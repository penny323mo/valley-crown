# R41 six-player rigid stock support

The R40 whole decoded-stock world AABB included empty gaps between rigid pieces. R41 leaves every stock's verified GLB, original native world position, yaw, triangles, materials and native current hex support unchanged. It splits each rigid primitive into exact position-welded triangle-connected components, checks every component's conservative transformed XZ bounds against the full same current support, includes unused vertices conservatively, and pads each box by 10 μm. Zero-width projected components are not ignored. The bounds area clip uses native hex polygons, local coordinates and relative tolerance rather than a fixed absolute area epsilon which could admit a tiny component. Dynamic/skinned/instanced/morphed/unsupported geometry is held.

The 96-entry bounded cache retains positive and negative outcomes keyed by exact session, stock ID, source SHA, world/yaw, topology domain, full canonical mask coordinates and fit revision. Current/explored/known status of every source cell is checked *before* any hit, and source load must already have returned its verified immutable geometry. This prevents a permanently rejected unchanged stock from cloning/rechecking every draw. Reset clears entries. The render receipt records whole-box versus per-component support distinctly, exact source pose, mask identity, near/visible camera membership and cache metrics. Settlement admission is unchanged.

## Integrate
1. Compose the R41 scene's other transforms first.
2. Run `python six-fit/apply.py <art-composed-scene.mjs> <final-scene.mjs>`. Distinct destination only; all anchors must match exactly once.
3. Stage `compatibility-six-stock-fit-r41.mjs` alongside the final scene and inherited exact `compatibility-six-authority-r39.mjs` / topology modules.
4. Actual screenshot qualification is separate. Do not infer visible new stock from the detached comparison.

## Detached evidence
The fixture uses exact R39 native six opening packet SHA `9f59e47da49fe636f460ee922427a606f72e733ae857e64df3a2c9de74a5b875` and exact R40 packaged catalog/GLB binary positions, indices and node TRS (no image material decoder, browser GLTFLoader or draw). 12/12 pass, 30 exact stock masks. Newly admitted compared with whole AABB: iron stock IDs 3, 13, 23 (3 components, no failed bounds). Other admitted food/iron IDs 0, 2, 5, 10, 12, 15, 20, 22, 25. All 18 wood stocks still fail 6 of 504 component boxes, so full forest is not claimed. This is opening packet geometry-only, not actual late R40/R41 visibility or screenshot. Native masks, scene and gameplay unchanged.

To replay without altering base, copy fixture/module into a scratch folder, symlink inherited authority/topology modules from exact package runtime, then
```sh
node fixture.mjs <exact-r40-six-package> <exact-r39-native-opening-packet.json> <result.json>
```
