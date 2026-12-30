# R44 six-player finger cues and exact render timing

Apply (pinned exact R43 host/interaction):
```
python apply.py /tmp/vc-r43-work/repo-batch/six-composed/compatibility-six-host-r43.mjs /tmp/vc-r43-work/repo-batch/six-composed/compatibility-six-interaction-r43.mjs candidate
```
By default host imports compatibility-six-scene-r44.mjs (compose next lane's scene or retain its R43 bytes under R44 name); --scene-name can name exact alternate scene. Copy all three candidate mjs files into candidate runtime. Scene untouched by this lane. Host mounts a pointer-transparent, aria-hidden SVG layer below status/buttons. It shows two soft gold finger rings and linked line updated directly from trusted event endpoints, and a text cue explicitly saying release-to-apply; finger separation percentage is physical input, not predicted camera zoom. A single-finger selection drag shows a light green rectangle. Out-of-bounds/native UI/missing current projection/cancel/unbind/expiry clears feedback, and no world reprojection, synthetic events, camera advance, native packet or fog mutation is introduced. Selection and camera commands are still only dispatched on qualified release, exactly one per gesture. No changed thresholds (700/2500/2000 ms), callback requirements, native ACK retirement behavior, or input predicates. No GPU draw calls or mesh changes by this overlay; DOM compositing cost not measured.

`interaction.read().cameraTiming` (last twelve camera requests) tracks last pointer-up handler clock and event timestamp if valid, exact ACK request ID/changed native view, first exact matching scene stamp and camera observed when canvas visible and frame committed, with release-to-commit and release-to-observation times. ACK alone, rejected/zero-ID ACK, unchanged camera, stale or hidden projections, wrong camera, and frame before ACK cannot qualify. A later matching frame with sequence >= exact ACK is permitted only when its camera key matches that ACK; first recorded match immutable. If unmeasured capture ends or is superseded, explicit reason; pending exact frame isn't proof. This is renderer committed frame while canvas visible, not compositor scanout or human/phone latency.

Fixture commands:
```
node --check candidate/compatibility-six-{host,interaction,gesture-feedback}-r44.mjs # run individually
node fixture.mjs > fixture-result.json
node legacy-guard-fixture.mjs /tmp/vc-r43-six-preview/runtime > legacy-result.json
node host-regression-fixture.mjs > host-regression-result.json
```
25 new detached checks + 24 original interaction and 22 prior host guard checks passed against pinned saved R39 authority and real interaction/pump/helper where applicable. These are fake DOM, mock draw and native ACK, no actual browser/GPU/game or iPhone claim, no screenshot. On next browser smoke, inspect `interaction.cameraTiming` for `matching-visible-render-committed` tied to the exact request and native camera, not simply ack. Gesture cue only substantiated visually if actual trusted motion is captured before release; automated final-frame screenshot cannot prove cue visibility. R43 frozen package/harness untouched. No push/CI/deploy.
