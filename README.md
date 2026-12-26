# Tampa — one OSM tile

**Play it: https://happydestiny79.github.io/tampa-ride/** — repo `happydestiny79/tampa-ride` (public, Pages from `main` root).

Downtown Tampa, 2.4 × 1.8 km of real OpenStreetMap data, rendered as a drivable three.js scene.
Tile bbox: `-82.4700, 27.9420, -82.4460, 27.9580` (W,S,E,N).

## Run

```bash
cd ~/Projects/tampa-ride
python3 -m http.server 8777          # then open http://localhost:8777/
```

Drag = orbit, wheel = zoom, `R` = ride (W/S throttle, A/D steer, Shift fast).
`window.step(n, dt)` advances n frames headlessly; `window.player.toggle(true)` enters ride mode.

## Rebuild the tile

```bash
python3 tampa_tile.py --out tile.json               # fetch OSM for the bbox, then convert
python3 tampa_tile.py --osm raw.osm --out tile.json # convert a saved XML (offline)
```

`tampa_raw.osm` is the cached 14 MB OSM API response. Different area? `--bbox W S E N`.

## What is in it (measured)

| | |
|---|---|
| streets | 5,087 ways → 36,468 flat quads, width by highway class (2–16 m) |
| buildings | 775 footprints, earcut top cap + walls, height from `height` / `building:levels` |
| guessed heights | 386 (no height tag) → median of known heights, 15.5 m, drawn greyer + HUD count |
| trees | 4,500 instanced (3,551 broad / 949 conifer) — trunks + 4-lobe canopies, placed along streets |
| water | 22 polygons (Hillsborough River, Garrison Channel) |
| tallest | 178.9 m at 27.94688, -82.45908 = 100 North Tampa |

Attribution: Map data © OpenStreetMap contributors, ODbL 1.0.

## Files

- `tampa_tile.py` — fetch + parse + project + emit `tile.json` (~90 lines, stdlib only)
- `tile.json` — 0.6 MB scene data (streets, buildings, water, meta)
- `index.html` — viewer: streets, footprints, water, 4,500 instanced trees, orbit + ride, HUD stats
- `shots/tampa-orbit.png` — orbit view
- `shots/tampa-trees.png` — high overview with trees
- `shots/tampa-trees-mid.png` — mid overview with trees
- `shots/tampa-trees-close.png` — tree close-up

## Not built yet (file-per-owner queue from the thread)

Docks (`docks.placed.json`) → tester agent / robot cyclist (raycast down +
forward, writes `stuck.json`, never patches) → "make it faster" perf pass. No collision yet, so
the rider can roll through walls.

Trees are placed on a 2 m occupancy grid built from road, building and water polygons:
0 trees inside footprints/water/roads, minimum 2.25 m off the nearest road edge, median 4.2 m.

## Quirks worth knowing

- Overpass mirrors were 502/406; the plain OSM API `api.openstreetmap.org/api/0.6/map?bbox=` works
  and allows this size, but it caps at 50k nodes — a bigger box needs Overpass or a tile split.
- Shadows on buildings are cast-only (`receiveShadow = false`): self-shadowing with a 1.4 km shadow
  camera produced acne stripes on the facades.
- Headless Chromium throttles `requestAnimationFrame` to zero on the hidden tab, so verification
  drives `window.step()` explicitly. Street-level `Page.captureScreenshot` times out; 900×520 orbit
  captures fine.
