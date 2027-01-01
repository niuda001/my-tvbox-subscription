#!/usr/bin/env python3
"""Temporary visual audit: grab frames from every published stream."""
from __future__ import annotations

import concurrent.futures as cf
import json
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
ROOT = Path("snapshots")
RAW = ROOT / "raw"
CELL_W, CELL_H, LABEL_H, GAP = 480, 270, 28, 10
COLS, ROWS = 2, 3


def read_entries():
    entries = []
    for filename in ("output/1080p.m3u", "output/4k.m3u"):
        current = None
        for line in Path(filename).read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("#EXTINF"):
                raw = line.rsplit(",", 1)[-1]
                name = re.sub(r"\s*\[[^\]]*\]\s*$", "", raw).strip()
                group = re.search(r'group-title="([^"]*)"', line)
                current = (name, group.group(1) if group else "")
            elif line.startswith(("http://", "https://")) and current:
                entries.append({
                    "name": current[0],
                    "group": current[1],
                    "url": line.strip(),
                    "file": filename,
                })
                current = None
    return entries


def grab(number, entry):
    prefix = f"{number:02d}"
    output = str(RAW / (prefix + "_%02d.jpg"))
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-user_agent", UA, "-rw_timeout", "20000000",
        "-allowed_extensions", "ALL",
        "-i", entry["url"],
        "-vf", "fps=1/4,scale=480:270:force_original_aspect_ratio=decrease,"
               "pad=480:270:(ow-iw)/2:(oh-ih)/2",
        "-frames:v", "3", "-q:v", "3", output,
    ]
    error = ""
    code = -1
    try:
        process = subprocess.run(
            command, capture_output=True, text=True, timeout=55,
            encoding="utf-8", errors="replace",
        )
        code = process.returncode
        error = process.stderr.strip().replace("\n", " | ")[-1000:]
    except subprocess.TimeoutExpired:
        error = "timeout after 55s"
    frames = sorted(RAW.glob(prefix + "_*.jpg"))
    return {
        **entry,
        "index": number,
        "frames": [str(frame) for frame in frames],
        "returncode": code,
        "error": error,
    }


def label_font():
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, 20)
    return ImageFont.load_default()


def sheet_page(items, page, font):
    width = COLS * CELL_W + (COLS + 1) * GAP
    height = ROWS * (CELL_H + LABEL_H) + (ROWS + 1) * GAP
    sheet = Image.new("RGB", (width, height), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for slot, item in enumerate(items):
        col, row = slot % COLS, slot // COLS
        x = GAP + col * (CELL_W + GAP)
        y = GAP + row * (CELL_H + LABEL_H + GAP)
        if item["frames"]:
            picture = Image.open(item["frames"][-1]).convert("RGB")
            if picture.size != (CELL_W, CELL_H):
                picture = picture.resize((CELL_W, CELL_H))
            sheet.paste(picture, (x, y))
            status = f"frames={len(item['frames'])}"
        else:
            draw.rectangle((x, y, x + CELL_W, y + CELL_H), fill=(55, 25, 25))
            draw.text((x + 14, y + 100), "NO FRAME", fill=(255, 210, 210), font=font)
            status = "no-frame"
        draw.rectangle((x, y + CELL_H, x + CELL_W, y + CELL_H + LABEL_H), fill=(0, 0, 0))
        text = f"#{item['index']:02d}  {status}  {item['group']}"
        draw.text((x + 6, y + CELL_H + 2), text, fill=(255, 255, 255), font=font)
    path = ROOT / f"sheet_{page:02d}.jpg"
    sheet.save(path, quality=88)
    return path


def main():
    if ROOT.exists():
        shutil.rmtree(ROOT)
    RAW.mkdir(parents=True)
    entries = read_entries()
    results = []
    with cf.ThreadPoolExecutor(max_workers=8) as executor:
        futures = {
            executor.submit(grab, number, entry): number
            for number, entry in enumerate(entries, 1)
        }
        for future in cf.as_completed(futures):
            item = future.result()
            results.append(item)
            print(
                f"#{item['index']:02d} {item['name']} frames={len(item['frames'])} "
                f"rc={item['returncode']} {item['error'][:120]}",
                flush=True,
            )
    results.sort(key=lambda item: item["index"])
    (ROOT / "status.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    mapping = ["index\tfile\tgroup\tname\turl\tframes"]
    for item in results:
        mapping.append(
            f"{item['index']:02d}\t{item['file']}\t{item['group']}\t{item['name']}\t"
            f"{item['url']}\t{len(item['frames'])}"
        )
    (ROOT / "channels.tsv").write_text("\n".join(mapping) + "\n", encoding="utf-8")
    font = label_font()
    for page, start in enumerate(range(0, len(results), COLS * ROWS), 1):
        sheet_page(results[start:start + COLS * ROWS], page, font)
    failed = [item for item in results if not item["frames"]]
    print(f"captured {len(results) - len(failed)}/{len(results)}; without frame: "
          + ", ".join(f"#{item['index']:02d} {item['name']}" for item in failed),
          flush=True)


if __name__ == "__main__":
    main()
