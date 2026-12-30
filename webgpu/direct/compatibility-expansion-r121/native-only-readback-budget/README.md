# Native-only passive readback performance candidate (source-only)
This does not repair GPU raster time, change native simulation speed, change
resolution, disable native rendering, alter a model/stock cell, or grant
renderer visibility. No native runtime/export/browser result exists.

Exact R119 source inspected:
- R51 view's independent 500 ms native-HD/HUD diagnostic remains untouched.
- R83 root process pulse originates from native _process and publishes at
  500 ms minimum intervals. Its full R53 snapshot duplicates actual full
  visibility bytes, intersects with model-visible cells (66,049 map
  positions), refreshes actual native landscape, reads 8 CPU atlas
  sources, builds camera crop (up to 112×112 cells; 80 output raw bytes
  per cell; nested current-only 3×3 road/court and 2×2 gate source), creates
  optional settlement/current-road payload, serializes these into JSON.
- Actual R119 native-only JS boot installs the optional renderer host, but
  its inspectable summary never uses terrain_art_current or
  settlement_authority. R119 host nevertheless parses and decodes these
  raw/base64 arrays, iterating all native crop cells and subcells.
  Theoretical maximum optional crop raw ~1MB, base64 ~1.33MB plus
  settlement road bytes 66,049 raw/~88KB base64. Actual opening crop size,
  per-pulse elapsed and physical phone performance are not measured here.

Apply exact hashed Godot R53/R83 files and paired JS host/boot templates
from source-receipt to a NEW independently staged native-only candidate.
Do not mutate previous stage/export. For the stronger exact sparse fog
variant, first use these then replace R53+host with
../passive-fog-budget receipt outputs. R83 and boot stay from this set.
Optional independent ../immutable-metadata-budget exact four files reduce
duplicate source SHA and full keep metadata checks without caching live
visibility. No test/runtime/CI/push has been done; JS syntax only checked.

The exact native read-only profile is explicit in the paired boot/host,
is sampled on native mount (not silently inferred), and cannot accept JS
command/lease dispatch. The whole existing native input path stays live.
Full renderer host and native QA without this profile still compute the
old optional terrain+settlement crop and can be admitted only through
existing strict full renderer gates. Passive frame never enters admitted
renderer WeakSet and cannot start or renew a Three lease. The same
current model/fog/camera/stock/actor/HUD/lifecycle authority and 1500ms
host freshness gate remain. Actual native landscape refresh is still
executed, and its result is separately identified as live, not a
pretended optional crop. Native detailed readback retains original live
source/art geometry. Full optional renderer diagnostics remain in the
explicit full-route protocol; this passive candidate does not request
them or expose a JS action to obtain them while running.

Future single integrated private browser: verify exact new pack/source
pins; actual native start, passive marker and native landscape true,
actual native 3D on/lease native; same strict current host freshness and
native art gate, actual camera, stock/actor/command authority and safe
physical touch. Capture real before/after current receipts and compare
actual native source/rendered artifact if available. Do not require
optional renderer readiness (deliberately false). No synthetic capture
or stale-frame fallback. Native headless original full-route fixture is
still useful but cannot prove paired Web passive profile. Native actual
source syntax and browser timing remain unverified.
