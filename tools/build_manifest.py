#!/usr/bin/env python3
"""Rebuilds manifest.json from every category folder. Run it from the repo root after any change:

    python3 tools/build_manifest.py

Each category folder (stickers/, washi/, papers/, frames/, doodles/ ...) holds the art files and an
items.json that lists them. Layouts are one JSON file each in layouts/. Nothing is written when
something is wrong (missing file, bad id, a live item removed or renamed), so a broken manifest
never reaches phones.
"""
import json, os, re, struct, sys, datetime

REPO = "app-rafter/scrapbook-assets"
BASE = f"https://cdn.jsdelivr.net/gh/{REPO}@main/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMAT = 2

# Folder name -> how wide the item lands on a page, in page units (a page is 342 wide).
# An item can override it with "size". Every folder except layouts/ holds images.
CATEGORIES = {
    "stickers": 56,
    "washi": 0,       # tape: its length is set on the page
    "papers": 0,      # full page background
    "frames": 110,    # photo frame
    "doodles": 64,
    "strips": 150,
    "shapes": 70,
    "stamps": 66,
    "tickets": 120,
    "trackers": 120,
    "lists": 120,
    "notes": 120,
    "calendars": 110,
    "clips": 44,
    "music": 120,
    "quotes": 120,
}
EXTENSIONS = (".png", ".jpg", ".jpeg")
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PAPERS = {"DOT_GRID", "LINED", "PLAIN", "KRAFT", "BLUSH_GRID", "BLUE_LINED"}
KIT = set("""doodle_star doodle_heart doodle_arrow doodle_sparkle doodle_squiggle doodle_flower doodle_underline
doodle_circle doodle_cloud doodle_sun strip_label strip_ribbon strip_ruler strip_film strip_lace strip_torn shape_circle
shape_scallop shape_arch shape_heart shape_blob shape_burst shape_square stamp_date stamp_word stamp_love stamp_postmark
stamp_postage stamp_seal ticket_cinema ticket_train ticket_concert ticket_receipt ticket_tag ticket_library tracker_habits
tracker_water tracker_ring tracker_sleep list_todo list_top3 list_grocery list_goals note_sticky note_index note_grid
note_torn note_tab cal_month cal_tear cal_week cal_countdown clip_paper clip_heart clip_pin clip_binder clip_safety
clip_corner music_player music_cassette music_vinyl music_lyric quote_card quote_typed quote_bubble quote_thought
quote_affirm""".split())
PUBLISHED = os.path.join(ROOT, "tools", "published.json")


def image_size(path):
    """Width and height of a PNG or JPEG, read from the file header (no Pillow needed)."""
    with open(path, "rb") as f:
        head = f.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:2] == b"\xff\xd8":
            f.seek(2)
            while True:
                marker = f.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    break
                if marker[1] in (0xC0, 0xC1, 0xC2):
                    f.read(3)
                    h, w = struct.unpack(">HH", f.read(4))
                    return w, h
                length = struct.unpack(">H", f.read(2))[0]
                f.seek(length - 2, 1)
    raise ValueError("not a PNG or JPEG")


def find_file(folder, item_id, version):
    stem = item_id if version == 1 else f"{item_id}.v{version}"
    for ext in EXTENSIONS:
        rel = f"{folder}/{stem}{ext}"
        if os.path.isfile(os.path.join(ROOT, rel)):
            return rel
    return None


def valid_date(value):
    try:
        datetime.date.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


def load_json(rel, problems):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError as e:
        problems.append(f"{rel}: not valid JSON ({e})")
        return None


def build_items(problems):
    items = {}
    for folder, default_size in CATEGORIES.items():
        listing = load_json(f"{folder}/items.json", problems)
        if listing is None:
            continue
        seen, out = set(), []
        for entry in listing:
            iid = entry.get("id", "")
            where = f"{folder}/items.json ({iid or 'no id'})"
            if not ID_RE.match(iid):
                problems.append(f"{where}: ids are lowercase letters, digits and single dashes, e.g. pumpkin-latte")
                continue
            if iid in seen:
                problems.append(f"{where}: listed twice")
                continue
            seen.add(iid)
            if not entry.get("name"):
                problems.append(f"{where}: needs a name")
            version = int(entry.get("v", 1))
            rel = find_file(folder, iid, version)
            if rel is None:
                want = iid if version == 1 else f"{iid}.v{version}"
                problems.append(f"{where}: missing {folder}/{want}.png (or .jpg)")
                continue
            w, h = image_size(os.path.join(ROOT, rel))
            added = entry.get("added")
            if added is not None and not valid_date(added):
                problems.append(f"{where}: added must be a date like 2026-12-15")
            item = {"id": iid, "name": entry.get("name", iid), "file": rel, "v": version,
                    "premium": bool(entry.get("premium", False)), "w": w, "h": h}
            if added:
                item["added"] = added
            size = entry.get("size", default_size)
            if size:
                item["size"] = size
            if entry.get("group"):
                item["group"] = entry["group"]
            if entry.get("hidden"):
                item["hidden"] = True
            if folder == "frames":
                win = entry.get("window")
                if not (isinstance(win, list) and len(win) == 4 and 0 <= win[0] < win[2] <= 1 and 0 <= win[1] < win[3] <= 1):
                    problems.append(f"{where}: frames need \"window\": [left, top, right, bottom] of the photo hole, each 0 to 1")
                else:
                    item["window"] = win
            out.append(item)
        items[folder] = out
    return items


def build_layouts(items, problems):
    folder = os.path.join(ROOT, "layouts")
    order = load_json("layouts/order.json", problems) or []
    files = sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json") and f != "order.json") if os.path.isdir(folder) else []
    ids = [i for i in order if i in files] + [i for i in files if i not in order]
    known = {f"{cat}/{it['id']}" for cat, lst in items.items() for it in lst}
    out = []
    for lid in ids:
        where = f"layouts/{lid}.json"
        if not ID_RE.match(lid):
            problems.append(f"{where}: file names are lowercase letters, digits and single dashes")
            continue
        data = load_json(where, problems)
        if data is None:
            continue
        paper = data.get("paper", "DOT_GRID")
        if paper not in PAPERS and paper not in known:
            problems.append(f"{where}: paper must be one of {sorted(PAPERS)} or papers/<id>")
        if data.get("added") is not None and not valid_date(data.get("added")):
            problems.append(f"{where}: added must be a date like 2026-12-15")
        placed = []
        for n, it in enumerate(data.get("items", []), start=1):
            kit, asset = it.get("kit"), it.get("asset")
            if bool(kit) == bool(asset):
                problems.append(f"{where} item {n}: give either \"kit\" or \"asset\"")
                continue
            if kit and kit not in KIT:
                problems.append(f"{where} item {n}: unknown kit \"{kit}\"")
            if asset and asset not in known:
                problems.append(f"{where} item {n}: \"{asset}\" is not in any items.json")
            if asset and asset.startswith(("papers/", "frames/")):
                problems.append(f"{where} item {n}: papers and frames can't be placed as items")
            if not all(isinstance(it.get(k), (int, float)) for k in ("x", "y")):
                problems.append(f"{where} item {n}: needs x and y (centre, page is 342 x 484)")
            placed.append(it)
        layout = {"id": lid, "name": data.get("name", lid), "v": int(data.get("v", 1)),
                  "premium": bool(data.get("premium", False)), "paper": paper, "items": placed}
        if data.get("added"):
            layout["added"] = data["added"]
        if data.get("hidden"):
            layout["hidden"] = True
        out.append(layout)
    return out


def check_published(items, layouts, problems):
    """Every id that ever went live must stay, or saved pages would lose their art."""
    live = {f"{cat}/{it['id']}" for cat, lst in items.items() for it in lst} | {f"layouts/{l['id']}" for l in layouts}
    before = set(json.load(open(PUBLISHED))) if os.path.exists(PUBLISHED) else set()
    gone = sorted(before - live)
    for key in gone:
        problems.append(f"{key} was published before and is gone. Put it back, with \"hidden\": true to stop offering it; never rename or delete a live id")
    return sorted(before | live)


def main():
    problems = []
    items = build_items(problems)
    layouts = build_layouts(items, problems)
    published = check_published(items, layouts, problems)
    if problems:
        sys.exit("Not written:\n  " + "\n  ".join(problems))
    manifest = {
        "format": FORMAT,
        "minAppVersion": 1,
        "updated": datetime.date.today().isoformat(),
        "base": BASE,
        "items": items,
        "layouts": layouts,
    }
    with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
        f.write("\n")
    with open(PUBLISHED, "w", encoding="utf-8") as f:
        json.dump(published, f, indent=1)
        f.write("\n")
    counts = ", ".join(f"{len(v)} {k}" for k, v in items.items() if v)
    print(f"manifest.json: {counts}, {len(layouts)} layouts")


if __name__ == "__main__":
    main()
