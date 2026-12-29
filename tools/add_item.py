#!/usr/bin/env python3
"""Add one garment to the wardrobe catalog (skips exact duplicate images).

usage: add_item.py IMAGE TYPE ID NAME DESCRIPTION COLORS
  TYPE   shirts | pants | shoes | coats
  COLORS comma separated, e.g. "ירוק,לבן"
"""
import hashlib, json, shutil, sys, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / "wardrobe" / "catalog.json"
TYPES = ("shirts", "pants", "shoes", "coats")

def main():
    image, kind, item_id, name, desc, colors = sys.argv[1:7]
    if kind not in TYPES:
        sys.exit(f"type must be one of {TYPES}")
    src = pathlib.Path(image)
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    for it in cat["items"]:
        if it["sha256"] == digest:
            print(f"skip (already in wardrobe as {it['id']})")
            return
        if it["id"] == item_id:
            sys.exit(f"id {item_id} already used by a different image")
    rel = f"wardrobe/{kind}/{item_id}{src.suffix.lower()}"
    shutil.copyfile(src, ROOT / rel)
    today = datetime.date.today().isoformat()
    cat["items"].append({
        "id": item_id, "type": kind, "name": name, "description": desc,
        "colors": [c.strip() for c in colors.split(",") if c.strip()],
        "image": rel, "sha256": digest, "added": today,
    })
    cat["updated"] = today
    CATALOG.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"added {rel}")

if __name__ == "__main__":
    main()
