# Tampa — STATUS

Last updated: 2026-12-26
Project: Tampa one-tile scene (`tampa-ride`)
Thread: `1586481204012519496`

## Accepted
- One real downtown Tampa OSM tile (2.4 × 1.8 km): 5,087 street ways / 36,468 quads, 775 buildings (386 guessed heights), 22 water polygons, tallest 178.9 m (100 North Tampa).
- 4,500 instanced trees (3,627 broad / 873 conifer): trunks + multi-lobed canopies, placed on a 2 m occupancy grid built from road/building/water polygons. 0 conflicts; min 2.25 m off the road edge, median 4.2 m.
- Orbit + ride (`R`, W/S/A/D, Shift), HUD stats, `window.step` / `window.player` headless hooks.

## Locked
- Tile bbox and OSM source; 4,500 tree cap; no collision yet (pre-existing).

## In review
- PR #1 (`feat/tampa-trees`): trees slice. Not on `main` until approved/merged.

## Known issues
- No collision; the rider can roll through walls.
- 4,500 shadow-casting instances are not device-measured on mobile.
- Heights are estimates; no photorealism pass yet.

## Single next step
- Approve/merge PR #1, then the docks slice (`docks.placed.json`).