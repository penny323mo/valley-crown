# R53 — latest launch gate and release transport handoff

**Source-only improvement and read-only audit. No public deployment, local Codex use, workflow/branch/settings modification, upload, hosted game request, browser run or engine export.** Prior R46 staging-helper and R48 transport lanes are reused, not replaced.

## What was actually missing

R34/R46 `fresh_entry.py` already produces a fullscreen launcher and nonce-tagged `latest.json` request with `cache:"no-store"`. Its `readPointer` checks the entry hash *format* but does not verify the actual HTML bytes before navigating. A stale CDN entry, an incomplete deployment or wrong page after a fresh pointer can therefore be reached without that check. R46 exact previous-URL closure fixes historical missing host/launch bytes, not this runtime admission gap.

R15 is still the actual Pages release. The prior R45 receipt at 04:00 UTC shows 1,094 files / 168,151,599 bytes, root `max-age=600`, source commit `3b8d98276d704d066c95d6f74ebb57ef59945d1b`, live receipt SHA `d584975103066d4f25461af00eebbefded7784caee9bbab046dba80d4d0b020c`; parent rechecked the root at ~08:16 UTC and still observed BUILD R15. This lane did not make another HTTP request. The correct future canonical address stays `https://penny323mo.github.io/valley-crown/` only when an actual new matching Pages receipt and root/pointer/entry are observed.

## Concrete patch

`patch_entry_hash.py` reads exact pinned `fresh_entry.py` and prior detached-browser fixture from the already generated R46 helper. It emits two source overlays into a NEW directory. No source checkout changes, no stage copying. `overlay-final/fresh_entry.py` adds:

- exact five-field pointer schema and same-origin known release path checks (unchanged digest identity);
- one bounded small-pointer request (4 KiB decoded), one bounded active entry HTML request (128 KiB) with nonce, `no-store`, same-origin credentials, no redirects, strict UTF-8 pointer, shared 9s deadline, and actual Web Crypto SHA-256 comparison to the pointer;
- unique navigation URL includes both source manifest and entry SHA, without a random suffix in the eventual game URL; stale/mixed/corrupt responses fail visibly closed; no old-version fallback, no new background downloads, no cache deletion/service worker, no forced reload of an already active game;
- stage asserts entry and pointer are within those same bounds before generating the receipt, so a too-large entry cannot silently pass staging and fail every launch;
- historical aliases still resolve root accurately, and stable root, installed manifest identity/start URL, old immutable URL closure and saved storage remain unchanged.

The preflight reads only the tiny HTML/CSS shell, never the pack/WASM/models; normal release launch overhead is one small HTML GET, not a second game download. A separately navigated document still relies on the exact immutable release scheme and same-origin host; this is not a mathematical guarantee against a provider changing bytes after the check. Always use a fresh `rNN` entry filename, never overwrite active entry content at the same version. A future stage may replace an older entry with the known latest-launch alias only under existing strict prior closure. Serving an entirely stale old pointer and matching old immutable entry remains possible if an intermediary ignores nonce/no-store; the real live readback and host cache policy matter. The cached pre-fix R15 root cannot run code it does not contain. At the first approved release, share a one-time cache escape URL `https://penny323mo.github.io/valley-crown/?published=<exact-new-release-id>` (only after verifying it), then use the canonical permanent root. An offline home screen or active foreground/background-resumed match cannot be promised to change versions instantly. Do not force-discard saves or send user to test a not-yet-published staging URL.

### Exact source-only reproduction (does not stage)

```sh
PYTHONDONTWRITEBYTECODE=1 python /tmp/vc-r53-prep/latest-entry/patch_entry_hash.py \
  /tmp/vc-r46-prep/cache-release-stager-fixture /tmp/new-r53-overlay
# Once separately approved staging is performed, copy just these two overlay
# files into a newly recreated ISOLATED R46 helper before calling stage_latest.py;
# never modify prior frozen helper/candidate.
```

Actual generated JS was evaluated in detached Node VM against local synthetic response objects only: 15/15 passing checks. Root and prior aliases navigate once to exact digest-addressed HTML; stale bytes, foreign pointer, unexpected field, HTTP errors, oversized content, redirects and missing secure digest refuse; hidden launch waits until visible, later pointer chooses different version. No browser/phone/network or actual full stage qualification. `test_fresh_entry.py` fixture was adapted to use exact HTML hash/address; not run in Chromium. `apply-result.json` and `fixture-result.json` are actual source-only outcomes.

## The actual release barrier is not a launcher issue

Earlier R48 transport (`/tmp/vc-r48-work/repo-batch/release-transport`) already seals/restores exact local stage bytes and proposes one manual Pages artifact delivery. It is explicitly **4P Timber / WebGL2 only**, excludes private pilot paths and uses public Release asset as transport only if separately approved. Do not make it accept new profiles by editing constants or stripping `private`. R46 `native_identity.py` expects the proven `index` engine / exact R32 occupancy pack `76da90a...` for R32+; it will reject new R52 or R46 six/duel engines by design. The native game/proof and new renderer are not interchangeable merely by changing pack filename.

Exact current distinct private candidates:

| Scope | Current local evidence | Exact PCK bytes / hash |
|---|---|---|
| 4P advanced Three.js R46 | Actual opened after same-session HOLD; trusted worker selection blocked `actor_overlap`; no new resource command; not release-qualified | 57,983,572 / `76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe` |
| 4P R52 native canvas | R50/R51 true collision/paid production/movement proof, exact isolated Web export stage; not yet browser-qualified or advanced renderer equivalent | 58,297,416 / `dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00` |
| 6P R46 new parallel map | Actual native Web opening + exact 20-model Three preview with zero missing, preview read-only, no full-art/playable admission | 58,390,640 / `76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b` |
| 2P R48 duel | Exact new native proof + isolated Web export, not browser-qualified or PBR admitted | 58,267,224 / `7ff3dd7c7700c6b46437df9caa151c28500b78f11cf2275f8e502278a2eb4c93` |

No unified 2/4/6 package exists yet. Stage exact new common shell, route-specific manifest/entry/engine config and signed hashes for each separately admitted playable mode; preserve native rules/save scope and disclose if any disabled. Verify old URLs against actual prior receipt. A mode with new PCK requires reviewed profile/boot adapters and qualification evidence, not just a manifest flag. Never upload current private pilot/staging packages wholesale to public repo. The repository is actually public; `private:true` is metadata, not access control. Existing Pages source mode is Actions-managed; a direct source Main update alone cannot ship binaries to the current live site. Existing live Pages routes, branch/deployment history and settings stay unchanged. Changing Pages source to branch to avoid CI is explicitly out of scope.

### Quota and content cache

R48 last size estimates are local metadata, not current Pages monthly traffic or Vercel usage. R46 4P staging approx. 294,505,006 B; actual final unified stage size unknown. All three distinct new native routes each have 37,700,666-byte WASM (R52 manifest exact SHA `26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6`); nominal pack+WASM 96,091,306 B six, 95,967,890 B duel, 95,998,082 B spacing. Current boot modules explicitly fetch verified PCK with `cache:"no-store"`; R52 fetches WASM the same verified way. That would repeatedly download large immutable assets on each launch, so do NOT reuse a force-cache policy for mutable root/pointer. Future qualified public transport can instead use cacheable SHA-addressed PCK/WASM only after verifying bytes on every cached retrieval and refusing mismatch, retaining a one-time explicit fresh retry. Use one exact common WASM content URL where actual engine loader can be adapted and requalified, not three logically equal named URLs by assumption. These could reduce repeated user transfer, not guarantee quota savings. Avoid new Vercel consumption entirely. No attributable Vercel transfer or current Pages bandwidth headroom verified here.

### Once one public release has explicit approval

1. Select one genuinely qualified final source commit and exact unified stage manifest; obtain separately approved public visibility/transport scope for exact package and current real Pages storage/bandwidth/hosting authority (or explicitly scoped verified private transport). Do not publish private pilots or release asset merely because Main push approved. Read live prior receipt once with nonce and independently pin SHA. No Vercel changes.
2. Adapt the existing strict R46 stage helper for new profiles and actual combined release, then apply this launcher overlay. Check final pointer/entry SHA, profile/ID/native pack names, bytes and proofs, static asset path/immutable dependency closure, fresh new version URL, route-specific scope, old root icons + manifest + old URLs, and one bounded local title/runtime selection check of actual final package. No full hosted CI matrix.
3. Use R48 transport infrastructure with a separately reviewed exact combined-scope adapter; seal one deterministic archive, actual bytes/hash receipt, preserve all existing deployments/branches. Direct Main source commit after exact trigger preflight, never `approved.json` loops. If repo public Release asset is the approved transport, transfer only the approved public staged ZIP once (source/private payload excluded); if no approved transport exists, halt release here, not developer tasks. Never move private files to public asset to dodge permission.
4. For current Actions-managed Pages one actual deploy job is necessary unless an already-approved non-CI host deploy API exists (none verified). No costly rebuild, only exact artifact restore and Pages publish, one manual dispatch/unique SHA, no re-run or marker. Check trigger and quota before adding control job. Unexpected trigger/failure stop. Read back current Pages exact root/latest/entry and prior aliases with cache-busted small requests, actual deployment ID/receipt; verify large asset lengths by HEAD/range, full content digest already validated in exact stage/restore; one separately authorized bounded public smoke if quota. Do not claim current playable link until actual readback agrees.

Current work can continue in cloud without any public write; this lane did not run release or alter live R15.
