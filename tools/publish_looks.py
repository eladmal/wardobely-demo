#!/usr/bin/env python3
"""Build today's look images from wardrobe photos and publish them to the archive.

usage:
  publish_looks.py --date 2026-12-29 --city "רמת גן, ישראל" --weather "14°-19°, גשם קל" \
      --temps "14-19C" \
      --look "black-overcoat,white-tshirt,blue-jeans,black-oxford-shoes|כותרת|הסבר קצר" \
      --look "..." --look "..."

Each --look is "item ids (comma separated)|title|note". Ids come from wardrobe/catalog.json.
A look needs exactly one shirt, one pants and one shoes item; a coat is optional.
Looks that fail are skipped. If no look succeeds nothing is written (exit code 2).
Running again for the same date replaces that day's looks.
"""
import argparse, json, pathlib, shutil, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
CREAM, INK, WHITE, LINE = (244, 239, 230), (17, 17, 17), (255, 255, 255), (216, 206, 189)
W, H, M, GAP = 1080, 1350, 40, 10


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # very old Pillow
        return ImageFont.load_default()


def tile(canvas, path, box, pad=12, cover=False):
    x, y, w, h = box
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE, outline=LINE)
    im = Image.open(path).convert("RGB")
    if cover:
        scale = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        left, top = (im.width - w) // 2, (im.height - h) // 2
        canvas.paste(im.crop((left, top, left + w, top + h)), (x, y))
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=INK)
        return
    iw, ih = w - 2 * pad, h - 2 * pad
    scale = min(iw / im.width, ih / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    canvas.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))


def build(look_no, items, date, temps, out):
    by = {}
    for it in items:
        if it["type"] in by:
            raise ValueError(f"two items of type {it['type']}")
        by[it["type"]] = it
    for need in ("shirts", "pants", "shoes"):
        if need not in by:
            raise ValueError(f"missing {need}")
    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)
    tile(canvas, ROOT / "profile" / "full-body.jpg", (M, M, 490, 980), cover=True)
    rx, col = M + 490 + 20, 240
    if "coats" in by:
        tile(canvas, ROOT / by["coats"]["image"], (rx, M, col, 480))
        tile(canvas, ROOT / by["shirts"]["image"], (rx + col + GAP, M, col, 480))
    else:
        tile(canvas, ROOT / by["shirts"]["image"], (rx, M, col * 2 + GAP, 480), pad=24)
    y2 = M + 480 + GAP
    tile(canvas, ROOT / by["pants"]["image"], (rx, y2, col, 490))
    tile(canvas, ROOT / by["shoes"]["image"], (rx + col + GAP, y2, col, 240))
    nx, ny = rx + col + GAP, y2 + 240 + GAP
    draw.rectangle([nx, ny, nx + col - 1, ny + 240 - 1], fill=INK)
    num = f"{look_no:02d}"
    f = font(150)
    b = draw.textbbox((0, 0), num, font=f)
    draw.text((nx + (col - (b[2] - b[0])) // 2 - b[0], ny + (240 - (b[3] - b[1])) // 2 - b[1]), num, font=f, fill=CREAM)
    by0 = M + 980 + 20
    draw.rectangle([M, by0, W - M - 1, H - M - 1], fill=INK)
    draw.text((M + 36, by0 + 44), "WARDROBELY", font=font(64), fill=CREAM)
    d = ".".join(reversed(date.split("-")))
    sub = f"LOOK {num}   |   {d}" + (f"   |   {temps}" if temps else "")
    draw.text((M + 38, by0 + 150), sub, font=font(34), fill=(189, 181, 166))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, "JPEG", quality=88, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--city", default="")
    ap.add_argument("--weather", default="")
    ap.add_argument("--temps", default="", help="latin text for the image, e.g. 14-19C")
    ap.add_argument("--look", action="append", required=True)
    a = ap.parse_args()

    catalog = {i["id"]: i for i in json.loads((ROOT / "wardrobe/catalog.json").read_text(encoding="utf-8"))["items"]}
    tmp = ROOT / "archive" / (a.date + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    looks = []
    for spec in a.look:
        parts = (spec.split("|") + ["", ""])[:3]
        ids = [s.strip() for s in parts[0].split(",") if s.strip()]
        n = len(looks) + 1
        try:
            items = [catalog[i] for i in ids]
            build(n, items, a.date, a.temps, tmp / f"look-{n}.jpg")
        except Exception as e:  # skip a failed look, keep the others
            print(f"look skipped ({spec[:40]}...): {e!r}", file=sys.stderr)
            continue
        looks.append({"image": f"archive/{a.date}/look-{n}.jpg", "title": parts[1].strip(),
                      "note": parts[2].strip(), "items": ids})
    if not looks:
        shutil.rmtree(tmp, ignore_errors=True)
        print("no look succeeded, site left unchanged", file=sys.stderr)
        sys.exit(2)
    final = ROOT / "archive" / a.date
    shutil.rmtree(final, ignore_errors=True)
    tmp.rename(final)
    idx_path = ROOT / "archive" / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    days = [d for d in idx.get("days", []) if d["date"] != a.date]
    days.append({"date": a.date, "city": a.city, "weather": a.weather, "looks": looks})
    days.sort(key=lambda d: d["date"], reverse=True)
    idx_path.write_text(json.dumps({"days": days}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"published {len(looks)} look(s) for {a.date}")


if __name__ == "__main__":
    main()
