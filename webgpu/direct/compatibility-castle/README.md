# Native-authoritative castle presentation on local WebGL2

An explicit **private loopback** rendering arm, not a public release and not
a WebGPU qualification. The original WebGPU route and the earlier WebGL2
compatibility route are byte-identical. Run only in a disposable exact 866-file
compatibility package:

    python apply.py /path/to/disposable/copy
    python browser_test.py /path/to/disposable/copy/package /tmp/castle --castle

Seven new files are added after verifying every original manifest entry.
The castle branch owns separate scene, pilot, terrain and contact modules:
only the complete mature castle bundle is accepted and the renderer still
must initialize actual WebGL2. Other private WebGPU presentation gates
(e.g. current armour, native construction stages, outpost and ridge sources)
remain unchanged. The native bridge, native save/authority, geometry fit,
source texture/material validation, actual current visibility and draw-lease
recovery are unchanged.

The actual native starting keep presents the original Warden great hall and
donjon, two attached stone watch turrets, curtain wall, arched gate and
half-timbered annex. The current-authority complete triangle SAT checks
all 8,824 triangles against the native 81-cell footprint. Current ground
contact is rasterized from actual geometry only and writes zero noncurrent
samples. No new actor, collision or game state changes.

Test from native title -> New 4P Timber -> native pause, exact matching
WebGL2 frame, native resume. The test captures the real battlefield at
844 x 390, actual native camera and native settlement authority, checks
zero held/missing assets and exact castle SAT. Compare against same native
entry in the prior compatibility package (no --castle). Mobile-emulated
software rendering, not iPhone hardware or evidence of native WebGPU.
No deployment, no production settings or hosted CI.

A/B readback: both displayed snapshot tick 2, exact same camera, native keep
row, 81 occupied cells and bank [115, 110, 24]. Old keep 15,600 triangles,
new whole keep court 8,824 triangles (-43.4%); total scene draw calls
135 to 168 (not a performance/FPS claim). New contact changed 1,341 actual
current samples and zero noncurrent samples. Genuine screenshot pair with
identical crop/scale recorded in ab-evidence.json. Separate trusted touch
regression in the castle branch also selected archer #9 and issued a
direct ground move; native displacement and actual replies are recorded.
Run touch_test.py with the same package and a fresh output path.
