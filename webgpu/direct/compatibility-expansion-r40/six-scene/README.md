# R40 separate six-player read-only Three preview scene

R39's first-frame wait timed out. The last runtime receipt did not preserve
post-timeout diagnostics; actual timeout cause is not proven. R39 source
did await each model in a draw then discard the entire frame if any more
recent snapshot was queued. R40 separates bounded immutable pinned-source
preparation from synchronous exact-current drawing.

- One newest validated native packet scheduled; stale or duplicate packet
  rejected, prior canvas hidden immediately, no historical entity rows
  exposed in invalidated receipt. No asynchronous pose/terrain/mask apply.
- Pinned role/stock or separately licensed settlement sources prepared once
  per immutable asset key, max three in flight, ready/load/error rows retained.
  Failure is not automatically retried. Asset completion redraws *current*
  validated packet (including same sequence). Pending or unavailable source
  rows are explicitly missing; never substituted with guessed art.
- Render submits native camera and actual known/current axial geometry,
  exact decoded full static footprint masks, no unknown terrain or invented
  roads/courts. ActualFrame receipt remains read-only, not playable,
  no draw lease, no native mutation. Native actor phase only if exact source
  animation clip exists.
- Per-attempt callback stages for renderer initialization, pinned catalog,
  terrain image decode, asset pool and draw. Durable read diagnostics
  include newest, attempted and rendered session/sequence/tick, accepted,
  staleRejected, superseded, drawStarted/drawCompleted, refreshRequested,
  active/queued/ready/failed asset stats and exact fault. A draw fault
  latches until new session or explicit clear; no repeated identical draw.
- Scene disposes its source assets/renderer on owned canvas; late immutable
  asset completions disposed without requesting more frames. R40 host owns
  separate per-attempt canvas and cancellation/reopen protection.

Copy both runtime modules into private staging:
`compatibility-six-scene-r40.mjs`, `compatibility-six-work-pump-r40.mjs`.
Existing R39 exact authority module and pinned catalog/asset identities
unchanged. Scene export `createSixScene({canvas,assetBase,pixelRatio,onPhase})`,
receipt status `R40_ACTUAL_SIX_READ_ONLY_PROJECTION`.

Local detached proof `node fixture.mjs` 14/14 PASS, both JS syntax valid.
No actual browser/session/image, actual phone, frame rate, hosted deployment
or proof of R39 timeout causality claimed by this source fixture.
