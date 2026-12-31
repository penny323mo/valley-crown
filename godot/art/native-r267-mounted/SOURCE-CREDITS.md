# R267 compact R259 original-authored horse tack source
The source horse is Valley Crown's existing original-authored continuous
coat/tack model, SHA256 50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70.
The exact original 56-bone rig and six creator clips derive from Mesh2Motion contributors,
CC0 1.0 Universal, commit 342da14956893dab0d2a4687588c2ce09f423e01:
https://github.com/Mesh2Motion/mesh2motion-app/tree/342da14956893dab0d2a4687588c2ce09f423e01 .
See existing `../native-r219-mounted/SOURCE-CREDITS.md`,
`LICENSE-MESH2MOTION-CC0.MD` and `MOUNTED-SOURCE-LICENSE-CLOSURE.json`.
Original material charts for 240 cloth and 868 leather triangles are
modified by the existing R259 authored chart derivation; all original
geometry/bone weights/clips/saddle registration remain unchanged at source.
The compact derivative removes only duplicate embedded coat image payloads and
uses the same existing three authored 2048² PNG source files, not new or upscaled
coat images. No protected Warhorse asset or unverified asset is included.
Tack shader consumes the current live shared texture objects of existing sources:
- ambientCG Fabric019, CC0 1.0, https://ambientcg.com/a/Fabric019 and
  https://docs.ambientcg.com/license/ — original 2K Color, NormalGL, Roughness;
  procedural PBR, not a photographic scan.
- Poly Haven Brown Leather by Rob Tuytel, CC0 1.0, https://polyhaven.com/a/brown_leather
  and https://polyhaven.com/license — original 2K albedo, GL normal and roughness.
See existing `../native-r145-woven/SOURCE-CREDITS.md`,
`../native-r115-worker-clothing/SOURCE-CREDITS.md` and
`../native-r133-actor-leather/SOURCE-CREDITS.md`; previous worker/infantry
Vinish.Dev CC BY 4.0 notices remain intact.
Source-only derivation and integration patch; actual importer, raster and phone
not verified. No human rider replacement or authority change.
