# Scrapo online designs

New art for the Scrapo app (Android package `com.tripleedge.pocketful`). The app reads `manifest.json`
through jsDelivr, downloads every item by itself and shows it **inside the tool it belongs to**:
new stickers appear in Stickers, new tapes in Washi, new papers in Paper, new doodles in Doodles, and
so on. There are no separate "packs" and nothing for users to download by hand. Items added in the last
21 days get a small **New** mark and are listed first.

- Manifest the app loads: https://cdn.jsdelivr.net/gh/app-rafter/scrapbook-assets@main/manifest.json
- Clear the CDN cache after every push: https://purge.jsdelivr.net/gh/app-rafter/scrapbook-assets@main/manifest.json

## Folders

Every category is a folder with the art files and an `items.json` that lists them.

| Folder | Shows up in | What to supply |
|---|---|---|
| `stickers/` | Stickers | Transparent PNG, 512 x 512, with a white die-cut border (the app does not add one to online stickers). |
| `washi/` | Washi | PNG, long strip, about 1200 x 160. Slightly see-through looks real. The app crops it to the tape and cuts the torn ends. |
| `papers/` | Paper | JPG (or PNG) covering a whole page, 1200 x 1698 (the page is A-paper shaped, 342 : 484). Keep it under about 600 KB. |
| `frames/` | Frames | Transparent PNG about 600 wide, with a **transparent hole** where the photo goes. Give the hole in `items.json` as `"window"` (see below). |
| `doodles/` | Doodles | Transparent PNG, 512 x 512, ink style. |
| `strips/` | Strips | Transparent PNG, wide (e.g. 1200 x 240). |
| `shapes/` | Shapes | Transparent PNG, 512 x 512. |
| `stamps/` | Stamps | Transparent PNG, 512 x 512. |
| `tickets/` | Tickets | Transparent PNG, about 900 x 500. |
| `trackers/` `lists/` `notes/` `calendars/` `music/` `quotes/` | the tool with that name | Transparent PNG, about 900 px on the long side. |
| `clips/` | Clips | Transparent PNG, 256 to 512 px. |
| `layouts/` | Layouts | One JSON file per layout (see below). |

Draw has no online items. Online kit pieces (doodles, strips, notes, tickets...) are pictures: they
can be moved, turned and resized, but the text on them can't be edited and doodles can't be recoloured.
For an editable note or list, use a built-in kit piece in a **layout** and set its text there.

`source/` keeps editable originals (SVG and so on). The app never reads it.

## Adding new items

1. Save the file in its folder, named with the item id: lowercase letters, digits and single dashes,
   e.g. `stickers/pumpkin-latte.png`.
2. Add a line to that folder's `items.json` (create the file if the folder is new):
   ```json
   [
     { "id": "pumpkin-latte", "name": "Pumpkin latte", "added": "2027-01-10" },
     { "id": "maple-leaf", "name": "Maple leaf", "added": "2027-01-10", "premium": true }
   ]
   ```
   - `name` is what the app shows under the tile.
   - `added` is the date it goes live; it drives the New mark.
   - `premium: true` makes it a Plus item. Free users see it with a Plus/crown mark and can unlock that
     kind of item for 24 hours with a rewarded video.
   - Optional: `"size": 80` sets how wide it lands on the page, in page units (the page is 342 wide).
     Defaults: stickers 56, doodles 64, shapes 70, stamps 66, clips 44, strips 150, frames 110, others 120.
   - Optional, stickers only: `"group": "coquette"` or `"ephemera"` also lists it under that chip.
   - Frames need `"window": [left, top, right, bottom]`, the photo hole as fractions of the image,
     e.g. `[0.12, 0.10, 0.88, 0.76]`.
3. Run `python3 tools/build_manifest.py`. It refuses to write if a file is missing, an id is badly
   formed, a frame has no window, a layout points at something unknown, or a live item disappeared.
4. Commit and push to `main`, then open the purge link above once (jsDelivr otherwise caches `@main`
   for up to 12 hours).

Phones pick it up the next time the app starts (or with Settings > New designs > Check now).

## Layouts

`layouts/<id>.json`, for example `layouts/cafe-date.json`:

```json
{
  "name": "Café date",
  "added": "2026-12-15",
  "premium": false,
  "paper": "papers/cafe-linen",
  "items": [
    { "kit": "strip_label", "x": 92, "y": 42, "rotation": -2, "title": "Café date" },
    { "asset": "stickers/latte", "x": 96, "y": 196, "scale": 1.5, "rotation": -6 },
    { "asset": "washi/coffee-gingham", "x": 171, "y": 112, "length": 0.55 },
    { "kit": "list_top3", "x": 120, "y": 340, "scale": 1.3, "title": "We ordered", "lines": ["Latte", "Croissant", "Cake"] }
  ]
}
```

- `paper`: a built-in paper (`DOT_GRID`, `LINED`, `PLAIN`, `KRAFT`, `BLUSH_GRID`, `BLUE_LINED`) or `papers/<id>`.
- Each item is either `kit` (a built-in, editable piece, ids listed in `tools/build_manifest.py`) with
  optional `title` and `lines`, or `asset` (`<folder>/<id>` of an online item).
- `x`, `y` are the item's centre in page units (342 wide, 484 tall). `scale` (default 1) and
  `rotation` (degrees) are optional. Washi takes `length`, a fraction of the page width.
- Optional `layouts/order.json` (a list of ids) sets the order; others follow alphabetically.

## Rules that keep saved pages working

- **Never rename or delete a live id.** Pages store `remote_<folder>__<id>`. The builder remembers every
  id that was ever published (`tools/published.json`) and stops if one goes missing.
- To stop offering an item, keep it and add `"hidden": true`. It disappears from the pickers but pages
  that use it still show it.
- To change the art of a live item, save the new file as `<id>.v2.png` and set `"v": 2` on its line.
  Phones download the new version and every page that uses it updates. (Don't overwrite `<id>.png`:
  jsDelivr and phones would keep the old one.)
- Don't commit huge files: jsDelivr serves files up to 20 MB, but phones download everything, so keep
  stickers under ~150 KB and papers under ~600 KB.

## Scripts

- `tools/build_manifest.py` builds `manifest.json` (no extra Python packages needed).
- `tools/draw_starter_stickers.py` and `tools/draw_samples.py` drew the first items; you won't need them.
