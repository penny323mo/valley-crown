# R37 native selection duty markers
The selected unit ring was formerly a static role colour. This additive source
now makes the actual visible native task perceivable directly on the map:
amber idle, sky blue move, green gather, orange proven positive carried load,
violet construction/repair, red attack, neutral unknown. It keeps the prior
worker/infantry/archer/cavalry/heavy role silhouettes unchanged, with the
original dark contrast border, same 80 triangles and one instanced draw per
role regardless of task. The colour of the inner band is updated using the
actual Three.js instance colour attribute. No new mesh per actor or duty.

The existing selection inspector includes a compact matching colour/key and
count for markers that were actually admitted to the displayed native frame.
It joins the rendered marker receipt to session, sequence, tick, actual 
selected ID and owner/current fog, mode, cargo material and amount. It is not a
new command; the existing R36 group task/readback and world touch/refusal path
remain unchanged. Cargo means currently borne, never delivery or proven
individual assignment. If state is stale, ambiguous, held, or missing, the
legend hides. No invisible/enemy/dead/unselected markers are manufactured.

Integration: invoke `transform_scene`, `transform_console`, and `overlay` in
the parent R37 additive apply engine over the exact R36 package. Tested
`node --check` for module and both transformed entry points. The fixture
runs against the exact pinned R36 Three.js and topology dependencies:
`node fixture.mjs /tmp/vc-r36-candidate/package`. It is synthetic native
input with real Three geometry and instance data, not a live-browser or
iPhone result. No direct push, CI, deployment or local device access.

Live evidence hook: `actualR15Selection.actualR37DutySelection` contains exact
session/sequence/tick, rendered admitted selected actor IDs, native mode,
duty and (if valid) positive actual load by material, count and colour;
`.vc-r37-duty-legend[data-r37-native-duties]` records the rendered legend.
