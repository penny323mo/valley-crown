# R41 four-player preview batching and diagnostics

Additive transform for the private exact R40 package: root R41 builder loads
`four-perf/apply.py` as a module. The new console references the new
`runtime/compatibility-resource-orders-r41.mjs`; the R40 module and routes
remain byte-exact. No native state, GPU watchdog, lease, time limit, or render
submission is changed.

## Actual R40 forensic finding

The original receipt and retained 512-row trace show no ordinary rendered
frame between the selected-worker reply and native heartbeat hold. The last
visible lease was at wall 98112.8 ms, the scheduled 29 ms yield actually
elapsed 2599.7 ms, and submission 8 was still pending at 101102.0 ms (7
completed). Its ready readback was observed at 101306.3 ms, 3211 ms after
submission. Native had already entered heartbeat_expired at 101263.5 ms.
Frame 54's ordinary scene sync took 178.4 ms, with another 17.4 ms until the
visible lease. This is a scheduling/fence readback gap; it **does not prove
GPU hardware duration or timer-only cause**, and the selected-worker shortcut
did not run in that interval. `trace_audit.py` is a read-only derivation from
the exact retained receipt; `trace-result.json` records it.

## Source changes

For the three resource-card previews, share one exact shown/live/render match,
stock/art uniqueness index, obstacle projection cache scoped strictly to one
synchronous batch and one layout rect. Each candidate still requires current
fog/art/ownership/cell/obstruction/hit-test checks. No cache survives a frame.
Do not write unchanged DOM text, aria state, disabled state, or target metadata.
The trusted click and console's final command dispatch still invoke the exact
R40 single-kind resourceOrderTarget independently and use fresh canvas hit and
native sequence checks. No command is sent by the preview.

Actual per-frame diagnostic evidence field `actualR41ResourcePreview` contains
only bounded scalar stage timings and counts, and a constant-size per-session
aggregate. It is emitted only when the selected-worker rail is ready. No
logging loops; no extra heartbeat or silent recovery. Timing data is not a
claim of end-device speedup.

`node fixture.mjs /tmp/vc-r40-candidate/package` passes 43 detached checks:
23 original action/receipt/cargo checks and 20 focused batch parity/count
checks. The comparator is exact R40 source instrumented only to count
projections. Fixture with 30 stocks and 25 actors across shown/live frames:
1530 original projections versus 80 in R41 (94.77% reduction for this fixture,
not FPS or device improvement). Missing art, duplicate IDs, stale camera,
blocked HUD/DOM, hidden fog, paid construction, actor/keep/site obstruction
and changed next-frame inputs remain fail-closed. New runtime not browser
tested in this lane.
