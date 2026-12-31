# Environment, terrain and natural-resource attribution — R366

This notice accompanies the immutable, known-good R366 Godot project source. It supplements the original `art/LANDSCAPE-CREDITS.md`, `art/REALM-THIRD-PARTY-NOTICES.txt`, `art/ASSET-CREDITS.md`, and the asset-specific `SOURCE-CREDITS`, conversion and provenance files. Preserve those original files with the source. It does not newly license Valley Crown-owned code or artwork, and it does not replace the individual licenses of third-party assets.

## Poly Haven — CC0 1.0 Universal

- Pine Tree 01 — original pine needle/branch RGB and alpha, bark photographs. The native game combines and crops them, grades some RGB, resizes older maps and generates mip chains. <https://polyhaven.com/a/pine_tree_01>.
- Forest Ground 04 — resized source soil/forest ground photograph. <https://polyhaven.com/a/forest_ground_04>.
- Leafy Grass by Charlotte Baglioni — original terrain photographs and OpenGL normal maps; older resized/renormalized maps and original higher-resolution maps. <https://polyhaven.com/a/leafy_grass>.
- Grass Path 2 by Rob Tuytel — original terrain/road photographs and OpenGL normals; older resized/renormalized maps and original higher-resolution maps. <https://polyhaven.com/a/grass_path_2>.
- Boulder 01 by Rico Cilliers — original photogrammetric natural rock; geometry welded, decimated and grouped into stock clusters, texture maps resized or reused at original resolution. <https://polyhaven.com/a/boulder_01>.
- Farm Furrows by Amal Kumar — source color/normal photographs; resized for working fields. <https://polyhaven.com/a/farm_furrows>.
- Modular Fort 01 by Rico Cilliers — original fort meshes, original color/normal/ARM maps and derivative stone materials; selected, fitted and resampled as documented by the game. <https://polyhaven.com/a/modular_fort_01>.
- Castle Wall Variation by Rob Tuytel — original stone photographic material; 512-pixel derivative data sampled on forecourts and masonry. <https://polyhaven.com/a/castle_wall_varriation>.
- Cobblestone Floor 001 by Rob Tuytel — original PBR photos, 512-pixel serialized derivative maps and original 2K maps. <https://polyhaven.com/a/cobblestone_floor_001>.

License: <https://creativecommons.org/publicdomain/zero/1.0/> and <https://polyhaven.com/license>. These permissions apply to the downloadable assets, not unrelated publisher website copy, branding or example/user-rendered images. No creator endorsement is implied.

## Tevy — CC0 1.0 Universal

- Scots Pine (v1), <https://tevy.dev/models/scots-pine>.
- Norway Spruce (v1), <https://tevy.dev/models/norway-spruce>.
- European Beech (v1), <https://tevy.dev/models/european-beech>.
- Fresh Spruce Stump (v1), <https://tevy.dev/models/tree-stump-fresh>.
- Wheat Field Patch (v1), <https://tevy.dev/models/wheat-patch>.

For native Godot use, original compressed Meshopt/KTX2 glTF assets have been decoded into standard GLB plus source texture data; earlier and higher-resolution native alpha/color/normal mip derivatives preserve the source material lineage. Wheat source cards were selected, arranged, moved and scaled to build game-authored rows. Exact upstream version metadata and conversion records are in the corresponding source asset directories. License: <https://creativecommons.org/publicdomain/zero/1.0/>. Provider catalogue: <https://tevy.dev/models>. No creator endorsement is implied.

## Shapespark — CC0 1.0 Universal

Bush-01 from the Shapespark Low Poly Exterior Plants kit, <https://github.com/shapespark/shapespark-assets>. Valley Crown uses three fitted source shrubs, two original alpha-cutout branch textures and independent game-authored fruit details. License: <https://creativecommons.org/publicdomain/zero/1.0/>.

## River and bridge source materials — attribution cross-reference

Water/channel geometry, current visibility masks, river surface shader and stock state logic are Valley Crown's procedural project source. Bank materials use the credited Poly Haven photos. The bridge timber texture derives from the pre-existing Vinish.Dev *Castle Courtyard and Keep* compound, <https://vinish.dev/free-3d-models/fantasy-game-worlds/castle-courtyard-keep>, licensed CC BY 4.0 International, <https://creativecommons.org/licenses/by/4.0/>. The compound was adapted by selecting, scaling, translating and combining original castle pieces; its plank image is reused in the river bridge. Retain the original model and adaptation credits in `art/ASSET-CREDITS.md` and `art/strongholds/stone-keep-ensemble-credits.txt`. No endorsement.

## Project-origin materials

The current civic grass and earth base art originated as project OpenAI-generated surfaces, subsequently resized from 1254 pixels to 512 pixels, as documented in `art/civic/ORIGINAL-PROVENANCE.json` and `art/civic/DERIVED-PROVENANCE.json`. The cloud bank resource is project-authored deterministic procedural data, per `art/REALM-THIRD-PARTY-NOTICES.txt`. These are not described as third-party CC0 assets. The owner authorizes inclusion in the exact canonical project source without granting a blanket public license here. There is no claim that copyright exists in AI output beyond what applicable law provides. Provider output ownership terms: <https://openai.com/policies/row-terms-of-use/>.

## Provenance and limitations

Current asset identities are pinned to the actual R366 SHA-256 source ledger; this notice describes origin and licensing, not a new game build or a claim that every old derivative was regenerated from updater inputs during this maintenance. Some old derived pine/forest and forecourt assets lack independently replayed conversion manifests, but retain the documented CC0 donor, source, and transformation information. No contradictory or non-redistributable upstream licence was identified for the environment payloads in this audit. Preserve the original provenance and rights declarations; do not present it as a blanket license for every asset in the game.
