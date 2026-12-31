# R377 forest donor audit (metadata and bounded real geometry; no asset import)

## Decision

**Prefer LOLIPOP's realistic oak pack, conditional on original matching atlas acquisition. Reject direct Poly Haven Tree Small 02.**

Original author API and artist page:
- https://api.sketchfab.com/v3/models/a5e4e64f9f1d4089bdcc6170a9333393
- https://sketchfab.com/3d-models/oak-trees-pack-17var-lods-seasons-gameready-a5e4e64f9f1d4089bdcc6170a9333393
- License: CC BY 4.0, author credit required; original artist describes shared 4096×4096 branch color/opacity, normal and MRAO map, 1024×2048 bark.
- Candidate split geometry: https://github.com/danemadsen/realistic_forest. Five complete small GLBs downloaded and verified against the listed exact Git blob SHA1 and independently SHA256. They are **split derivatives**, not proof of unchanged original author archives. Their metadata documents baked transforms, separate LODs and externalized textures. No raw GLB in this source-only audit directory.

|Candidate|Actual triangles|Actual GLB bytes|
|---|---:|---:|
|Big1 LOD0|11,016|398,012|
|Big1 LOD1|4,859|201,420|
|Big1 LOD2|3,193|152,064|
|Medium1 LOD0|5,122|206,372|
|Medium1 LOD2|1,071|49,508|

All inspected meshes contain indexed triangles, POSITION, NORMAL and TEXCOORD_0; selected near/mid sizes fit the desired basic budget. Exact bounds and material bindings in geometry-probe.json. The split GLBs lack original author-described COLOR_0, so retaining wind/AO channels is not proven; do not claim it.

Six actual HTTP 206 33-byte PNG IHDR and CRC probes confirm the three split-repository foliage textures are 4096×4096, including RGBA base color, and the three bark textures are 1024×2048. Full color/normal/ORM/alpha distribution, pixel-level originality, author source byte matching and native rendering not verified. Full split map metadata reports 22,523,931 bytes foliage and 12,591,254 bytes bark; these exceed the capped 8MB acquisition. Nothing downloaded past the 33-byte headers. Do not mix these maps onto unrelated existing trees. Obtain original artist atlas, verify actual matching UV, normal and alpha, retain attribution, then consider source-proven 4K→2K reduction (never upscale). Source GLBs use BLEND; mobile alpha-cutout / coverage-preserving mip preparation and actual native raster follow later.

Poly Haven:
- CC0 license https://polyhaven.com/license
- Catalog https://polyhaven.com/a/tree_small_02, official API https://api.polyhaven.com/files/tree_small_02.
- Exact acquired 9,075-byte official 2K glTF descriptor MD5 matches. It contains a single LOD0 node with 2,062,487 indexed triangles and a 95,102,324-byte shared mesh buffer. The 4.65m wild syringa/Burkea is not the requested mature temperate oak. Catalog LOD designation and source 4.65M triangle count do not establish an available game-ready lower LOD. Lower Blender LOD unresolved. Separate alpha map exists, but direct glTF uses JPEG base color for the BLEND foliage, and does not directly bind opacity. Reject direct import.
- No Poly Haven binary mesh or map was downloaded.
 
No project edits, no actual game screenshot, no CI/hosting/publish/deploy, no raw asset upload. Complete receipt pins source and metadata files.
