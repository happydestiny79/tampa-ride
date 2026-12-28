# Tampa — STATUS

_Updated: 2026-12-28 by Zimmy (Hermes). Fields are fixed — see the ready gate below._

## Live URL

- Game: https://happydestiny79.github.io/tampa-ride/
- APK: none — Pages only
- Source: `main` root; `deploy.sh` publishes

## What's playable

- One real downtown Tampa OSM tile (2.4 × 1.8 km): 5,087 street ways / 36,468 quads, 775 buildings (386 guessed heights), 22 water polygons, tallest 178.9 m (100 North Tampa).
- 4,500 instanced trees (3,627 broad / 873 conifer), placed on a 2 m occupancy grid: 0 conflicts, min 2.25 m off the road edge, median 4.2 m.
- Orbit camera + ride (`R`, W/S/A/D, Shift), HUD stats, `window.step` / `window.player` headless hooks.
- Not playable yet: no collision, no docks, no objectives.

## Test results

- Suite: **none** — this repo has no automated test suite. The ready gate cannot be met until one exists.
- CI: `screenshots` workflow (`.github/workflows/shots.yml`) checks the live URL returns 200, then captures **desktop 1440×900** and **phone 390×844 @2x** after the canvas draws, and uploads the `shots` artifact.
- Headless checks that do exist, run by hand: rider moves 0 → 12.1 m over 144 simulated frames; tallest-building centroid back-projects to 27.94688, -82.45908.

## Known bugs

- No collision — the rider passes through buildings. Reproduce: ride into any wall.
- 4,500 shadow-casting tree instances are not measured on a real phone; mid-range Android frame time unknown.
- Building heights are estimates (fallback = median 15.5 m); no photorealism pass.

## Next step

Wire one headless test (page loads → canvas draws → rider moves > 0 m over N frames) so CI can gate the loop, then take the docks slice (`docks.placed.json`).

## Ready gate

- [x] live URL loads
- [ ] tests pass in CI — no suite yet
- [x] full loop playable start to finish (orbit + drive the tile)

Two of three. **No `Ready for playtest` issue is open** — the gate is not met, and it is not opened to look finished. Nothing to close.
