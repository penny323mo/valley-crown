# Valley & Crown — canonical Godot source

This is the stable Godot project root for future native source maintenance.
Use `godot/` for future game source changes rather than creating additional
version-numbered project roots. Existing repository directories (including
`game/`, `rebuild/`, and historical archives) remain intact.

## Preserved baseline

- Source baseline: R366, 2,667 original project files, 298,174,376 bytes.
- Exact original per-file SHA-256 ledger: [ORIGINAL_SOURCE_SHA256.json](ORIGINAL_SOURCE_SHA256.json).
  Ledger SHA-256: `fbd5004a8a8a4e822fd45f1f924cc948632a9b72bbda84a575bb1a3a4c29e241`.
  Paths are relative to this project root; this preserves the original verified
  ledger without rewriting it. This README, ignore rules and separately added
  distribution notices are not part of the frozen 2,667-file baseline.
- Godot version used for the prior actual R366 import: **4.6.3.stable.official.7d41c59c4**.
- The original project keeps `.gd.uid` and `.import` sidecars as tracked source.
  Generated editor/import cache is intentionally not part of this baseline.

## Local verification (not a release)

Use the exact Godot engine version above. From the repository root, a fresh
isolated checkout may be verified with:

```sh
godot --version
godot --headless --editor --path godot --import
```

A fresh GitHub clone and cache-free import have not yet been verified for this
canonical layout. The previously verified R366 import used its existing cache;
that does not establish a cold-import pass. Verify actual import exit status,
resource/UID mappings, unchanged original source digests, and any warnings before
claiming a successful local build. Historical frozen duplicate UID sidecars are
preserved, not silently rewritten.

The original asset and engine notices remain in the project's `art/` and
`ui/fonts/` directories; supplemental distribution notices are additive and do
not relicense game-authored code or art. Preserve the exact original source files
and respect each applicable third-party license.

This source-only maintenance does not build or deploy the game, modify Pages or
Vercel production settings, or change the public R15 trial.
