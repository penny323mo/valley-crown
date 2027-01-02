# Optional private lossless CTEX pack reduction

Do not select this utility in normal export, CI, Pages, release or deployment.
It is an explicitly invoked **local private** post-export experiment for the
Godot 4.6.3 PCK v3, ordinary unencrypted flags and aligned format used by this
project. It is not a replacement for the original official nine-file Web
export. Never overwrite that export or its original receipt.

Example from the repository root, using a previously independently pinned
original pack SHA-256 (supply the actual verified receipt hash, not a guess):

```sh
mkdir -p private-dedup
python3 godot/web/repack_identical_ctex_private.py \
  private-web/index.pck private-dedup/index.pck \
  private-dedup/repack-receipt.json \
  --expected-original-sha256 <verified-original-pck-sha256>
```

Both output names must be absent, in existing output directories outside
the original export directory. Invalid input or no positive saving is HOLD;
the tool publishes only after full logical verification. Use the fresh
receipt and independently verify all output hashes. Only imported
`.godot/imported/*.ctex` entries with identical payload bytes can share a
physical offset. All names, ordered directory rows, sizes, flags, MD5 and
SHA-256 must remain identical. No texture pixels, dimensions, mipmaps,
raw `.bin` pins, original resources, or logical dependency paths are changed.
Other PCK versions, flags, malformed paths and unexpected overlaps fail closed.

The original scratch algorithm, on the exact cold local batch22 product
PCK SHA-256 `273490e56a21bbff8cf44f0a67a418665df675c4b1e9d6ab3f98c1068b735e99`
(269,039,192 bytes), produced derived SHA-256
`a2b3a4be67d4febc29b33063a7234c467a3c5f37a759329c6d300fe4b716fbf0`
(253,825,304 bytes): 15,213,888 bytes saved across 103 physical aliases,
all 2,680 logical entries verified. The independent minimal Godot reader
verified 248 paths including all 76 raw BIN members and six original/derived
texture loads. Actual local strict CDP private 2/4/6 startup checks each
passed separately, with real title/battle and advancing native model ticks;
earlier 4P intermittent WASM abort remains an unresolved historical HOLD.
This canonical utility adds input/path/physical bounds and fresh-output
publication safety around the tested algorithm. On January 2, 2027, the
canonical utility independently reproduced the same exact derived SHA-256;
a binary comparison confirmed identity with the tested scratch artifact.
New input packs still require their own verification.

The output is **derived**, not an official Godot export. Do not feed it
to the ordinary official-export stage builder or silently alter the
official HTML fileSizes. A separately verified private loopback stage must
pin the derived pack length/hash and matching copied shell configuration,
while preserving original engine/WASM assets, exact route arguments and
strict transport gates. No automatic stage is selected here. New packs
need their own native and real Web validation before further adoption.
No actual iPhone, GPU-memory, FPS, public release or CDN claim follows.
