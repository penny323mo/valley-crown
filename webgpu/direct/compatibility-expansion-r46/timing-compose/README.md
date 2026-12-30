# R46 opt-in timing profile on exact R45 six-player rich keep

Status: ready for one later scheduled cloud smoke only. Generated six overlay files and runner; static syntax checked, lightweight detached fixtures **18 + 28**, and exact source replay passed. No browser, HTTP server, Godot, native export, game command, actual screenshot or deployment executed for this lane. No modification to frozen R45 or any other candidate.

## Scope / integration

- Base is exact private R45 six-player scene and authored Vinish.Dev compound (8570 source triangles), including unchanged original PCK SHA `64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1`, WASM SHA `26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6`, seven-file stage receipt SHA `7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935`; native rules and existing launch remain untouched.
- `compose.py` exact-pins five base sources, generates six *new* filenames into separate `overlay/`: special HTML, one copy of exact minified Godot JS with one main-loop span inserted, profiled host/pump/scene clones, and one-shot profile module. Native executable config unchanged. Exact output hashes in `overlay-receipt.json`, SHA `fc3941ae17b958ae398a686d1b7c32b253d0eb3d52ed797c52b509182a49ad10`. Replayed to a second small overlay and obtained identical receipt/runner. No complete package copy.
- `overlay_verify.py` checks the exact seven-file private base stage/compound/credits/PCK, unchanged WASM, five exact base source hashes, six overlay files and absent shadow paths before binding loopback. Only those six normalized URLs map to new overlay bytes; all existing URLs map to original R45 package. No public URLs. Other lanes can build independent source.
- `compose_harness.py` replays exact R45 smoke source `7229b655877df63fb8455e4e1dbeb00ad037e169b31dad32bd5d61f178e160f9` and keep gate `924129f379cddfb60897beedea424c977a43d32b1d975836aafaf0d0930ebfcf` into `smoke_profile.py` SHA `eb1f4b75784982c3fcb1cf24c97a0e11bee195ac8967d4eaeaadb4716cacd111`. Inherits actual exact rich art/current-fit gate, screenshot bracket and legacy storage check, one trusted close. Profiler arm only after actual existing trusted touch opt-in and unobstructed canvas point selection. One explicit trusted release zoom, live-camera toggle never touched, no native command injection, no repeated gesture. Arm 4 seconds/192 spans maximum, UserTiming marks off, capture once after CDP call returns (before debug-heavy readback), even on CDP error. Existing actual native ACK/visible logical commit check remains the primary interaction proof. If late arm or duration omits any required spans, diagnose as inconclusive; no rerun.
- `reduce_profile.py` joins exact source stamp using existing native request/ACK and verifies same-page `performance.timeOrigin`. If native outer iteration is absent or ambiguous, report unmeasured; if exact host/pump/queue/phase is absent, report inconclusive. Distinguish queue scheduled stamp versus consumed stamp. Main discriminator is host-return → enclosing native callback return → iteration return → microtask entry; avoid attributing main-thread gap to Three.js without evidence. The WASM callback includes nested JavaScript and engine work, not purely simulation. Render submit and logical commit are not actual GPU completion or physical display. No iPhone claim.

## One planned later run (do not execute now; no retry)

```sh
cd /tmp/vc-r46-prep/timing-compose
sha256sum -c SHA256SUMS
python smoke_profile.py /tmp/vc-r45-six-preview /tmp/vc-r46-six-profile-smoke \
  --preview-timeout 120 \
  --baseline /tmp/vc-r44-six-smoke/receipt.json \
  --baseline-sha256 280c650de6db674e4df11b54d3c92b4258baa6a618f2762904f37c88f05105ea \
  --stage-receipt /tmp/r45-six-stage-vc-r45-six-preview.json \
  --release-gesture
python reduce_profile.py /tmp/vc-r46-six-profile-smoke/receipt.json \
  --output /tmp/vc-r46-six-profile-smoke/timing-profile-reduction.json
```

This is a separate R45-visual-lineage diagnostic candidate, *not* a proof of performance of new R46 artwork/gameplay lanes. If actual art gate fails, inherited harness does not attempt the gesture. If profile fails but ordinary gate passes, report both independently, no extra browser run. Collect raw receipt and actual images separately from pinned source. The no-op profile is inactive by default until one explicit arm. Instrumented route still carries low probe overhead, so compare broad ownership of the delay, not precise speed improvement.

Reproducible source: retain `compose.py`, profile module, `overlay_verify.py`, `compose_harness.py`, reducer, gate, both fixtures + concise receipts, and exact overlay-receipt hashes. Generated overlay and smoke runner can be rebuilt from exact R45 sources; avoid committing redundant copied engine or full game files.
