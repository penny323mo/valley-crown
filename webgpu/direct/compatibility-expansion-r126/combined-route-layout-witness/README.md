# R126 distinct native layout-readiness witness after R123 actual title HOLD

R123 actual check-only exit0, native exit1, no routes/actions, no saves.
Raw log SHA d9ddbcf99c4f061766a5fb5b7e2a196e35edac3d40d0cd383d8a9b9ea15040ea;
receipt62ea94a747d146b02b30401624a0e1447883feba380cf2e96b9e1543c060c764.
Its first compound title assertion read the actual current scene directly
after scene_changed, with no readiness synchronization and no per-term
diagnostic. Exact source proves the title renderer defers its real layout:
R67 mount calls _request_layout -> _layout.call_deferred; R118 layout then
splits the title button with records. This is a concrete test sequencing
defect. The previous raw result does NOT establish which subpredicate failed
or actual rect size, therefore do not assert measured product breakage or
that timing is proven the only cause.

The distinct fixture keeps original exact gameplay actual_slice and
button_live threshold byte-for-byte. It observes initial actual state then
awaits real process frames (max12) of same title view/layout; requires
two consecutive stable actual rects, same old full compound predicate and
not layout_waiting. No forced layout, UI geometry alteration, fake click,
arbitrary fixed sleep, retry or weakened >=44 logical gate. Every current
sample includes actual script/scene ID, router count/pending/epoch,
title/lab/transition/modal state, title layout_waiting, actual button
visibility/enabled/pressed connection names, root/viewport/scale, rect and
clipped dimensions and ancestor clip chain. Same bounded stable actual
check for the native mode selector before sole original callback.
If still blocked, receipt contains exact first and last failing subgates
and no fake gameplay. If first sample false and later succeeds, new
actual evidence identifies deferred readiness; if first sample true,
do not retroactively claim original geometry measured.

Future actual one-run command:
    bash /tmp/vc-r126-prep/combined-route-layout-witness/run_once.sh /workspace/scratch/539b1a9434de/vc-r126-combined-native-layout-actual

Reuses exact prior isolated project source verified against original
materialization and R120 source ledgers, new XDG/cache/data output,
distinct external fixture, no project source changes, imports or copies.
One check-only of new fixture, one actual Godot4.6.3 native run max180s;
not identical R123 retry. Existing test-only source admission remains
private [2,4,6] only, public R122 still [4]. No new publication, no
CI/export/phone/browser. Physical gesture delivery is not proven by
native handler fixture. Source-only work done here; no execution.
