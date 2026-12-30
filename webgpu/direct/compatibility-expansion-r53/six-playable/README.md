# R53 six-player native contextual input (detached source only)

Supersedes the narrowly allowed R48 own-actor/box/open-ground/zoom/map HUD
preview input **in a new additive route**, not the native game controller.
Parent package is the exact R48 integrated six-player stage receipt
`204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5`.
Unchanged actual R46 six-player PCK SHA
`76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b`
(58,390,640 bytes), manifest SHA
`2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3`,
profile `vc-r46-parallel-fronts-six/1`, exact native V45 axial parallel
geometry/model, 337×337 fog, fresh-only. Verified R46 actual map/preview
receipt before this lane; R48 HUD/masonry candidate still requires real smoke.
No native/PCK/public-route modifications and no actual game/browser run here.

## Changes from R48

- A selected own worker/group may directly touch a rendered, currently visible
  owned food/wood/iron stock on its exact physical native cell/mask. Native
  exact 7-/19-cell mask, unique nearest owned node in native strict <3-cell
  gather search, actual raw ray-projected click, current source stamp and
  model admission all gate it. No coordinate snapping, target-id dispatch,
  fixed fake resource button, hidden enemy disclosure or inferred payment.
- Selected own military may directly touch an unambiguous rendered hostile
  actor or exact native occupied centre of a visible/rendered hostile keep/
  supported completed site. No hostile attack offered to worker-only/mixed
  selection. Exact own keep or completed own facility centre with no selected
  unit is also routable. Native point() alone decides inspect/select/repair/
  attack/other action and reachability. Guard refuses unsupported, unrendered,
  ambiguous, unknown/stale or competing rows. Flag/other unsupported targets
  stay native-only; no speculative hit geometry.
- Browser actor anchor now follows source native `model.position + UP*.52`
  for both single and box selection, rather than Three model feet. Strict
  native active-context direct radius (3–8 logical pixels) is inherited;
  unselected open-ground unique own actor gets modest 14px admission,
  never where native structure context or another candidate can compete.
  Exact current open-ground move remains ordinary raw tap; known ridge/water
  held. Box drag and two-finger release pan/zoom retain R48 native gates.
- Pointer-down/up must admit the *same* native-context kind, selected actor
  IDs, target, material and raw cell (where applicable); a moving or vanished
  actor, changed resource/selection or ambiguous overlap cannot turn a user's
  tap into a different command at release. No retarget/retry. Current visible
  frame/camera/native input surface/session/sequence/tick, <700ms packet,
  existing native UI exclusions, one shared in-flight request, trusted event
  and final pre-dispatch context revalidation still required. UI explicitly
  tells user uncertain target was **not** sent and native route is available.
- Generic zero-ID reply can no longer count as an ACK. Matching positive
  request/session + newer accepted native sequence + monotonic tick required.
  Own actor select/box additionally records exact matching selected-ID
  witness from actual ACK snapshot if it exists. Gather/attack only record
  expected intent and routed native ACK, **not** arrival, new target job,
  damage, gathering or debit. Native status remains native-only.
- If an actually accepted exact native HUD command newly arms native
  placement/rally state, reveal already-running underlying native canvas
  automatically and preserve that exact native state for manual placement.
  No second input/payment, no native resume/render lease, no replay; record
  positive request/session/sequence/tick, pending/rally in readback. When
  no placement/rally is armed, stay in preview. User can always manually
  return to native scene. No save/reload work or full playable renderer claim.

Source/native oracle reviewed, not executed: R46 project
`frontier_team_view.gd` SHA 3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3
(`_point_original`, `select_rectangle`, `preview_worker_tap_direct_id`,
`cell_at`); `frontier_v21_crossroads_webgpu_bridge.gd`
SHA 6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b
(`snapshot` current actor/stock data + `dispatch` exact `world_tap_px`,
`world_box_px`, authorized native token/camera).
`frontier_r46_parallel_fronts_view.gd`
SHA 454573c1fbed1d1eba1640ca97fc716541c8e74e01cccc1ee5a5266ce7c20a07
(native route starts correct private map; no save, no native draw lease).
Native result authority never replaced.

## Reproduction

From this folder, on exact original R48 stage:

```
python apply.py /tmp/vc-r48-parallel-private NEW_EMPTY_DETACHED_DIRECTORY
# Source fixture imports supplied detached/ generated modules:
node fixture.mjs /tmp/vc-r48-parallel-private
sha256sum -c SHA256SUMS
```

Five new text paths, exact bytes/hashes in `detached/compose-receipt.json`:
`frontier-six-r53-parallel-context-pilot.html` plus context, interaction,
host, boot modules. Integrator can copy these onto a fresh hardlink stage
of exact original R48 (never overwrite inherited paths), pin receipt and
manifest, preserve native PCK and existing scenes/old routes. R53 art lanes
may change selected scene only through separately reviewed additive exact
source transform. No runtime package generated here.

17/17 detached synthetic DTO and callback fixtures passed; four new JS files
also passed `node --check`. These are not physical trusted UI events or actual
browser/native/phone tests. No public deploy, export, CI, push or screenshot.

Future one-shot: after exact R48 actual visual smoke and if parent chooses
the new R53 route, prove exact native packet/PCK/title open; enable genuine
touch once, find a unique currently projected rendered owned actor and
native stock centre with safe mask and exact current frame. One selection
attempt, one subsequent stock tap only after exact matching selection ID,
one native ACK with exact expected material/stock witnessed; record native
status and any independently observable worker cargo/mode. An ACK or mode
alone doesn't prove new job target or harvest, and stock-specific job target
is absent from the current native DTO. On indistinct visual/selection hold,
record and stop; no retries. Optionally a later distinct scoped test can
verify exact native placement handoff (one actual authorized command and
native pending state, **not** payment until independent real native placement).
A real capture only if source bracket valid; no fabricated visuals or
performance claims. Actual six preview remains narrow; `playable:false`.
