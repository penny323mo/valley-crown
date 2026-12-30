# R107 official 2K foliage / R108 integrated source overlay

Source only against frozen `vc-r108-four-hd-materials-private-source/project`.
The user's actual low-resolution tree complaint is addressed by replacing two
old 512/1024² leaf color atlases with actual authored 2048² official source,
and two low-resolution bark atlases with authored 1024×2048 / 512×2048.
No generated alpha, image enlargement, substitute photograph or new geometry.
The mature existing grove remains four beech LOD2 + one spruce LOD1; 37,114
triangles, six surfaces and at most two current qualified owned groves.

Official Tevy CC0 sources:
- https://tevy.dev/models/european-beech (LOD0 original 38,648 triangles)
- https://tevy.dev/models/norway-spruce (LOD0 original 41,432 triangles)
- https://tevy.dev/docs
Original bytes are individually pinned in the adjacent scratch
vc-r107-official-tree-sources directory and detailed provenance JSON.
Only known semantic atlas bands with strong normalized alpha/RGB mapping were
accepted. Original alpha is retained byte for byte at every authored mip;
existing RGB grades retained. Alpha scissor .42→.36 is a disclosed cutoff-only
change, not a fake opacity expansion. At top level source coverage is still
lower than prior, therefore no foliage density/raster quality claim.
Bark original lower normals, material PBR properties, UVs and geometry stay
unchanged; do not claim 2K tree normal maps (beech original source 512² and
spruce1024²). All 11 lower authored mip levels are retained.

Transport uses verified losslessly Zstd-compressed decoded source bytes, so
the four game payloads total 10,160,310 bytes instead of 61,516,464 raw.
The raw official source originals total 8,213,332 bytes, kept outside game
project, never copied into pack. This is not GPU residency/phone performance.
Exact SHA checks guard compressed and decoded payload, exact known opaque
material names and original lower dimensions guard bark assignment, existing
native owned/current mask/placement/footprint/visibility fallback unchanged.
Current R108 landscape original 2K relief normal pins and binder unchanged.
No changes to view or export preset; existing wildcard includes .bin/.json.
Old tree mip provenance describes earlier bytes and this source JSON supersedes
those two payload identities.

Apply only six files listed in overlay-receipt.json against verified exact
base; do not copy compose/derive, patch, README or official GLBs into project.
One actual future integrated headless proof shall verify current actual
surface material identity and dimensions, 2K leaf and HD bark mips,
native current fog/mask, then one private real same-camera screenshot;
report source-only and HOLD if runtime/actual image fails. No public
admission, runtime, export, browser or deployment done in this lane.
