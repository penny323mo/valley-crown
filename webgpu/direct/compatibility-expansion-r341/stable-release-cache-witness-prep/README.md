# Stable-link / immutable-pack verification: tiny synthetic fixture only

This lane is deliberately **not a game, browser test, public release, or proof of phone/cache behavior**. It uses two wholly original synthetic payloads (44 and 53 bytes) and the exact pinned R329 latest selector and chunk assembly source, never genuine game PCKs. The source and the previous R329 actual stage, R336 export, public R15, and production routes remain unchanged.

## Executed non-browser test

```sh
node --experimental-vm-modules mock-witness.mjs
```

Node VM executes the exact pinned selector and assembly bodies with actual WebCrypto SHA-256; network, DOM, navigation and HTTP caching are deliberately modeled in memory. The assembly uses the **unchanged 64 MiB production chunk-limit rule**, with each tiny payload forming one last chunk. It demonstrates two independent gates: same stable start A→B after modeled origin pointer update, and B→B modeled reuse with zero served bytes. This does **not** prove browser HTTP caching, multi-chunk performance, PCK format, Safari/Home Screen, GitHub CDN, exact real 274 MB package memory, real game rendering or public latest-link rollout.

Negative gates include digest, length, HTTP failure, redirect, corrupt manifest, bad pointer path, invalid chunk plan/path/schema/size, active service worker rejection, and whole-pack mismatch with intact chunk. No automatic retry or old-version fallback. Further explicit limitations were demonstrated:
- A valid but stale A origin pointer still selects A. Fresh cache request is not proof of newest origin state.
- Mutable pointer label is not bound to the manifest version. The real R329 boot has its own fixed release identifier; the future witness must compare the immutable entry+visible build identity and actual pack hash, never the pointer label alone.
- The optional R329 MEMFS adoption patch's exact generated JS diff is reversible; wrong-size synthetic PCK input rejects before write and other path writes keep original behavior. The actual exact PCK-sized positive same-buffer write, engine startup, browser memory and Safari remain untested. Do not claim zero-copy.

## Future one controlled browser run (not executed)

After separate root authorization, with the existing cloud Chromium and Playwright installed:
```sh
python future_browser_witness.py /tmp/vc-synthetic-cache-witness-NEW --chromium /tmp/chromium --authorize-private-synthetic-browser
```

The named run directory must be fresh; the script creates a tiny local fixture, starts a loopback-only HTTP origin using a new ephemeral port, opens one fresh persistent browser context with normal HTTP caching, and makes exactly three navigations to the **identical stable entry**. No route intercept (which would disable cache), no cache clearing, no hard reload, no browser restart between A/B/B, no service worker registration. The origin serves immutable parts with long cache headers and latest.json no-store, and switching A→B is a local atomic pointer update. The original selector is SRI-pinned and unmodified. Each synthetic immutable entry independently verifies its pinned manifest and exact chunk bytes, then displays its own manifest version and recomputed SHA (clearly labeled synthetic, not gameplay). The test separately records browser resource timing and actual origin events/bytes, not a modeled cache:
1. A cold: verify actual immutable entry and A digest, actual response body 44 bytes.
2. Same stable link after pointer B: actual B entry, B digest and B cold chunk body 53 bytes.
3. Same stable link again B: actual B entry/digest, B chunk resource timing transferSize 0 and decodedBodySize 53, and no B chunk request/body observed by origin. If transfer reused condition is not proved, HOLD, no retry.
Every launch must request latest.json freshly with a unique query. The actual browser receipt is written only if that future run occurs, with partial/HOLD evidence if stopped. The command never launches the real game or publishes anything.

Even a future PASS on this tiny fixture only supports one local Chromium transport witness. It would not establish actual game pack caching or public rollout. At a real separately approved release use the same ordinary-cache A→B on the actual deployed stable bookmarked entry and game-visible B build ID/expected B pack digest; then independently reopen B and measure transfer. If actual stable entry cannot be proved, send verified **versioned** published URL rather than permanent latest promise. Physical iPhone Safari and installed Home Screen must be separate observations if advertised. First/new-pack bytes, HTTP cache retention, quota/site-size and peak memory remain unknown in production.
