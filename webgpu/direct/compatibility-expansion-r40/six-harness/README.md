# R40 private six-player staged route and diagnostic evidence runner

No native export, deployment, hosted CI, user data, or iPhone claim. The
separate R39 6P native PCK and current-only authority remain byte-exact.
R40 aliases only the HTML host module URL, preserving executable, PCK/wasm,
import map and all historic routes.

## Exact deterministic stage

With the exact prior R39 stage and manifest/receipt files:

```sh
python stage_web.py /path/r39-six-preview /path/r38/manifest.json /path/r39-stage-receipt.json /path/new-r40-six-preview \
 /path/host/compatibility-six-host-r40.mjs \
 /path/scene/compatibility-six-scene-r40.mjs \
 /path/scene/compatibility-six-work-pump-r40.mjs
```

The stage validates R38 manifest 93bf3b58… and R39 stage receipt 0dc818d9…,
1,533 exact inherited paths and bytes, and native PCK 64faffd1…. It creates
four additive exact output paths; stage-result.json records the hashes.
No old route is rewritten. The separate private R40 entry remains
`frontier-six-r40.html`; executable name remains `frontier-six-r39`.

## One actual bounded test, not an automatic retry

```sh
timeout 320s python smoke_bridge.py /path/new-r40-six-preview /path/new-evidence --chromium /tmp/chromium
```

Output directory must not already exist; redirect run log outside it.
Native opening uses real trusted canvas touchscreen New, six native seats,
six keep nodes and exact 337² fog storage, then observed later ticks.
Before clicking the read-only preview, confirm native attached current-only
6P bridge. Actual touchscreen preview button click and hit-test are recorded.
One-second preview-phase diagnostics persist live native/session/sequence,
preview epoch/fault, stage, attempted/newest/rendered counters, asset state
and trusted touch trace; cap is 65 seconds by default. Failure readback
is captured while context is still alive, before optional actual Close or
teardown. Even an outer watchdog interruption leaves incremental receipt.
No repeated same-run retry, no injected game command or forced state.

Only a real compositor PNG bracketed by visible, actual, exact current native
session/sequence/tick and read-only renderer receipts with at least one
admitted model, no unknown geometry, and real trusted preview press qualifies.
Native may advance during capture; separately bracket both exact-current
frames and require non-decreasing renderer sequence. Unqualified PNG is
diagnostic-only, not actual screenshot evidence. Actual trusted Close verifies
native active continuation for at least two more ticks. Disposable localStorage
legacy sentinels must remain unchanged. No full game, playable Three renderer,
native draw lease, complete art, or hardware performance claim.

Detached syntax/global checks, 17 embedded JavaScript parser checks and 16
synthetic acceptance/negative gates passed; these are not actual browser proof.
