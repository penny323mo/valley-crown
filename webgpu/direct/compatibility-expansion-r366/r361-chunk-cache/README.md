# R361 actual adopted native pack: read-only chunk reuse proof

Both actual exclusive R179-adopted stages and every staged file were rehashed. The R354 previous directory-anchored extent plan was independently reproduced exactly using the pinned prior method. R361's 283,159,064-byte PCK has 38 ordered extents (maximum 32 MiB). Its current release entry is R361, while the manifest references the actual R359-named packed stem; the manifest path and SHA, not guessed filenames, determine the source.

The actual reconstruction stream selected a prior R354 extent only when exact SHA256 and byte length matched; all other bytes came from R361. Every byte of the reconstructed stream was compared against the actual R361 pack, and the whole digest matched 9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5. No new PCK or binary chunk objects were written.

- 27 shared extents, 101,732,816 B (35.9278%).
- 11 novel extents, 181,426,248 B; a first cold PCK remains 283,159,064 B, or 320,859,730 B including identical engine WASM.
- Fixed 64 MiB partition: zero shared extents.
- Potential two-release content-addressed object storage: 49 unique objects totaling 460,811,052 B rather than 562,543,868 B of complete packs. Three-release metadata (R346, R354, R361): 59 unique objects totaling 491,174,232 B instead of 838,231,016 B.
- Identical non-PCK staged content: 38,077,412 B (revision-normalized paths); no network reuse assumed.

Five forced 32 MiB novel extents alone comprise 167,772,160 bytes, around 92.5% of the novel stream. They dominate the lost reuse compared with the previous R346→R354 update. A future separately reviewed design can anchor within those large data regions, but this unchanged proven method does not yet do so. No altered transport boot or publication has been performed in this lane; these are theoretical cached transfer and content-store totals, not host billing or actual browser/phone cache evidence. Public Pages remains untouched.
