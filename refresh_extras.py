#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Collect and speed-test all supplemental TVBox channels on GitHub Actions.

Targets come from the old TVBox channel set plus every channel name discovered
in the original candidate pool and current public feeds. Candidate URLs are
re-fetched from public feeds and original candidates, decoded, live-confirmed,
filtered to 1080p-or-better progressive video, and ranked by download speed.
Only channels with a verified qualifying line are published.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
from collections import defaultdict
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import build
import legacy_channels
import merge_tvbox


FEED_URLS = (
    "https://raw.githubusercontent.com/Supprise0901/TVBox_live/main/live.txt",
    "https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_cctv.m3u8",
    "https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_province.m3u8",
    "https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_pay.m3u8",
    "https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_all.m3u8",
    "https://raw.githubusercontent.com/vbskycn/iptv/master/tv/iptv4.m3u",
    "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/cn.m3u",
    "https://raw.githubusercontent.com/zxb7500644/tv-source/main/output/all.m3u",
)


def source_kind(origin):
    low = origin.lower()
    if "supprise0901/tvbox_live" in low:
        return "provider"
    if "best-fan/iptv-sources" in low:
        return "bestfan"
    if "vbskycn/iptv" in low:
        return "vbskycn"
    if "iptv-org/iptv" in low:
        return "iptvorg"
    if "zxb7500644/tv-source" in low:
        return "zxb7500644"
    return "other"


def load_main_keys(out_dir):
    keys = set()
    for filename in ("1080p.m3u", "4k.m3u"):
        path = Path(out_dir) / filename
        if not path.exists():
            continue
        for entry in merge_tvbox.parse_playlist(path):
            keys.add(merge_tvbox.channel_key(entry["name"]))
    return keys


def is_blocked_key(key):
    """主流程实测卡顿而被屏蔽的频道，补充流程也不允许重新收录。"""
    return key in {merge_tvbox.channel_key(name) for name in build.LAGGY_CHANNELS}


def is_acceptable(entry):
    """Only progressive 1080p+ streams, with enough speed margin over bitrate."""
    width = entry.get("w") or 0
    height = entry.get("h") or 0
    if width < 1920 or height < 1080 or entry.get("scan") != "p":
        return False
    speed = entry.get("download_mbps")
    bitrate = entry.get("mbps")
    if speed and bitrate and speed < bitrate * build.SPEED_HEADROOM:
        return False
    return True


def sort_candidates(entries, group):
    required = 2160 if group == "4K专区" else 1080

    def score(entry):
        height = entry.get("h", 0) or 0
        speed = entry.get("download_mbps", 0) or 0
        if height >= required:
            return (0, -speed, -height, entry.get("ms", 10**9), entry["url"])
        return (1, -height, -speed, entry.get("ms", 10**9), entry["url"])

    return sorted(entries, key=score)


def add_candidate(candidates, catalog, key, raw_name, url, src_kind, logo=""):
    if key not in catalog:
        return
    url = url.split("$", 1)[0].strip()
    if not url.startswith(("http://", "https://")) or url.count("://") != 1:
        return
    if any(item["url"] == url for item in candidates[key]):
        return
    if build.source_block_reason(key, url):
        return
    try:
        parts = urlsplit(url)
        host = parts.hostname
        if not host or parts.username is not None or re.search(r"[\x00-\x20\\|]", url):
            return
        if re.search(r"(?:[?&](?:password|username|user_id|msisdn)=|/v2/live/[^/]+/[^/]+/)", url, re.I):
            return
    except ValueError:
        return
    info = catalog[key]
    candidates[key].append({
        "name": raw_name, "url": url, "src": src_kind,
        "group": info["group"], "grp": info["group"], "ch": key,
        "logo": logo or "", "host": host,
    })


def load_feeds(timeout):
    def load(url):
        return build.load_source(url, timeout), url

    with cf.ThreadPoolExecutor(max_workers=6) as executor:
        return list(executor.map(load, FEED_URLS))


def add_classified(catalog, candidates, main_keys, row, src_kind, raw_name, url, logo=""):
    classified = None
    try:
        classified = legacy_channels.classify(row)
    except Exception:
        pass
    if not classified:
        return False
    group, display = classified
    display = merge_tvbox.clean_channel_name(display)
    key = merge_tvbox.channel_key(display)
    if key in main_keys or is_blocked_key(key):
        return False
    if key not in catalog:
        catalog[key] = {"key": key, "group": group, "name": display, "url": ""}
    add_candidate(candidates, catalog, key, raw_name, url, src_kind, logo)
    return True


def collect_catalog_and_candidates(out_dir, seed_path, original_path, feeds):
    main_keys = load_main_keys(out_dir)
    catalog = {}
    candidates = defaultdict(list)

    seed = merge_tvbox.parse_playlist(seed_path)
    for entry in seed:
        key = merge_tvbox.channel_key(entry["name"])
        if key in main_keys or key in catalog or is_blocked_key(key):
            continue
        catalog[key] = {
            "key": key, "group": entry["group"], "name": entry["name"],
            "url": entry["url_line"].split("$", 1)[0].strip(),
        }

    original = json.loads(Path(original_path).read_text(encoding="utf-8"))
    classified = 0
    for row in original:
        key = merge_tvbox.channel_key(row.get("name", ""))
        if is_blocked_key(key):
            continue
        if add_classified(catalog, candidates, main_keys, row,
                          row.get("source", "other"), row.get("name", ""),
                          row.get("url", "")):
            classified += 1

    for text, origin in feeds:
        if not text:
            continue
        kind = source_kind(origin)
        for entry in build.parse(text, origin):
            if is_blocked_key(merge_tvbox.channel_key(entry["name"])):
                continue
            row = {
                "source": kind, "group": entry.get("group", ""),
                "name": entry["name"], "url": entry["url"],
            }
            if add_classified(catalog, candidates, main_keys, row, kind,
                              entry["name"], entry["url"], entry.get("logo", "")):
                classified += 1

    for entry in seed:
        key = merge_tvbox.channel_key(entry["name"])
        if key in catalog:
            add_candidate(candidates, catalog, key, entry["name"],
                          entry["url_line"], "legacy")

    print(f"  原候选 {len(original)} 条，分类命中 {classified} 条；"
          f"目录 {len(catalog)} 个频道（已排除主流程 {len(main_keys)} 个）", flush=True)
    return catalog, candidates


def probe_candidates(candidates, workers, timeout):
    items = [item for entries in candidates.values() for item in entries]
    print(f"  探测 {len(items)} 条补充候选（超时 {timeout:g}s）", flush=True)
    # 复用主流程的按主机分批探测，避免同一 CDN 瞬间收到几十个并发连接。
    decoded, _ = build.probe_all(items, min(workers, 40), timeout)
    accepted = [entry for entry in decoded if is_acceptable(entry)]
    print(f"  符合 1080p+ 与速度要求 {len(accepted)}/{len(items)}", flush=True)
    return accepted


def confirm_choice(key, entry, timeout):
    try:
        return key, build.confirm_live(entry, timeout)
    except Exception:
        return key, None


def select_extras(catalog, decoded, workers, timeout):
    by_key = defaultdict(list)
    for entry in decoded:
        by_key[entry["ch"]].append(entry)
    queues = {
        key: sort_candidates(entries, catalog[key]["group"])
        for key, entries in by_key.items()
    }
    picked = {}
    rounds = 0
    with cf.ThreadPoolExecutor(max_workers=min(workers, 12)) as executor:
        while queues:
            rounds += 1
            batch = []
            exhausted = []
            for key, queue in queues.items():
                if not queue:
                    exhausted.append(key)
                    continue
                batch.append((key, queue.pop(0)))
            for key in exhausted:
                queues.pop(key, None)
            if not batch:
                break
            futures = [executor.submit(confirm_choice, key, entry, timeout)
                       for key, entry in batch]
            for future in cf.as_completed(futures):
                key, result = future.result()
                if result:
                    picked[key] = result
                    queues.pop(key, None)
            print(f"  直播确认第 {rounds} 轮：累计 {len(picked)}/{len(catalog)}", flush=True)
    return picked


def write_extras(path, catalog, picked):
    lines = ["#EXTM3U"]
    for key, info in catalog.items():
        result = picked.get(key)
        if not result:
            continue
        lines.append(f'#EXTINF:-1 group-title="{info["group"]}",{info["name"]}')
        lines.append(result["url"] + "$GitHub")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"  -> {path} ({len(picked)} 个补充频道，每频道 1 条)", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="output/extras.m3u")
    ap.add_argument("--catalog", default="seed/extra_channels.m3u")
    ap.add_argument("--original-candidates", default="seed/original_candidates.json")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--timeout", type=float, default=5)
    args = ap.parse_args(argv)
    if min(args.workers, args.timeout) <= 0:
        ap.error("workers and timeout must be positive")

    out_dir = Path(args.out).parent
    print("[补充 1/4] 读取公开上游与原候选池", flush=True)
    feeds = load_feeds(timeout=20)
    catalog, candidates = collect_catalog_and_candidates(
        out_dir, args.catalog, args.original_candidates, feeds,
    )
    total = sum(len(entries) for entries in candidates.values())
    print(f"  候选 {total} 条，覆盖 {sum(1 for v in candidates.values() if v)}/"
          f"{len(catalog)} 个补充频道", flush=True)

    decoded = probe_candidates(candidates, args.workers, args.timeout)
    print("[补充 2/4] 连续分片复核并按下载速度选线", flush=True)
    picked = select_extras(catalog, decoded, args.workers, args.timeout)
    missing = [info["name"] for key, info in catalog.items() if key not in picked]
    shown = "、".join(missing[:80]) + ("……" if len(missing) > 80 else "")
    print(f"  直播确认通过 {len(picked)}/{len(catalog)}；未通过 {len(missing)} 个："
          + (shown if shown else "无"), flush=True)
    print("[补充 3/4] 写入补充频道列表", flush=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_extras(args.out, catalog, picked)
    print("[补充 4/4] 完成", flush=True)
    return 0 if picked else 1


if __name__ == "__main__":
    raise SystemExit(main())
