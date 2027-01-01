#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 GitHub 每日实测结果与原有电视列表的补充频道合并成单条 TVBox 订阅。

主流程产出的央视、卫视和 4K 频道直接覆盖同名条目；旧电视列表中不在主流程里的
地方、专题频道从 seed/extra_channels.m3u 补入。每个频道只输出一条线路。
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

GROUP_ORDER = {"4K专区": 0, "央视频道": 1, "卫视地方": 2, "其他频道": 3}
GROUP_MAP = {"央视": "央视频道", "卫视": "卫视地方", "卫视4K": "4K专区",
             "央视4K": "4K专区", "付费": "其他频道"}
GROUP_OVERRIDES = {"中国教育1": "其他频道"}

CCTV_LABELS = {
    1: "综合", 2: "财经", 3: "综艺", 4: "中文国际", 5: "体育", 6: "电影",
    7: "国防军事", 8: "电视剧", 9: "纪录", 10: "科教", 11: "戏曲",
    12: "社会与法", 13: "新闻", 14: "少儿", 15: "音乐", 16: "奥林匹克",
    17: "农业农村",
}
DISPLAY_NAMES = {f"CCTV-{i}": f"CCTV-{i} {name}" for i, name in CCTV_LABELS.items()}
DISPLAY_NAMES.update({
    "CCTV-5+": "CCTV-5+ 体育赛事",
    "CCTV-4K": "CCTV-4K 超高清",
    "CCTV-8K": "CCTV-8K 超高清",
    "南国都市": "南国都市",
    "江苏卫视4K": "江苏卫视 4K",
    "深圳卫视4K": "深圳卫视 4K",
})
ANNOTATION_TAIL = re.compile(r"\s*\[[^\]]*\]\s*$")


def clean_channel_name(name):
    """去掉旧列表附加的实测标记，例如 [1920x1080p|H264|...]。"""
    return ANNOTATION_TAIL.sub("", name).strip()


def channel_key(name):
    """把主流程频道名与旧电视列表频道名归一到同一个合并键。"""
    s = clean_channel_name(name)
    compact = re.sub(r"\s+", "", s).upper()
    if compact.startswith(("CCTV4K", "CCTV-4K")):
        return "CCTV-4K"
    if compact.startswith(("CCTV8K", "CCTV-8K")):
        return "CCTV-8K"
    if compact in ("CCTV5+", "CCTV-5+", "CCTV5PLUS", "CCTV-5PLUS"):
        return "CCTV-5+"
    if s in ("CCTV-4 欧洲", "CCTV-4 美洲"):
        return s
    match = re.fullmatch(r"(CCTV-(?:\d+|\d+\+))\s+.+", s)
    if match:
        return match.group(1)
    if s.endswith(" 4K"):
        return s[:-3] + "4K"
    if s == "南国都市4K":
        return "南国都市"
    return s


def parse_playlist(path):
    entries = []
    current = None
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line.startswith("#EXTINF"):
            attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', line))
            title = line.split(",", 1)[1].strip() if "," in line else ""
            current = {
                "group": attrs.get("group-title", ""),
                "title": title,
            "name": clean_channel_name(title),
            }
        elif line.startswith(("http://", "https://")) and current:
            current["url_line"] = line
            entries.append(current)
            current = None
    return entries


def fresh_display_and_group(entry):
    """把主流程条目转换成旧电视列表的显示名称和分组。"""
    key = channel_key(entry["name"])
    display = DISPLAY_NAMES.get(key)
    if display is None:
        display = key[:-2] + " 4K" if key.endswith("卫视4K") else entry["name"]
    group = GROUP_OVERRIDES.get(key, GROUP_MAP.get(entry["group"], entry["group"]))
    return key, display, group


def load_merged(out_dir, seed_path, order_path):
    out_dir = Path(out_dir)
    fresh = {}
    for filename in ("1080p.m3u", "4k.m3u"):
        for entry in parse_playlist(out_dir / filename):
            key, display, group = fresh_display_and_group(entry)
            fresh[key] = {
                "key": key, "group": group, "name": display,
                "url_line": entry["url_line"] + "$GitHub",
            }

    merged = {}
    seed_entries = parse_playlist(seed_path) if Path(seed_path).exists() else []
    for entry in seed_entries:
        key = channel_key(entry["name"])
        if key in fresh or key in merged:
            continue
        merged[key] = {
            "key": key, "group": entry["group"], "name": entry["name"],
            "url_line": entry["url_line"],
        }
    merged.update(fresh)

    order = []
    if Path(order_path).exists():
        order = [
            line.strip() for line in Path(order_path).read_text(encoding="utf-8-sig").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
    order_index = {key: index for index, key in enumerate(order)}
    result = list(merged.values())
    result.sort(key=lambda item: (
        GROUP_ORDER.get(item["group"], 99),
        order_index.get(item["key"], len(order_index)),
        item["key"],
    ))
    return result


def write_merged(path, entries):
    with Path(path).open("w", encoding="utf-8", newline="\n") as f:
        f.write("#EXTM3U\n")
        for entry in entries:
            f.write(f'#EXTINF:-1 group-title="{entry["group"]}",{entry["name"]}\n')
            f.write(entry["url_line"] + "\n")
    print(f"  -> {path} ({len(entries)} 个频道，每频道 1 条)")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="output")
    ap.add_argument("--seed", default="seed/extra_channels.m3u")
    ap.add_argument("--order", default="seed/channel_order.txt")
    args = ap.parse_args(argv)
    entries = load_merged(args.out, args.seed, args.order)
    write_merged(Path(args.out) / "tvbox.m3u", entries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
