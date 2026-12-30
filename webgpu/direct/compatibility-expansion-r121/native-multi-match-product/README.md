# R121 unified native match selector — exact integration plan (source only)

## Decision
Do **not** expose currently dead 1v1/3v3 switches or re-label old gameplay.
Keep frozen R119 4P default, current manual-create-only slot, full native
authority and touch path. Ship a single common game-native title/router
only after new combined-source actual native and Web route evidence. Do not
copy old pack/route or use Three.js as game authority. A shared pack has
material source risk: literal closure demonstrates 17 shared-path differences
between R119 and each older private 2/6 lane. Blind copying older common
scripts would revert R119 worker/gameplay/shader/market/terrain fixes.
The static tables enumerate 15 unique 2P and 13 unique 6P source files plus
the six dynamic layout JSON. This is not a full asset closure; inspect lazy
dynamic resources, exact imported remaps and all export include filters.

## Route identities (must be checked at actual scene binding)
- 1v1: exact DuelEntry, DuelScope.Model V17 model identity
  v17_civic_crossroads_timber_model_2p_v1; V15 square r98, 197² fog;
  2 seats, 1 living AI seat1; native view frontier_r62_duel_art_view.tscn.
  Fresh only; DuelSlotFence rejects old/any save. Existing 2P Web raster
  from R90 was older source, not this new combined package.
- 2v2: exact SpacingEntry/PRESET and SpacingScope.controller, R50 native
  reserved-contacts model vc-r50-timber-reserved-contacts/1, V15 square
  r128, 257² fog, 4 seats, 3 AI seats1–3; frontier_r51_spacing_view.tscn.
  Preserve R119 exact manual-create-only records; no change to codecs,
  continue remains disabled, no migration or alternate 2/6 saves.
- 3v3: exact ParallelEntry/PRESET parallel_fronts_6p_balanced_private_r102_v1,
  PROFILE vc-r102-parallel-fronts-balanced-six/1, distinct R102 native model
  /geometry IDs from source; r168 hex, 337² bounding fog; 6 seats, 5 AI
  seats1–5; frontier_r46_parallel_fronts_view.tscn. Fresh-only.
  Actual R102 native model receipt verified 7 objectives × 7 nodes with
  true [230F,260W,85I] per flag, 49 neutral finite nodes including new
  unowned invisible iron at [0,-21]. Equal home totals and mirrored
  roles, no claim equal distance to every map target. Prior R88 native
  browser is old pre-R102 unbalanced map profile, not acceptable.
  Native route map JSON candidate-layout-balanced-r102.json must be
  exact and explicitly export included; never fall back to old manifest.

## Merge order and scope
1. Root owns frozen R119 (or exact subsequently accepted R120) as base.
   Bring route-exclusive code from listed pinned donors; current exact 4P
   shared files remain base. Reconcile all 17 divergent shared source files
   by rule semantics, not old versions. Model/AI changes R119 to old base
   must remain: lower 2/6 candidates inherit shared rules, so their old
   receipts are not qualifications of these new shared bytes.
2. Check common scope-only art hooks cannot accidentally apply 4P-only
   facilities, portrait, touch or fog to 2P/6P. Preserve 2P exact
   DuelScope and 6P exact ParallelScope (including strict resource_path
   equality); do not subclass or alias views; native geometry/fog/AI
   identity fences unchanged. Use exact current native model+controller
   setup, never select a count by changing only UI labels.
3. Single full-screen native title from R119 remains home. Source add
   R121MatchSelector (separate modal on that title) only after at least
   two independently admitted actual modes. No dead options shown.
   4P one-tap direct Start remains unchanged when no other admission.
   Candidate art/modal has no runtime or production admission.
4. Add persistent native scene router (only registered in combined
   candidate project, no changes to R119). Route entry must be explicit
   user Button.pressed event from current title. Guard single pending
   transition, disallow title modal while save verification visible,
   consume intent once after process_frame to avoid mobile emulated
   second release, scene change with exact path, after scene_changed
   verify actual expected script resource_path/current title state; then
   call that view's normal request_lab_new(count,true). No direct
   setup or model injection, no alternate JS command API. Existing
   native deferred handler builds authoritative selected model and
   validates actual scope before first simulation tick. If source/setup/
   readback fails, retain/restore hub and show actual failure.
5. For 2/6, existing native pause confirmation and win return already
   route through _finish_duel_title / _finish_parallel_title and
   return_to_launch_title. Add conditional router return to R119 common
   title after exact current native consent/winner. Existing local
   route otherwise untouched. Dispose old native bridge/timer/world via
   scene teardown; never mount multiple view trees/whole game worlds.
   Preserve 4P original direct return, save scope and existing confirm.
6. Web native-only product route must use exact same packed runtime
   identity, native-only render owner. Explicit distinct readback schemas;
   never accept stale 4P callback as 2/6 readiness. Current 4P host
   assumes exact per-pack R51 schema/entry; adapt only new candidate
   host to route-aware readback and clear old per-route observational
   globals on scene switches. No previous host lease/callback fallback,
   disable previous Three bridge for combined product unless independently
   qualified. Preserve 700ms freshness and fallback. All asset paths
   use immutable exact same pack release, not stale mode URL or old pack.

## Actual admission gate (future, no execution here)
- For new common authoritative bytes: one native per-route fixture with
  actual setup/model/geometry/AI identities and live selected nonhuman
  seats, home stocks and actual neutral parity, fog arrays exact, current
  legal owned opening positions, normal resource/gather and paid command.
  At least one real native ordinary movement/arrival per new mode and
  no fake worker, price, save, or readback mutation.
- One combined Web release after native qualification; exact 3 distinct
  native launch identities via real title touch, actual world/keep count,
  current fog arrays/world authority, actual one trusted worker selection
  and movement (same worker) in each newly enabled route, and actual
  return-to-common-title then another mode. For 4P existing manual slot
  create-only proof stays separate, verify no slot from 2/6. Capture genuine
  1v1 and 3v3 battle screenshots at same tactical scale, not title previews.
  Browser timeouts/incorrect route never admit that mode. Hardware
  rendering/FPS unverified until actual iPhone. No automatic retries.
- 44 physical CSS-pixel minimum actual hit areas, safe insets for iPhone
  portrait/landscape/foldable, actual clipped controls and route-aware
  labels. Modal scroll and real button states; no dummy icon/card.
- Admission ledger must pin exact newly packed resource SHA and actual
  proof per route. Release defaults to 4P only until gates prove otherwise.
  No CI, Vercel, branch deletion, local computer, runtime, export, or push
  in this lane.

## Candidate source files in this package
`frontier_r121_native_match_router.gd` and
`frontier_r121_native_match_selector.gd` are inactive source additions,
not installed in R119. Router admission table is intentionally **4 only**;
modal mount rejects fewer than 2 actually admitted modes. Exact resource
path and actual native model/controller/fog checks are additional guards,
not replacement of each view's own scope. Native title modal is scrollable,
uses existing title theme and actual safe inset scaling, with no disabled
placeholder options. Failure on current hub unlocks actual selection.

Future combined-source integration anchors (no blind replace):
- Project `[autoload]` register R121NativeMatchRouter as the new router
  resource; current main scene remains R119 hub. No autoload in frozen
  source now.
- R119 `_show_lab_menu`: only if router has >=2 immutable admitted routes
  replace direct button signal with native modal request, rename button to
  OpenMatchSelector and update actual readback action accordingly. Else
  retain `title_new.pressed.connect(request_lab_new.bind(4,true))` exactly.
  Modal absence check, records-modal exclusion, one active selector.
- 2/6 native view `_finish_duel_title`/`_finish_parallel_title` and
  `return_to_launch_title`: before current local title fallback, call
  router.return_from_confirmed_match(self) only after their existing
  exact active/confirmed paused model or actual win gate. No return bypass.
- After future combined actual native/Web qualification, admission table
  change is exact source release delta corresponding to those verified
  new route bytes. Do not enable 2/6 via a dynamic external flag, old
  receipt, or direct user URL.
