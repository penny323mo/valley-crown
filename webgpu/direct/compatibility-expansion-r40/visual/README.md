# R40 unified civic material / daylight direction

R39's real zoom close-up showed dark, noisy overlapping roof planes and muddy stone.
R40 changes broad material hierarchy, not tiny extra geometry:
* exact current-owner native keep inherited R39 timber gallery; replace pre-gallery
  R36 crafted material recipe, preserving the same physical 38,042 triangles,
  original source donor/license pins, UV support policy, material batches and
  texture sample count. Slate is cooler silver-blue with appreciably brighter
  linear map luminance; separate warmer clay, limestone, oak, lead and plaster.
  Limestone keeps original bonded six-course mortar/ashlar relief, lighter face
  and recessed seams, quieter micrograin. Vertex pigment no longer double-darkens
  the already dark map and cast-contact material. Existing wet patina retained.
* two existing daylight lights only; neutral warm sun, slightly stronger sky and
  reflected ground fill (3.20 -> 3.00 direct, 1.27 -> 1.55 hemi for noncanopy),
  unchanged 36-degree altitude, exact azimuth, camera, shadow map policy and
  source world authority. Existing software-shadow disable remains; no hardware
  performance claim. No new textures/geometry, asset fetch, or sampler/draw.

Runtime evidence: current keep row `actual_keep_court.actualR40MasonDaylight`
contains `actualArchitecturalMaterialProfile:"r40-silver-slate-limewashed-ashlar"`,
4 roof batches, source geometry position/normal/index byte exact, 0 added draws,
0 added triangles; R39 gallery/38,042 triangles unchanged. Existing R36 marker
retained as explicitly superseded alias for strict R39 gallery donor validation.
`lighting.lighting.actualR40BalancedDaylight===true` with actual light colors
and intensities, current snapshot identity. These are actual runtime markers
only when an admitted live scene runs, not derived from CPU fixture.

Detached CPU fixture against exact old texture generator verifies raw average
linear map luminance slate 0.09128 -> 0.21104, clay 0.13620 -> 0.17040,
limestone 0.21037 -> 0.33050; nonuniform pigment separation, 960 grading
samples, 12 synthetic existing mesh buckets (unchanged physical positions,
normals, indices and sampler presence), synthetic software daylight/camera
authority. This is NOT a rendered image or iPhone result. No browser or CI run
here. Real screenshot verification belongs to the integrated root test.

Deterministic `apply.py` exports exact-pinned `transform_scene(s)` and
`overlay(src)` (3 additive modules). Reproduction from staged package:
`node fixture.mjs /path/r39/package /path/r40/package` with Three.js resolved
from the pinned candidate vendor. No added dependency. No push/deploy.
