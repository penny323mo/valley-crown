# Frontier settlement building assets

- **Medieval House**, by Mint, https://mint.gg/free-3d-models/medieval-house, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Textures resized from 2048 to 512 pixels; no geometry modified.
- **Thatched Cottage**, **Stable**, **Granary**, **Tithe Barn**, **Thatched Cottage**, by vinish.dev, https://vinish.dev/free-3d-models/medieval-village, [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Used as source game meshes; resized and positioned in the game. Tithe Barn may serve as a troop hall rather than an original military building.

Use attributions where game assets are distributed, including the game credits and public playable build package. Do not imply creator endorsement. Original provider URLs and exact byte hashes are recorded in `pull_settlement.py`.

Generate with `python3 tools/pull_settlement.py /path/to/rebuild/art/settlement` (Python 3 + Pillow). Use `VC_BUILDING_CACHE=/tmp/vc-house-source` for the independently verified downloaded originals; no cache required in CI.

## Godot integration starting dimensions

| Asset | Tris / surfaces | Scale | Y offset | Approx installed W × H × D |
|---|---:|---:|---:|---|
| Mint house | 19,014 / 1 | .84 | .796 | 1.43 × 1.61 × 1.19 |
| Vinish stable | 1,387 / 8 | .18 | 0 | 2.03 × 1.01 × 1.13 |
| Vinish granary | 2,428 / 6 | .27 | 0 | 1.27 × 1.42 × 1.28 |
| Vinish tithe barn troop hall | 2,176 / 6 | .125 | 0 | 2.35 × 1.19 × 1.14 |

Y-up GLBs. Start with yaw zero and validate actual Godot north/facade orientation. At the canonical camera use a thin banner near the entrance for troop-hall differentiation, not a new structure body. Meshes can be reused across instances (not duplicated files or textures). Asset previews were rendered from real binaries in Blender CPU Cycles, not generated marketing images. Rebuild integration and phone performance not yet measured.
