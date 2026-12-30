# R46 4P landscape — connected groundcover carpets and lower software blade count

Source-only private 4P Timber candidate; no new native geometry, fog, camera, player/resource state, external downloads or asset files. The existing licensed Charlotte Baglioni / Poly Haven CC0 leafy_grass photograph is preserved byte-for-byte (existing derived meadow_photo.jpg, SHA 2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2; existing MEADOW-PHOTO-PROVENANCE.json pinned). Six per-channel median photo swatches sampled at integer luminance bins feed the artist-graded vertex-color palette. Actual texture reads already present in the current meadow shader are recomposed into coherent native wet/fallow habitat root beds and leaf crowns; no new texture samples or bindings. Existing natural current terrain gate and measured road/court/woodland composition remain in place. This is geometry and material composition, not recoloring alone.

Each previously single radial grass instance becomes three uneven, interlocking low rosette fans: 9 cupped green broad leaves, with a shorter fringe of 9 blades on hardware or 6 broad blades on the actual existing software profile. Existing vertex-colored instancing, native current ordinary-grass 3×3 interior / paint / occupied / fog guards, exact transformed cell bounds fit, dry seedheads, verge, shore and woodland skirt remain. No new meshes, instance cap or draws. Software local foliage keeps shading under the existing disabled-shadow profile; not an actual hardware-shadow claim.

Detached real vendored Three CPU geometry:
- R39 63 triangles; R46 hardware 63; software 54 (−14.3% per living groundcover instance). R46 hardware 90 vs old 84 vertices; software 75. Reduced height .313m → .256m, wider cupped overlapping leaf surface, not a bigger gameplay footprint.
- Projected triangle-area sum (includes overlaps, not visible union/pixel coverage) .08479m² → .11063 hardware (+30.5%); .10591 software (+24.9%). Projected convex hull .12767 → .11786m²: the patch is denser and slightly more compact, not expanded outside native cell.
- Same synthetic test-data native authoritative eligibility, 650 admitted instanced tufts and 2 active draw batches in the detached fixture. Hardware 42,534 triangles unchanged; software 36,684 (−13.8%). All actual instance matrices preserved own native current unpainted cells; invalid view hides every instance. TSL graph construction with actual vendor library passed. **12/12 detached checks**, not shader compilation, actual gameplay, screenshot, frame time or iPhone performance.

## Reproducible integration
Root stage builder calls `transform_scene(s)` on exact R45 scene (may compose independent command-feedback changes), and `overlay(src)` with exact R45 package root. The only scene changes are two import paths and forwarding existing `r28bQuality.software===true` to the foliage factory. Exact inherited SHA pins guard terrain, foliage, geometry, habitat and licensed photo/provenance. The overlay adds five modules; old route files, source photo and native packs unchanged. New material evidence is `currentTerrainArt` existing natural meadow source branch `actualR46ConnectedGroundcover`; actual instanced evidence is `currentTufts.actualR46ConnectedGroundcover`. Both describe actual configuration / constructed template and native matrix gate only, with `visualAdmission:false`; later actual screenshot and matching renderer readback required.

```sh
python source_samples.py /tmp/vc-r45-qualified/package
# Root invokes overlay/transform_scene. For detached fixture pass the newly generated 5 modules.
node fixture.mjs /tmp/vc-r45-qualified/package /tmp/vc-r46-prep/four-landscape-generated
```

Use same exact 4P opening camera and actual current render marker for before/after localized terrain evidence; no whole-map screenshot substitutes, no claim that painted color improves gameplay or software CPU result predicts iPhone. This lane modified only source, generated small candidate modules and detached geometry / graph fixtures, never ran actual browser/Godot, changed the frozen R45 stage, pushed or deployed.
