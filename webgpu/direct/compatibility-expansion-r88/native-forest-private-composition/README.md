# Exact private native forest visual A/B, R87 fallback vs R88 pilot

**Never publish pilot on strength of native geometry alone.** R87 camera+worker source is unchanged (A). R88 independent copy (B) adds the earlier actually imported/native-bound R86 authored spruce+beech pilot, only active in B, quality admission false. Both use exact same camera/helper, worker view, native game authority and raw materials. R88 is not independently run or checked in combined project.

## Source composition

From workspace:
```
python vc-r88-native-forest-private-composition/compose.py \
  vc-r87-four-camera-worker-source vc-r88-four-camera-worker-private-forest-source \
  --base-full-manifest-sha256 ec8a5524e66817a2546236842f30f2c01287fd5f0651ce338030294e2c21d9cb \
  --base-source-manifest-sha256 bc9bbbe77a7ffc1f5639636505d417771858ddae72f6ab0775e6c8e0f5523e1b \
  --base-import-manifest-sha256 12cdb97548998af8d7be17e3afb1cb08bee751beeba57dd85c975786a497bbeb
```
Already materialized once, receipt SHA1a431c40a8a15792fb083103147e89cf6c334b05bc6783642588fe929b252355. Do not rerun into same dir. Use independent export copies; parent-owned one-shot exact path. Source B includes prior verified 10 new imported resources and raw assets, base editor/UID caches intentionally not copied from different pilot; exporter must reconcile/import scan on its own independent work copy if necessary, record any resulting exact new import closure. Explicit raw include paths `art/native-r86-forest/*.bin,art/native-r86-forest/*.json`. No actual runtime asset admission from static overlay.

## One A/B capture per distinct private candidate

Both paths use real native title New with trusted input, no Three.js overlay/lease, same exact browser viewport 960×540, same device scale1 and same camera at actual current fully visible own wood stock. The initial camera can depend on viewport/HUD, so prove exact native readback view equality rather than assume. Native state/world stock mask must match in both. Prefer actual paused early scene at same simulation tick via existing real UI if available; no synthetic game model freeze. If opening stock1 is not camera-visible after closer zoom, choose another actual authored/private stock visible in both and use its ID. Don't invent world position or overzoom for crop. Distinguish actual capture ticks if they differ. If exact camera/stock drift or clip, HOLD and preserve original raw captures; no retry to seek nicer imagery.

Private stage `snapshotSummary` currently exports native stocks/view, but not `stock_art_current`. Add read-only existing field `stock_art_current:s.stock_art_current` from already filtered native packet, no new native gameplay/hidden data. Capture metadata record alongside native actual PNG with fields:
- screenshot exact filename (same folder), sha256, actual_browser_pixels=true and qualified=true only when real capture verified.
- stage_sha256, pack_sha256 from actual exact admitted private stage; two candidates distinct.
- before_capture_q and after_capture_q = full raw existing `READ` result bracketing same page screenshot, including native camera/view/current stock mask/native environment receipt and nativeCanvas CSS rect+dimensions; do not mutate or synthesize fields.

```
python vc-r88-native-forest-private-composition/crop_pair.py A/capture.json B/capture.json fresh-crop-output --stock 1
```
Script strictly compares actual full-current stock/tile mask/native camera/CSS geometry and canvas state before/after both. It writes two pairs of local unresampled actual raster crops (canopy stock envelope, slightly wider ground-context envelope), same exact boxes for A/B, hashes of source PNGs/metadata/stage pack and crop. Envelope is actual mask cells at native 0.85m scale with fixed conservative height 4.4m, not a guessed exact mesh bounds claim. No standalone screenshot generation or automatic visual quality PASS. Human/agent review of clear foliage density, color/black flecks, coherent realistic canopy silhouette and ground transition remains necessary; if worse than proven fallback or crop mismatch, keep R87 hold. Actual iPhone/GPU performance remains unverified.
