#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild the supplemental TVBox channels from current public feeds.

The old TVBox list was itself built from public feeds.  Keep its channel
catalog (seed/extra_channels.m3u), collect fresh candidate URLs from every
current feed (plus the old URL as a fallback candidate), decode and verify
them live on GitHub Actions, then choose the fastest working line per channel.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
from collections import defaultdict
from pathlib import Path
import re
from urllib.parse import urlsplit

import build
import legacy_channels
import merge_tvbox


EXTRA_SOURCES = (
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


def load_catalog(path):
    catalog = {}
    for entry in merge_tvbox.parse_playlist(path):
        key = merge_tvbox.channel_key(entry["name"])
        if key in catalog:
            continue
        url = entry["url_line"].split("$", 1)[0].strip()
        catalog[key] = {
            "key": key, "group": entry["group"], "name": entry["title"], "url": url,
        }
    return catalog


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


def load_feeds(source_file, timeout):
    urls = []
    for line in Path(source_file).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    for url in EXTRA_SOURCES:
        if url not in urls:
            urls.append(url)
    urls = list(dict.fromkeys(urls))

    def load(url):
        return build.load_source(url, timeout), url

    with cf.ThreadPoolExecutor(max_workers=6) as executor:
        return list(executor.map(load, urls))


def collect_candidates(catalog, feeds):
    candidates = defaultdict(list)
    for key, info in catalog.items():
        add_candidate(candidates, catalog, key, info["name"], info["url"], "legacy")
    for text, origin in feeds:
        if not text:
            continue
        kind = source_kind(origin)
        for entry in build.parse(text, origin):
            row = {
                "source": kind, "group": entry.get("group", ""),
                "name": entry["name"], "url": entry["url"],
            }
            try:
                classified = legacy_channels.classify(row)
            except Exception:
                classified = None
            if not classified:
                continue
            _, display = classified
            key = merge_tvbox.channel_key(display)
            if key in catalog:
                add_candidate(candidates, catalog, key, entry["name"], entry["url"],
                              kind, entry.get("logo", ""))
    return candidates


def probe_candidates(candidates, workers, timeout):
    items = [item for entries in candidates.values() for item in entries]
    decoded = []
    print(f"  探测 {len(items)} 条补充候选（超时 {timeout:g}s）", flush=True)
    with cf.ThreadPoolExecutor(max_workers=min(workers, 32)) as executor:
        futures = [executor.submit(build.probe, item, timeout) for item in items]
        for index, future in enumerate(cf.as_completed(futures), 1):
            try:
                result = future.result()
            except Exception:
                continue
            if result.get("tier") == "decoded":
                decoded.append(result)
            if index % 100 == 0:
                print(f"  {index}/{len(items)}，解出音视频 {len(decoded)}", flush=True)
    print(f"  解出音视频 {len(decoded)}/{len(items)}", flush=True)
    return decoded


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
    with cf.ThreadPoolExecutor(max_workers=min(workers, 24)) as executor:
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
    ap.add_argument("--catalog", default="seed/extra_channels.m3u")
    ap.add_argument("--sources", default="sources.txt")
    ap.add_argument("--out", default="output/extras.m3u")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--timeout", type=float, default=5)
    args = ap.parse_args(argv)
    if min(args.workers, args.timeout) <= 0:
        ap.error("workers and timeout must be positive")

    catalog = load_catalog(args.catalog)
    print(f"[补充 1/3] 频道目录 {len(catalog)} 个，读取公开上游", flush=True)
    feeds = load_feeds(args.sources, timeout=20)
    candidates = collect_candidates(catalog, feeds)
    covered = sum(1 for entries in candidates.values() if entries)
    total = sum(len(entries) for entries in candidates.values())
    print(f"  候选 {total} 条，覆盖 {covered}/{len(catalog)} 个补充频道", flush=True)
    decoded = probe_candidates(candidates, args.workers, args.timeout)
    print("[补充 2/3] 连续分片复核并按速度选线", flush=True)
    picked = select_extras(catalog, decoded, args.workers, args.timeout)
    missing = [info["name"] for key, info in catalog.items() if key not in picked]
    print(f"  通过验证 {len(picked)}/{len(catalog)}；未通过："
          + ("、".join(missing) if missing else "无"), flush=True)
    print("[补充 3/3] 写入补充频道列表", flush=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_extras(args.out, catalog, picked)
    return 0 if picked else 1


if __name__ == "__main__":
    raise SystemExit(main())
