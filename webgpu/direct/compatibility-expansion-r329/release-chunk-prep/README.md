# Private R329 chunked release candidate — source only

**Not deployed, not an alternate live link, not a browser proof.** Existing R329 stage and R336 export recipe are untouched. This is a release-readiness recipe for a future separately approved deployment.

## Exact existing pack and transport

The actual R329 PCK is 274,031,748 bytes (exact SHA-256 in `chunk-plan.json`). Its five chunks were computed by reading the existing pack in 1 MiB blocks: four 64 MiB chunks and one 5,596,292-byte chunk. No chunk files were generated. Future authorized local materialization can use the exact plan hash with the separate `materialize` action; it verifies every chunk and refuses to overwrite a mismatched existing hash-addressed file.

The candidate boot verifies an exact no-store manifest, all existing native scope/asset pins, every chunk size and SHA, and the whole assembled PCK before starting the native engine. It fills one preallocated full ArrayBuffer sequentially from response streams and passes that same object to Engine.preloadFile. The browser's ordinary HTTP cache may reuse only identical hash-addressed chunk URLs; every reused byte is still verified. No Service Worker, Range tricks, automatic chunk retry, old-version fallback, or parallel fetch. The stable candidate selector requests only the mutable latest.json with a new query and no-store; immutable chunk URLs do not churn. It verifies the selected manifest's hash/size and opens its content-addressed release directory. During loading the release version and full pack SHA are shown. Origin/CDN cache behavior and mobile HTTP cache persistence remain unverified; this cannot guarantee that a stale server/origin will always supply the newest pointer.

## Engine and peak memory

Default candidate engine is byte-identical to the actual original R329 JS. It retains the exact buffer at the preloader but its original MEMFS write lacks canOwn, and the actual MEMFS code has a buffer.slice fallback on a first write. Thus there can be an extra whole PCK copy with the original engine.

The optional adoption candidate is separate. It changes exactly one generated JS statement, only for the exact synthetic R329 PCK path, byte length and non-WASM ArrayBuffer, requests canOwn=true and checks the actual resulting FS node references the same underlying buffer. Every other FS write is unchanged. No fallback copy on the exact PCK path if the guard fails. It has not been run; real same-buffer adoption, startup and Safari memory need actual private browser/phone verification. The optional entry is not selected by latest.

Even the adoption candidate cannot promise one-copy process peak memory: WebCrypto may internally allocate while hashing views/full PCK, streamed response chunks and WASM allocations remain, and Godot allocates/decompresses assets. Native Engine.load may retain its existing built-in WASM fetch retries; the new chunk/selector code does not retry. The deadline limits fetch/stream work and rejects late digest completion, but it cannot interrupt an in-progress WebCrypto implementation operation.

## Transfer and publishing limits

A cold first pack load still needs all 274,031,748 PCK bytes, plus the existing 37,700,666-byte WASM and other assets (PCK + WASM = 311,732,414 bytes before HTTP transport encoding). The original full staged file set is 312,151,983 bytes; replacing the full PCK by chunks does not reduce its sum. A prior identical chunk may be reused if the browser cache is available; actual cache hits and cross-release reuse are not established. Fixed-size chunk boundaries mean changes early in a subsequent pack may invalidate many later chunks. No actual current Pages quota/storage data verified.

Official limits verified by the root today:
- [GitHub individual file limit: 100 MiB](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- [GitHub Pages limits: 1 GB published site; soft 100 GB monthly bandwidth](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- [Git LFS is not supported with GitHub Pages](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage)

Chunking addresses individual Git file size, **not** total published site size, request bandwidth, or initial load. Publishing multiple full historical release packs risks the 1 GB limit; actual deduplication and retained release policy require separate review. A future approved release must publish the complete immutable chunk/engine/manifest directory and verify end-to-end privately before changing the live mutable latest pointer. Old entry route remains unchanged in this source-only task; no GitHub or Vercel actions.

## Candidate paths (not actual site)

- `chunk-plan.json`: exact local read-only plan.
- `packaging_recipe.py plan`: source-only manifest/bootstrap generation (no large chunks).
- `candidate/latest-index.html` + `candidate/latest.mjs`: stable selector source draft; future mount at site root, with `latest-selector.candidate.json` as latest.json only after release approval.
- `candidate/native-only-manifest.json` and `candidate/runtime/native-only-boot.mjs`: immutable release transport candidate.
- `candidate/frontier-four-r329-native-playable-private.html`: original engine default candidate entry.
- `optional-engine-adoption-patch.json` + optional entry/engine: separately pinned candidate.
- Original WASM, worklet and existing icon/support files remain required from the exact actual stage; not copied into this tiny prototype.
