# R43 six-player gesture deadline investigation / timing witness

R42 actual receipt: /tmp/vc-r42-six-smoke/receipt.json. Both trusted pointerdowns passed exact-current with actual scene sequence115 tick152, while cached host diagnostics were stale sequence93 tick122. Down 1 at 105350.9ms, down 2 105353.5ms (2.6ms apart); current draw committed 105342.1ms (8.8/11.4ms before handler), native packet age147.2/149.8ms. First up 109782.8ms, about 4431.9ms after first down, fails existing 2500ms wall-time gesture lease. At up current native seq121 tick160, exact draw committed109779.6, begun109774.9 (4.7ms submission), age423.4ms; no request sent. No evidence of stale handoff on those events. R42 runner used three serial blocking CDP sends (start/move/end), no per-call timestamps and no source move timestamp/long-task witness. 4.43s could be inter-command transport/ack delay, browser/native/renderer scheduling, or a mixture. No root cause established.

## Apply
From exact R42 qualified source:
```
python /tmp/vc-r43-prep/six-touch/apply.py <R42-host> <R42-interaction> <R43-output-dir>
python /tmp/vc-r43-prep/six-touch/apply_harness.py <R42-or-current-R43-smoke> <distinct-R43-smoke>
```
Host imports same R43 scene name that root must compose/qualify separately. Interaction imports unchanged authority. No scene changes. Candidate harness only replaces one_interaction and its exact semantic proof; root must handle R43 path/schema/visual bracket updates independently. Apply refuses missing anchors. No changes to R42 actual evidence.

## Source-owned timing fields
- interaction.pointerTrace each trusted down/up includes eventTimestampMs (native browser timestamp), eventDispatchLagMs if nonnegative and in current performance origin, client, gestureSerial, gestureStartedAt, gestureAgeMs. Source clock remains performance.now() at handler and same existing packet receive timestamp. A late event with an old event timestamp still fails. Original limits remain 700/2500/2000ms.
- interaction.motionTiming bounded 12 rows (one row per gestureSerial/pointerId, first/last trusted owned move timestamp/current handler clock, stamp, packet age, count). No debug clone in move handler or UI state. A move record is not an admission or native command.
- previewAttempt.timingWitness contains bounded host sync timing (32, exact native sequence, synchronous queue/UI time), longTasks (48, attempt-owned, PerformanceObserver only when supported, disconnected and drained at close). Longtask overlap can establish main-thread activity; it cannot by itself attribute to native/renderer or transport. No longtask entry is not proof of no delay.
- Client CDP monotonic start/return is a separate clock; do not subtract it from browser performance clock. Compare durations and source event interval/dispatch lag, draw timings, host sync timing, longtask overlap. Source remains authoritative. No fake Event.timeStamp or native freshness.

## One independent browser-native pinch
R42's blocking CDP roundtrip between start/move/end is unlike an ordinary user's independently scheduled finger phases. R43 uses single Input.synthesizePinchGesture with touch source and scale1.35/speed350 px/s centered on actual unobstructed canvas (checked DOM point/probes, native UI exclusion still enforced). Installed Playwright CDP protocol types explicitly document this as issuing touch events over time; it is browser automation, not physical iPhone proof. No injected DOM events or provided timestamps, no forced readiness, no alternate attempt/retry. Browser support / trusted actual events remain unproven until one real run.
Proof still requires 2 distinct trusted pointerdowns, exact fresh trace matching final up/request, one real command and corresponding native ACK, sequence advancement, exact same native session. Instead of testing pan, assert request nonunit zoom in allowed range and acknowledged camera orthographic size changes in expected direction. No zoom-size change, wrong direction or stale up fails. A successful source gate is not ACK. Actual CDP errors are captured without retry, with best-effort actual post-command readback.

## Detached evidence
- Source fixture.mjs 22/22, exact saved 6P authority, real host/interaction/work pump, verbatim scene commit helper; mock DOM/draw/PerformanceObserver.
- Legacy guards 24/24, actual saved R39 opening packet detached; retained native input/ack/expiry/old-camera/stale-sequence behavior.
- harness-fixture.py 7/7, patched one_interaction/proof actual code AST, mock CDP/session/native receipts only. One command, touch source no timestamp, client timings, reject unchanged/wrong zoom or stale up.
- Both JS syntax and harness Python compilation pass. Candidate smoke not executed; no browser rerun, no git push/deploy.

Additional explicit detached regression: a 4.43-second handler-time gesture with a fresh exact projection at release and a much earlier event timestamp remains gesture-expired, sends zero additional requests. Result SHA 7b5dd2eb3b3215e267eca3224bc19b3df271d34e8be95852e739c5f8571d1feb.
