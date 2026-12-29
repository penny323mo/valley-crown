# R38 private six-player direct native Web route

A distinct, actually opened browser route for the R37 six-player native gameplay scene, for development only. The exact 4P Three.js entry and R32 native pack are not changed. **This six-player route uses Godot 4.6.3 Compatibility/WebGL2 directly, not the R38 Three.js renderer.** The test is a genuine opening and running match, not proof of mature graphics or of a complete playable victory. The native screenshot visibly still has the older native building/terrain art; the Three.js visual upgrade remains future work for this separate topology.

## Source-only build

Starting with the full exact R37 project after its native installer, including the earlier R32 import cache, use:

```sh
python build_private_web.py /path/to/qualified-r37-project /path/to/empty-private-web-output /path/to/godot-4.6.3 /path/to/web_nothreads_release.zip
python smoke_opening.py /path/to/private-web-output /path/to/empty-evidence-directory --chromium /path/to/chromium
```

The build recipe checks 1,801 complete source/asset/config paths plus 458 exact imported files and pins the 4.6.3 executable and template. It creates a disposable clone with the actual six-player scene as its main scene and patches only that clone's exact private view. No change to original R37 scene, save authority, historical routes, current four-player PCK or GitHub Pages. The loader remains Godot's generated native canvas shell. No binary PCK/WASM files should be committed through this source handoff. The exported route is `frontier-six-r38.html`, with its separate 58,246,092-byte PCK SHA-256 `97558813b07783b6bedd5db6fe1e972544386bb60db1614bdba500e702ef8d34`. All nine exact output pins and unchanged 4P PCK are in `export_receipt.json`. The final convenience recipe was source-checked against the exact baseline; a second full export for recipe replay was intentionally not run. The actual exported tree came from a separately cloned exact R37 project, same source transform, pinned Godot and template, parser exit 0, exporter exit 0. Editor cache/settings writes were denied, but no script export error and the exported route actually boots.

## Actual browser opening (single bounded run)

Actual mobile-emulated Chromium with SwiftShader at 390×844 and 844×390 (not an iPhone benchmark). Both New and Continue buttons are legible-sized native controls: portrait 292.5×58.5 CSS pixels, landscape 245.7×72.2 CSS pixels; full native rect equals clipped rect, center maps to actual canvas, blank-slot Continue disabled. The New button receives a trusted touchscreen input at the real native button position (no JS game command/input dispatcher). Its normal native scene callback loads the six-player battle after 38.9 seconds, with six actual native keep nodes, six seats, 113,569-cell fog, exact model/AI controller scope, real inherited renderer and pause controls bound. Native state advances from tick 7 to tick 12 unpaused; no browser/page console errors. Same-page actual localStorage legacy sentinels unchanged after New; private slot remains absent (New never saves). Actual full browser compositor screenshot at 844×390: SHA `8ae20b3ec51b1868f8f301be918f730ee8a788af7a26ff53fed401219d97d9fd`, available separately from this source handoff. The raw readback includes native geometry, lifecycle and actual trusted input, not hidden map or enemy-unit positions. Read-only browser diagnostics expose no game action callback.

## Explicit limits and next lane

No browser Save → engine page close/reopen → Continue test performed: the R37 native disk save proof does not establish browser persistence. Web uses the distinct key `valley-crown.realm.session.food-access-6p-private.v1` in localStorage, not a separate origin merely because the route is separate. The next browser persistence proof must use the same disposable browser profile and origin, verify that exact key's compressed envelope and unchanged old key sentinels, close/reopen the actual engine page, invoke actual Continue and show exact saved tick and later ticks after Resume. Current 4P Three.js native pack remains `76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe`; no 6P Three.js renderer, public deployment, iPhone GPU performance, 6P full combat, or hosted CI claimed.
