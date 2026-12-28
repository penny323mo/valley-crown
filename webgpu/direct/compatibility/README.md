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
