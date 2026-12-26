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

## R132 conditional authentic compact production architecture

- **Tithe Barn** and **Stable**, by Vinish.dev, Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/), https://vinish.dev/free-3d-models/medieval-village. The actual existing 3D model meshes and textures are reused; Tithe Barn adapted as a compact stone guard hall by normalization, scaling, orientation, slate finish and fitted original signal cote. Stable adapted by normalization, scaling, orientation and extending only the front roof slope eave of the original tiled roof surface; original ridge, structure, stall doors, water trough, hay, mesh topology and UVs preserved. Existing Vinish castle and stable material textures are reused.
- **Modular Fort 01**, gate module `wall_thin_gate_01`, by Rico Cilliers / Poly Haven (CC0 1.0), https://polyhaven.com/a/modular_fort_01, https://creativecommons.org/publicdomain/zero/1.0/. Existing source mesh normalized, scaled and rotated as the hall portal, no new source asset.
- **Castle Wall Variation**, by Rob Tuytel / Poly Haven (CC0 1.0), https://polyhaven.com/a/castle_wall_varriation. Existing 512px source-photo-derived diffuse, OpenGL normal and ARM reused on real stone surfaces with world triplanar projection. Attribution and derivation already documented in `art/strongholds/forecourt/SOURCE-CREDITS.md`.
- Original fitted signal cote is adapted Valley Crown game-authored art. No endorsement by creators. Exact asset hashes and adaptations: `art/settlement/R132-COMPACT-PRODUCTION-PROVENANCE.json`.
- **Granary / Storehouse (倉庫)**, by Vinish.dev, Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/), source collection https://vinish.dev/free-3d-models/medieval-village, original model https://vinish-models.pages.dev/medieval-village/granary.glb. The existing licensed `art/settlement/storehouse.glb` is the actual paid warehouse model in the compact V5 candidate. The original six surfaces and materials are retained; Valley Crown centers the mesh and ground contact, applies a uniform .55 scale and a muted team roof finish, and uses anisotropic texture filtering. No new mesh donor was acquired. Exact retained GLB SHA-256: `8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f`. The .27 scale above is a historical integration starting value, not the V5 warehouse scale. `ui/storehouse.svg` is an original schematic command icon, not a rendered donor portrait or gameplay screenshot. Attribution is not creator endorsement or a public release claim.

### R132b refinement (conditional candidate, not published assertion)
- Vinish.Dev Stable CC BY 4.0 (source link/license above): replace exactly two source front board wall triangles with UV-matched original game board strips to form real working stalls; rotate existing lower doors and iron hinge art together, recess original dark window panels, shorten front source roof eave along pitch. Original stall frame, hay, water, rear/gable geometry and all other source materials retained. Existing source hay material is reused on three real threshold surfaces within already occupied footprint. Roof diffuse 512→128 linear-light lowpass/aged clay tone, normal 512→128 vector average/renormalization; exact source and derivative in `art/settlement/R132B-ROOF-PROOF.json`. No new creator endorsement.
- Rico Cilliers/Poly Haven Modular Fort 01 CC0 1.0: existing `modular_fort_01_wall_thick_end_01` source module fitted as two compact guard piers. Existing original Valley Crown gable heraldry and signal cote adapted to real guard hall; no new licensed geometry acquired. Source credits and raw proof `art/settlement/R132B-ARCHITECTURE-PROVENANCE.json`.

### R143/R144 compact V5 renderer budget adaptations
- Vinish.dev Castle courtyard keep / Gatehouse and Drawbridge / Curtain Wall and Tower, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), https://vinish.dev/free-3d-models/fantasy-game-worlds/castle-courtyard-keep. Existing exact `art/strongholds/stone-keep-compound.glb` (`f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c`) remains the geometry source. Valley Crown retains actual imported mesh LOD index levels, groups matching static stone/dark material surfaces and adds renderer shadow geometry where selected; original visual base arrays, donor textures and the prior fitted architecture remain the source. See `art/strongholds/stone-keep-ensemble-credits.txt` and `art/strongholds/R134-TOWN-COURT-PROVENANCE.json`; `frontier_town_lod_data.gd` retains the imported index-only metadata. No new artist/source mesh or endorsement.
- Compact V5 archer native LOD retains three imported index levels from the exact existing Quaternius/KayKit CC0 role source, not a new imported character. See `art/frontier_donor/ASSET-CREDITS.txt` and original Quaternius/KayKit notices in `art/frontier_units/licenses/` for exact source, modifications and license.

## R043e bounded coherent landscape and actual paid Warden housing

"Half-Timbered House" by vinish.dev (https://vinish.dev/free-3d-models/medieval-village), CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Original source https://vinish-models.pages.dev/medieval-village/half-timbered-house.glb
Original SHA-256 e60b339f6650896c75a55d104aeda1d0086cc310292b4569dd6516d5ebdd0468.
Modified for Valley Crown: mesh weld, UV/material-boundary coplanar dissolve, subpixel decorative muntin/door-fitting removal and per-material mesh simplification; original structural design, UVs and PBR texture lineage retained. Actual 1,779 indexed triangles, 8 material surfaces, fitted world proportions without changing paid physical cells. Derivative SHA-256 5f68933c9a1e67e09884ee1564a3b01d79ccd24a4ad85179dbeeb6073ff63f1a.

The real paid Smithy reuses the exact already credited Vinish.dev CC BY 4.0 source (art/settlement/SIEGE-WORKSHOP-CREDITS.txt), with fitted world proportions and original licensed material textures. Existing Poly Haven CC0 pine/forest photograph sources and exact civic meadow/track sources are reused for branch-derived linked opaque crown interiors, real occupied contact/courtyard and current-visible landscape materials. Original provenance notices remain in art/LANDSCAPE-CREDITS.md, art/civic/MEADOW-PHOTO-PROVENANCE.json, and the licensed existing town material notices. No creator endorsement; ordinary gameplay footprint and resource counts unchanged.

## Crossroads V2 Warden gatecourt composition (R141 candidate)

- Vinish.dev Castle Courtyard Keep / Gatehouse and Drawbridge / Curtain Wall and Tower, CC BY 4.0, https://vinish.dev/free-3d-models/fantasy-game-worlds/castle-courtyard-keep ; https://creativecommons.org/licenses/by/4.0/. Valley Crown reuses the exact already credited source compound, broadens the central hall and repositions and heightens the original towers as an integrated gatecourt. Rico Cilliers / Poly Haven Modular Fort 01, CC0 1.0, https://polyhaven.com/a/modular_fort_01 ; https://creativecommons.org/publicdomain/zero/1.0/. Existing real arch, curtain and return modules are normalized, scaled and fitted to the original stone/wood/roof composition. Existing licensed materials, UV/index topology, LOD and shadow-surface structure retained. No new source geometry, artist endorsement, or modification to historical Crossroads V1/Ash art. See frontier_v16_crossroads_warden_gatecourt.gd for the exact runtime derivative.

## Crossroads Timber V3 Ash bastion, coping and matte exposed stone (R145d candidate)

- Vinish.dev Desert Fortress, CC BY 4.0, https://vinish.dev/free-3d-models/castles ; https://creativecommons.org/licenses/by/4.0/. Existing licensed desert-fortress-lod.glb is the actual source. Valley Crown widens its original closed wooden gate and normalizes masonry roof-course heights, replaces 176 miniature two-tier merlons with 132 adapted single-course original lower source shapes (only supported adjacent spans joined), preserving authentic structure and imported lower structural LOD index streams. Rico Cilliers / Poly Haven Modular Fort 01 CC0 1.0, https://polyhaven.com/a/modular_fort_01 ; https://creativecommons.org/publicdomain/zero/1.0/. The existing licensed wall and trim albedo/normal maps remain; orientation-aware matte exposed-stone shading samples the real weathered lower trim photo patch and larger vertical stone courses. No new binary asset or artist endorsement. Existing Crossroads V1/V2 Ash appearance and all prior save formats are retained. See frontier_v16_crossroads_ash_bastion.gd, frontier_v16_crossroads_ash_coping_plan.gd, and frontier_v16_crossroads_ash_matte_cap.gdshader.

Timber gate forecourt (ground-only presentation): uses the existing licensed
Poly Haven Cobblestone Floor 001 by Rob Tuytel (CC0), already recorded in
art/strongholds/forecourt/SOURCE-CREDITS.md, and the previously credited
track photograph in art/civic/track_photo.jpg. No new image or donor mesh;
a dedicated ground-mask derivative blends the existing paving and worn
track into the actual currently visible, legal entry approach. Existing
asset files and credits remain unchanged.


## Crossroads Timber V3 paid garrison enclosure (R164 candidate)

- Tithe Barn by Vinish.dev, Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/), https://vinish.dev/free-3d-models/medieval-village; existing licensed guard-hall source art/settlement/barracks.glb. Vinish.dev Castle Courtyard Keep / Gatehouse and Drawbridge / Curtain Wall and Tower, CC BY 4.0, https://vinish.dev/free-3d-models/fantasy-game-worlds/castle-courtyard-keep; existing art/strongholds/stone-keep-compound.glb is the guard-tower source. Valley Crown repositions and scales these previously fitted original source meshes, retaining original topology, UV and fitted materials; real attached hall and tower form a coherent courtyard.
- Rico Cilliers / Poly Haven Modular Fort 01, CC0 1.0, https://polyhaven.com/a/modular_fort_01 and https://creativecommons.org/publicdomain/zero/1.0/; existing thin-gate and thick-end stone modules are re-fitted as the same portal and joined courtyard returns. Rob Tuytel / Poly Haven Castle Wall Variation and Cobblestone Floor 001, CC0 1.0, https://polyhaven.com/a/castle_wall_varriation and https://polyhaven.com/a/cobblestone_floor_001; original source-photo-derived wall and paving materials reused through world-scaled stone and the existing legal current paid ground mask. Existing track photograph as already credited. Original fitted gable heraldry is Valley Crown-authored art. No added binary/source asset, artist endorsement, altered building footprint, or new gameplay authority. Exact visual derivatives frontier_v20_timber_garrison_compound.gd and frontier_v19_timber_gate_forecourt.gd; historical Crossroads V1/V2 retain original fitted guard-hall rendering.
