# R36 actual-native selected labour readback
An exact-source additive module for the existing R35 battle console. It does
not alter Godot/PCK, worldTap coordinates/dispatch, native selection, camera,
orders, economy, or AI. Mixed or worker-only multi-selection uses the
existing non-interactive group footer; no extra DOM controls or layout reads.

- Reports current displayed, native-owned workers' actual modes and positive
  cargo by material. A matching live group identity is required, and both
  snapshots must have known current cells. Cargo is not deposited bank.
- One ordinary native world tap is the authority. The independent readback
  observes exact request/session/tick/sequence, retained group identity,
  native gather status and observed transition into gather mode. Existing
  gatherers do not count as new transitions. Native farm response provides
  explicit assignment count. No inferred actor job, target ID/location,
  individual assignment, completed travel, or deposit; these flags stay false.
- No acknowledgement before the corresponding validated frame. Clear on other
  commands, selection/session/status changes, hold, hide, and disposal.
  Existing native march readback retains display priority.
- apply.py exports transform_console and overlay. Reproduce contract test
  with node fixture.mjs /path/to/R35/package. 47 lightweight checks on the
  exact topology dependency with synthetic native packets. Source syntax
  and transformed console syntax checked. No claim actual game/phone verified.

Actual smoke if budget permits: normal trusted one-finger box select two or
more fully visible own native workers, tap visible user-owned resource on
unobstructed canvas, and read r36-group-gather-receipt signal and
.vc-r17-group-modes[data-r36-group-task] after native/displayed identity
matches. Check actual acceptance, current mode and retained selection, not
invented target/deposit. Do not repeat the test just to obtain a receipt.
