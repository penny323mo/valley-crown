# R54 real-source high-resolution upgrade (private preparation)

Penny's low-detail complaint has two independent causes: actual R46 FOUR software raster was 365×168 pixels, while output screenshot was 844×390 (61,320 vs 329,160 pixels, only 18.6% of output sample count); actual R46 SIX 844×390 image independently exposed coarse geometry and reduced assets. Source textures must be corrected independently. Software renderer screenshot quality is not an iPhone benchmark. This work improves actual material source bytes, not upscales old screen images, does not increase framebuffer resolution or claim final product/AoE IV quality.

## Read-only actual R46/R48 source inventory

`current-inventory.json` (from `inventory.py`) checks embedded GLB images, real image headers, texture sampler references, mapless material triangles, SHA and R46-vs-R48 identity. Filename suffix is not a resolution proof.

| Actual material source | Dimensions / limitations |
|---|---|
| Stone keep compound, exact 8570-triangle GLB | Embedded JPEGs 256² and 512²; central Stone 4264 + Stone_Trim 1361 triangles albedo-only before R48; some intentional material-only black openings/iron/banner etc. mapless (1661 tris total). R48 wall diffuse/normal/ARM **512² despite `_1k` filenames**. |
| Tevy castle keep LOD1, 15,600 tris | Embedded KTX2: 64²,128²,256²,512². Stone 512²/dressed 256² per R53 keep lane. This lane upgrades only intended stone/dressed or actual R48 masonry, not remaining wood/slate/etc. |
| Worker / spear / bow | Worker 256/512/1024 atlases, spear 256/1024 atlases; spear accessories include intentional mapless 1842 tris (team0). Bow one 1024 atlas. Cannot recreate original omitted atlas detail by scaling. |
| Photo ore source | 512² albedo, normal, ARM embedded; 2040 triangles. Current stock-2 variant also embeds 512² maps. No ore rebind in this lane. |
| Woodland / tree LOD2 | Scots pine 128×256 and 512², spruce 64×256 and 512², beech 128×256 and 512², apple includes 64×32, 256² and 512². Fine leaves silhouettes contain deliberate LOD compression, unchanged. |
| Meadow / earth | Real current meadow diffuse 512² (prior CC0 leafy grass derived 1024→512); catalog earth `civic_earth.png` 512²; separate prior track photo 512². Existing Six terrain normal maps from Vinish compound only 256². |

Ground UV base = 0.32 repeats per world metre (3.125 m/repeat), so baseline 512 diffuse ≈163.84 texels/m and 256 normal ≈81.92 texels/m. R54 2048 diffuse ≈655.36 texels/m (4× linear, 16× source pixels); full 2048 normal ≈655.36 (8× linear, 64× source pixels), balanced 1024 normal ≈327.68 (4× linear,16× source pixels). R53 UV variation will alter exact local density while retaining continuous world coordinates. R48 wall repeat estimates from prior actual source audit 0.621 and 0.605 repeats/m at central Stone/Trim: 512 baseline ≈318/310 texels/m; 2048 full≈1272/1239. Stone/dressed R53 hall has its own authored repeating UVs; independent exact density must reflect those, not these R48 values.

Important: current exact native road cells in R46/R48 are **vertex-pigmented meadow**, not a separate texture/mesh. The `earthPathDiffuse` and `earthPathNormal` are the authentic high-res grass-path photographic pair for the existing earth material slot. Until an authoritative road material binding is implemented, do NOT claim that road itself separately samples path artwork; it samples HD meadow plus native-road pigment. Native terrain fog/road/collision truth, geometry, authored UV orientation and material groups are unchanged by this loader. The integration agent retained this scope.

## Actual licensed original downloads

All seven source JPGs directly fetched from `https://dl.polyhaven.org/file/ph-assets/.../jpg/2k/...`, HTTP200, exact canonical path, exact content length and 2048×2048 RGB JPEG actual image decode. The API was 403 but direct source worked. Credits: https://polyhaven.com/a/modular_fort_01 Rico Cilliers, https://polyhaven.com/a/leafy_grass Charlotte Baglioni, https://polyhaven.com/a/grass_path_2 Rob Tuytel, all Poly Haven CC0 1.0, https://polyhaven.com/license . Existing source credits corroborate each asset. No game asset extraction or screenshot upscaling. `official-source-manifest.json` pins SHA256, exact original file byte sizes and dimensions, original URLs and author. Original total 27,968,322 bytes.

`build_manifest.py` creates deterministic true 1024 px normal/ARM derivatives from actual 2048 sources, not the old 512 maps: normalize each area-averaged 2x2 tangent normal vector and re-encode lossless PNG; average ARM linear channels 2x2 in lossless PNG. No generated details. Exact runtime asset pins and all source lineage `hd-source-manifest-r54.json`; total unique local original+derived 36,437,364 bytes. Original 2K files retained locally for full-tier candidate; do not upload all unneeded assets to public GitHub or duplicate download. No binary asset pushes in this lane.

| Profile | Wall photo packet | Ground photo packet | Estimated decoded RGBA8+all mip levels, both |
|---|---:|---:|---:|
| balanced (three 2k diffuse total, four 1k data) | 7,611,916B | 12,179,717B | 89,478,483B (~85.3 MiB) |
| full (all seven 2k) | 11,860,316B | 16,108,006B | 156,587,347B (~149.3 MiB) |

These are deterministic uncompressed allocation estimates, not actual GPU memory/transfer/network/hardware frame rate, and omit existing meshes/materials. Full candidate is a quality comparison on private desktop, not assumed viable iPhone default. A future GPU-native compressed KTX2 source pack and memory/frame profiling should be done before phone deployment. No blanket claim that 2K alone fixes composition/model fidelity. Requested anisotropy4/trilinear; actual device capability not measured. Full diffuse source resolution is always 2048². If full pressure too high, use balanced without dropping high-res diffuse. Avoid changing native drawing/raster guard arbitrarily.

## Composable loader and candidate staging

Copy only `hd-material-sources-r54.mjs` and `hd-runtime-pins-r54.mjs` to the independent composed stage `runtime/`. Add selected exact assets with:

```sh
python /tmp/vc-r54-prep/hd-assets/stage_assets.py /tmp/<independent-composed-candidate> --wall full --ground full
```

Or choose `balanced` independently for either. The stage root must already have `assets/`; do not point at frozen R48/R53. Output `assets/hd-material-r54/` contains selected exact assets plus `SOURCE-CREDITS.json`, immutable existing bytes mismatch rejected. Root integration should hash exact new modules/assets into candidate stage manifest and startup SRI, retain prior public links/old assets unchanged; no release action here.

`loadHDWallSet({T,assetBase,pinned,preset:'full'}) -> {textures:[diffuse,normal,arm],pins,proof}`. Wrap actual stone/dressed only or current R48 Stone/Trim/outer masonry rebind; no unrelated band substitution. Existing renderer verified same-origin callback must be supplied; loader performs independent same-origin URL, byte-size, SHA256 and real 2K/1K image decoded-size tests. Color diffuse SRGB and data linear, `flipY=false`, channel0, repeat, trilinear, requested anisotropy4. On any failed pin/decode, partial allocations close; caller retains original source with explicit fallback status, no HD claim. Exact `proof` source rows and dimensions, preserve material binding proof at actual current native admitted geometry. Do not infer final rendered pixels from a successful load.

`loadHDGroundSet` returns `[meadowDiffuse,earthPathDiffuse,meadowNormal,earthPathNormal]`. Ground UV orientation retains existing default `flipY=true`. Integration replaces existing four terrain texture load slots together; catches set failure and uses previous exact catalog+normal pins only; `sixGroundMaterials` can remain unchanged; existing ground material lifecycle should dispose selected textures once. No mix-and-match fallback misleading normal/source evidence. Scene current receipt should expose actual source profile and selected source hashes/decoded dimensions for each used binding; `sourceRows` alone prove bytes, not material attached. A candidate gate should require actual selected HD texture identities after mapping on visible scene. For ground, new actual meadow/earth/current road vertex pigment proof separate from actual native fit.

No browser or renderer tests in this lane. `test_detached.mjs` verifies 20/20 source/contract checks with real filesystem bytes and SHA; ImageBitmap and Three objects are mocked, not browser decode. Also CPU PIL prior and official source image dimension tests real. Stage source preparation, no new screenshot, no deployment/CI/push, do not change active Main or physical source map geometry. Integration agent has exact stage instructions, parent chooses actual single game test.
