# Loopback native-authoritative WebGL2 compatibility research

This is a separate local entry, not a new release of the WebGPU renderer.
The exact original package (including old native binary, proof gates, art and
WebGPU entry) is unchanged. Copy it into a fresh disposable directory, then
run `python apply.py <copy-root>`. It adds four files; the compatibility
launcher refuses non-loopback hosts. The test launches a fresh Chromium
profile on a random loopback port (no real player saves or hosted traffic).

The compatibility branch uses an existing explicit Three.js WebGL2 profile,
real backend detection and GL finish, validated native snapshots, real source
models and the original native lifecycle/gesture path. In this separate arm
the premium console and safe recovery guards require actual WebGL2 instead
of the original WebGPU-only arm. It never relabels WebGL2 as WebGPU, never
rewrites WebGPU proof receipts, and never bypasses the native pause/acknowledge
and safe held recovery guards. No public use, native save migration, or
qualification of latest WebGPU-only settlement/armour/stock art is claimed.

Run opening_test.py on the new package to repeat title → real native 4P Timber
→ owned pause → actual matched WebGL2 frame → native resume. browser_test.py
extends this to actual touchscreen selection and movement if currently supported.

Opening was validated twice; 18 actual native actors, native bank [115,110,24],
matched WebGL2 frame with no missing visible assets, accepted native pause/resume.
The extended touch test reached the opening but timed out waiting for the
selected worker; selection and movement are NOT admitted. Record accepted
native tap and coordinate/debug receipts next, rather than replaying blindly.

## Native touch follow-up
Two distinct fresh-origin arms exposed the earlier test miss: a moving worker
had moved 41.12 native logical pixels by the actual trusted pointer event
(native input was routed but selection stayed empty). A stationary archer
was selected through a real touchscreen down/up at the exact current
projection (native selection [9], tick 25). Tapping current unoccupied
ground directly, without a Move command button, was accepted at tick 58;
native coordinates reached the target [60.35, 0, -6.8] at observed tick 74
from [56.95, 0, -3.4], a 4.81 m displacement. Current WebGL2 screen and native
selection proved; no new visual assets, no phone, no multi-touch, no moving
worker selection, and no new deployment admitted. See touch-evidence.json.
The browser harness preserves actual native requests and read-only event
receipts even when selection fails before subsequent assertions.
