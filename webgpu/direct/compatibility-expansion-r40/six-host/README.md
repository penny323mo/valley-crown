# R40 private six-player preview host lifecycle

Exact source-only replacement of the separate R39 host. It imports the
unchanged R39 native authority validator and the new R40 scene module; no
change to native authority/4P, draw lease, save, game command dispatcher, or
public route. The existing preview/close/canvas selector IDs remain stable,
but the compositor canvas is allocated **per attempt**, not shared.

A trusted close immediately detaches the active attempt canvas. A late
import/scene initialization rejection may not call hide on a different epoch.
A late successful initialization can dispose only the old attempt's own
canvas. Canceled RAF callbacks and stale asynchronous phase callbacks are
guarded by object identity. Bounded attempt history preserves late outcome,
phase timings and faults, separately from the active attempt; valid native
packets update packet health but never erase preview initialization/rendering
faults. An invalid native packet still clears authority and closes preview
fail-closed. The original native canvas stays intact outside the read-only
overlay; no game input forwarded, no native state changes.

`window.ValleyCrownSixPresentation.read()` retains the prior read API and
adds separate `packetFault` (also legacy `hostFault`), `previewOpening`,
`previewPhase`, `previewFault`, `previewAttempt`, `lastPreviewAttempt`,
`previewAttemptHistory`. Attempts expose epoch, latest/starting native
sequence, elapsed/current phase times, phase events (24 entries max),
scene phase/renderer receipt, sync calls, own canvas connection flag and
late outcomes. Last four completed attempts retained. The runner must save
this readback before browser teardown on timeout. Existing read-only flags
remain; nothing here proves the first-frame timeout cause or a real Three.js
per-player match.

Detached fixture:
```sh
node fixture.mjs /path/to/r39-six-preview/runtime
```
20/20 checks pass with mock DOM, asset promises and packet validator; exact
R39 authority source imported, its native packet validation previously proved
separately. Includes A-close/B-open/A-reject, A-close/B-open/A-resolve, stale
import error, trust gate, active B receiving native snapshots, invalid
packet fail-closed and durable current init/scene failure. Node syntax check
passes. No browser/actual renderer or phone test independently launched.
