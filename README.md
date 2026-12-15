# Scrapo sticker assets

Online sticker packs for the Scrapo app (Android package `com.tripleedge.pocketful`).
The app reads `manifest.json` through jsDelivr, so new packs reach users without an app update.

- Manifest the app loads: https://cdn.jsdelivr.net/gh/app-rafter/scrapbook-assets@main/manifest.json
- Clear the CDN cache after every change: https://purge.jsdelivr.net/gh/app-rafter/scrapbook-assets@main/manifest.json

## Layout

```
manifest.json                 built by tools/build_manifest.py, don't edit by hand
packs/order.json              order the packs appear in the app
packs/<pack-id>/pack.json     title, premium flag, version, sticker ids and names
packs/<pack-id>/v1/<id>.png   the stickers (512 x 512, transparent PNG)
source/<pack-id>/<id>.svg     editable vector sources
tools/                        scripts
```

Current packs: **Café days** (free, 6 stickers) and **Pressed florals** (Plus, 6 stickers).

## Adding a new pack (a "drop")

1. Make the stickers: transparent PNG, 512 x 512, with a white die-cut border. Use short lowercase ids with dashes, e.g. `pumpkin-latte.png`.
2. Put them in `packs/<new-pack-id>/v1/`.
3. Create `packs/<new-pack-id>/pack.json`:
   ```json
   {
     "title": "Autumn walk",
     "premium": true,
     "version": 1,
     "stickers": { "pumpkin-latte": "Pumpkin latte", "maple-leaf": "Maple leaf" }
   }
   ```
4. Add the pack id to `packs/order.json` (first = shown first).
5. Run `python3 tools/build_manifest.py`. It refuses to write if a PNG is missing.
6. Commit and push to `main`.
7. Open the purge link above once. jsDelivr otherwise caches `@main` for up to 12 hours.

## Rules that keep installed apps working

- Never rename or delete a pack id or sticker id that is already live. Pages people saved point at `remote_<pack>__<sticker>`.
- The app keeps downloaded PNGs by pack id and sticker id. To change the art of a live sticker, give it a new sticker id; overwriting the PNG will not reach phones that already downloaded it.
- To retire a pack, remove it from `packs/order.json` but keep its files, so old links still resolve.
- `premium: true` packs are Plus packs. Free users can still unlock one for 24 hours with a rewarded video.
- Extra fields (`packVersion`, `cover`, `minAppVersion`, `availableFrom`) are ignored by the current app and are ready for later versions.
