# R40 selected worker resource orders
A touch-sized optional **採糧食 / 採木材 / 採鐵礦** strip in the minimap
dock while only current own workers are selected. Native direct field
tap is unchanged. The shortcut chooses the nearest currently visible
own stock with exact native/displayed identity and a rendered stock
row, projected cell-center, actual DOM hit test, native exclusion
geometry, and conservative separation from actors and buildings.
At least one worker must be empty in both snapshots; paid construction
and repair selection are refused, as are mixed military groups,
stale/missing render, hidden/depleted stock, overlapping objects,
pending build or rally, incompatible camera or gesture state. No
auto-selection, automatic retry, or arbitrary hidden target. Real
trusted click sends exactly one existing native worldTap; no direct
job or model writes. Refuses changed target/selection rather than
redirecting a tap to a different target.

The raw exact native reply must match current live session, sequence,
tick and status, retain the same selected workers, and actually report
gather mode with the exact chosen material's native success text.
Request telemetry `r40-native-resource-order` exposes explicit
`resource_kind`, intended stock ID and native logical coordinates;
`r40-native-resource-order-receipt` distinguishes transport acceptance
from native gather ACK and **does not** infer individual target slot,
assignment, arrival or final deposit. A later separately emitted
`r40-native-resource-cargo-observed` requires a previously empty
selected actor, same session, actual native+displayed matching positive
cargo of that resource, and current rendered actor identity.
The observation is not causal assignment/deposit proof, especially
for an actor whose earlier gather job was not exposed. It does not
claim bank additions. Existing native order gesture still works even
where the shortcut refuses safety or ownership.

Detached fixture: 23 contract checks (current projected iron, stale
render/stock/camera, actor/structure/GUI obstruction, cargo, response
correlation, refusal boundaries). Synthetic fixture uses the known
actual perspective only; neither actual game action nor device usability
is claimed. JavaScript parse checks on both new module and exact R39
console transform pass; root owns one actual integrated browser run.
No native PCK, CI, hosted deployment or prior routes changed.

Reproduce: `node fixture.mjs /path/to/r39/package`.
Integration uses `apply.py:transform_console` and `overlay`; generated
console-check.mjs is auxiliary, not delivered.
