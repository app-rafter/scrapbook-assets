#!/usr/bin/env python3
"""Rebuilds manifest.json from every packs/<id>/pack.json.

Run it from the repo root after adding or changing a pack:
    python3 tools/build_manifest.py
It checks that every sticker listed in pack.json has a PNG in packs/<id>/v<version>/.
"""
import json, os, sys

REPO = "app-rafter/scrapbook-assets"
CDN = f"https://cdn.jsdelivr.net/gh/{REPO}@main"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    packs_dir = os.path.join(ROOT, "packs")
    order_file = os.path.join(packs_dir, "order.json")
    ids = json.load(open(order_file)) if os.path.exists(order_file) else sorted(os.listdir(packs_dir))
    out, problems = [], []
    for pid in ids:
        meta_path = os.path.join(packs_dir, pid, "pack.json")
        if not os.path.isfile(meta_path):
            continue
        meta = json.load(open(meta_path, encoding="utf-8"))
        version = int(meta.get("version", 1))
        folder = f"packs/{pid}/v{version}"
        assets = []
        for aid, name in meta["stickers"].items():
            if not os.path.isfile(os.path.join(ROOT, folder, aid + ".png")):
                problems.append(f"missing {folder}/{aid}.png")
            assets.append({"id": aid, "name": name, "url": f"{CDN}/{folder}/{aid}.png"})
        entry = {"id": pid, "title": meta["title"], "premium": bool(meta.get("premium", False)),
                 "packVersion": version, "cover": assets[0]["url"] if assets else None, "assets": assets}
        if meta.get("availableFrom"):
            entry["availableFrom"] = meta["availableFrom"]
        out.append(entry)
    if problems:
        sys.exit("Not written:\n  " + "\n  ".join(problems))
    manifest = {"version": 1, "minAppVersion": 1, "packs": out}
    with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False); f.write("\n")
    print(f"manifest.json: {len(out)} packs, {sum(len(p['assets']) for p in out)} stickers")

if __name__ == "__main__":
    main()
