# R48 six-player tactical HUD / explicit native command lane

**Source-only detached candidate, not a released or browser-proven feature.**
Exact base: R47 separately staged parallel art private route; actual exported
native R46 six-player PCK SHA 76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b,
verified manifest 2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3.
The new UI route preserves the existing exact art scene and pack verification,
the native profile/model/geometry, old routes and fresh-only no-save scope.
Requires the prior new-map browser proof before scheduling this new route.
No Godot, actual browser, native code change, CI, push, export or deployment.

## What changes

- Replaces the preview's otherwise plain overlays with a restrained actual
  tactical game HUD: resource icons with **authoritative** bank counts, age
  when native supplies it, selected count, horizontal thumb command deck with
  native labels/actual optional price vector, and small physical axial minimap.
  CSS safe-area padding and 44px minimum action areas. No new network images
  or textures. Not a full UI layout/device qualification.
- Commands mirror **only** the current native authorized visible/enabled
  native rows from the existing bridge's `hud.commands`: exact token, action,
  method, native label, native bounds and supplied display_cost if present.
  Missing/invalid cost never imputed. Invalid/doubled rows hold HUD buttons
  rather than expose synthetic controls. Distinct lifecycle/return/save
  commands remain outside this lane. Dynamic slot fingerprint remains native.
- The minimap uses same topology helper as native geometry source with one
  bounded 192×166 pixel lookup to exact physical axial cells per session.
  Raster caches accepted terrain object and rebuilds only when fog source
  changes; redraw current markers on accepted sequence change, no RAF scan of
  entire state. Unknown/unexplored/outside data never draws as revealed terrain;
  explored-only terrain subdued and distinct from current; entity markers
  require exact current cell and physical position, with no remembered hidden
  actor. Camera outline uses four exact inverse projected ground corners.
  Colors represent local terrain visibility, and markers local present rows.
- A trusted click on an explored minimap cell sends **one** bounded native
  camera pan, only when the existing armed interaction has a current exact
  visible projection, matched camera/source/input, <700ms packet and no
  native pending/rally/paused state or gesture/in-flight request. Delta from
  native affine ground projection (target minus focus, zoom=1); uniform clamp
  to that command's allowed single viewport step for distant target. Never
  auto-repeat or promise destination reached. +/- send one native zoom (.8 or
  1.25). No local camera warp. UI states that distant tap only sends one step.
- A trusted current deck click routes one `type:"command"` with its exact
  native token through the original shared monotonic request/in-flight/
  acknowledge gate. Revalidates command row equality at event time. No second
  dispatcher or ID counter. Existing gesture paths retained; interaction's
  pure `current` function rebinds to exact parallel authority rather than
  radial-route import. Native acknowledgement is not proof of actual gameplay
  effect, arrival, debit, construction, or training. Native own status shown
  separately. If a native command arms placement/rally, close original
  interaction as before and tell user to return to native battlefield for
  completion. This is explicitly not the separate R47 housing advisory route.
- HUD exceptions remove only optional HUD, preserve original host/gesture
  and native fallback. Host readback adds hudMounted/hudFault; original
  `playable:false`, no lease and public false remain truthful.

## Exact reproduce (source-only)

```
python apply.py /tmp/vc-r47-parallel-private /tmp/vc-r48-prep/parallel-command-hud/detached-replay
node fixture.mjs /tmp/vc-r47-parallel-private
sha256sum -c SHA256SUMS
```

`apply.py` pins exact stage receipt, host, inherited interaction, topology,
authority, boot and HTML before creating new five text paths only:
`frontier-six-r48-parallel-hud-pilot.html`, HUD module, separate interaction,
host and boot modules. New detached compose receipt records every byte/hash.
Root may later stage as additive hardlink copy from **verified** original
R47 stage, copying only these five exact new paths; never overwrite shared
hardlinks or old native pack. This lane has not created a runtime package.

Detached fixture 15/15 tests exact scope, raw token/label/cost row handling,
duplicate/rejected/stale rows, current/unknown raster distinction, no hidden
entity markers, inverse-camera polygon, explored-only map/affine sign and
native step bounds, synthetic callback with original shared request ordering,
pending/ACK/state isolation and fake DOM card/disabled/reset behavior. Fixture
uses synthetic native DTO-shaped data and fake DOM, no actual native packet,
trusted browser click, WebGL2, device or screenshot. All generated JS syntax
passed; no engine launched. Repeat only the future planned actual smoke
after prior exact R47 native/art browser baseline: check actual HUD marker and
bank/native command token in latest actual source; one explicit native
command or a distinct one bounded map pan as justified, record actual same
request native ACK and matching real frame/state. No claim that a command
result occurred without independent observed native state. Capture actual
screenshot only after appropriate live gate; no simulated image.
