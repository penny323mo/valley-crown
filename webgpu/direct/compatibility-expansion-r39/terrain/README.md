# R39 native-current terrain habitat and meadow
Additive 4P render-only source changes. The same deterministic curved metre-space
wet/dry habitat now controls ground substrate and decorative meadow species/density;
this replaces the independent visual density map that gave dark scattered dots.
The exact native wet/fallow channels are still input, and the existing native
current + ordinary/unpainted support gates remain unchanged. Material uses
existing pinned grass/soil photographs and normals, with greener continuous
short-grazed terrain and directional relief. No new samplers, draw groups,
roads, resources, playable heights or topology.

Living meadow meshes now have seven broad folded basal leaves with raised
midribs, and seven taller arched blades. The 63 triangles per instance, current
cell bounds, five existing mesh batches and caps are retained. Groundcover is
broader and a little lower than R38. Candidate placements rank by the shared
habitat as well as the deterministic hash to create continuous swaths instead
of isolated black flecks. Native road shoulders, known forest and current
shore flora still have priority. The current water surface now uses elongated
silver/cool reflection bands, brighter crests and earthy-to-green depth with
the existing exact current bank distance and original geometry; no unknown
bank influence.

Use `apply.transform_scene(s)` and `apply.overlay(src)` through standard
R39 additive builder. Source pins reject all nonexact R38 terrain, verges and
water modules. For a detached fixture, generate the overlay into
`generated/runtime`, copy exact prior `sward-bank-r38.mjs` there and link
`generated/node_modules/three` to exact base `vendor/three`. Then run
`node fixture.mjs /path/to/r38/package /path/to/generated`. No standalone browser
run or deployment. The detached check confirms 63 nondegenerate triangles,
2,430 transformed current cell fits, 49,923 habitat samples,
16,641 native moisture monotonic checks and a lower adjacent field change
(.06078→.05754), untouched source crop validation/texture read count/current
water geometry. Actual visual and phone performance proof remains pending.
