# R38: split a selected regiment member without ordering the regiment
In the existing selected-group information panel, each native selected unit
gets a touch-sized (44 CSS px minimum) **獨立框選** action. This is useful when
a mixed detachment needs one worker or injured soldier reselected without
searching for a moving miniature. It uses the already routed native **box**
gesture, not a contextual tap, an ID mutation or an emulated DOM click.
No resource/stance, movement, combat, build or train request is generated,
and the native game remains responsible for the resulting selection.

The action recomputes exact selected group, actor identity and rendered
current position, camera projection, owner, current fog and native/visible
canvas geometry on actual trusted click and again after closing the drawer.
It tries several rectangle aspect ratios with enough separation from **all**
other visible owned actors (including unselected ones), generous minimum
native and presented CSS drag thresholds, and samples the true battlefield
hit area while checking native exclusions over the entire rectangle. It
refuses stale camera/rendering, ambiguous overlaps or blocked targets.
It never retries internally. The ordinary native response is additionally
checked for exact request/session, intended actor as its sole selected ID,
and the native box wording `已選 1 個單位。`. Receipt telemetry is available
as `r38-native-regiment-detach` and `r38-native-regiment-detach-receipt`.
A routed input ACK alone is not a successful detachment.

Use existing additive apply engine: `transform_console` and `overlay`.
The overlay creates two new runtime modules, preserving earlier routes. No
new assets, backend data or native pack changes.

Detached synthetic contract fixture `node fixture.mjs /tmp/vc-r37-candidate/package`
passed 24 checks (positive isolatable selection, actual native ID/status ACK,
duplicates/blocked native GUI/DOM overlap, stale camera/sequence/render,
foreign unit, build/rally state, native scale, rejected/mismatched ACK).
`node --check` passes new runtime and transformed inspector/console.
No browser action or iPhone evidence is claimed; tightly packed or occluded
actors intentionally require manual selection. Native gesture code currently
uses 12 px drag threshold; R38 computes conservative lower scale of actual
native full canvas CSS/backing and visible canvas, minimum 36 CSS and 40
logical px diagonal. No CI, push, deployment or local device use.

Integration freeze: exact pre-smoke console transform (matched candidate manifest)
is retained. A later draft changes only whether a negative native detachment
feedback banner appears when the feedback tracker handled that request.
That one-line guard is deferred to the next revision; no claim that actual
browser detachment was exercised in R38. All exact native request/selection
admission fences are identical.
