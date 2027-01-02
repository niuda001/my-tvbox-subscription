#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build.py — 央视全频道 + 卫视全频道直播源自动构建

流程: 拉多上游 -> 归一化频道 -> 逐条探测真实分辨率/码率 -> 每台按画质排序取前 N -> 生成 m3u

用法:
  python build.py                 # 全量构建
  python build.py --per 5         # 每频道保留 5 条备源
  python build.py --workers 40    # 并发数
  python build.py --timeout 5     # 单流超时
"""
from __future__ import annotations
import argparse
import concurrent.futures as cf
from collections import Counter, defaultdict
from http.client import HTTPException
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

import hls

# 下载速度至少要是码率的这个倍数，才发布；否则播放时容易卡顿。
# 1.5 倍表示留出 50% 的缓冲余量。
SPEED_HEADROOM = 1.5
# 实测在电视上播放卡顿的频道：即使云端测速通过也直接过滤，不再发布。
LAGGY_CHANNELS = frozenset({"CCTV-4K", "河北卫视4K"})
# 因为速度不达标而被剔除的候选，写入日志便于核对（仅本次进程内有效）。
SPEED_REJECTED = []

ATTR = re.compile(r"([\w-]+)=\"([^\"]*)\"")
TAIL = re.compile(r"\s*[\[(（【][^\])）】]*[\]）】]|\s*-\s*(sdr|hdr|hevc|h264|h265|2160p?)\b.*$", re.I)
MIRRORS = ("{u}", "https://gh-proxy.com/{u}", "https://gh.bravetimes.cn/{u}", "https://ghfast.top/{u}")
# Max4ev1r 每天实测并发布的国内快源。它的线路优先参与选择，但仍需通过本项目的
# 坏源过滤、真实解码和连续分片复核；不通过时自动回退到原有上游。
FAST_SOURCE = "https://raw.githubusercontent.com/Max4ev1r/iptv-subscription/main/tv.m3u"
PRIORITY_SOURCES = frozenset({FAST_SOURCE})


# ---------------- 频道归一化 ----------------
SAT = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", "东方", "江苏",
       "浙江", "安徽", "东南", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西",
       "海南", "重庆", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏",
       "新疆", "深圳", "三沙", "厦门", "延边", "兵团", "大湾区"]
SAT_ALIAS = {"上海": "东方", "福建": "东南"}
SAT4K = ["北京", "东方", "江苏", "浙江", "湖南", "广东", "深圳", "四川", "山东", "河南", "河北"]


def strip_name(n):
    return (TAIL.sub("", n).strip() or n).strip()


def canon(name):
    """返回 (标准频道名, 分组) 或 (None, None)"""
    n = strip_name(name)
    s = re.sub(r"[\s\-_·]", "", n).lower()
    s = re.sub(r"[（(].*?[)）]", "", s)
    if not s:
        return None, None

    # 央视 4K / 8K
    if "cctv" in s:
        if "8k" in s:
            return "CCTV-8K", "央视4K"
        if "4k" in s:
            if re.search(r"cctv16", s):
                return "CCTV-16 4K", "央视4K"
            return "CCTV-4K", "央视4K"
        if re.search(r"cctv5\+|cctv5p|cctv5赛事|cctv5体育赛事", s):
            return "CCTV-5+", "央视"
        m = re.search(r"cctv(\d{1,2})", s)
        if m and 1 <= int(m.group(1)) <= 17:
            return "CCTV-" + str(int(m.group(1))), "央视"
        return None, None

    if "cgtn" in s:
        if "纪录" in s or "记录" in s or "doc" in s:
            return "CGTN 纪录", "央视"
        if re.search(r"(?:西|俄|法|阿)语|spanish|french|arabic|russian", s):
            return None, None
        return "CGTN", "央视"

    # “内蒙古蒙古语卫视”不是内蒙古卫视的汉语频道，不要合并到同一频道。
    if ("内蒙古" in s or "内蒙" in s) and ("蒙语" in s or "蒙古语" in s):
        return None, None

    for alias, std in SAT_ALIAS.items():
        s = s.replace(alias + "卫视", std + "卫视")
    # 卫视 4K
    if "4k" in s:
        for p in SAT4K:
            if p in s:
                return p + "卫视4K", "卫视4K"
        if "苏州" in s:
            return "苏州4K", "卫视4K"
        if "南国" in s:
            return "南国都市4K", "卫视4K"
        if "欢笑" in s:
            return "欢笑剧场4K", "付费"
        return None, None

    # 普通卫视
    for p in SAT:
        if p in s and "卫视" in s:
            return p + "卫视", "卫视"
    if re.search(r"(?:中国教育|中教|cetv)(?:电视台)?1(?!\d)", s):
        return "中国教育1", "卫视"
    return None, None


# ---------------- 抓取 ----------------
def mirror_list(url):
    out = [m.format(u=url) for m in MIRRORS]
    m = re.match(r"https?://raw\.githubusercontent\.com/([^/]+)/([^/]+)/(?:refs/heads/)?([^/]+)/(.+)", url)
    if m:
        out.append("https://cdn.jsdelivr.net/gh/%s/%s@%s/%s" % m.groups())
    return list(dict.fromkeys(out))


def load_source(url, timeout=20):
    last = ""
    for cand in mirror_list(url):
        try:
            _, raw = hls.fetch(cand, timeout, 8 << 20)
            txt = raw.decode("utf-8-sig", "replace")
            if "#EXTINF" in txt or "#genre#" in txt or re.search(r",\s*(https?|rtmp|rtp)://", txt):
                return txt
        except (OSError, ValueError, EOFError, HTTPException) as e:
            last = type(e).__name__
    print("  [skip] %s (%s)" % (url, last), file=sys.stderr)
    return None


def parse(text, origin):
    out, group = [], ""
    lines = [l.strip() for l in text.replace("\r", "").split("\n")]
    for i, ln in enumerate(lines):
        if not ln or ln.startswith("#EXTM3U"):
            continue
        if ln.startswith("#EXTINF"):
            attrs = {k.lower(): v for k, v in ATTR.findall(ln)}
            body = ATTR.sub("", ln)
            name = body.split(",", 1)[-1].strip() if "," in body else ""
            if attrs.get("group-title"):
                group = attrs["group-title"]
            for j in range(i + 1, min(i + 5, len(lines))):
                nx = lines[j]
                if nx.startswith("#EXTINF"):
                    break
                if nx and not nx.startswith("#"):
                    out.append({"name": name, "url": nx, "logo": attrs.get("tvg-logo", ""),
                                "group": attrs.get("group-title", group), "src": origin})
                    break
            continue
        if ln.endswith(",#genre#"):
            group = ln[:-8].strip()
            continue
        if ln.startswith("#"):
            continue
        name, _, address = ln.partition(",")
        if re.match(r"^(https?|rtmp|rtp|rtsp|udp)://", address.strip()):
            out.append({"name": name.strip(), "url": address.strip(), "logo": "",
                        "group": group, "src": origin})
    return out


# ---------------- 探测和复核 ----------------
# 观看端重复测试时这些 CCTV-3 入口重置连接。仅排除对应频道，不影响其他台。
EXCLUDED_HOSTS = {
    "CCTV-3": {
        "69.30.245.50", "173.208.212.130", "204.12.221.218", "198.204.228.26", "192.151.150.154",
    },
}

# 上游会把个别源标到错误的频道。下面只拦截“指定频道 + 指定地址”的组合，
# 避免同一地址在正确频道下被误删。规则来自电视/播放器画面逐条复核。
# 频道 "*" 表示所有频道。
SOURCE_BLOCKLIST = (
    ("*", re.compile(r"(?i)siauliairsavlt\.pw(?:/|$)"), "俄语付费提示页"),
    ("*", re.compile(r"(?i)cdn5\.163189\.xyz/163189/ngds(?:$|[?#])"), "HLS 分片扩展名异常"),
    ("*", re.compile(r"(?i)kazmazpaz\.ru(?:/|$)"), "俄语付费提示页"),
    ("CCTV-2", re.compile(r"(?i)^https?://p2\.bdstatic\.com/rtmp\.liveshow\.lss-user\.baidubce\.com/"), "实为 CCTV-1"),
    ("CCTV-4", re.compile(r"(?i)^https?://[^/]*wcetv\.com/"), "CCTV-4 美洲版，非主频道"),
    ("CCTV-5", re.compile(r"(?i)(?:[?&]id=cctv5p(?:&|$)|(?:/|_)cctv5p(?:[._/-]|$))"), "实为 CCTV-5+"),
    ("CCTV-8", re.compile(r"(?i)(?:[?&]id=cctv8k(?:&|$)|(?:/|_)cctv8k(?:[._/-]|$))"), "实为 CCTV-8K"),
    ("CCTV-10", re.compile(r"(?i)^https?://221\.226\.51\.220:50081/newlive/live/hls/11/"), "实为 CCTV-11"),
    ("CCTV-13", re.compile(r"(?i)^https?://118\.122\.144\.115:8888/newlive/live/hls/14/"), "实为 CCTV-14"),
    ("CCTV-14", re.compile(r"(?i)^https?://221\.226\.51\.220:50081/newlive/live/hls/15/"), "实为 CCTV-15"),
    ("CCTV-14", re.compile(r"(?i)^https?://event\.pull\.hebtv\.com/jishi/cp2\.m3u8(?:$|[?#])"), "TVU 测试画面，非 CCTV-14"),
    ("CCTV-16", re.compile(r"(?i)^https?://219\.147\.245\.238:25480/newlive/live/hls/17/"), "实为 CCTV-17"),
    ("CCTV-17", re.compile(r"(?i)^https?://113\.195\.172\.192:1808/hls/42/"), "实为 CCTV-16"),
    ("CCTV-17", re.compile(r"(?i)^https?://36\.110\.54\.118:866/hls/18/"), "实为 CGTN 西语"),
    ("东方卫视", re.compile(r"(?i)^https?://222\.90\.21\.30:9901/hls/20/"), "实为陕西新闻资讯"),
    ("山东卫视", re.compile(r"(?i)^https?://222\.90\.21\.30:9901/hls/26/"), "实为北京卫视"),
    ("广东卫视", re.compile(r"(?i)^https?://222\.90\.21\.30:9901/hls/22/"), "实为陕西银龄"),
    ("湖北卫视", re.compile(r"(?i)^https?://222\.90\.21\.30:9901/hls/19/"), "实为陕西卫视"),
    ("广东卫视", re.compile(r"(?i)(?:^|/)nfws(?:\.m3u8)?(?:$|[?#])"), "实为大湾区卫视"),
    ("山西卫视", re.compile(r"(?i)G_SHANXI-HQ"), "实为陕西卫视"),
    ("陕西卫视", re.compile(r"(?i)(?:^|[/_.-])sxws(?:hd)?(?:[._/-]|$)"), "实为山西卫视"),
    ("新疆卫视", re.compile(r"(?i)218\.84\.12\.186:8001/hls/main/playlist\.m3u8"), "实为奎屯 KTTV-1"),
    ("东南卫视", re.compile(r"(?i)^https?://101\.66\.(?:198\.104|199\.59):9901/tsfile/live/0137_1"), "实为东方卫视"),
    ("东南卫视", re.compile(r"(?i)live\.zohi\.tv/video/s10001-fztv-3"), "实测为不可用提示页"),
    ("河北卫视", re.compile(r"(?i)^https?://101\.66\.(?:195\.168|198\.104):9901/tsfile/live/0117_1"), "实为湖北卫视"),
    ("厦门卫视", re.compile(r"(?i)^https?://120\.40\.39\.246:352/newlive/live/hls/28/"), "实为深圳卫视"),
    ("欢笑剧场4K", re.compile(r"(?i)hxjchd"), "实为多彩文体 4K"),
    ("中国教育1", re.compile(r"(?i)^https?://[^/]*wcetv\.com/"), "实为美国 WCETV 频道"),
    ("内蒙古卫视", re.compile(r"(?i)^https?://play1-qk\.nmtv\.cn/live/1769652018126032\.m3u8(?:$|[?#])"), "实为内蒙古蒙语卫视"),
)


def source_block_reason(ch, url):
    """返回该地址在此频道下被拦截的原因；未命中则返回 None。"""
    for channel, pattern, reason in SOURCE_BLOCKLIST:
        if (channel == "*" or channel == ch) and pattern.search(url):
            return reason
    return None


# 观看端验证过的主机。仍从当日上游获取播放地址，全部失效时再尝试其他主机。
PREFERRED_HOSTS = {
    "CCTV-3": (
        "shangyan-livod-cdn.cmsrict.com",
        "153.0.171.163",
        "221.7.175.154",
        "222.223.41.27",
        "113.195.172.192",
    ),
    "CCTV-4": ("122.136.195.178", "shangyan-livod-cdn.cmsrict.com"),
    "CGTN": (
        "english-livebkali.cgtn.com",
        "english-livetx.cgtn.com",
        "amg00405-rakutentv-cgtn-rakuten-i9tar.amagi.tv",
    ),
    "山西卫视": ("173.208.212.130", "192.151.150.154"),
    "广东卫视": ("192.151.150.154",),
    "湖北卫视": ("221.14.142.118",),
    "中国教育1": ("shangyan-livod-cdn.cmsrict.com",),
}


def collect(documents):
    # 先识别频道再去重，防止同一地址被上游的无关条目抢占。
    pool = {}
    blocked = Counter()
    for text, origin in documents:
        if not text:
            continue
        entries = parse(text, origin)
        print(f"  {len(entries):6d} 条 <- {origin}", flush=True)
        for e in entries:
            ch, group = canon(e["name"])
            url = e["url"].split("$", 1)[0].strip()
            if not ch or not url.startswith(("https://", "http://")):
                continue
            # 同一地址被拼接多次的坏条目（例如上游把两个源用分号接在一起）。
            if url.count("://") != 1:
                continue
            reason = source_block_reason(ch, url)
            if reason:
                blocked[ch] += 1
                continue
            try:
                parts = urlsplit(url)
                host = parts.hostname
                if not host or parts.username is not None or re.search(r"[\x00-\x20\\|]", url):
                    continue
                if re.search(r"(?:[?&](?:password|username|user_id|msisdn)=|/v2/live/[^/]+/[^/]+/)", url, re.I):
                    continue
            except ValueError:
                continue
            if host in EXCLUDED_HOSTS.get(ch, ()):
                continue
            if url in pool:
                old = pool[url]
                if ch.endswith("4K") and old["ch"] == ch[:-2]:
                    old.update(ch=ch, grp=group)
                if origin in PRIORITY_SOURCES and old["ch"] == ch:
                    old["feed_priority"] = 0
                continue
            e.update(url=url, ch=ch, grp=group, host=host,
                     feed_priority=0 if origin in PRIORITY_SOURCES else 1)
            pool[url] = e
    if blocked:
        print("  已过滤已知错台/坏源：" + "、".join(
            f"{ch}×{n}" for ch, n in sorted(blocked.items())
        ), flush=True)
    return list(pool.values())


def probe(entry, timeout):
    started = time.monotonic()
    try:
        pl = hls.playlist(entry["url"], timeout)
        observed = time.monotonic()
        info = hls.inspect_segment(pl, timeout)
        ms = round((time.monotonic() - started) * 1000)
        return dict(entry, **info, ms=ms, playlist=pl, observed=observed, tier="decoded")
    except HTTPError as exc:
        return {"tier": "http", "code": exc.code}
    except (URLError, TimeoutError, ConnectionError):
        return {"tier": "unreachable"}
    except (OSError, ValueError, EOFError, HTTPException, OverflowError):
        return {"tier": "invalid"}


def probe_all(pool, workers, timeout):
    # 同一入口最多四路并发。若整个入口都无法建立连接，不对数百个频道重复等待。
    hosts = defaultdict(list)
    for e in pool:
        hosts[e["host"]].append(e)

    def probe_batch(batch):
        results = []
        failures = 0
        for entry in batch:
            preferred = entry["host"] in PREFERRED_HOSTS.get(entry["ch"], ())
            if failures >= 4 and not preferred:
                results.append({"tier": "skipped"})
                continue
            result = probe(entry, timeout)
            if preferred and result["tier"] == "unreachable":
                result = probe(entry, timeout)
            results.append(result)
            if result["tier"] == "unreachable":
                failures += 1
            else:
                failures = 0
        return results

    batches = []
    for entries in sorted(hosts.values(), key=len, reverse=True):
        entries.sort(key=lambda e: "4K" not in e["ch"] and "8K" not in e["ch"])
        batches.extend(entries[i::4] for i in range(min(4, len(entries))))
    decoded, counts = [], Counter()
    with cf.ThreadPoolExecutor(max_workers=workers) as executor:
        tasks = [executor.submit(probe_batch, batch) for batch in batches]
        for future in cf.as_completed(tasks):
            before = counts.total()
            for r in future.result():
                counts[r["tier"]] += 1
                if r["tier"] == "decoded":
                    decoded.append(r)
            if counts.total() // 200 != before // 200 or counts.total() == len(pool):
                print(f"  {counts.total()}/{len(pool)}，解出音视频 {len(decoded)}", flush=True)
    print("  探测结果", dict(counts), flush=True)
    return decoded, counts


def confirm_live(entry, timeout):
    previous = entry["playlist"]
    wait_until = entry["observed"] + previous.interval + 1
    time.sleep(max(0, wait_until - time.monotonic()))
    try:
        # 从发布给播放器的原始入口重走跳转。旧的子清单可用时，入口仍可能已失效。
        current = hls.playlist(entry["url"], timeout)
        if not hls.advanced(previous, current) or current.segment == previous.segment:
            return None
        info = hls.inspect_segment(current, timeout, verify_uhd=is_uhd(entry))
        if any(info[k] != entry[k] for k in ("w", "h", "scan")):
            return None
        if info.get("slow") or not has_enough_speed(info):
            SPEED_REJECTED.append({
                "ch": entry.get("ch"), "url": entry["url"],
                "h": info.get("h"), "mbps": info.get("mbps"),
                "download_mbps": info.get("download_mbps"),
            })
            return None
        return dict(entry, **info, tier="ok")
    except (OSError, ValueError, HTTPException, EOFError, OverflowError):
        pass
    return None


def is_uhd(e):
    return e["w"] >= 3840 and e["h"] >= 2160


def has_enough_speed(entry):
    """下载速度必须达到码率的 SPEED_HEADROOM 倍，未知码率时按通过处理。"""
    speed = entry.get("download_mbps") or 0
    bitrate = entry.get("mbps") or 0
    if not speed or not bitrate:
        return True
    return speed >= bitrate * SPEED_HEADROOM


def classify(entry):
    e = entry.copy()
    if e["ch"].endswith(("卫视", "卫视4K")):
        base = e["ch"].removesuffix("4K")
        e["ch"] = base + "4K" if is_uhd(e) else base
    if e["grp"] != "付费":
        family = e["grp"].removesuffix("4K")
        e["grp"] = family + "4K" if is_uhd(e) else family
    return e


def route_hosts(entry):
    return entry["host"], entry.get("media_host") or entry["host"]


def rank(e, used_hosts=()):
    """优先画质，同档备线尽量分散到不同入口和分片主机。"""
    preferred = PREFERRED_HOSTS.get(e["ch"], ())
    priority = preferred.index(e["host"]) if e["host"] in preferred else len(preferred)
    host, media = route_hosts(e)
    shared = host in used_hosts or media in used_hosts
    return (-e["h"], -e["w"], shared, e["scan"] != "p", e.get("feed_priority", 1),
            priority, e.get("slow", False), bool(used_hosts) and media != host, -e["fps"],
            not e["hdr"], -e["depth"], -e["mbps"], e["ms"], e["url"])


def label(e):
    bits = [f'{e["w"]}x{e["h"]}{e["scan"]}', e["codec"].upper()]
    if e["fps"]:
        bits.append(f'{e["fps"]:g}fps')
    if e["depth"] > 8:
        bits.append(f'{e["depth"]}bit')
    if e["hdr"]:
        bits.append(e["hdr"])
    if e["mbps"]:
        bits.append(f'{e["mbps"]:g}Mbps')
    bits.append(f'{e["ms"]}ms')
    if e.get("slow"):
        bits.append("缓冲风险")
    return " [" + "|".join(bits) + "]"


def select_live(decoded, per, workers, timeout):
    candidates = defaultdict(list)
    fallback = defaultdict(list)
    for entry in decoded:
        e = classify(entry)
        ch = e["ch"]
        if ch in LAGGY_CHANNELS:
            continue
        entries = candidates[ch]
        preferred = PREFERRED_HOSTS.get(ch)
        if (preferred and e["host"] not in preferred and not is_uhd(e)
                and e.get("feed_priority", 1) != 0):
            fallback[ch].append(e)
        else:
            entries.append(e)

    # 先复核每台的高画质候选。未通过时继续从同频道候选里补位。
    picked = defaultdict(list)
    checked = 0
    with cf.ThreadPoolExecutor(max_workers=min(workers, 24)) as executor:
        while True:
            batch = []
            for ch, entries in candidates.items():
                # 每台最多保留 per 条。已有观看端可用线路时，不用仅云端验证的线路凑数。
                if not entries and not picked[ch] and ch in fallback:
                    entries.extend(fallback.pop(ch))
                slots = per - len(picked[ch])
                hosts = {host for item in picked[ch] for host in route_hosts(item)}
                for _ in range(min(slots, len(entries))):
                    candidate = min(entries, key=lambda item: rank(item, hosts))
                    entries.remove(candidate)
                    hosts.update(route_hosts(candidate))
                    batch.append(candidate)
            if not batch:
                break
            checked += len(batch)
            for e in executor.map(lambda item: confirm_live(item, timeout), batch):
                if e:
                    picked[e["ch"]].append(e)
    return {ch: sorted(entries, key=rank) for ch, entries in picked.items() if entries}, checked


CCTV_ORDER = [f"CCTV-{i}" for i in range(1, 18)]
CCTV_ORDER.insert(5, "CCTV-5+")
CCTV_ORDER.extend(["CCTV-4K", "CCTV-8K", "CCTV-16 4K", "CGTN", "CGTN 纪录"])
ORDER = {ch: index for index, ch in enumerate(CCTV_ORDER)}


def fongmi_line(number, e):
    details = [f"线路{number}", f'{e["h"]}{e["scan"]}', e["codec"].upper()]
    if e["hdr"]:
        details.append(e["hdr"])
    if e["mbps"]:
        details.append(f'{e["mbps"]:g}Mbps')
    if e.get("slow"):
        details.append("缓冲风险")
    return e["url"] + "$" + " ".join(details)


def fongmi_rows(ordered):
    # 影视按分组和逗号后的显示名合并频道，线路说明放在地址的 $ 后面。
    groups = defaultdict(list)
    for entries in ordered.values():
        groups[entries[0]["grp"]].append(entries)
    for group, channels in groups.items():
        for entries in channels:
            name = entries[0]["ch"]
            logo = next((e["logo"] for e in entries if e["logo"]), "")
            for number, e in enumerate(entries, 1):
                yield name, group, logo, name, fongmi_line(number, e)


def write_playlist(path, rows, epg):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(f'#EXTM3U x-tvg-url="{epg}"\n')
        count = 0
        for name, group, logo, title, url in rows:
            tags = f'tvg-name="{name}"'
            if logo.startswith(("http://", "https://")) and '"' not in logo:
                tags += f' tvg-logo="{logo}"'
            tags += f' group-title="{group}"'
            f.write(f'#EXTINF:-1 {tags},{title}\n{url}\n')
            count += 1
    print(f"  -> {path} ({count} 条)")


def emit(path, items, epg):
    rows = ((e["ch"], e["grp"], e["logo"], e["ch"] + label(e), e["url"]) for e in items)
    write_playlist(path, rows, epg)


APTV_EPG = "https://epg.aptv.app/pp.xml.gz,https://epg.aptv.app/xml"
APTV_CHANNEL_IDS = {
    "CCTV-5+": "CCTV5PLUS",
    "CGTN 纪录": "CGTN纪录",
    "河北卫视4K": "河北4K",
}


def aptv_channel_id(ch):
    """把频道名映射为 APTV/EPG 使用的 tvg-id。"""
    match = re.fullmatch(r"CCTV-(\d+)", ch)
    if match:
        return "CCTV" + match.group(1)
    if ch in ("CCTV-4K", "CCTV-8K"):
        return ch.replace("-", "")
    return APTV_CHANNEL_IDS.get(ch, ch)


def aptv_group(e):
    return "4K/8K" if is_uhd(e) else e["grp"]


def write_aptv_playlist(path, items):
    """生成 APTV 专用 M3U：干净频道名、tvg-id/台标/分组和官方 EPG。"""
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(f'#EXTM3U x-tvg-url="{APTV_EPG}"\n')
        f.write("#EXT-X-APP APTV\n")
        f.write("#EXT-X-APTV-TYPE remote\n")
        for e in items:
            name = e["ch"]
            tags = f'tvg-id="{aptv_channel_id(name)}" tvg-name="{name}"'
            logo = e.get("logo", "")
            if (logo.startswith(("http://", "https://")) and '"' not in logo
                    and "\n" not in logo and "\r" not in logo):
                tags += f' tvg-logo="{logo}"'
            tags += f' group-title="{aptv_group(e)}"'
            f.write(f"#EXTINF:-1 {tags},{name}\n{e['url']}\n")
    print(f"  -> {path} ({len(items)} 条)")


def report(path, picked, counts, checked, feeds):
    total = sum(map(len, picked.values()))
    missing = [ch for ch in CCTV_ORDER + [p + "卫视" for p in SAT] if ch not in picked]
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("# 构建报告\n\n")
        f.write(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
        f.write(f" ｜ 上游 {sum(bool(doc) for doc, _ in feeds)}/{len(feeds)}")
        f.write(f" ｜ 去重候选 {counts.total()} ｜ 解出音视频 {counts['decoded']}")
        f.write(f" ｜ 复核 {checked} ｜ 保留 {total} 条 ｜ 频道 {len(picked)} 个\n\n")
        f.write("## 超高清实测\n\n")
        uhd = [e for entries in picked.values() for e in entries if is_uhd(e)]
        if any(e.get("slow") for e in uhd):
            f.write("标有“缓冲风险”的线路在本次构建网络中分片采样下载速率低于分片码率，其他地区可能不同。\n\n")
        if not uhd:
            f.write("本轮未找到通过解码及直播复核的 2160p 或以上线路。\n\n")
        for e in uhd:
            speed = e.get("download_mbps")
            speed_text = f'，实测下载 {speed:g} Mbps' if speed else ''
            f.write(f'- {e["ch"]}{label(e)}{speed_text}\n')
        f.write("\n## 各频道首选线路\n\n")
        f.write("以下各列来自同一条首选线路。耗时包含清单读取、分片采样和解码，码率按整段长度估算。"
                "检测结果只代表本次构建网络，不保证各地区都能播放。\n\n")
        f.write("| 频道 | 分组 | 保留源 | 分辨率 | 编码 | 帧率 | 分片码率 | 耗时 |\n")
        f.write("|---|---|---:|---|---|---:|---:|---:|\n")
        for ch, entries in picked.items():
            e = entries[0]
            bitrate = f'{e["mbps"]:g} Mbps' if e["mbps"] else "—"
            fps = f'{e["fps"]:g}' if e["fps"] else "—"
            f.write(f'| {ch} | {e["grp"]} | {len(entries)} | {e["w"]}x{e["h"]}{e["scan"]} | '
                    f'{e["codec"].upper()} {e["hdr"]} | {fps} | {bitrate} | {e["ms"]}ms |\n')
        f.write("\n本轮缺少的常规频道：" + ("、".join(missing) or "无") + "\n")
        f.write(f"\n连接异常 {counts['unreachable']} 条，HTTP 错误 {counts['http']} 条，"
                f"清单或音视频无效 {counts['invalid']} 条，连续失败跳过 {counts['skipped']} 条。"
                f"复核未通过 {checked - total} 条。\n")
        f.write("\n## 订阅读取情况\n\n")
        for doc, url in feeds:
            f.write(f"- {'成功' if doc else '失败'} · {url}\n")


def publish(args, picked, counts, checked, feeds):
    ordered = {ch: picked[ch] for ch in sorted(picked, key=lambda ch: (ORDER.get(ch, 99), ch))}
    all_items = [e for entries in ordered.values() for e in entries]
    published = [
        e for e in all_items
        if is_uhd(e) or (e["w"], e["h"], e["scan"]) == (1920, 1080, "p")
    ]
    lists = {
        "4k": [e for e in all_items if is_uhd(e)],
        "1080p": [e for e in all_items if (e["w"], e["h"], e["scan"]) == (1920, 1080, "p")],
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # 发布 1080p、4K/8K 两份 TVBox 列表，并另生成 APTV 专用列表；旧产物清理掉。
    for stale in ("cctv.m3u", "satellite.m3u", "best.m3u", "all.m3u", "fongmi.m3u"):
        (out / stale).unlink(missing_ok=True)
    for name, items in lists.items():
        emit(out / (name + ".m3u"), items, args.epg)
    emit(out / "tvbox.m3u", published, args.epg)
    write_aptv_playlist(out / "aptv.m3u", published)
    report(out / "report.md", ordered, counts, checked, feeds)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default="sources.txt")
    ap.add_argument("--out", default="output")
    ap.add_argument("--per", type=int, default=5)
    ap.add_argument("--workers", type=int, default=40)
    ap.add_argument("--timeout", type=float, default=5)
    ap.add_argument("--min-channels", type=int, default=1)
    ap.add_argument("--epg", default="https://epg.112114.xyz/eps.xml")
    args = ap.parse_args()
    if min(args.per, args.workers, args.timeout, args.min_channels) <= 0:
        ap.error("数量、并发数和超时必须为正数")
    lines = Path(args.sources).read_text(encoding="utf-8-sig").splitlines()
    urls = list(dict.fromkeys(u.strip() for u in lines if u.strip() and not u.lstrip().startswith("#")))
    start = time.monotonic()
    print(f"[1/4] 读取 {len(urls)} 个上游", flush=True)
    with cf.ThreadPoolExecutor(max_workers=8) as executor:
        feeds = list(zip(executor.map(load_source, urls), urls))
    pool = collect(feeds)
    print(f"[2/4] 分片解码 {len(pool)} 条候选", flush=True)
    decoded, counts = probe_all(pool, args.workers, args.timeout)
    print("[3/4] 复核直播分片，按画质补位", flush=True)
    picked, checked = select_live(decoded, args.per, args.workers, args.timeout)
    if SPEED_REJECTED:
        names = "、".join(
            f'{r["ch"]}({r["mbps"] or 0:g}→{r["download_mbps"] or 0:g}Mbps)'
            for r in SPEED_REJECTED
        )
        print(f"  速度不达标已过滤 {len(SPEED_REJECTED)} 条：{names}", flush=True)
    if len(picked) < args.min_channels:
        print(f"仅 {len(picked)} 个频道通过检测，保留原有输出。", file=sys.stderr)
        return 1
    print("[4/4] 生成订阅和报告", flush=True)
    publish(args, picked, counts, checked, feeds)
    print(f"完成 {time.monotonic() - start:.0f}s ｜ 频道 {len(picked)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
