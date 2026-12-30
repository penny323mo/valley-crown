# R179 private Web pack handoff

Actual R177 target4.6.3 exported file: 251,385,776-byte PCK. The exact generated
engine `preloadFile` retains original ArrayBuffer; `start` copies it to
`GodotFS.copy_to_fs`, which calls `FS.writeFile(path,new Uint8Array(buffer))`.
Existing generated Emscripten MEMFS uses `buffer.slice` on initial write when
`canOwn` is false. Therefore two full backing buffers coexist at mount
(502,771,552 bytes of PCK payload, excluding engine/hash/graphics allocations).
This is source-path evidence, not measured process RSS, allocation failure,
or proven R166 crash cause. R166 actually crashed after title; runtime
renderer cost is a separate issue. No implication that direct adoption will
repair that failure or make iPhone operation qualified.

The alternate private glue uses the existing MEMFS ownership mode, never
changes ordinary FS/drop/preload behavior, validates one exclusive fresh
root path, full fixed-length buffer and exact digest name, verifies actual
mounted node backing object identity and file byte length. The boot integrity
policy remains same-origin,no-store,no redirects, exact response URL, exact
byte count, SHA256, manifest pin and one start only. The buffer hashed is the
one used by MEMFS; boot never exposes or mutates it, drops its local reference
before native startup. Metadata only, not the buffer, is read back. Independent
WASM verify helper exits and engine initializes before PCK fetch; official
engine automatically unloads its download promise after init (existing
default). Browser internal SHA snapshots and GC are not measured.

No texture/mesh/quality change. Native R82 forest already stages compressed
read, inflate, raw SHA, six tiny-mip alpha bytes, derived SHA, actual upload
and clears compressed/raw arrays. Max one current leaf raw22,369,620 bytes,
largest compressed spruce3,823,568, matching two bark sizes. Image/GPU/driver
resident allocations are separate. Existing actor loaders have local raw
encoded arrays; one R145 normal JPEG8,118,019 bytes then decode 2K+mips.
No evidence that these arrays persist after returning, so do not claim
their source-level lifetime as ongoing RAM. A future distinct native
optimization could clear local encoded bytes immediately after verified
decode and before generate_mipmaps, but actual native/GPU proof is separate;
not bundled here.

## Parent's future one actual stage, no new native export required
- Pins verify exact R177 actual target-generated JS and boot template;
  `compose.py` recreates overlays byte-for-byte, checks unique exact source
  anchors. Existing native PCK/wasm remain exact same actual bytes.
- Use a separate private stage receipt and new directory. Copy original
  generated JS to distinct file from overlay, **never overwrite existing
  hardlinked stage/export JS**. If stage IDs remain R177, label distinct
  transport variant and no false native build revision. If revision IDs
  change, compose the stage's schema/stem/entry consistently; source
  pin/anchors must be checked separately.
- Current stage recipe's HTML script SRI recomputed from actual modified
  JS and exact final boot after manifest placeholders filled. Explicitly
  record engine-glue provenance base/new SHA and exact private variant
  in stage receipt, include in actual stage file closure. All PCK/wasm
  contents/exact export manifest identities and native observation proof
  remain unchanged; generated original export JS still retained as source
  evidence. New stage verification must not falsely assert modified glue
  equals original export byte hash.
- Actual browser readback `actualPackAdoption` must report schema
  `vc-r179-exclusive-verified-mainpack/1`, same actual backing buffer,
  actualBytes251385776, exact digest path, external reference nulled,
  preload queue unused, WASM verified before pack; verifies actual MEMFS
  alias only, never RSS/FPS/GPU memory. Opening still requires real current
  native title/tick/scope and raster evidence; no bypass or fallback on
  adoption guard failure, no retry storm. SRI/whole-pack integrity cannot
  be disabled to pass. One genuine native title start only.
