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

## Verified clean checkout and private Web build (2026-12-31)

Godot **4.6.3.stable.official.7d41c59c4** is the required engine. Install its
matching official export templates first. From a new clone, without copying
any previous `.godot/` cache, run from the repository root:

```sh
godot --version
godot --headless --editor --path godot --import --quit
mkdir -p private-web
godot --headless --path godot --export-release Web "$(pwd)/private-web/index.html"
```

- GitHub Actions [Godot canonical check #52903966960](https://github.com/penny323mo/valley-crown/actions/runs/52903966960)
  passed on main commit `c33705e62023ddf08863a51266da2bafeac15740`: cold
  import, eight parser checks, actual native 4-player opening and advancing tick.
- Separately, a new depth-one GitHub clone of that same commit, sparse checkout
  of `godot/` (2,676 tracked files), with isolated HOME/XDG paths and no prior
  cache or object alternates, passed cold import (exit 0) and Web export (exit 0).
  The repository's actual Web export preset was used unchanged; the Git worktree
  remained clean after both operations. No error messages were recorded.
- Private output: **321,593,650 bytes (306.70 MiB)**, nine files. No Web artifacts
  were committed or deployed.

| Output | Bytes |
| --- | ---: |
| `index.apple-touch-icon.png` | 11,952 |
| `index.audio.position.worklet.js` | 2,973 |
| `index.audio.worklet.js` | 7,298 |
| `index.html` | 5,453 |
| `index.icon.png` | 5,702 |
| `index.js` | 315,759 |
| `index.pck` | 283,522,404 |
| `index.png` | 21,443 |
| `index.wasm` | 37,700,666 |

PCK SHA-256: `e40b929ec93cdaecde9e39992f308f62fe0980deada7cc3a7f51d0ca971fd4f2`.

Warnings retained: cold import reported 13 duplicate UID warnings in historical
`r3_frozen/` copies and 8 glTF2 missing-default-scene warnings (Godot selected
the first scene); export reported the same 13 duplicate UID warnings. No errors
were logged. The historical files remain unchanged. This verifies a successful
cold build, not byte-identical historical exports, browser gameplay, rendering,
or physical iPhone performance.

The sole canonical check remains a bounded, non-deploying standard runner job.
The six-player opening is checked alongside the existing four-player smoke:
it exercises the actual title's 3v3 selector and Start callback, verifies six
keeps, 3v3 teams, 5 AI, 337×337 hex map, and a live simulation tick. See the
workflow run for the actual result of each commit. Every main push must pass the
canonical check before the next change; fix failures first. New game source
belongs in `godot/` only.

The original asset and engine notices remain in the project's `art/` and
`ui/fonts/` directories; supplemental distribution notices are additive and do
not relicense game-authored code or art. Preserve the exact original source files
and respect each applicable third-party license.

The private export did not deploy the game, modify Pages or Vercel production
settings, or change the public R15 trial. Do not publish without owner approval.
