# Valley & Crown — canonical Godot source

This is the stable Godot project root for future native source maintenance.
Use `godot/` for future game source changes rather than creating additional
version-numbered project roots. Existing repository directories (including
`game/`, `rebuild/`, and historical archives) remain intact.

## Preserved baseline

- Source baseline: R366, 2,667 original project files, 298,174,376 bytes.
- Exact original per-file SHA-256 ledger: [ORIGINAL_SOURCE_SHA256.json](ORIGINAL_SOURCE_SHA256.json).
  Ledger SHA-256: `fbd5004a8a8a4e822fd45f1f924cc948632a9b72bbda84a575bb1a3a4c29e241`.
  Paths are relative to this project root; this preserves the original verified
  ledger without rewriting it. This README, ignore rules and separately added
  distribution notices are not part of the frozen 2,667-file baseline.
- Godot version used for the prior actual R366 import: **4.6.3.stable.official.7d41c59c4**.
- The original project keeps `.gd.uid` and `.import` sidecars as tracked source.
  Generated editor/import cache is intentionally not part of this baseline.

## Verified clean checkout and private Web build (2026-12-31)

Godot **4.6.3.stable.official.7d41c59c4** is the required engine. Install its
matching official export templates first. From a new clone, without copying
any previous `.godot/` cache, run from the repository root:

```sh
godot --version
godot --headless --editor --path godot --import --quit
mkdir -p private-web
godot --headless --path godot --export-release Web "$(pwd)/private-web/index.html"
```

- GitHub Actions [Godot canonical check #52903966960](https://github.com/penny323mo/valley-crown/actions/runs/52903966960)
  passed on main commit `c33705e62023ddf08863a51266da2bafeac15740`: cold
  import, eight parser checks, actual native 4-player opening and advancing tick.
- Separately, a new depth-one GitHub clone of that same commit, sparse checkout
  of `godot/` (2,676 tracked files), with isolated HOME/XDG paths and no prior
  cache or object alternates, passed cold import (exit 0) and Web export (exit 0).
  The repository's actual Web export preset was used unchanged; the Git worktree
  remained clean after both operations. No error messages were recorded.
- Private output: **321,593,650 bytes (306.70 MiB)**, nine files. No Web artifacts
  were committed or deployed.

| Output | Bytes |
| --- | ---: |
| `index.apple-touch-icon.png` | 11,952 |
| `index.audio.position.worklet.js` | 2,973 |
| `index.audio.worklet.js` | 7,298 |
| `index.html` | 5,453 |
| `index.icon.png` | 5,702 |
| `index.js` | 315,759 |
| `index.pck` | 283,522,404 |
| `index.png` | 21,443 |
| `index.wasm` | 37,700,666 |

PCK SHA-256: `e40b929ec93cdaecde9e39992f308f62fe0980deada7cc3a7f51d0ca971fd4f2`.

Warnings retained: cold import reported 13 duplicate UID warnings in historical
`r3_frozen/` copies and 8 glTF2 missing-default-scene warnings (Godot selected
the first scene); export reported the same 13 duplicate UID warnings. No errors
were logged. The historical files remain unchanged. This verifies a successful
cold build, not byte-identical historical exports, browser gameplay, rendering,
or physical iPhone performance.

The sole canonical check remains a bounded, non-deploying standard runner job.
The six-player opening is checked alongside the existing four-player smoke:
it exercises the actual title's 3v3 selector and Start callback, verifies six
keeps, 3v3 teams, 5 AI, 337×337 hex map, and a live simulation tick. See the
workflow run for the actual result of each commit. Every main push must pass the
canonical check before the next change; fix failures first. New game source
belongs in `godot/` only.

The original asset and engine notices remain in the project's `art/` and
`ui/fonts/` directories; supplemental distribution notices are additive and do
not relicense game-authored code or art. Preserve the frozen baseline in Git history and respect each applicable
third-party license. The original SHA-256 ledger documents the historical R366
baseline, not a requirement to keep subsequently edited canonical files unchanged.

The private export did not deploy the game, modify Pages or Vercel production
settings, or change the public R15 trial. Do not publish without owner approval.


## Subsequent private development (2026-12-31)

- Human workers now continue gathering finite home wood/iron after the original
  stock is exhausted, only to another visible owned reachable stock. The
  native 2-, 4- and 6-player model tests depleted the original stock through
  normal gather/deposit commands and observed deliveries from the next stock.
- The native title uses the existing cover artwork with a left-aligned
  landscape action deck and a guarded portrait layout. The private Web loader
  reports real engine download progress and shows errors with manual retry.
- Export excludes eight obsolete, unreferenced historical raw payload/ledger
  paths only from the Web pack; the original files and all notices remain in
  Git. The exact integrated candidate exported privately with a 268,312,116 B
  PCK and 306,462,883 B total output (15,130,767 B smaller than the prior
  clean original-preset export). Pack inventory verified exactly those eight
  paths removed, no other previous entries removed, and no common asset
  payload modified. The three changed game scripts compiled into the pack.
- Actual private Chromium WebGL2 title appeared and was captured at 1280×720
  and 844×390. The browser renderer still crashed after the attempted Start;
  no Web battle/tick was confirmed and the cause is not established. Native
  headless 4P and 6P start/tick checks passed. No physical iPhone test or new
  public release.

### Six-player AI and private startup diagnostic

The canonical R102 six-player AI now uses the same authenticated authored
scenario coordinates as the already gated R218 route. Previously its inherited
ring treated all six keeps as (0,0) and could treat a hidden enemy keep as
visible when a scout saw the map centre. A native model reproduction confirmed
that failure; the candidate verified all six unique keeps and 18 valid
shoulders, kept hidden enemies unknown, issued an actual AI scout order,
moved a real spearman along a 52-cell route and identified the enemy only
when the actual keep became visible. The same bounded test passed R218.
No new attack, movement, fog, economy or save rules were added.

Same-byte texture decode now clears encoded input before mip processing/upload
and hashes the already-read bytes for the two terrain helpers. No resolution,
digest, source art or mip rule changes. Actual integrated private Web export
succeeded: 268,313,572-byte PCK, 306,464,339-byte total. The private startup
transport tooling in `web/` is opt-in, loopback-only and cannot change default
Web admission. It verifies all original exported files and the exact Godot
4.6.3 engine JS, creates a separate direct-adoption stage without modifying
the original PCK/WASM, and records private startup phase diagnostics.
An actual stage was prepared from the actual export; browser execution was
held before opening because available memory (2,180,956,160 bytes; no swap)
was below the conservative 3 GiB diagnostic guard. No renderer crash cause,
Web battle fix, actual runtime adoption, GPU-memory savings or iPhone support
has been established by this step. Do not deploy the private stage.

Example (private output and a locally recorded JSON receipt with exact
`files` names, byte sizes and SHA-256 for all nine export files):

```sh
python3 godot/web/prepare_private_pack_adoption.py private-web export-receipt.json private-adoption --custom-template godot/web/private_loader.html
```

Only run the resulting `private-adoption.html` via local loopback for
diagnostics; do not upload the stage or modify the official export.

### Native six-player AI managed economy and open-ground construction

The standard R102 six-player AI previously excluded already-paid, actually
producing farm and forestry workers from its material-slot census, because
the existing managed-production qualification was restricted to R218.
Actual native same-model tests now count two productive farm workers and one
productive woodlot worker; active worker totals, assigned jobs, resource banks,
fees and saved fields remain unchanged. The R102 test paid normal barracks,
Age II, farm, guild, Age III and woodlot costs, naturally depleted finite
berries and observed 192 crop delivered and then real managed timber delivery.
The native material-growth gate changed from false to true; the full AI
recruitment scheduler was not claimed to pass (the observed field army was
below its existing deliberate defense gate). R218 opening census regression
passed unchanged.

Actual 2-, 4- and 6-player native model tests also verified that housing
can be built at a legitimate visible plot 52 native cells from entry,
outside the home zone. Hidden footprint rejected without cost; the worker
walked normally to reveal the foundation, paid exactly 45 wood and completed
construction. No construction-authority restrictions were loosened. Extend
existing local, visibility-safe placement denial feedback to non-housing
2P and default R102 6P. Actual reasons are reported only after the original
native rejected command, unchanged site/bank, and current visibility of the
footprint; no hidden enemy information or second placement/payment. 4P and
the existing reserved-pad native route are unchanged.

Native 2P and R102 6P interface tests exercised the real title route, worker
point selection, barracks command and a visible reserved road footprint.
Both rejected without any payment or new site and displayed the actionable
"avoid road" reason. An actual 2P HUD initialization error from a reference
to the absent legacy `console_active` field was reproduced and fixed; the
same 2P route then mounted its real field HUD with no script errors or
warnings. Add a bounded 1v1 native boot/HUD/tick check to the same canonical
job alongside its existing 2v2 and 3v3 checks. These headless results do not
establish raster or physical iPhone touch behavior.

### Native six-player AI market recovery

The standard R102 AI previously identified its ordinary paid market alternative
but returned before submitting a trade order. Reproduce in a deliberately
prepared native stress model using normal paid Age III, market, five living
troops, eight villagers, finite wood naturally exhausted, no carried wood and
13 ordinary paid wood-to-iron conversions. At tick 2940 the baseline
`_economy` had 440 food, 17 wood and 364 iron; it returned
`native_market_alternative` without model changes. The candidate uses the
existing exact market queue to debit 40 iron immediately (364→324), gives
no early wood, rejects a duplicate busy order without payment, and at tick
3020 (80 ticks later) delivers exactly 60 wood (17→77). The existing ordinary
archer-plus-claim reserve is then affordable. All pre-existing typed scope,
visibility, home ownership, fees, queue, cadence and reserve checks stay
unchanged. This is an actual prepared native stress test, not a natural
full-match AI win or subsequent troop spawn claim; R218's existing branch
remains unchanged.

### Optional private Web diagnostic on the existing standard runner

Normal Main pushes still run the existing 12 native checks only, with the
same single workflow, 10-minute job cap and concurrency cancellation.
For a specifically authorized one-time private browser check, the
owner `penny323mo` may manually run that same workflow on main, first
attempt only, selecting `range` (strict bounded HTTP 206 exact verified
official template member) or `full` (explicitly elected complete official
TPZ download with pinned hash). A failed range request will not silently
download the full package. See the instruction 3 section at the end of
this file: the manual run now checks 4P and 6P separately, with actual
screenshots and a seven-day report artifact. No game files, release,
Pages/Vercel deployment, automatic retry or involvement on normal push
runs. A diagnostic HOLD is not a gameplay pass or actual iPhone test.

### Native six-player AI paid repair after combat

The standard R102 AI can now call its existing native paid repair workflow
after danger has genuinely passed; this scope fixes the previous R218-only
gate without altering repair fees, safety, visibility or army reserves.
An actual prepared native combat test used a paid Age III economy, four
living field troops, eight workers and normal occupied troop production.
An opposing spear physically attacked the AI keep, reducing HP 820→786.4,
and the visible-danger gate rejected repair. After the enemy withdrew
naturally to distance 18, the unchanged prior economy left the model
unchanged. The candidate actual economy ordered one eligible worker to
repair with no immediate resource or HP grant; the native worker moved
and the actual event healed 8 HP and debited exactly 2 wood. This is a
prepared native combat scenario, not a full spontaneous AI match test.

### Native mesh-validation cost

The authored spear and horse validation helpers now ask an indexed ArrayMesh
for its exact index count instead of repeatedly retrieving every vertex,
normal, UV, blend weight and index array simply to divide the index count
by three. For non-indexed or other mesh types the original fallback remains
unchanged. The actual authored 4,981-triangle spear body produced identical
14,943 index counts with both methods; its native mesh arrays contained
453,564 bytes. Two orders of a 200-iteration Godot 4.6.3 microbenchmark
measured about 33.65 ms old vs 0.087 ms new. The actual remaining 44-triangle
board and 24-triangle horse saddle counts matched, as did the BoxMesh
fallback and existing exact role checks. No art or rules changed. This
is isolated helper time and array payload, not a measured frame-rate,
memory-residency or iPhone-performance claim.

### Actual private Web diagnostic (e1a0227)

The optional manual range-mode diagnostic run 52910932864 succeeded on
standard hosted Linux with Chrome 158 (SwiftShader), not a physical iPhone.
It fetched 9,617,217 network body bytes for the verified 9,574,223-byte
Web template member, without claiming verification of the whole TPZ.
The actual private export PCK was 268,315,140 bytes; the direct transport
adopted the exact same backing buffer. At an 844×390 emulated viewport,
the native title appeared at 16.147 seconds, a single actual start touch
was sent at 16.491 seconds, the native four-player battle with four keeps
appeared at 32.806 seconds, and the native simulation advanced tick 1→6
at 36.392 seconds, without a renderer crash. The actual battle screenshot
was deliberately retained only as the digest
`94d9eda11b4a22f1a79eb14ce3ee18b20a47d0a85597735eaa250d47a91ace4e`.
It is not a downloadable screenshot. This is one private desktop software
renderer smoke test, not proof of phone performance or a public build.

### Native six-player woodland and fog-safe shadows

The default native R102 route now uses the existing authenticated beech
woodland art (the R218 route remains unchanged). The actual native battle
bound five 5,708-triangle trees per grove, capped at two groves (ten trees,
57,080 triangles), using the original 2,048-square leaf colour map, 512-square
leaf normal map and 1,024×2,048 bark colour map; no upscaling or new asset
bytes. In the actual six-player native scene, stock 7's 15 authored mesh
parts initially cast no shadow while 20 of 161 conservatively projected
hexes were hidden. An existing troop walked to scout (84,-122), tick 81,
revealing all 161 hexes and enabling all 15 parts. A normal retreat at
tick 87 concealed three projected hexes while the stock itself remained
current, and the 15 parts stopped casting shadows again. No authority,
stock footprint, collision, resource cost or fog state was altered.
This validates real scene bindings and visibility guards, not a new
raster screenshot or Web/iPhone rendering comparison.

### Native six-player first-touch selection consistency

The six-player active route now uses the same initial single-finger strict
body hit policy as two/four players; existing bounded down-intent capture,
selected context orders, drag boxes and two-finger navigation remain intact.
Actual R102 native title and Start plus synthetic screen events handed to
the real native callback (Godot 4.6.3): on an identical current-visible empty
point 12 logical pixels from worker 1, direct hit was -1 with no captured
intent. Previously the broad legacy halo selected worker 1 incorrectly;
after this change selection remained empty. Exact direct worker tap still
selected worker 1. A one-finger drag box selected exactly [1,2,4,6] without
moving the camera; two-finger pinch changed camera size 19.5→14.48868,
panned focus, retained the selected units and cleared all gesture state.
Both actual native runs exited 0 with no diagnostics. This is not OS touch,
Web or physical iPhone proof.

### Native six-player higher-detail road terrain

The default R102 native six-player battlefield now admits the existing
physical 674×674 road coverage and cart-track mask (0.425 m texel instead
of the legacy 337×337, 0.85 m macro mask), using the original four
2,048-square grass/path colour and normal maps and existing scan relief.
The real native R102 battle bound the higher-resolution mask, while the
same live model rebuilt with the original baseline retained identical
legacy macro/legal image bytes, geometry, routes, bank, stock and fog.
The exhaustive CPU scan of the actual mask found 13,966 nonzero pixels,
9,519 primary bed pixels, 5,378 minor bed, 7,101 paired cart wear and 3,658
foot wear (overlapping classes); zero nonzero pixels outside legal coverage.
The 18 arterial roads and 60 feeders remained unchanged. No shaders,
source asset bytes or model geometry changed; R218 is unchanged. Exact
tested candidate bytes were recovered after the cloud workspace reset;
original local evidence was not recovered, and this was not a new rerun.
No native raster comparison was captured (private display could not start).

### Native six-player moving-target combat and current-sight approach

The native R102 six-player model previously planned an omniscient global
route for a real currently visible enemy, including two hidden cells
(8,-14) and (9,-15). It now searches a bounded radius-eight disk (at most
217 cells) for a currently visible, free, sight-preserving attack approach;
when no complete approach is visible it may choose a strictly closer
current-visible partial goal, then replan only as actual sight reveals
remaining cells. Existing R218 behavior and native damage/cooldown/fees
remain unchanged. In the actual prepared native obstacle scenario, actor
44 at (6,-21), enemy 17 at (10,-17), tick 63, the candidate chose a visible
5-cell partial route ending (7,-17) rather than the previous 10-cell hidden
route. Real movement revealed the approach, a native spear hit reduced HP
95→83 at tick 81, and a normal enemy move to (10,-22) triggered replan
and another real hit 83→71 at tick 92. Initial hidden target rejection
remained transactional. Real unobstructed moving-target tests also passed
for both R102 and unchanged R218; this is native model verification,
not a full AI match, Web or iPhone combat test.

### Current clean private Web export (92fede2)

After the cloud workspace reset, a new sparse clone at exact Main 92fede2
was imported without a prior cache (21 historical warnings, exit 0, no
errors), and exported privately with the pinned official Godot 4.6.3
Web template (range acquisition verified exact template SHA-256). The
nine files totalled 306,471,091 bytes, PCK 268,320,324 bytes, SHA-256
`40c5c0b4e6e0f67192bb4a7095a7361db5db0def4d7392e6d58e9d2b9b235e7c`.
Private staging verified all export pins. Local browser startup was blocked
by the new execution environment's Unix socket restriction, before native
Start or capture, even with a verified browser runtime. No new raster or
phone result is claimed. The earlier e1a0227 hosted manual Web test is
separate and remains the actual positive 4P browser result.

### Default four-player authentic keep masonry detail

The exact default R51 native four-player keep no longer needs optional
legacy private CLI flags to use the existing original 2,048-square normal
and ARM maps. The original 2K diffuse was already used; only the previous
1,024-square derivative auxiliary maps are replaced, after tick 40 with
existing current-visible role/footprint/pose and one-upload-per-frame
checks. Actual default native 2v2 Start with no user flags: tick 48 bound
both exact original 2K maps on the 7,232 structural stone, 400 wall and
2,134 curtain cap triangles (9,766 total). All three original mesh, pose,
layers and shadow states matched; the actual 8,570-triangle query, original
native model and 81-cell footprint remained unchanged. The optional
shoulder/crown geometry was not enabled. The original settled/failure/tick
guards run before the new default scope check, avoiding repeated checks
after binding. Final reordered patch repeated the same actual native test
with identical result. Existing four-player Web route uses the same source
scope and included asset bytes; actual new Web raster and iPhone not tested.

### Map startup distance calculation (exact model results)

The common distance-only BFS now takes a local current walkability bitmap
once, then traverses exact flat neighbours using a bounded queue. The
normal and flank bitmaps are reused only within a synchronous team report,
never after a resource/blocker/map change; unusual shapes retain the legacy
fallback. Actual Godot 4.6.3 baseline/candidate model runs across 2P, 4P,
standard 6P and R218: all 44 full distance-array digests matched, including
blocked/out-of-map starts, and complete initial model state, reports and
post-stock-exhaustion/released-cell distances matched exactly. Observed
headless model setup 2P 2.412→1.490 s, 4P 8.874→5.393 s, standard 6P
10.767→1.209 s, R218 10.998→1.673 s. Team reports 4P 2.997→0.334 s,
standard 6P 8.370→0.713 s, R218 8.308→0.572 s. These are the one-time
observations on a shared cloud host, not a controlled device benchmark or
measured Web/iPhone launch, network latency or FPS. Both actual runs exit 0.

### Default six-player native command interface and role art

The exact native R102 route now mounts the existing compact R301 instrument
rail and current-visible worker shortcut rather than the legacy command
layout. The prior R218 private Web route and its paid batch gate remain
separate. Existing seven role icons resolve to their original pinned
512-square PNGs (villager, archer, barracks, stable, house, farm, storehouse).
In actual headless native 3v3 Start, the real barracks icon upgraded from
128×128 to 512×512; 13 visible icon buttons and all original command grid,
minimap, pause and pressed-signal bindings were retained. The shortcut
was enabled at 54×71 logical pixels for seven eligible currently visible
workers; its actual press selected worker 1 with actor, bank and tick
unchanged. The real native barracks button showed fee 70 wood, armed the
command without charging, and on a visible legal plot (58,-137) actually
charged 70 wood (110→40) and added site 5→6 with builder 1. The R218-only
batch button remained absent. Both baseline and candidate native tests
exited 0, no diagnostics; these are actual engine UI bindings and logical
geometry, not CSS/phone touch sizing or a new raster screenshot.

### Native R102 AI guarded central expansion

A complete baseline native R102 six-player model (seed 1, idle human,
normal five AI) ended at tick 3378, winner 1. All five AI reached Age III
and eight workers; two seats advanced to nine and ten paid workers, while
some lost keeps in active battles. No satellite gatherers were observed at
sampled intervals; this is not proof of all-seat maximum population.
The exact R102 map allocates seven finite legal stocks at center flag 0,
but the historical AI's inherited flag lower bound silently excluded it.
The R102-only hook now considers that center through the original owned,
visible, uncontested and physical-guard checks. Since its radial vector is
zero, a fixed public compass direction permits only currently visible/free
neighbours with the existing danger and survey bounds, not hidden stock.
Actual prepared paid native scenario: barracks cost 70 wood; a real guard
marched to center, claim paid at tick 55 (115F/48W/24I→100F/23W/24I).
The prior controller rejected guarded center departure at tick 68; the
candidate accepted worker 39, walked eleven scouting steps, actually
revealed wood stock 62, issued ordinary gathering at tick 286, and deposited
8 wood from that finite stock at tick 349. Existing fees and model unchanged.
Actual R218 center rejection and original first-flag selection remained
unchanged. No full candidate match, Web, phone or raster proof is claimed.

### Native R102 authenticated animated workers

The standard native six-player route now admits the existing original
Vinish worker geometry and rig and original 2K Fabric019 material tranche
(CC BY 4.0 geometry with existing credit; original source-authored CC0 PBR
colour/normal/roughness, not a photographic or full-body HD claim).
The actual default 3v3 no-flag native battle at tick 2 began with seven
normal workers and no detail upload. At tick 31, three current workers
(3,7,1) bound 16,816-triangle authored bodies instead of the previous
5,150-triangle body, preserving existing 264 native tool triangles, actors,
body nodes, skins, skeleton/animation, pose and selection. The actual
carry_walk/Walk/gather_food clips remained; Wool_Green 1,304 and Wool_Cream
4,828 authored faces use the three original 2,048-square material maps.
The existing cap of three detail workers and three cached texture objects
was retained. A real camera jump away tick 32 retired the three bodies to
originals; return tick 44 rebound all three using the same texture cache
and model. R218 and optional leather admission unchanged. R102 work begins
after tick 26 and avoids the existing actual forest/keep upload frames.
Actual headless binding test exited 0, no Web, device or raster proof.

### Exact terrain atlas generation cost

The shared atlas raster now skips mathematically zero contributions only
outside the conservative patch radius and reuses exact synchronous seat
origins. Actual Godot 4.6.3 baseline/candidate 2P, 4P, R102 and R218 generated
14 complete image SHA matches (10,012,798 bytes), including original macro,
legal, mature/projected road and actual physical 674-square road masks;
route/curve/map hashes and track counters matched. Base atlas generation
observed 2P 347→301 ms, 4P 835→536 ms, R102 1,550→984 ms, R218
1,538→666 ms across the single shared-host pair; not controlled device
benchmark, whole-scene timing, FPS or raster-rendered evidence. Both actual
runs exited 0. No material resolution or terrain/legal geometry changed.

### Four-player selected production FIFO display

The exact owned/current-visible completed production selection now shows
its genuine native paid FIFO roles as four noninteractive slots inside the
existing selection card, independent of optional Web world-plaque projection.
Empty slots have no texture or implied order. The current head ETA uses
existing native status; display hides on modal/ineligible selection and only
suppresses the selected duplicate world plaque when the real strip fits.
Actual native default 2v2: real barracks placement cost 70 wood, completed
at 241 ticks; actual two mixed paid orders (spear then bow) debited 50 food
and 58 wood in total (155F/120W→105F/62W). The visible selection card then
showed spear, bow, empty, empty, head status 6 seconds/2 of 4; original
128-square spear and genuine 512-square archer portraits retained (not a
claim of all-HD art). Strip 149×29 logical pixels, safe/no visible button
overlap, both existing production controls remained visible. Native pause
hid the strip while the real queue stayed unchanged. Actual native test
exited 0 with no diagnostics. Web/phone sizing and raster not tested.

### Native 1v1 original keep material auxiliaries

The default exact native R83 duel keep now stages six already-included
original 2,048-square Poly Haven CC0 normal/ARM maps for fort stone,
dressed ashlar and timber, one texture per eligible frame after tick 40.
The original 2K diffuse was already used; the prior auxiliary maps were
1,024-square derivatives. Actual native title→1v1: six source maps loaded
on frames 216–221/ticks 40–46; tick 47 all four exact material rows bound
original 2K auxiliaries (7,232 stone, 6,702 dressed ashlar, 228 wood triangles,
14,162 total). The same mesh, pose, UV, material objects, layers, shadows,
8,570-triangle query, 81-cell footprint and native model stayed unchanged.
No R67 house-cache change or iron/dark/lead upgrade claim. Higher-resolution
resident material data increases memory; actual iPhone performance and
raster not tested. Godot 4.6.3 parser and actual native run exited 0.

### Native selected FIFO across all three match sizes

The same real selected production FIFO strip now mounts for exact native
Duel (1v1) and standard R102 (3v3), with the existing corresponding compact
HUD adapters; prior 4P world plaques and private Web/R218 scope unchanged.
Actual native 1v1: normal 70W barracks built at (70,-19), 229 ticks plus 65
ordinary economy ticks; actual paid spear/bow cost 50F58W, bank187F64W→137F6W.
Card [spear128,bow128,empty,empty], head5.9s, actual safe strip149×29 logical;
59 ticks later real spear19 spawned, card became [bow,empty,empty,empty]
with 6.8s remaining; Pause hid the strip without changing queue. Actual
native 3v3: normal barracks built at (58,-137), 218 ticks, matching fees
bank147F112W→97F54W. Card [spear128,bow512,empty,empty], head5.8s; 58 ticks
later real spear60 spawned, same actual bow shift and pause behavior.
Both kept original train controls visible, no overlap; both actual native
runs exited 0. No new charges, production rule, Web/CSS/phone or raster claim.

### Native physical route checks and paid deployment cost

Common open construction, hypothetical preview occupancy and troop
reachability now share an exact synchronous physical flood with current
walkability and current blocker/extra masks, preserving directional
insertion order and the old exceptional-start fallback. The existing
route, contact, resource, ownership, visibility, fee and cancellation
checks remain unchanged. Actual 2P, 4P, R102 and R218 baseline/candidate:
all full reached dictionary SHA/order matched, including hypothetical extra
blocker, blocked/edge starts and the same deployment cache object after
paid changes. Hidden placement was still rejected. Eighteen paid actual
70W barracks completed and eighteen paid 30F20W spears spawned, 530 ticks
per mode; complete final players/people/stocks/sites/blocker/fog/ticks SHA
exactly matched, with 20/40/60/60 actors respectively. Total paid build
operation timings observed 2P157→87ms, 4P501→396ms, R1021158→728ms,
R2181247→729ms. Individual deployment timings varied or regressed in some
modes; no claim that all floods improved, nor FPS, Web or phone speed.
Both corrected real native test runs exited 0. Earlier 190-tick fixture
cap was insufficient for the builder's travel plus construction time;
that initial fixture HOLD was not a product failure or candidate proof.

### Native R102 center scouting within existing guarded second-haul policy

The center's fixed public compass scout now extends at most three straight
adjacent axial cells in the same chosen direction, validating each actual
current-visible/free cell, survey radius and visible-danger bounds. The
existing strict second-haul permission, guard requirement and 130-tick
limit remain unchanged; the earlier proposal to bypass that admission was
rejected after actual HOLD and is not included. Actual prepared paid R102
scenario retained normal barracks70W and center15F25W, four living troops
through two paid 30F20W recruits, and ordinary queued reinforcement fees
to create a real shortage. Baseline same setup delivered only +8F at tick653.
Candidate actual first deposit +8W node62 tick518, 135 ticks earlier; existing
renewal kept the guard while119W<120. Existing lease expired/recalled at
tick650 with second cargo already loaded; guard and lease false then, no
new AI order. The native already-loaded cargo deposited +8F node60 tick653.
This is two genuine deliveries versus one in a prepared model, without
changing resource values, fee, lease duration or R218 behavior. No full
candidate match or Web/phone/raster proof.

### Native Duel authenticated worker geometry and wool

The exact native R62 1v1 route now admits the same authenticated Vinish
original worker detail and 2K Fabric019 source material tranche already
used by R102, separately scoped to real native Duel, with its existing cap,
visibility/LOD and R83 keep-upload frame guard. Native no-flag title→1v1:
tick2 seven ordinary workers/no texture load; tick31 actual three workers
7/4/6 upgraded 5,150→16,816 authored body triangles each, preserving existing
264 native tool triangles, actor/body/skin/rig/pose/selection and actual
Walk/gather_wood clips. Original 2K colour/normal/roughness on 6,132 wool
faces per actor, cap3 and exactly three shared cached texture objects.
Camera away tick32 restored all original bodies; tick48 return re-bound
three using same textures/model. Optional leather, R102, R218 and Web
admission unchanged. Actual native test and parser exit 0; no new device
or raster claim. Vinish CC BY 4.0 existing credit, Fabric019 CC0 original
source-authored PBR, not full-body HD or photo claim.

### Native R102 bounded tactical regroup

The canonical R102 six-player AI now reuses the existing bounded
current-visible tactical regroup only after the opening tick340 gate and
ordinary paid army, preserving priority for home defence, protected
expedition/supply guards and native combat. Existing R218 branch remains
unchanged. Actual paid native scenario: 70W barracks,15F25W claim, two
30F20W paid recruits spawned (four living troops); guard44 at owned center.
At tick541 the six actually visible hostile troops had local strength
6.25 vs 3.0833 for the three mobile allies (ratio2.027), no home threat.
Baseline ordered all three to attack and moved the guard. Candidate used
three distinct safe current-visible native rally goals (2,-4),(2,0),(-2,0),
with 9/12/12 visible path cells. Tick559 all arrived idle, HP66/95/95
unchanged, guard44 remained in place, same bank. Actual R218 regression
retained prior attack goals; existing 4P ranking branch unchanged in source
(not a new 4P runtime regression test). No full candidate match claimed.

### Native four-player movement contention cost

The existing same-owner traffic system now probes a single destination
cell by exact eligible minimum actor ID rather than sorting and building
all owned occupancy for every clear physical step. Full existing occupancy
and bounded replan still apply when genuinely blocked; no hidden/opponent
scan or persistent current-position cache. Actual Godot 4.6.3 baseline and
candidate 4P paid growth: four paid barracks, twenty paid workers, twenty-eight
paid spears; 84 actors, 1,670 ticks, all full model/traffic/throughput checkpoint
SHA identical, 3,864 occupancy probes matched, 20,992 gather steps, 2,280
move steps, 5,530 move blocked, 47 move HOLD and 180 move/558 gather rejoin
counts and traces exact. Observed two untraced movement windows total
3.020→2.777s, traced wave3.056→2.438s; growth phase5.194→5.501s (variable,
slower). One shared-host pair, not universal improvement/FPS/device claim.
Both actual runs exit0. No movement, collision, fog or gameplay changes.

### Native contextual repeated harvest preserves earned work

The exact active 4P player context click can acknowledge an already settled
current-visible owned finite home stock gather with positive native work,
without reissuing the native gather order. Retargeted, interrupted,
path-blocked, delivery, depleted, other roles or other scope use the
original native API. Actual native worker3 harvesting owned wood stock1 at
tick12, identical real projected resource click and target cell(58,-1):
baseline work0.8→0 and actor changed despite identical goal/job/bank/stock;
candidate retained work0.8 and exact entire actor dict, goal/job/bank/stock.
Natural subsequent load8 occurred tick29 and native deposit tick41, cargo
cleared, own deposited0→8 and bank+8, stock140→132. Actual native callback
baseline and candidate exited0 with no diagnostics; not physical phone,
Web or raster proof. View-only idempotent acknowledgment, no reward,
resource or native economy rule change.

### Native R102 fictional siege unit role-aware danger

The canonical six-player AI previously treated an unarmed opposing worker
as immediate siege-crew military danger despite the native handler denying
workers attack commands. Only exact R102's existing close crew-danger hook
now counts current-visible hostile military, not a worker; the actual
native attack, retreat, flag-safety, cost, hit and cooldown mechanics remain.
In a real prepared paid model, ordinary barracks70W, flag15F25W, two ordinary
30F20W recruits, AgeII80F60W30I, farm100W with actual128 crop, AgeIII40I,
workshop100W30I and siege crew45F65W30I produced five living troops.
Tick2033 actual currently-visible enemy keep820HP, crew57(45,-24), enemy
worker10(45,-26) whose native attack was rejected, no visible military within
the immediate radius, secure owned center. Baseline ordered crew retreat.
Candidate issued actual native keep attack, tick2034 HP820→790, cooldown1.5.
When a genuine hostile troop moved to(46,-26), actual tick2064 crew retreated
to center under the unchanged military-danger rule. R218 actual paid test
retained old worker retreat. Original 4P default hook unchanged in source
(not separately retested). Actual baseline/candidate/R218 exit0, not a full
new match or Web/phone/raster result.

### Native 1v1 and standard six-player repeated harvest consistency

The same exact scoped native settled owned visible finite-home-stock
acknowledgment now applies in local Duel and R102 six-player only; original
4P, Web and alternate R218 admissions unchanged. Actual native Duel iron
worker7/stock3 tick29, identical repeat point: old work0.5→0, fixed0.5→0.5
whole actor identical, normal cargo8 tick49 and bank+8 iron deposit tick74.
Actual native R102 wood worker3/stock1 tick9 similarly old work0.5→0,
fixed0.5→0.5 entire actor unchanged, load8 tick29 and real bank+8 wood tick39.
No immediate bank/stock change; original retarget/cancel, ownership,
visibility, fees and AI/model rules remain. All four native paired runs
exit0, no physical phone or raster claim.

### Four-player original pine fallback material refinement

The exact default four-player existing pine fallback now uses the existing
authenticated Poly Haven CC0 pine_tree_01 original 4K-source crop at native
836×1708 pixels and the existing 11-level alpha-aware derived mip chain.
This is a source crop, not a complete 2K/4K texture or enlarged old image.
Independent decode verified all 1,427,888 top-level alpha bytes and 459,281
nonzero-alpha RGBA texels exact; only transparent-edge RGB bleed changed.
Native 4P default title Start tick0 had six own pine originals. Tick1 two
eligible in-camera stocks1/4 (25-cell visible mask, source within native
stock/AABB) bound the mip chain on the same native node/mesh/pose/layers/
shadow; their per-instance non-emissive clone reduced emission0.18→0,
retaining unchanged shared original, 0.19 alpha threshold, filtering and
other shading properties. Cap2, one texture cache. Real camera-away tick3
cleared both overrides; re-entry re-bound, and tick47 one stock promoted
to its existing authored near grove with fallback override cleared first,
the other remaining corrected fallback. Same model/resources and old
R82 authored raster-admission HOLD unchanged. Actual native/parser exit0;
no new raster, GPU mip or iPhone proof, no claim jagged edges are resolved.

### Native current-visible route union cost

The common current-visible repair/approach union now creates each exact
ordered radius offset set once per synchronous call and stamps it from
actual authorized living allied actor/home/active tower centers in the
same prior order. Nothing persists across a call; current and hidden
visibility, model, tower/flag/source gates and order rules unchanged.
Actual 4P77 actors and 6P119 actors after ordinary paid growth and completed
paid watchtower, actual paid outer flag capture plus real scouting changed
current sight. Across opening/developed/explored, 270 actual union queries
per process matched complete dictionary SHA/order/count, actual `_visible`
samples, normal and remote hidden path results, costs and full model SHA.
Observed developed 4P48 queries423→281ms, explored412→214ms; developed
6P72 queries1080→534ms, explored1144→509ms. Initial 4P65→46ms and 6P179→111ms.
One actual shared-host baseline/candidate pair, not measured phone FPS or
universal game performance. Both corrected native processes exit0; initial
harness guessed an outpost `id` field not present and stopped, corrected
index enumeration only, not a game failure or candidate change.

### Four-player pine inheritance integration correction

Canonical check for 0d32c6f failed before real opening checks: the new
four-player R82 member names `R332Pine` and `r332_pine` collided with the
existing six-player R293 child members. The correction renames only the
four-player parent members (`R332FourPine`, `r332_four_pine`) and their
references; reversing the two names exactly restores the prior parent
source. The inherited six-player child member names and implementation
are unchanged. This is a source integration correction, not alpha/texture,
model or gameplay change. The failed canonical run is retained, not rerun.
The corrected exact source passed all four dependent native parser checks
(R82, R293, R46 and R51), and actual isolated default native 4P and R102 6P
opening runs. 4P retained the same authentic pine fallback and camera
retirement/authored promotion behavior. In 6P, parent and child helper
instances were actually distinct; the unused parent helper remained at
compressed stage with zero bound nodes, while the existing child exact
source authentication was ready. Three existing authored workers also
bound, retired and re-bound normally at ticks32/33/45. Both actual runs
exited 0 with no diagnostics, no raster or Web/phone claim.

### Native R102 paid second sustainable farm

The canonical six-player native model already permits two farms, but the
inherited AI visited/staffed only the first. The optional second genuine
paid plot is considered only after prior civic/military/repair decisions,
actual finite visible home food exhaustion, first farm staffed/delivering,
real food need, ordinary reserve, safe current home footprint and native
100W fee. Original R218 behavior remains. In a deliberately prepared paid
native 9-troop/eight-worker AgeII/III model with first farm and market,
natural berries reached [0,0], two first-farm workers produced actual
lifetime crop816; 28 ordinary paid food-to-wood trades prepared the real
shortage, bank176F1121W169I (not spontaneous match). Old 500-tick economy
left one farm. Candidate tick6331 paid100W (1099→999) on a visible native
home footprint(-36,16), builder41; genuine completion and additional farm
worker actual delivered +10 food at tick6582. Food material slots2→4,
wood/iron2/0 unchanged. Actual R218 regression retained one farm and
baseline final bank. All final native model runs exit0. Earlier insufficient
1700-tick depletion fixture HOLD preserved; no grant, full candidate match,
interrupted builder resume, Web/phone or raster proof.

### Native long-distance path request cost

The existing authoritative search scratch now also stamps the current
blocker set under its fresh epoch and uses a flat row-major queue; previous
path ordering, candidate filtering, reflected home tie order, exceptional
fallback and current physical blockers remain. No visibility/path answer
persists across queries. Actual normal paid 4P80 and 6P120 actor models,
1,320 ticks, 80 accepted long move/formation commands and 4,137 actual path
steps (2,006/2,131), 260 local resource/blocked/exceptional path probes,
resource exhaustion reclaimed200/228 cells, epoch rollover, full model and
path ordering SHA exact. Observed actual order batches 4P254→126ms and
6P339→195ms; grown local probes65→41ms and280→154ms. 6P walking tick1081→743ms,
4P2026→1960ms; 4P growth4456→4923ms (slower). Additional scratch at most
908,552 bytes for 337² grid. Actual shared-host pair, not universal speed/FPS
or phone claim. Both real native exit0.

### Native four-player distant-zoom hostile halo distinction

The exact native R51 selected-own-military context now distinguishes a
currently visible legal unoccupied ground click outside the hostile rig's
conservative current projected mesh+gear bounds (with 3-pixel safety
margin) from a genuine enemy hit. Strict direct hits and other/unverified
routes retain the original forgiving behavior; only a visible clean ground
command can decline the old 22-pixel center halo. Actual native zoom63.0849
through ordinary wheel callbacks, tick189, actual two own troops8/9 moved
to(47,14)/(47,16) and visible foe26(53,15), selected via actual rectangle.
Identical click screen(461.7073,467.0650), visible blank cell(53,13), 19.71
logical px from enemy, outside its projected real five-part rig/gear bounds
+3: baseline both erroneously attacked26; candidate both real move with
empty attack and distinct formation goals(54,13),(52,13), eight native path
steps each, same selection/bank/tick. Then direct enemy screen(480.0001,
474.4045) immediately issued both true native attack commands. Both paired
native callback runs exit0. Prior blocked-position fixture and close-zoom
nonblank candidate HOLD not claimed as proven. No GPU pixel, phone or Web
input claim; original combat/formation rules unchanged.

### Native four-player paid building and original archer detail

The actual paid building material path previously hit a native script error
assigning an untyped ternary Array to `Array[String]`. It now builds the same
explicit typed key list without changing keys, model or prices. The R159
original archer cloth path is admitted for exact default native 4P only,
with its existing original source pins/LOD/skin and stage guards; no broader
Web raw-source flags. The final combined native run: real paid70W barracks
completed239 ticks, previously failing R82 now bound actual site3
`AuthenticStoneDrillHall` four existing role slots (Stone592, Stone_Trim408,
Door_Wood202, Tile_Red62 =1,264 triangles), genuine original 512→2048-square
diffuse, 1024-square derived normal/ARM remain, same source mesh/transform;
R82 current errors empty. Real bow20F38W fee bank155/112/56→135/74/56,
70 ticks actual archer40 spawned. Original24-bind/two surfaces tick322,
tick379 three genuine 2K colour/normal/rough maps on exactly793 cloth faces
(522 hood,95 torso,176 trouser), all 5,376 source textured triangles and
three exact LOD partitions retained, same native actor/rig/body/skin/anim/
selection. Camera away381 restores, return392 cached rebind; same model.
Twelve parser/dependent checks and actual final native exit0, no diagnostics.
The earlier actual paid test with the typed Array script error is retained
as an explicit HOLD, not a clean result. No Web/device/new raster claim.

### R102 late ordinary reinforcement after two productive farms

The native troop cap was already14, but inherited normal economy stopped
at field9 even with genuine productive surplus. Exact R102-only subordinate
late reinforcement now allows ordinary paid training up to a bounded target
12 (never above native cap), only after prior doctrine, civic, repair,
worker, siege and second-farm decisions, genuine two completed productive
staffed farms, current safety and real next ordinary+claim+hire reserve.
Actual prepared same native model (normal paid second farm in both variants
isolates the reinforcement; prior normal fee-based market stress deliberate,
not spontaneous match): nine troops, eight workers, two actual farm workers
each, second crop produced and deposited, native cap14, bank232F1029W169I
tick6441. Prior doctrine payment tick6448 and home employment tick6461
unchanged. Baseline400 ticks later field9/empty queue/no additional payment,
bank306F1039W149I. Candidate tick6474 ordinary preferred bow paid20F38W,
182/999/149→162/961/149, queue7s, reserve70F78W. Tick6544 actual bow63 spawned,
field9→10, original native cap14. R218 actual baseline unchanged; all three
native tests exit0. Only 10th real troop proven, not target12 or entire match.

### Native Duel and standard six-player distant hostile context

The exact conservative current-visible blank-ground versus hostile body
hit policy now also applies to native Duel and standard R102 six-player
only; existing 4P, Web and R218 scope unchanged. Actual ordinary position
and box/point callbacks at native zoom58.5788: Duel tick161 legal visible
blank(44,14), 20.6009 logical px outside foe17's current five-part rig bounds
+3px; old selected8/9 attacked17, fixed both move goals(44,14),(43,14),
5/6 actual native steps, direct foe17 still both attack. R102 tick101 blank
(32,-101),13.8972px outside foe35 bounds: old both attack35; fixed actual
move goals(32,-101),(32,-102),8/6 steps; direct foe35 still both attack.
All four actual baseline/candidate native runs exit0/no diagnostics,
selection/bank/tick same at click, original model/combat/formation rules
unchanged. Unknown/occluded/other cases retain the old forgiving behavior.
No physical touch, raster, Web, or phone proof.

### Exact current tactical-map delta updates

The compact realm-style minimap in the exact default four-player and native
R102 six-player scene geometries can use the current DirtySight union's
changed cell list for the same consecutive revision only. A reverse
current-map cell-to-sampled-pixel index updates exact prior RGB bytes using
the original palette and static feature authority; unchanged sampled RGB
skips the texture upload, while marker/camera updates remain ordinary.
Fresh map, initialization, repeated/skipped revision or style mismatch
uses the original full raster. Other modes retain full update path.
Actual Godot 4.6.3 native 3v3 title Start→240 ticks and ordinary scout/retreat
→actual pause/return confirmation→fresh title/4P Start→same real scouting.
Across 108 six and 96 four fog revisions, all actual raw CPU map image bytes
and converted image bytes passed to existing texture upload, current and
explored masks, marker outputs and palette stats exactly matched baseline
and full oracle, including actual new map reset. Total full pixel visits
3,342,336 versus 1,165 changed sampled RGB pixels; 21 unchanged texture
uploads skipped. Observed changed-refresh time 6P4.452→1.569s,
4P3.220→1.222s; all refresh5.254→2.195s and4.257→1.845s. Same native ticks/scout
steps, one shared-host pair. Actual CPU image/texture input, not a new
GPU raster, Web or iPhone FPS result. Both actual native processes exit0,
no diagnostics. No simulation visibility or hidden terrain authority change.

### Native Duel visible idle-worker shortcut

The exact native 1v1 compact HUD now enables its already wired R119 worker
shortcut (previously hidden and disabled) using the existing direct current
visible ownership/screen eligibility, idle-first cycle and modal gates.
Original Web hidden behavior and 4P/6P controls unchanged. Actual native
Duel title: baseline button had one callback but hidden/disabled. Candidate
same real button visible/enabled 54×71 logical pixels at (513,16), enclosed
safe932×932, no overlap with other main controls or layout HOLD. Real ordinary
moves placed workers3/4 at(58,-7)/(56,-5), actually idle; eligible idle[3,4],
busy[5,6,7]. Three actual button presses selected3,4,3; entire actor dicts,
bank and tick unchanged. Actual pause blocked scope and eligible count0,
selection unchanged. Both actual native runs exit0, no diagnostics; not
physical iPhone/CSS/raster proof, no payment or world order changed.

### R102 late timber shortage native market recovery

The existing early forestry planner rejects field≥9 before market recovery;
exact R102 late ordinary reinforcement can now use the same real native
market FIFO to recover wood only when the established two productive farms,
current visible actual timber/cargo deficit, earlier mandatory/civic/repair/
siege/counter/expedition priorities and ordinary+claim+hire reserve allow.
No broad expansion of old forestry and no new stock/capacity/fee rule.
Actual prepared normal paid field9/eight-worker army, two productive farms
(crop1096, second produced288), all six finite home woods naturally
exhausted[0,0,0,0,0,0], actual timber home/neutral/cargo zero; seven normal
paid wood→iron trades prepared real shortage, bank1576F41W274I. Baseline
400-tick actual economy field9 left41W and empty FIFO. Candidate inherited
gate logged ordinary cap/visible counter at tick6097; lower-priority exact
native action queued40I→60W, iron274→234 and wood41 unchanged initially.
Reserve target70F78W, busy duplicate transaction rejected; tick6176 after
79 ticks still41W, tick6177 native actual deposit60W→101 and FIFO empty.
R218 actual same prepared old result41W/empty FIFO. Three model tests exit0;
no new timber employment slots or extra troop/whole spontaneous match claim.

### Exact paid native four-player barracks original material auxiliaries

The actual default native R82 paid barracks already binds original 2K
colour maps on the four authenticated authored roles. It can now stage
all eight matching already-canonical original 2K normal/ARM maps for
stone, dressed ashlar, timber and roof slate instead of 1K derivatives.
Only exact current in-camera visible/free-standing paid sites with the
existing 21-cell footprint gate; isolated per-site material clones retain
the original shared cache, same mesh/pose/UV/layers/shadow and old fallback.
Reuse exact existing castle/dressed source texture objects for four maps;
only four new uploads across frames141–144/ticks307–311, cap2 current sites.
Real 4P worker1 paid70W at(72,-21), barracks site3 completed239 ticks;
actual tick312 four role materials across1,264 triangles bound all eight
original 2K auxiliaries, same original mesh/pose/material base cache in
all four. Real camera away tick314 restored all four base materials with
zero current detailed site; return tick326 rebound using same four-upload
cache and model. Source maps CC0 original, no new asset files or upscale.
Native dependent parser and actual proof exit0; no raster/GPU/Web/phone
performance claim, no claim all building materials are 2K.

### Native current-visibility stamp update processing

DirtySight now computes each exact ordered radius offset template once per
synchronous `apply`, preserving original edge clipping and source ordering.
A cleared packed scratch mark array retains exact first-touched index order
rather than repeatedly hashing the same cells; it is cleared before every
return/reset and stores no persistent sight or path answer. Real native
R102 title Start→240 normal scout/retreat ticks→actual pause/Return→fresh 4P
Start→240 ticks. Across both, 460 actual changed-source applies, 204 genuine
union revisions, 6,264 actual changed cells; a test-only original shadow
ran on the same actual source sequence. Every return/coverage/stamp/current/
explored/pixels/revision/ordered changed_indices and scratch-clear state
exact, zero mismatch. Full raw and converted minimap CPU oracle, marker and
palette stats also exact to prior actual run. Same-sequence observed per-call
aggregate original/candidate 6P1,022→635ms,4P927→594ms; max113,569-byte marks.
Corrected private-env actual run exit0/no diagnostics; earlier pre-title
launch failed because runtime HOME/XDG were not writable, not product proof.
No iPhone/FPS or GPU raster claim; no hidden visibility or gameplay change.

### Native R102 paid home facility defense outside entry circle

A genuinely completed paid owned home facility can lie outside the old
native AI entry-threat radius14. Exact standard R102 now also recognizes a
current-visible hostile military actor actually in native attack range of
such a current-visible owned home facility, with original entry-threat
priority and protected expedition/supply guard exclusion unchanged.
Actual normal paid native barracks70W at(-72,46), entry distance27,
full home footprint visible; paid center flag15F25W guard44. Tick442 real
visible enemy17 at(-69,43), entry distance24, native barracks damage220→208.
Old home danger=false/defender=-1; candidate detects danger and real defender45
issues native attack, tick443 enemy95→70.3HP, bank/guard44 at center unchanged.
Actual raider later moved to(-69,35), still live/visible outside actual
facility range; tick455 threat cleared. Actual near-entry regression:
raider walked to distance4, tick497 original castle_home_defend invoked,
defender45 attacks17, guard44 unchanged. Actual R218 old remote behavior
preserved. Four native fixture runs exit0; no model/combat/fee/fog change,
no hidden target mode read or full match claim.

### Native four-player paid houses original timber and ashlar detail

The existing exact paid R109 Warden Tevy house now shares the already
verified matching original 2K timber/ashlar normal and ARM maps on six
role materials (1,088 timber +114 dressed stone =1,202 triangles); prior
2K diffuse retained, old auxiliary derivatives replaced only in the exact
current visible paid 9-cell site. Existing thatch and daub/plaster remain
unchanged, the latter with no matching full original available; no full
house 2K claim or upscale. True 4P paid45W house worker1 at(70,-22) site3
completed169 ticks. Actual tick242 six exact material rows original2K
aux on same mesh/pose/UV/layers/shadow/base cache, two new texture uploads
frames126–127/ticks240–241; existing shared actual source retained. Real
camera leave tick243 restored all six base materials, zero bound site;
return256 re-bound from same two-upload cache/model. Thatch/daub remained
same existing material. Actual native parser/paid proof exit0, no raster,
Web/phone or whole house HD performance claim. Cap2 current house sites,
no new asset bytes or license change.

### Native one-touch on-screen military group selection

The exact default R51 four-player and standard native R102 six-player
compact HUD now provides a separate real army shortcut beside the existing
worker shortcut, using existing authored 512-square archer icon. It selects
only current visible, projected non-UI, living own military troops (up to
existing native selection bound) through the ordinary local group selection
state, without issuing movement, payment or camera changes. Actual old
native 4P/R102 had seven own workers and two current visible military8/9,
worker button but no army button. Candidate actual safe nonoverlapping
54×71 logical button at(588,16)/(598,16), both initially8/9; after normal
camera pan offscreen9/8 excluded, selected8/9 respectively. Full camera
restore, 4P real blank(68,-20) ordered distinct goals(68,-21)/(68,-19),
33/16 steps; R102 blank(55,-135) goals(55,-136)/(55,-135),22/29 steps; both
actually moved over ten ticks. Actual armed barracks disabled shortcut with
zero eligible, no bank/site/selection mutation, ordinary unpaid cancel and
real pause blocked. Initial select preserved full actor/model/bank/tick/
camera. Native 4P fixture initially did not wait for ordinary deck refresh;
corrected harness used same source and existing refresh, both final native
proofs exit0. Web, Duel, R218 and existing direct touch/box/pan unchanged.
No device CSS/physical touch or raster claim.

### Native current-known 4P squad formation route planning efficiency

The exact R66 4P formation uses a synchronous packed current-known search
instead of repeated Dictionary traversal, with the same per-actor bounded
BFS, rotated directions, first preferred/fallback/order and native `_free`
physical checks only for authorized known cells. No hidden terrain access,
no cache across commands. Actual R51 default native title Start, four
normal paid barracks, six normal recruit/worker waves: 80 live actors and
eight actual own troops. Eight separate genuine current-visible formation
plans had entire original/candidate SHA exact, 64 paths and 3,480 steps,
model unchanged during planning. Actual candidate issued native installer
with matching baseline goals/path/pace for all eight; all actually moved
within 45 ticks, costs unchanged, unknown-anchor fallback exact. Observed
plan time aggregate626.5→380.5ms (-39.3%), each70.7–96.3→43.6–60.3ms on one
shared cloud model. Scratch per command about594KB, no unrelated/R102/legacy
route or authority change. Original pure planner compared on same model;
no separate original full runtime, Web/iPhone/FPS/raster claim. Actual test
exit0/no diagnostics.

### Default native 4P original animated cavalry geometry

The exact no-flag default native four-player route now admits the existing
R366 authenticated four-source pack and R219 rider/socket guard for the
original continuous horse body, without broadening the existing Web,
R218/six or optional tack/rider detail flags. Actual native no-flag title→
paid84W stable site3 [72,-21] completed279 ticks; true horse43F12W15I
bank163/122/72→120/110/57,90 ticks actor40 born. Tick381 original separate
16 native mount parts and base coat774 tris, no optional source auth.
Tick406 authenticated all four exact native source files, continuous authored
horse10,444 triangles including8,808 coat, three original2048-square PBR
maps, Mesh2Motion CC0 56-bind rig, actual Idle. Original16 parts retained
hidden unchanged, same authoritative actor/body/rider/grip/lance/selection.
Normal native move (72,-18)→(67,-23) produced actual next cell(72,-17) with
actual source Walk and measured saddle/native rider gap0.006589m under0.055m
limit. Camera away408 restored all16 original exact parts, return409 cached
original model rebind, no repeat auth/new model. Original authored PBR not
photographic; human rider/tack unchanged, no full cavalry HD or gait
pixel equivalence claim. Five relevant parser checks and real native run
exit0/no diagnostics. No device/GPU/Web/raster proof.

### Native R102 own productive supply anchor preference

When choosing a new or unsecured supply anchor, exact native R102 can
prefer an already legitimately owned, current-visible secure resource flag
with actual visible needed finite stock and an eligible physically present
real defender rather than a closer teammate-owned flag that this seat
cannot gather. Original active secure allied guard, expedition and home
priority retained; no hidden stock access or forced switch.
Actual normal paid mixed five-troop AgeIII farm/market model, owned center
claim15F25W and real teammate5 paid flag5(0,90), current guard45 at center;
visible own wood62=130, bank55W<120. Baseline tick1874 selects ally flag5
with guard44 and ordinary four-troop assault sends guard45 to(44,-25),
35 ticks later actual(21,-2) and center guard false. Candidate assigns
own center existing guard45; ordinary assault uses other four, guard remains
(0,0). Genuine worker37 departs tick1909, current-visible exploration and
wood62 gather tick2041, actual +8W deposit tick2104, guard remains center.
Separate actual existing secure allied flag regression: while own wood
was hidden tick1794 establishes valid ally flag5/guard44; later real own
stock revelation and shortage tick1942 does not switch that secure guard.
Actual R218 unchanged ally flag5/old assault. Four native tests exit0;
no new prices/rules/hidden target or full spontaneous match claim.

### Native Duel on-screen military shortcut

Exact native 1v1 now uses the previously verified shared R70 visible own
military selection shortcut and a held-button no-reflow guard. Prior 1v1
had worker shortcut but no army button; candidate actual safe54×71 logical
rect(572,16), original512 archer portrait, no main-control overlap. Real
initial troops8/9 both selected; camera pan offscreen8 excludes it and selects
only9, actor/bank/tick/camera unchanged by selection. Normal full group
restore and blank point(70,-19) sends real distinct formation goals(70,-20)
and(70,-19), 34 steps each, both actually moved in ten ticks. Actual worker
shortcut retained, worker4 selected, true original barracks control armed
placement, army button disabled with zero eligible, same bank/sites/selection;
normal cancel unpaid, real pause blocks. Both baseline/candidate native
callback tests exit0/no diagnostics. 4P/R102/Web/R218 unchanged, no phone,
CSS/physical touch or raster claim.

### Native R102 actual escort readiness before siege infrastructure

The inherited fictional siege infrastructure policy considered a visible
nearby supply guard ready even while that guard had a genuine native order
to leave. Exact R102 now uses the existing authenticated guard-eligibility
predicate before that optional workshop reserve/purchase, preserving other
military/economic priorities and native fees/caps. Real normal paid AgeIII
five mixed troops/eight workers, owned center, tick1423 guard45 at(0,0) had
actual accepted move to(0,-10) and guard eligibility false. Old still paid
100W30I workshop (193F106W154I→193F6W124I); candidate deferred false escort
and retained actual ordinary paid bow20F38W (173F68W154I), no workshop.
Real guard arrived(0,-10), center no longer visible; after actual return to
(0,0), tick1558 candidate normal economy paid workshop100W30I
(205F100W170I→205F0W140I), completed tick1844 at210HP. R218 actual retained
old payment. Three native model tests exit0; no resource grant, prices,
combat, mixed army or full-match claim.

### Default native 4P authentic spear body semantic roles

The exact default no-flag native R51 route now admits the already licensed
Vinish CC BY4 authored spear body source role stages, with existing source
pins, exact geometry/UV/rig/material gates, staged uploads and per-instance
admission. No broader Web/R218/other six private flags. Actual normal
native title→70W barracks completion239 ticks, real spear30F20W bank
155/112/56→125/92/56, actual actor40 born after60 ticks. At tick311 the
current old two-slot body was selected through native point; tick376 seven
actual authored material roles with5,333 body triangles matched
747/544/349/672/454/1840/727. Exactly4,042 semantic faces use genuine original
2K material maps: leather349, chainmail672, woven454, helmet1840, stitched727.
Remaining1,291 original512 and native736 hands/props preserved, not entire
body HD. Thirteen unique 2K textures (3 leather,3 mail,3 wool,4 helmet,
stitched reuses wool), six exact native raw source authorizations; no upscale,
new assets or license change. Same actor/rig/skin/animation/shield/selection;
real camera away378 restored original mesh, back390 re-bound cached source,
same model. Actual paid native test exit0 no diagnostics; source role
material binding, not a GPU screenshot, Web/phone test or FPS claim.

### Native R102 local paid production-hall siege

Exact R102 previously sent a paid ram crew to pursue an enemy worker
instead of attacking an already visible production hall in native attack
range. Optional stationary hall siege now requires real current-visible
completed hostile barracks/stable footprint, mixed local safe escort, secure
owned/allied supply guard, no visible keep, nearby tower/counter or military
danger, with no route movement. A tracked exact hall order is stopped on
loss of eligibility; ordinary priorities resume. Native damage, visibility,
payment and unit rules are not changed.
Actual normal paid crew57 plus mixed escort3 and enemy paid70W barracks
site3(68,-21), completed220HP; tick2298 crew(68,-18), hostile keep hidden
22 tiles from hall. Baseline attacked builder10, hall stayed220 after10
ticks; candidate tick2299 native hit220→190HP then subsequent hits to130HP.
At tick2339 actual visible hostile17 enters danger; candidate cancels only
tracked hall attack, further20 ticks hall remains130, own guard44 still
at center. Corrected baseline, candidate and R218 actual exit0. Initial
baseline fixture expected scout but observed builder attack, original HOLD
retained. Transient order state like existing counters; save/restore, complete
natural match, hall destruction, Web/iPhone not tested.

### Native 4P central slate roof original auxiliary maps

Exact default R51/R95/R194 central 94-triangle pitched roof uses the
existing licensed Poly Haven CC0 Roof Slates02 photograph and shared R82
original 2048 normal and ARM maps in place of 1024 derivatives.
Actual native Start tick43 original 2048 diffuse/1024 normal/1024 ARM;
two original auxiliary uploads in separate frames61/62 (ticks56/57),
tick58 exact same original shader, diffuse, mesh/pose/shadow/geometry and
projected UV repeat .55 now bind 2048/2048/2048 with native mipmaps.
Original normal SHA 4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e;
ARM SHA 2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193.
Camera away current receipt false; camera back same shader/mesh, cached
two uploads, tick/bank unchanged. Existing main geometry and query retained,
unchanged paid hall counters, no added asset. Corrected real native harness
exit0 with no diagnostics; initial fixture typed parse error retained.
Not entire castle HD, GPU raster, Web or mobile performance proof.

### Native 4P actual paid forge original 2K auxiliaries

Existing licensed Tevy CC0 Smithy mesh keeps all original model and gameplay
authority. True original CC0 timber/dressed/stone 2048 normal/ARM (six
uploads, shared R82 exact keys) replace five visible original role groups
with 1K derived auxiliaries, while existing 2K diffuse remains. Native
opening: normal paid barracks70W tick0, AgeII80F60W30I tick208, farm100W
tick388, real crop24 delivery, guild40I tick880, forge100W30I tick1120
from203F216W114I to203F116W84I, site2(59,-18), builder3, 329 ticks and
21 footprint cells. Tick1450 visible original ten material slots; tick1480
21-node genuine author mesh9334 tris, 5934 wood/dressed/stone tris
(4708oak+356plank+520wood+96dressed+254stone) exact original2048 color,
normal and ARM. Actual uploads frames25,26,28,29,31,32 shared; daub280 and
shingle352 kept their 1K auxiliaries, other props retained. Original hidden
mesh, site/model/query/fit unchanged. No new assets or prices. Native
actual exit0/no diagnostics and12 dependent parsers PASS; not all forge
HD, no GPU raster/Web/iPhone or FPS claim. R82 counts only each actual
paid architecture consumer; roof and forge have distinct receipts.

### Native 1v1 / standard 6P direct production rally

Exact native Duel and default R102 now use the existing guarded blank
visible/legal-ground dispatch after selecting a completed owned production
hall. No extra command selection, no payment/set-rally rule changes.
Duel actual70W hall1(70,-19), paid30F20W spear: tick305 direct ground
(63,-12) formerly deselected hall, no rally, paid spear20 idle. New selected
hall1 and exact queue/site/bank/actors/tick remain unchanged except rally;
existing actual marker bound, paid spawn follows native11-step path and
arrives(63,-12) in16ticks. R102 actual70W hall5(58,-137), paid spear60,
direct visible blank(65,-142) formerly deselects and paid spear idles;
candidate keeps hall5 and rally, native10-step move arrives in15ticks.
This is a fog-edge rally with two of four projection corners hidden,
so the existing full-marker fog rule correctly hides the marker. All four
final actual native logs exit0/no diagnostics; initial six fixture assumed
marker visible, corrected assertion only and preserved original log.
No cross-run identical tick assertion (ordinary frames differ by one).
Web/R218/4P explicit rally/model payments/fog unchanged; no device or
rendered pixels claim.

### Native 2/4/6P two-finger zoom anchor

The shared real gesture camera result now includes previous and current
two-finger centroids. Exact R51/R62/R46 view routes preserve ground under
the old centroid at the new centroid after native scale and bounded pan.
Matched actual native 4P title Start and ScreenTouch/ScreenDrag callbacks
in 1168x540 logical landscape: identical start camera/focus/world/finger
positions, zoom25→15.217391, stationary off-center centroid735.84,216,
old final ground drift2.919253m → corrected0.00001014m
(midpoint1.9140005→0.00001775m). Native 1v1 and default R102 six corrected
final error exactly zero. Pure two-finger pan held zoom and moved focus
~1.3764m, 4P anchor error0.00000286m, 2/6 zero. Minimum zoom clamp12.0
4P error0.00000954m, 2/6 zero. Real actor/site/bank/tick/fog/selection
unchanged; gestures clear, selection rectangle hidden. Five actual native
tests exit0. These are actual native callback inputs, not physical iPhone
or OS/browser events; matching script routes also include admitted Web
and R218, whose runtime is unverified. Other script paths retain original
center-based zoom. No map boundary clipping or gameplay authority change.

### 1v1 home gather approach reservation and map-family audit

Actual exact Duel opening had two food workers targeting the same
persistent home stock cell. Reserve only live own working/seeking peer
goals for a conflicting ordinary home stock gather; choose true free
native approaches by path length and mirrored local-frame tie-break.
No extra search if no peers; no stock/fee/occupancy/speed/save identity
change. Only fresh exact 197x197 Duel scope (not 4/6P, farm, woodlot or
satellite fields). Actual 250 ticks: identical paired deposit events
and cumulative64F48W48I per side, one first full food deposit +4 ticks;
stationary same-stock overlap72 ticks/seat→0, total overlapping
cell-ticks257/266→45/82. Not universal hard traffic.
2/4/6 and legacy R218 static deterministic actual map audit byte-identical:
each seat start115F110W24I, home660F840W240I; nearest enemy entry124/132/90
cells, nearest neutral food/wood/iron 58/62/58,48/52/62,35/35/35.
Per-seat home free cells2482/2546/3065; raw footprint-legal house centers
over15 cells away1305/1375/1687 (not all actual placement checked).
Duel native scout/worker paths79/72 cells, paid claim15F25W,
finite primary wood depleted16 in90 ticks, satellite wood and food
ordinary deposits3x8W/2x8F; real forward house(-7,20) outside original
survey paid45W and finished tick590. Actual expansion and neutral gather
records identical before/after. Native controlled model, no bot orders
injected; no browser/phone/GPU raster or all-match claim.

### Default native R102 six home iron stock art

Existing same-authored Boulder01 authenticated CC0 material role was
previously available only in flagged R218. Exact no-flag native default
R102 now admits the original iron appearance for its two exact owned
stocks, preserving all placement/ownership/current visibility gates.
Actual title 6P Start, stocks2(27,-107)19 cells and3(66,-127)7 cells:
original 512 diffuse/normal/ARM replaced at ticks43/44 using three shared
mipmapped objects (original2048 diffuse,1024 normal/ARM; not all2K).
Same 2040-triangle authored UV mesh, pose, collision, layer, shadows,
stock endpoints. Actual full geometry array SHA
f8d9749133e18b2377b4a87ddd6430c37bbdabe57302b94309110705271e87cf
same; 76.96x84.29 /97.94x97.16 logical pixel projected bounds.
Both camera-away restores original material, camera return same cached
replacement, no new source read, model tick, resource or collision change.
Actual native exit0, no diagnostics; existing R218 flag and Web gate
unchanged in source, not retested. No new assets, upscale, GPU screenshot,
Web or physical phone performance claim.

### Native 4P blocked facility repair contact

When the chosen repair contact is actually occupied by a living own actor,
the existing hard traffic fence correctly prevents overlap, but repair
previously held this original contact indefinitely. Exact R76/R50 now
retargets another native current-visible free perimeter contact through
the existing bounded traffic search, without moving the blocker or
changing costs, reservation, repair interval, target HP or route authority.
Actual normal70W barracks site0(64,10), enemy26 native hit220→208HP then
withdrew, worker1 repair at tick473 chose(63,6) occupied by own troop8.
32 valid visible contacts; old after240ticks held at(63,5), attempts4,
209wait and no payment/heal. Candidate original same native paid scenario
alternate(64,6), tick532 native2W→8HP (208→216). Real R106 save_model
217,668B at tick532 restored actual worker/building; original and restored
model both advanced30ticks, actual final1W→4HP at562, HP220, worker idle,
same bank and guard8 still(63,6). Three bounded actual model runs exit0.
No new fee/HP/time rule, no graphical session/save UI or Web/iPhone claim.

### Duel formation free-ground destination reservation

Exact fresh-only native 1v1 pure military known-ground dispatch opts into
the existing R66 atomic visible formation planner; reserved own actor
cells cannot become destination slots. Real paid45W house(53,-6)
completed and nonselected worker physically moved to(51,-14); actual
group move to free(51,-13) original spear goal(51,-14), bow(51,-13),
one arrival overlap. Same native paid model candidate helper chooses
(51,-13) and(51,-12), path lengths15/25→14/24, both arrived, overlap0.
Blocked paid house anchor rejected atomically with prior orders preserved,
unknown/mixed/no-opt-in fallback original. Existing actual 4P default
two-soldier plan/path/arrival log byte-identical. Actual baseline Duel
view group_move against real model; candidate native planner real model
and parsed exact view integration, not mounted view UI regression.
No universal path collision avoidance, Web/iPhone or screenshots claim.

### Cross-HUD multitouch command cancellation

Actual native full viewport GUI dispatch exposed a command leak: world
finger starts on map(78,5), second finger down on consuming real resource
HUD ledger, then both release. Old world gesture never sees second press,
actor1 unexpectedly abandons gather and receives a23-cell native move.
Exact R51/R62/R46 raw touch lifecycle now observes real finger IDs before
GUI dispatch (does not consume GUI events). More than one raw finger cancels
single world command and clears preview/box, while two-world camera gestures
still work. Raw state clears on app focus-out/background and explicit pause;
physical platform focus events not tested.
Actual 4/2/R1026 full root.push_input world-first and HUD-first sequences
keep real gather goal and actor/people/sites/bank/fog/tick/selection
unchanged; raw and world IDs clear. Pure two-world pinch19.5→15.042
works, 4P ordinary single tap actual native move(79,5). Actual armed
barracks ordinary control: mixed touch no order/payment, pending remains;
same free(56,-21) one normal touch creates site0/builder1 and charges
115F110W24I→115F40W24I exactly once, raw/world empty and pending clears.
All four candidate native tests exit0; no actual OS/device event, GPU
raster or Web/iPhone. Matching view scripts all OS including reachable
Web/R218 untested; other view paths retain original gesture behavior.

### Default native six-player authentic spear role art

Exact R102 no-flag native source admission uses the six existing
authenticated 4P role-art GLB/atlas sources, not R218's distinct old
base model; provider remains six-specific. Actual strict first attempt
verified paid unit but held when source differed, preserved; corrected
exact source proof exit0. Genuine70W barracks site5(58,-137) builder1,
218ticks; 30F20W spear bank147/112/64→117/92/64, actor60 after60ticks.
Tick290 original visible two-slot role-art, selected actor60 via actual
point. Tick330 seven material groups5333 original authored triangles,
4042 genuine2K role faces (349 leather/672 chainmail/454 woven/1840 helmet/
727 stitched), remaining1291 original512 and736 native props/hands.
13 distinct original source maps, six exact source auth, same rig,
skin, animation, shield, selection, per-role cap2. Camera off331 restores
old source, return347 cached same model. 5 direct dependencies parser
clean and native actual no diagnostics. No new art/license, existing
4P/R218/private flag/Web admissions retained in source, not all rerun.
No raster, Web/iPhone, FPS or entire unit HD claim.

### 4P native on-hold construction footprint preview

Exact native default R51 actual armed single raw/world finger preview projects
the native known-current footprint cells. Amber means locally clear only,
not a legal or paid commitment; red only known visible obstacles/road.
Full current footprint gate; no hidden information, no fee/order on down.
Composed with exact cross-HUD cancellation. Matched actual native title,
worker1 and armed barracks bank115/110/24: same road cell(69,-21) old
no ink, new21 projected Node2D cells and exactly3 red road cells, no
model/actor/tick mutation; actual release rejected unpaid. Same free
(72,-21) old none, new21 amber local only polygons, zero known blockers.
Drag, pinch21→16.15385, raw world+HUD second touch, partial fog(71,-22),
canceled and paused states all hide footprint unpaid. Final same legitimate
release actual site3→4 builder1 at72,-21, bank115/110/24→115/40/24,
one native70W charge only, preview disappears. Both baseline & composed
actual exit0/no diagnostics; native geometry proof, not GPU/iPhone/Web.

Follow-up mounted Duel formation: actual default title→1v1 Start, real
worker 32-cell route to(44,-19) tick182, native projected box selected
exactly[8,9]; click ground(44,-18), mounted group_move installs the exact
expected R66 shared-march goals(45,-18)/(43,-18), both actually arrive
tick382 with guard unchanged. First mounted fixture did not complete the
extra paid-house prerequisite (already tested in native model); lean
actual mounted fixture passes, no source change or physical phone claim.

### 4P native actual productive estate and paid population growth

Exact R50 4P census already counts managed farm workers as active/total
slots but not in food material classification. Authenticated productive
owned paid farm and distinct present/current-visible legal contacts now
contribute only allocated material food slots, capped by managed count
and actual farm capacity; no additional total/population cap, economy
or fees. Actual ordinary paid barracks70W, AgeII and farm100W,
eighth worker35F15W and two ordinary military; home berries250/290→0/26
(below native32 stock slot threshold), delivered crop152, eight active
workers including two genuine paid farm workers. At tick2219 legacy
material slots[0,8,2] total12, bank712/159/162, reserve45/45/0,
no normal hire. Candidate just food slots[2,8,2], all other census
fields identical, genuine growth callback pays35F15W to677/144/162,
native ninth worker40 appears tick2340; reserve retained. Actual R102
and R218 model census at ticks0/100, all six seats, old/base candidate
and inherited R135 all equal (24 cases). Four actual model runs exit0.
Controlled normal paid preparation of seat0, not whole natural AI match,
no new Web/raster/phone/save test.

Combined exact R102 ore/spear material source-cadence coordination: both
stages now consult each other's actual frame mark (ore also checks horse
mark), only default native R102 branch. Actual paid spear with the two
reciprocal guards: tick287 original,319 all seven authored role materials,
321 restore,333 cached rebind; real map pan brings own iron3 into exact
current view, authentic 2048/1024/1024 binding. Observed ore frames
12,85,86,87 and spear frames37–50,53–60,83 had zero overlap; both actual
operations verified, not every possible contention. Combined candidate
horse source was present but no horse paid/staged in this particular
fixture. Native actual exit0/no diagnostics, no raster/device.

### Orientation change cancels old world touch

Canonical direct scenes do not suspend portrait by default. Actual 4P
root viewport resize844x390→390x844→844x390, logical1168x540→960x2077
→1168x540, while selected gather worker map touch is held: old release
after resize unexpectedly issues native 23-cell move to(78,5).
Corrected exact R51/R62/R46 raw handler installs viewport size callback
on first actual raw touch, clears world gesture/preview/selection box
on resize, retains physical raw IDs until UP. Ordinary model and camera
policy unchanged. Actual old stale UP leaves actor1 gather(57,7),
all native model/bank/site/fog/tick/selection state exact, new single
tap correctly moves to(78,5). Combined actual same R51 21-cell unpaid
barracks ink at(71,-21) vanishes on resize/return; raw1/world0 until
stale release, no payment, fresh same site single release exactly70W
(bank115/110/24→115/40/24; site3→4 builder1). All corrected actual native
exit0. First viewport connection in inherited base _ready unreachable,
held fixture replaced by correct first touch hook. Route-specific
including reachable Web/R218, actual corrected and composed 4P only,
other modes/physical iPhone/CSS/GPU raster unverified.

### Default native R102 original authored horse

Exact no-flag R102 six-player native cavalry admits existing licensed
Mesh2Motion CC0 genuine continuous horse, exact source and per-frame
gates including reciprocal ore/spear staging. Actual title Start,
paid84W stable site5(58,-137) builder1 completes256ticks; ordinary
43F12W15I horse bank155/106/72→112/94/57, actor64 after90ticks.
Tick356 original16 visible procedural parts/coat774 tris. Tick372
4 exact source auth, 10,444 author mesh triangles, 56 bone binds,
8,808 coat faces true original2K color/normal/rough-metal. Same native
actor/body/rider/grip/lance/selection; original16 hidden same original
mesh and pose, source Idle saddle gap0. Native move56,-133→55,-137,
next actual cell55,-133, source Walk, native rider/socket gap0.00364876m
under0.055m. Camera away373 original16 restored, return374 cached
same model and four auth. Actual native exit0, five direct parser
checks clean, same combined R130/R350 source. No claim for human rider,
tack, all unit HD, Web/raster/phone performance.

### Native 4P inactive enemy strategic contacts

Exact R50 native AI now excludes historical positive-HP actors from
defeated factions in strategic threat/supply checks after current
visibility, consistent with native ordinary live-owner military logic.
Actual normal paid70W barracks, paid spear/bow, owned flag1;
enemy seat2 troop26/27 in visible home/flag were live threats before
elimination. Actual attackers destroy keep2 820→0 tick1408, enemy3
remains alive820 HP, match winner=-1, historical troop HP95/66 persists
and ordinary native visible force0. Old home emergency true,
secure flag false and military1, spends30F20W unnecessary spear.
Candidate home false, flag true, military0; actual AI seat1 normal
AgeII fee80F60W30I bank298/237/224→218/177/194, actual age2 tick1589,
guard stays(36,36). Both actual native tests exit0; shared extra
armour/siege force/keep-defender filter static not separately exercised.
Exact R50 only, legacy/six excluded in source but not retested. No
historical actor deletion, fee/cost/combat or full natural match claim.

### Duel AI assault frontage and actual full-match convergence

Exact fresh 1v1 bot post-native accepted attack on a currently visible
hostile keep: while approaching and not in native attack range, reuse
existing bounded R351 current-visible alternate frontage to avoid
duplicate approach contacts. Preserve target, actor, range, damage,
cooldown, fee and existing active hits; no general route collision claim.
Actual identical full seed2 idle-human native match audit: samples every
300ticks through1800 byte-identical, bot claims all3 flags by300, AgeII
600, paid farm1200, AgeIII1800, siege workshop by end. Old tick2100 four
spears overlap(59,5) and two bows(57,3); candidate six actual separate
positions(60,5),(61,5),(62,5),(59,5),(57,4),(57,3). Active keep-attack
overlap actor-ticks1103→14 (-98.7%), four actual legal route detours
tick1912. Native bot conquest win tick2187→2189, +0.2 simulation sec,
same final bank220F9W134I/deposits440F520W240I, 8 workers/7 troops,
three flags and ages/farm/workshop. Peak transient approach overlap
still4; complete observed idle-human seed only, not general match
balance, device or visual render.

### Default native R102 authentic archer cloth

Exact no-flag six-player R102 uses new separate existing R159 stage
after earlier six art without changing legacy/Web flags. True native70W
barracks site5(58,-137) builder1, 218 ticks, ordinary20F38W archer
bank147/112/64→127/74/64 actor60 after70ticks. Tick299 exact original
role-art GLB two slots with24 binds; tick355 authenticated original
mesh5376 textured triangles with793 cloth faces (522 hood/95 torso/
176 trouser), 3 existing exact LOD partitions bind original 2048²
Fabric019 Color/NormalGL/Roughness. All three actual exact R316 original
wool texture objects reused (zero new archer texture uploads), unchanged
actor/body/rig/skin/animation/selection/UV0. Original 1024 atlas for
noncloth roles retained. Actual stage frame150 vs worker149, forest26,
ore12, spear/horse absent; reciprocal ore guard prevents same frame
when active. Camera off357 original restore, return368 cache same model.
13/13 dependencies plus actual exit0 clean. Proof with exact staged
R219 horse source present, not paid horse in this fixture. No new asset,
not full unit HD, GPU/raster/iPhone/Web unverified.

### Exact native 4P ordinary construction after enemy elimination

Native keeps defeated historical actor IDs/HP/positions in model records
but old ordinary construction treated their positive HP as occupied ground.
New shared predicate default unchanged, exact R50 ordinary non-storehouse
build only excludes inactive owners. Exact R51 preview uses same predicate;
its native current-visible lazy actor lifecycle retires eliminated actor
views (other models/Web unchanged), no record deletion or hidden read.
Actual controlled native movement: living enemy troop26 HP95 on visible
house plot(53,-22) rejects placement unpaid. Our actual spear8/9 walked
to keep(-72,0), native attack tick427→1248 destroyed820→0, match continues.
Old historical actor remains actual visible Node3D at same plot; real
housing button/9 polygons show1 red occupied, release rejects unpaid.
Candidate retains same HP95/pos, current sight true, no actual unit node.
Actual live own worker1 still blocks after defeat; then moves to(46,-29).
New housing button/down on53,-22 yields nine locally-clear polys,
zero blockers/no model mutation; genuine release only45W bank491/430/232
→491/385/232, sites2→3, builder1, same center, completes138ticks.
Both mounted and model paired tests exit0/no errors, exact four source
parsers clean. Combined shared base has independently tested orientation
fix plus disjoint visual hunk; combined parser required. Storehouse
separate path intentionally unchanged; no full match/save/Web/raster
or physical phone claim.

### Native default Duel home iron original material

Actual default native title→1v1 Start no flags, both owned iron2(46,11)
and3(71,-8) exact 25-current square stock masks. Same authored
2040-triangle CC0 Boulder01 original mesh and array geometry SHA
f8d9749133e18b2377b4a87ddd6430c37bbdabe57302b94309110705271e87cf,
source maps from512/512/512 to genuine2048 diffuse/1024 normal and ARM,
mipmaps present, no upscale/new geometry. Actual projected bounds
76.96x84.29 and97.94x97.16 logical px. Tick43/55 bound, camera away old
material restore, back cached source; stock/collision/bank/tick exact.
Shared deferred ore stage after native keep/worker, actual ore48/62
vs keep-1/57 and worker39/61, no general contention proof. Original
fallback and full visibility gates retained, fog loss not exercised.
Actual native exit0/no diagnostics, exact default native Duel only; no
all-2K, Web/raster/iPhone claim or new source asset.

### Native 4P formation after actual enemy elimination

Exact existing four-player visible R66 planner no longer reserves
historical positive-HP inactive owner cells, while visible live occupants
and Duel scope retain original behavior. Actual native defeat at tick1632
of enemy keep while other enemy remains, visible enemy26 retained HP95
at(-4,62). Both baseline/candidate reject live occupant before defeat.
Old after actual defeat still rejects occupied_anchor and issues no
movement. Candidate actual human troop8/9 native distinct formation
orders7/4 steps, cross former enemy cell, arrive(-4,63)/(-4,61) tick1651,
bank565/462/264 unchanged at command. Actual live ally17 anchor(36,36)
remains rejected, hidden(100,100) preserves original fallback and actors.
Two actual native model logs exit0. No separate Duel regression for
this exact new hunk, explicit not-Duel scope, no UI/raster/Web/phone claim.

### Default native Duel original spear role art

Exact no-flag 1v1 now admits same authenticated role-art GLB and semantic
role maps, dedicated deferred R67 instance after actual keep/worker/house/
ore stages. Actual title Start normal70W barracks site1(70,-19)
builder3,229ticks,65 normal economy ticks, paid30F20W spear
187F64W80I→157F44W80I, actor20 after60ticks. Tick361 original visible
two-slot exact role-art GLB, point-selected actor20. Tick397 seven
genuine author material roles5333 tris (4042 genuine original2K
leather/mail/woven/helmet/stitched; 1291 original512 and736 native
props/hands remain). Six exact auth and six already existing original
texture object shares; same actor/rig/skin/animation/selection/shield.
Camera off398 original restore, return411 cached same model and auth.
Actual map pan native ore3 still2048/1024/1024, observed no source frame
overlaps with keep/worker/ore, not all possible contention. 5 dependency
parser checks and actual exit0 clean. Explicit native Duel only, other
routes' flags retained, not retested; Web receipt adds inert spear key,
no Web stage admitted. No new assets, full unit HD/raster/phone claim.

### Native default R102 central keep dressed ashlar facade

Exact default no-flag native R102 admits original existing licensed
CC0 medieval blocks 2048 diffuse/normal/ARM maps on large central
dressed_l1 facade, rather than 256² original albedo/normal/noAO.
Actual title native6 Start, tick2 visible genuine6702 facade triangles,
logical projected bounding221.28x253.41 pixels; tick44 all three
genuine original2K mipmapped maps exact binding, same source geometry
full array SHA1f6622d7fb5bba3326ee523a0fefa42351954b1abc23303f4b6c236fda455bf8,
pose/layer/shadow retained, density4.4219→.8844 repeats/m.
Observed keep frames55–58 distinct from woodland26/worker49/spear54
(no active ore/horse/archer); reciprocal forest frame guard after
native retirement. Camera away original256 material restored, return
same three cached map objects, exact hierarchy/authority hash unchanged.
Native actual clean exit0, both parsers and harness clean; first
interrupted baseline-only log preserved (resource coordination).
Not whole castle HD, GPU raster, Web/iPhone or FPS proof, no new asset.

### R102 established market-backed ordinary reinforcement

Exact native R102 optional late force may count legitimate wood income
without inventing material slots, only when both completed paid farms
produce, zero timber slots/finite/cargo/neutral/woodlot, exact visible
owned completed empty market and real full fee+ordinary/civilian reserves
plus funding another normal quote. Preserve old first market recovery
threshold, second top-up targets actual full need, no new quote/fee/cap.
Actual real paid setup 9 infantry/8 workers, two productive farms,
finite six home wood stocks0, actual material slots[4,0,0], prior
normal paid first trade tick6097 40I, credit6177 41→101W, legitimate
doctrine tick6188 30W20I leaves71W. Old baseline same real setup and
priority decisions, after650 ticks still field9 bank1782/71/214.
Candidate actual second normal quote40I6487 bank1642/71/214→1642/71/174,
credit6567 gives131W. At6578 actual normal bow20F38W
1682/131/174→1662/93/174, native reserve70F78W, future quote funded;
tick6648 actual tenth troop63 native spawn, bank1692/93/174. Existing
R218 actual legacy no trade bank1696/41/274 at6488. 3 native runs exit0
and no diagnostics. First 400tick fixture stopped ten ticks after
credit and before recruit; same source extended fixture PASS. Controlled
normal paid setup, not full naturally played match or Web/phone.

### Shared 2/4/6-player native construction foundation ink

Extract exact already-proven default R51 read-only preview into common
existing V15 parent; route virtuals authorize exact native default
Duel, R51 and R102 with current visible geographic masks/role footprint,
actual HUD exclusions, model construction_actor_blocks (keeps R51
historical owner rule), one raw lifecycle and one world dispatch.
Unknown and legacy/R218/Web routes remain inactive in source. Actual
default title starts: Duel selected worker3, 21 exact projected square
cells, one known red road; R102 worker1,19 exact native axial hex
polygons, three red road and two other known blocks; 4P worker1,21
square cells,3 red road. All clear ink amber local only, not legal
permission or payment. Actual raw second touch on HUD, drag, pinch,
partial fog, pause hide unpaid; initial touch-down unchanged model,
actors, tick, bank. Ordinary final legal real releases: Duel(62,-21)
site1→2, R102(62,-140)site5→6, 4P(72,-21)site3→4; each actual one
70W charge115/110/24→115/40/24. Exact camera projection, all 3 native
candidate tests exit0 clean, 4 direct parsers plus harness clean;
old 2/6 lack audited from source, not rerun old modes. R51 previously
mounted paid conversion and actual new regression passed. No new
file/root or gameplay rule; native callbacks not physical phone,
raster or Web test.

### Native Duel authentic authored horse

Exact no-flag native Duel also admits genuine previously licensed
Mesh2Motion CC0 continuous horse in dedicated deferred R67 stage, with
reciprocal keep/worker/ore/spear/horse frame gates. Actual normal84W
stable site1(70,-19) builder3,269ticks, additional123 normal economy ticks,
ordinary43F12W15I horse bank219/58/96→176/46/81, actor20 after90ticks.
Tick490 old16 procedural parts,coat774tris, zero auth; tick506 source
10,444 genuine triangles,56 bone binds,8808 coat faces true original2K
color/normal/rough-metal, four exact raw source auth, same hidden16
original meshes/poses and native actor/body/rider/grip/lance/selection.
Actual native move70,-16→65,-21, next69,-16, source Walk socket error0m;
camera off508 restore16, return509 cached same model. Actual horse
frames31–36,42 vs keep11–17,ore27–30,41,spear9,10,worker18–26, no
observed overlaps (not all cases); exact prior Duel spear present.
5 relevant parsers and harness clean, actual exit0. No new assets,
no whole rider/tack HD, all Web/4/6 runtime untested for this hunk,
no GPU/iPhone/raster/public claim.

### Default native 4P verified manual Continue

Exact default native args-empty R51 now exposes the previously gated
Continue button only for existing verified local records. Existing private
argument behavior, Web gate and 1v1/6P fresh-only codec fences unchanged.
Actual genuine prior ordinary paid70W barracks saved via real native
AI cadence: compressed30984B canonical1136828B digest
e7f8dfd7701c0d3ce9d86b5b418dcabea614da724ae025cbf2047d49629d915f,
tick30, bank115F40W24I, actual paid site. Baseline native title no args
verifies actual visible slot but missing Continue; candidate clean native
title no args verifies row and real Continue mounts native battle
paused at tick30 with exact full model/AI/fog/view canonical digest,
paid site identical, original saved bytes unchanged. Actual normal
Resume moves tick31 only after user action, no automatic resume/write.
Both final actual runs exit0/clean. Earlier fixture-only AI cadence and
title teardown dictionary assumptions preserved HOLD. No 1v1/6P save
support claimed, no Web/raster/physical iPhone.

### Private historical Web package audit (not a deployed or current build)

On the previously verified 92fede2 private Web export PCK
268,320,324 bytes (SHA40c5c0b4...), a private exact duplicate-payload
repack prototype kept all2,619 table entries, paths, per-file MD5 and
SHA-256 and all other table/header bytes (except offsets). Derivative
252,937,732 bytes (SHA9ef07ddec946974208a91c2c359aadac323195bd685b3dd856e90e624ea12494),
saving15,382,592 bytes. Actual Godot4.6.3 native mount of original and
derivative read all2,619 files identical normalized payload digest
8d20b1b5..., both exit0 no diagnostics. No asset/image quality reduced.
Streaming gzip6 old PCK265,449,228 bytes, compact250,166,221;
old WASM37,700,666→9,436,629 bytes gzip, decoded exact. Dedupe plus
WASM gzip theoretical transport reduction43,646,629B (14.26%);
not a measured server/network/browser result. This is an old private
export prototype, no runtime game startup/browser/iPhone proof, no
current build or deployment claim. Derivative/transport not integrated
or published before actual browser validation.

### Default native Duel authentic archer cloth

Exact native args-empty Duel existing R159 source stage and R67
deferred independent archer instance after exact previous spear/horse/ore
guards. Actual ordinary 70W barracks site1(70,-19), builder3,231ticks,
62 normal economy ticks, paid20F38W archer187/64/80→167/26/80,
actor20 after70ticks. Tick372 actual original role-art GLB24 binds/2 slots;
tick424 authentic 793 cloth faces522hood/95torso/176trouser original
Fabric019 2048² color/normal/rough; all5376 authored textured faces,
3 native original LOD partitions and same actor/body/rig/skin/animation/
selection. Three exact worker wool source objects reused, no new texture
upload; observed final archer frame212 vs worker207/keep17/ore31/spear10/
horse inactive, no contention observed or universal claim. Camera off426
restore, return437 cached same model. 5 direct dependency parsers+harness
and actual native exit0 clean, 1024 noncloth atlas retained. No source
asset novelty, all unit HD, Web/raster/iPhone or public version claim.

### Native R102 AgeIII lost productive farm recovery

Old exact R102 subsequent-farm policy refused zero surviving farms, while
ordinary first-farm priority exists only AgeII. Native late replacement
is optional subordinate, requires prior completed productive ruined estate,
known visible legal home plot, no surviving farm, depleted local berries,
low food, no current danger and full existing ordinary/civilian reserve.
Actual real normal paid farm HP160 and crop528 deposited; real enemy17
native attack tick4043→4174 destroys farm/crop owner-1 left0, enemy
retreats to own entry. Natural berries[0,0], normal22 market payments
prepare bank128/941/169 AgeIII with9 troops; same actual higher priority
doctrine50F30W20I tick6071. Old after650ticks no replacement
(bank78/943/149, tick6714), R218 actual byte-identical. Candidate real
ordinary AI replacement site3 tick6344 native100W from78/919/149→78/819/149,
no revival old site; actual completes6513, new crop110 produce16 and two
workers38/39; true crop deposit528→536 tick6583, historical crop owner-1
left0 unchanged. Three actual model runs exit0 clean. Controlled ordinary
paid setup/attack, not full natural match, save or Web/phone proof.

### Default R102 native core stone original auxiliary maps

Large exact no-flag native R102 keep stone_l1 original 7,232-triangle
author role, projected222.978x267.201 logical pixels, now uses existing
authentic CC0 modular_fort01 wall original2048 normal/ARM instead of
derived1024 map pair; original2048 color stays identical. Actual native
tick48 same imported source mesh full array SHA
4fb5646296fec39f115113c247cc906036d5ec39ba2a9556a19c3a74cfbe5686, same
pose/layers/shadow, genuine mipmaps. Prior 6,702-tri dressed facade still
true2K; actual keep frame54–60 distinct from forest26/worker48/spear53,
other stages inactive. Offcamera restores original fallback then cached
same map objects, same model/authority hash. Clean native no-args actual
exit0/no warnings/errors plus parser and harness. Previous scratch
imported-cache missing scenes diagnostic HOLD retained (no product
change, exact cache restored). Existing R218 gate/early return preserved
statically, not rerun. No full castle HD, Web/raster/iPhone/FPS claim.

### Native Duel and R102 real paid work world plaques

Existing selected native FIFO cards remain, but prior default2/6 provided
no visible world construction progress or unselected production queue.
Exact native Duel and R102 now call shared read-only R147 world cues,
using actual projected 21-square or19-hex footprint and current
clipped HUD controls; no fake Web bridge or new gameplay/cancel/refund.
Both actual normal70W barracks native construction: initial19s/0%
worker approaching, after41 ticks actual18.5s/2.63% working. Actual
paid spear+bow50F58W, selected real FIFO no duplicate world plaque;
deselect hall via normal worker shortcut/point, native world shows real
queue spear5.6s (Duel) or5.4s (R102), bow7s. Real spear IDs20/60 born
after56/54ticks, world cue shifts bow6.8/6.7s. Existing true portraits
128/512 (not HD); pause hides cards/plaques and does not change order.
Old native paired baseline both had absent world rows and identical
paid construction/production outcomes. All four actual candidate and
baseline exit0 clean and4 parsers clean. Initial R102 fixture disabled
shortcut HOLD, corrected actual worker point without source change.
Existing 4P branch unchanged, not separately replayed. Native root
callbacks only, no Web/R218/physical device/raster claim.

### Native default Duel paid house original material auxiliaries

Exact previously admitted authored timber/stone/door groups now share
four exact already-loaded R83 original 2K normal/ARM maps instead of
1K derivatives, keeping existing 2K diffuse and no new uploads. Actual
normal default Duel title start, paid45W house site1(70,-19) builder3,
163 native ticks,9 footprint cells. Tick177 actual donor1779 tris,
timber924 + stone86 + door60 =1070 genuine original2K color/normal/ARM
faces. Other five original surfaces retained; old1024 auxiliary fallback
available, exact R83 cache6. Same source mesh, pose, role and material
scalars, query/footprint/native game state; camera away/return same
cached model. Three relevant parsers + actual native exit0 clean,
first harness inferred-type parse HOLD preserved, source unchanged.
Not full house HD, actual GPU raster, Web or iPhone proof; no new asset
or public version.

### Default native Duel separate verified manual save and Continue

Exact default native Duel seed2 route now has a dedicated canonical
view/session checkpoint over actual V17 model/V19 guarded AI, distinct
create-only realm-session-duel-native-v1 namespace (max8, no overwrite
or auto save), actual full verified title records/one-use router restore
transaction and explicit paused battle mount. Existing legacy seed1,
old single slot, generic 4P route and Web/non-default argument gates
remain unchanged. Shared hub selected 1v1 shows its own records.
Actual native hub→1v1 with empty records/Continue disabled, ordinary
house45W at(53,-6), tick32 bank115F65W24I; real pause Save creates one
distinct18247B slot. Real confirmed return to hub, selected1v1 records,
actual verify and Continue reconstruct same native paid site, full
canonical model/AI/fog/view digest
350d833a22e7503cc3a93615aa72330e8b5bd9575a7e48f8134fdc992bbcf7eb,
camera focus57.083885,1.136675/zoom19.5, paused tick32, original file
bytes unchanged, four-player namespace absent. Actual explicit Resume
advances tick33. Existing diagnostic native_duel_slot false is not
claimed true; authoritative save ok true and re-read verified.
Prior actual model/AI session114263B seed2 paid housing test re-encode
byte-identical, actual subsequent30 native ticks through61 exact.
Eight source parsers plus harness clean, actual same-process real
scene teardown/new title/restore exit0 without diagnostics. New UID
files generated by verified native ResourceUID tool and uniqueness
checked; runtime proof preceded UID metadata only. Combined R62 one
disjoint paid cue tick hunk separately tested, combined parser required.
No separate process restart, 6P or Web/physical iPhone/raster claim.

### Exact 3053ea2 private current Web export diagnostic HOLD

Warm and independently clean cold import/export from all 2,682 exact
tracked source Git blobs with verified Godot4.6.3. Cold import exit0
69s,21 historical warnings (13 duplicate UID+8 glTF fallback), no
import errors. Cold export exit0 36s,13 historical UID warnings but
six actual exporter diagnostics: v13/v14/v15 legacy product_landscape_view
cannot resolve corresponding district class when serializing title
scene (SCRIPT ERROR and ERROR per). Warm→cold reproducible, not merely
stale import cache; direct six standalone source parsers exit0.
Nine cold output files total306,566,003B; PCK268,415,236B SHA
0f0ef3b24f812a5ed7feaee063297bcd86da623f129ac15422f2d6929e229867,
WASM37,700,666B. Cold actual verified native engine --main-pack reads
all six packed class resources (instantiable, exact parents) and three
legacy binary title scenes (correct root script) exit0/no diagnostics;
same compiled legacy script payloads as prior tested export. Unmodified
canonical main harness on cold packed artifact, no source project:
actual native title Start opens authoritative 4P, 4 keeps,28 workers,
8 troops, AI[1,2,3],257² map,66049 fog cells, tick0→1, same live model,
exit0 clean. Targeted source-order fixture reproduces unresolved legacy
tactical parent after39 prior resource loads whereas direct load passes.
Evidence supports export-time source resource/parser ordering issue;
exact root cause not yet conclusively identified. Do NOT claim Web
export PASS, Web browser start, GPU/iPhone or public deployment. Native
development proofs remain independently valid; no public build.

### Default native R102 real paid batch training

Existing qualified R359 same-hall batch button now admits exact default
desktop native R102 (existing R218 branch unchanged). Actual paid 70W
barracks completes215 ticks, ordinary first spear paid, same existing
head remaining5.7s, bank117/92/64. Baseline actual selected hall no
batch button. Candidate one mounted safe136x54 logical button, one
signal handler, actual plan[5,5,5] spear cost90F60W, actual three normal
30F20W append transactions same tick230, bank117/92/64→27/32/64,
original paid head time5.7s unchanged. Four actual paid spears born
and FIFO empty bytick467. Both actual paired exit0/no diagnostics and
relevant parsers clean. Same-hall action not multi-hall or physical
gesture; no fees/queue/cap model change, no 2/4/Web/R218 scope expansion
or raster/iPhone/public claim.

### Default native Duel paid barracks masonry

Existing exact authored barracks body/portal/pier geometry and native
placement admitted; native Duel own 21-cell site with R83 six matching
authentic original granite/ashlar 2K map objects reused. Actual normal
70W barracks site1(70,-19) builder3 complete229ticks,21-cell footprint.
Tick249 eight original masonry role groups (592+408 body,384+984 portal,
128+314 each pier) total3252 author tris; original512 C/N/ARM replaced
by true2048 color/normal/ARM, six already-authenticated exact R83
textures, no new upload. Same original mesh/pose/layers/shadow/tints.
Observed frame31 after ore30/worker26/keep17/spear10, cap2. Camera
off250 original overrides restored, return251 same cached model/
source meshes and texture objects. Three final parsers and native
actual exit0 clean. Initial stale scratch symlink parse failure for
new native Duel helper corrected exact current links, fixture HOLD
retained. Roof/doors etc unchanged; not entire building HD, Web,
GPU/raster/iPhone or publication claim.

### R102 home defender actual military threat priority

Exact R102 native original entry radius14 defense could return nearest
already-attacking own defender even when target was a harmless visible
worker and armed enemy damaged paid home facility. New exact branch
retargets same defender to legitimate current-visible local military
threat only when current attack is not that; preserves existing
protected supply/retained guard and siege exclusions and native rules.
Actual paid barracks115/110/24→115/40/24 (70W), completed tick204 HP220,
real hostile military17 hits208HP. At tick360 selected own defender44
already attacks enemy worker13; old leaves target13 and native worker30→18
HP by368 while armed enemy95 stays95. Candidate same defender, actual
bank, true target armed enemy17 receives native hit95→83 while worker
stays30; repeated defense invocation leaves actor exact. Actual R218
legacy result byte-identical old. All3 controlled native runs exit0
clean, prior unloaded worker premise corrected fixture after legitimate
cargo order rejected, HOLD retained. Static supply/retained/crew
exclusions not separately replayed. No new combat rules/price/fog,
whole spontaneous match or raster/Web/phone claim.

### Native R102 courtyard original material and natural apron

Exact default six-player native existing OccupiedPaving actual keep court
61 native cells/366 tris, projected505.286x357.292 logical pixel bounding
(not raster coverage), prior512 color/normal/ARM. At actual tick51
original CC0 Cobblestone Floor001 2048 each and genuine mipmaps, same
existing R296 feather shader towards real native terrain (edge1.86–2.67m,
variation ≤.105m), reuse exact actual R142 grass/path2048 color/normal
pair. Same current own home/entry/ruined state, native mask/fog/pose/
shadow/authority, mesh geometry array SHA
35de7d528bbc8f545e3addfd25aa1af5fe4736372d3004d5195d6e166f7ccfab.
Actual offcamera restores previous shader512, cached original three
maps on return, prior6702 facade+7232 core still2K. Observed keep54–64
distinct from worker49/forest26/spear53, other stages inactive.
Actual native no-flag title Start and product/direct dependent+harness
all exit0/no diagnostics. No new geometry/assets, Web/R218/phone/GPU
raster or full scene quality claim.

### Default native Duel cross-hall paid production

Existing R168 actual multi-hall queue control now admits exact native
Duel using real owned current completed production halls, normal fee,
FIFO/cap and affordability. Actual paired two ordinary paid70W barracks
site1(70,-19),site2(61,-19), complete226/229ticks; actual worker6
normal visible wood tap restored affordability (no bank injection),
source ordinary paid spear head remaining5.8s, target empty and
bank253/22/176. Old actual no cross-hall button. Candidate mounted
one safe182x64 logical Button/one signal, target site2 only,
listed actual normal30F20W, native paid same tick764
253/22/176→223/2/176. Original source queue unchanged, target left6s;
two actual separate paid spear births within60 ticks (824), both
FIFOs empty. Both paired native exit0 clean, three parsers clean.
First fixture normal bank34W below two spear fees HOLD preserved,
corrected with actual normal wood gather, source candidate unchanged.
Existing 4P scope source unchanged, not separately rerun, no model
cost/queue rules, Web/raster/iPhone/public claim.

### Web exporter-order root-cause candidate, native ink retained

Exact source 3053ea2 / unchanged V15 on3029160 reproduced six
legacy parsing diagnostics under 22-scene actual editor-style source
conversion order. Old92fede2 and current source with only four view
files reverted 22/22 valid/no errors. Exact current common V15 alone
with old three modern views reproduces; current three views with old
V15 + diagnostic no-op hook interface 22/22 valid. Two lazy dependency
experiments failed. Minimal production candidate extracts only the
nested native foundation Node2D draw class into independent fixed
Godot script, exact same class body (dedented), lazy runtime creation
behind existing exact native guard; no other preview behavior or scope
changed, no whole rollback/export config changes. Actual same
editor-style source fixture 22/22 valid/no diagnostics, same clean log
SHA ad40cfc4e1464db6d5cbbee1df452cd79b5d2af2c7412c8153d308ab5f520d91.
Three direct source parsers exit0. Actual 4P native title and normal
armed barracks:21 projected cells, known3 red road, clear21 no
actor/bank/tick mutation on down; drag, second HUD finger, fog, pause,
pinch hide unpaid; ordinary release72,-21 one native70W,
115/110/24→115/40/24 site3→4 builder1. Native actual exit0.
Engine-generated new UID unique in project. Full exact private cold
Web export verification pending after native CI; until then Web export
still HOLD, browser/iPhone/GPU/raster/public not claimed.

### Clean private Web export on 5cb544e (export diagnostic resolved)

Exact 2,692 tracked Git blobs before and after, no old .godot cache,
private fresh HOME/XDG, verified Godot4.6.3 engine/template unchanged.
Cold import70s exit0 zero errors/21 historical warnings (UID13, glTF8);
full private Web export51s exit0 zero errors and13 historic duplicate
UID warnings only. All six previous exporter diagnostics disappeared.
Nine files306,595,915B; PCK268,445,148B SHA
1facab15f7d12f1a1a59e3edb305c686226bf0ee1dcad0f2e4f10df33fe651db;
WASM37,700,666B SHA
26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6.
All2629 PCK entries embedded MD5 and SHA audit, new helper gdc/remap
present. All2692 tracked source unchanged after export. Actual
prior error resolved in complete package export, not browser/phone
gameplay or GPU raster validation. No publication.

### Default R102 native inactive enemy AI contacts

Exact default R102 native uses same authenticated live-owner predicate as
the already verified 4P strategic filters, plus direct paid facility
current attack scan. Actual normal70W hall,30F20W spear,20F38W bow and
15F25W flag claim, visible real enemy military17 and18 threaten home,
actual paid production hall and owned flag. Genuine native assault
destroys enemy820HP keep tick1181, other enemy keep820 alive,
historical actors retain95/66HP but inactive. Old reports false home
emergency/unsafe flag/military1 and pays unnecessary30F20W spear.
Candidate home danger false, own flag secure, military0, paid facility
threat id17→-1; actual bank242/233/256→162/173/226 pays ordinary native
80F60W30I AgeII at1181, actual completes1362 while guard remains own flag.
Actual 8/8 native model tests clean; R218 actual entry and hall pairs
byte-identical baseline. Existing model history/fees/fog preserved,
not full natural match, Web/raster/phone claim.

### Default native R102 central pitched slate roof

Actual no-flag six-player title, exact body_lead 94 authored broad
roof triangles (92.7% actual area slope), originally all 128x128 maps,
logical projection97.1x81.3 bounds. Tick58 original CC0 Poly Haven
Roof Slates02 2048 color/normal/ARM, authored slope projection
0.55 repeats/native m vs original4.113, mipmaps; unchanged same imported
source mesh array/pose/layers/shadows. Camera away old restore, return
same three cached objects. Existing true2K courtyard/facade/core retain
quality; wood/iron optional stage deliberately not admitted. Actual
keep frames57–71 distinct from forest26/worker50/spear56, other stages
inactive. Four parsers + real native exit0 clean. No new asset, full
castle HD, GPU/Web/iPhone or public deployment claim.

### Default native Duel paid stable original timber roles

Exact no-flag native title, genuine84W stable site1(70,-19) builder3
271 normal ticks and21 footprint cells. Tick293 actual authentic
747tris = timber350+boards181+door196+stall panels20, old512 color/
normal maps now actual original2048 Color/Normal/ARM. Three exact
already-authenticated R83 shared texture objects (zero new uploads),
unchanged model/pose/layers/shadow/UV/tint and native authority.
Actual frame30 vs ore29/worker25/keep17/spear10, camera off294 all
original overrides restored, return295 same meshes/maps. Roof128
retained, not entire stable HD. Inherited raw harness label
original_three_map_512_roles measured original C/N only (not old ARM).
New all3 exact2K verified. Three parsers + native actual exit0;
first harness type annotation HOLD preserved. No Web/raster/iPhone.

### Default native Duel optional same-hall batch

Existing R168 exact default native Duel may offer two ordinary paid
orders when no other compatible visible eligible hall is available,
after original cross-hall plan priority. Actual 70W barracks229ticks,
62 normal economy ticks, normal first spear head5.6 and bank157/44/80.
Old one selected hall with no other hall has no button; new safe182x64
button one signal plan[1,1] ordinary60F40W, two actual appends same
tick306, bank97/4/80, original head5.6 unchanged; 3 genuine paid native
births and empty FIFO tick482. Both actual paired exit0 no diagnostics.
Earlier real insufficient wood fixture bank141/36/64 correctly hid
unaffordable batch; HOLD retained, no bank injection. Existing cross-hall
priority and 4P/Web source scope remain unchanged (not rerun).
No cost or production changes, physical phone/Web/raster unverified.

### Owner-requested private browser validation (instruction 3)

The existing `Godot canonical check` workflow remains the single automatic
main push check. Its owner-dispatched private Web diagnostic is now intended
to exercise both 4P and 6P against the same freshly exported canonical source,
with isolated cold browser sessions and real native title controls. The 6P
private Web route uses the already-admitted R218 balanced geometry/model
and exact manifest gate (not the default R102 native route). No public
admission, default launcher, publishing workflow or production setting
is changed by this diagnostic.

The manual workflow will report the exact commit, download bytes, time
to title and battle, whether the real simulation advances, and observed
errors. Only actual title and battlefield PNGs plus the short report
are eligible for the seven-day diagnostic artifact; the game package
is not an artifact. This change is test infrastructure, not proof of a
new successful browser run. The prior hosted 4P smoke at e1a0227 and the
clean export/native-package checks are distinct. Actual latest 4P/6P
browser and iPhone device results remain unverified pending the run.

### Same-commit 4P and 6P private browser receipt (2027-01-01)

Owner-dispatched canonical check #32, run 53071141419, on
efd0f87aa12a285467726ba51f4cda06dbf729db completed successfully.
Artifact 18372669652 ZIP SHA-256
b8a5e0a0d4f27add3eb2bf124bd291da7184bc2d78d4958a1b91d0120fc6c8c1
matches GitHub digest; the actual report.json and all four original
PNG hashes were verified, each image visually inspected. 844×390
fresh Chrome/SwiftShader, cache disabled, same PCK/WASM.

| Mode | Navigation→title | Start→battle | Completed loopback body bytes | Native model | Errors |
|---|---:|---:|---:|---|---:|
| 4P | 6.649 s | 16.034 s | 306,574,509 | 4 keeps, tick 0→5 | 0 |
| 6P | 6.520 s | 16.906 s | 306,574,543 | 6 keeps, tick 3→9 | 0 |

Official Web export nine files 306,601,995 bytes, PCK 268,451,228
bytes SHA-256 81ac011ac885363a629004679a1af96bfd7752a865ef98de20ed2270134c8874;
export errors 0. Six-player browser uses R218 private route, not
default R102 native. No public publication, physical iPhone,
long match, FPS, temperature, external connection timing, or
art-quality acceptance. Browser receipt satisfies instruction 3
opening diagnostic only. Source development resumes with grouped
main changes and canonical green check; no public release.

Evidence: https://github.com/penny323mo/valley-crown/actions/runs/53071141419
and https://github.com/penny323mo/valley-crown/issues/1#issuecomment-8270546576 .
The diagnostic ZIP is retained seven days by GitHub (until
2027-01-08 01:48 UTC); no game files in artifact.

### Native Duel central slate roof (re-qualified after instruction 3)

Fresh isolated native Godot 4.6.3 opening from efd0f87 plus this source:
real title Start → Duel. Body_lead original 128×128 color/normal/ARM
replaced by authentic original 2048×2048 Poly Haven CC0 slate maps
at tick 56; projected bounds 97.137×64.514 logical px on the same
94 triangles. Exact mesh, pose, layers, shadows, four previously
qualified keep roles retained. Roof upload frames 84–87 distinct
from other uploads. Offscreen restores original material and re-entry
at tick 57 reuses the same cached maps. Three parsers and native
runtime exit 0, no final warnings/errors. This is native material
binding proof, not a Web or raster/physical-phone quality claim.

### Native R102 ordinary construction after opposing keep defeat

Fresh isolated baseline and candidate model and mounted 6P R102 title
Start reproduce the live blocker (historic enemy actor still HP95)
and real opponent keep defeat (other opposing keep alive, no winner).
Baseline leaves the inactive enemy node visible and blocks ordinary
paid barracks. Candidate removes this inactive owner's visual node and
excludes it from ordinary barracks actor blocking, preserving the
historical dictionary, current sight, own worker, camera and fees.
Mounted candidate paid 70W at tick 963, bank 217/262/216→217/192/216,
valid site 6→7, completed at 1159; actual ordinary 30F20W spear spawned
as fifth troop at 1219. Separate model fixture paid 70W at 1197,
completed 1395, fifth troop at 1455. Six fresh native runs exit 0,
no diagnostics; legacy R218 native model logs byte-identical.
Scope native R102 ordinary barracks, not a new map rule, other building
admission, R218 mounted Web, phone, or full match proof.

### Actual 4P court edge lifecycle (native first, private Web pending)

Baseline default 4P title Start on efd0f87 had an unmounted R53 forecourt
and square legacy OccupiedPaving visible. The existing qualified R53
ground was reachable only through optional artist-bridge readback.
Exact route now mounts it from native refresh, with existing fallback
and per-tick/current-sight/explored guards. Real candidate native
Start with no manual mount or JS bridge: own/allied 81-cell paving
hidden; 342/334 authorized earth and 35 stone samples each, authentic
existing 2048² meadow/track and retained 512 gate stone. Two same-tick
refreshes caused zero new atlas/authority/apron uploads. Actual model,
map, footprints, fog, paving/query mesh and query pose unchanged,
natural tick 0→2 same model and court; zero diagnostics, exit 0.
No new art asset or geometry; private Web/raster and phone performance
remain to be verified separately.

### Pine opening source and minification correction

Actual native default title Starts, 4P 12 and R102 6P 18 existing
fallback pine stock meshes, all share authenticated existing
836×1708 source crop with 11 total alpha-aware mip levels; legacy
emission energy 0.18 becomes zero if source verification succeeds.
R332 reuses the same texture instead of uploading again (2/1 eligible
current slots). Top mip alpha is byte-identical and all RGB at nonzero
alpha unchanged; only 579,366 transparent-border RGB texels filled.
Paired geometry/array/AABB checks 12/12 identical, same texture
dimensions and source stock positions/capacity, no new asset or
resolution reduction. Both actual native model ticks advanced.
Existing card silhouettes remain; exact degenerate fallback retains
prior path if authentication fails. Visual quality and mobile FPS
require raster/physical-phone evidence, not inferred from binding.

Combined local candidate warm Web import/export completed with 0
errors and 13 historical duplicate UID warnings in each log; nine
files 306,605,883 bytes. Local browser diagnostic could not launch:
system Chromium executable is absent (launcher exit 127), and cloud
browser could not reach private localhost. No new raster or Web
gameplay claim from that attempt. Prior #32 screenshots remain the
most recent verified browser images.

### Six-player cloud/fog edge continuity

Actual 27833d3 baseline 4P already had the authenticated cloud, but
R142 six-player replacement ground lost the existing 512×256 fog
cloud texture still bound to the water/basin. Candidate restores the
same exact original resource (SHA-256 77444cb16cf4952106981daa322ebe94cda5c76a5cb5dfb29108108726747cfb)
and adds inward six-cell edge attenuation only on already-faded
authorized pixels. Both actual R102 title Start and native R218
private Start advanced to tick 2, exit 0/no diagnostics, original
18 primary roads, 60 feeders, 674² authored atlas, 337² legal mask,
2048² original color/normal, geometry/pose and authority retained.
Formula-only 34,560 neighbor geometry checks: factor 0..1, known
center unchanged, unknown faces attenuated. No GPU/raster, Web,
iPhone or visual acceptance claimed.

### Native 4P same-hall training batch

Actual native 4P title Start and paid 70W barracks (234 build ticks):
baseline 125F/92W/56I and first paid spear had no batch button despite
valid helper scope. Candidate same single hall mounts safe 182×64
logical button, one callback, plan [3,3,3]. Immediate bank
125/100/56→35/40/56, three ordinary paid 30F20W entries, original
5.4s FIFO head unchanged; four actual births and queue empty at tick
488. Native headless logical viewport 1168×540 (request 844×390);
no physical touch, Web, raster, iPhone, or multi-hall rerun claim.
Initial fixture stale-bank mismatch retained as HOLD; corrected
immediate pre-click sample and actual completion pass, exit 0.

### R102 native AI productive one-slot forestry

Controlled native paid baseline and candidate identical setup: two
productive farms, nine ordinary troops, finite timber exhausted,
real managed plantation paid 45F8I tick5541, worker40 actual deposit
8 wood at5888 and [4,1,0] admitted work slots. Baseline field9 and no
paid reseed by6609 despite bank. Candidate ordinary bow paid 20F38W
at5902, bank1425/299/141→1405/261/141, retained110F78W8I reserve,
tenth troop born5972, actual exhausted plot reseeded at6214 with
20F4I (bank1509/285/141→1489/285/137) and generation2 real delivered
wood32→40 by6443. Existing receipt/state fields and exact R102
authority retained. Legacy R218 matched runs fully byte-identical
SHA d2d16964e9b409fe83497adb8be17accde313724f9072a1ce4fe9aa9973e16e4,
exit0. Natural five-AI idle-human sample ended at tick1800 (bounded
timeout, no complete match proof). No browser/phone/public claim.

### Native 6P manual save and Continue

Dedicated strict R102 native model/session/view/chronology codecs
and immutable six-player slot/records/pause path, segregated from
Duel and 4P. Existing legacy/WEB route fence is not relaxed.
Actual 3v3 title Start → paid45W housing (110→65) → real pause Save
created one immutable 41,296B slot → confirmed return to shared title
→ 6P records verify → Continue reconstructs exact paused digest at
tick32 (camera/clock/fog/building/economy) → real Resume tick34.
Separate cold Godot process actual title selector/verify/Continue
with the original slot exact paused tick32; real Resume and 60
ordinary model+bot ticks identical independently decoded state
tick92; original file unchanged. Native 2P/4P namespaces reject
actual six slot, remain untouched; 2P/4P/6P labels exclusive.
Seven fresh Godot-generated UID sidecars unique against tracked UIDs.
Standalone cold exact full view after paid house 1,532,447B,
113,569 fog bytes; 180 future model+AI ticks exact. Native late
paid market exchange 40I→60W 416201B, 80 matching ticks plus corrupt
fee rejected; actual paid siege attack save394297B, opposing hall
HP220→190 and matching continuation. Expanded late reinforcement
fixture did not reproduce a reinforcement by6827 (HOLD, not codec
pass for scenario); no Web, iPhone, raster, public or arbitrary
full-match compatibility claim.

### Native 4P mature beech canopy and castle facade staging

Actual opening facade 6,702 tri original 256² ashlar → existing
authentic 2048² C/N/ARM, local matched isolated baseline tick32 →
candidate tick16, combined facade with full forest tick20/frame22.
Wood roles 48+180 tris, maps 2048/1024/1024→2048/2048/2048 original
shared keys. Actual geometry/pose/layers/shadow/query and resources
unchanged; material restoration on camera re-entry verified.
Combined genuine native default 4P starts admit two fully-authenticated
five-beech groves, each 28,540 tris, actual original stock mesh/query,
pose, terrain material and rules retained. No temporary 128px bark
on this 4P route; source verification streaming ≤2MiB chunks, combined
accounted peak35,651,584 under36,350,636 bytes. Measured headless
source-stage maximum62.652ms vs prior baseline320.505ms, not phone FPS.
Actual forest/facade frame uploads disjoint with free frames.
Trade-off: first full grove tick77/frame67, second tick79/frame69,
later than previous mixed grove tick47/frame48; no speed gain claim
or first-frame full canopy. Original fallback retained on auth
failure/retirement. 6P forest path untouched. No raster or iPhone.

### R102 real tactical pressure excludes defeated seats

Actual native paid-match baseline/candidate each start with four
hostile actors vs two own, pressure ratio2.0 identical. After genuine
keep 820→0 tick1460 (other enemy keep820, no winner), historical
actors still HP95/66 visible. Baseline false ratio2.0 and two retreat
orders tick1532; candidate no contacts/retreat, guard/bank unchanged,
native expand resumes scout flag3. Complementary defeated allied
support scenario tick1742: two active troops face four actual opponents;
baseline falsely counts dead ally support/no pressure; candidate
allied strength0, enemy4.1667 vs own2.0833, ratio2.0. Four native runs
exit0/no diagnostics, exact R102 route only; not whole match,
legacy/4P route runtime or Web/phone proof.

Combined actual managed-woodlot and strict six-player save codec:
queued ordinary reinforcement at tick5902, 421,152B session, 60
future ordinary ticks byte-identical; separate actual paid reseed
at6214 (20F4I, active12s), strict 426,348B save/restore, 60 future
ticks equal; original fixture produced generation2 delivered40 vs
32 by6443. Scheduler boundary fixture faults preserved; no relaxed
validation or free resource. Independent native scenario only.

### Native 4P/6P global idle worker focus

Existing visible-worker shortcuts exclude genuinely off-screen idle
workers. New native rail button 54×71 logical, one native callback:
4P ordinary movement makes two actual idle workers (27/39 ticks),
select actual army [8,9], pan away, cycle two ids and focus first
offscreen (6.9,-1433)→(584,260), then second. No model/actor/bank/tick
mutation on locator; normal worker2 placement (54,-22), paid45W
bank115/134/32→115/89/32; real movement, completed151ticks. Native
default6P actual move idle20ticks, offscreen (397,-1362)→(584,260)
and existing paid house45W bank115/110/24→115/65/24, actual worker
movement and completion133ticks. All four native runs and two
parsers exit0/no diagnostics. No new order/gesture or Web/phone
admission; 6P multi-id cycle not separately tested.

### R102 productive parallel worker and army queues

Controlled real AgeIII, field4 mixed soldiers, eight employed workers,
16 current work slots, native cap12, no current home/military threat.
Baseline existing ordinary spear30F20W tick1301 bank222/135/114→192/115/114
with worker queue idle. Candidate same genuine soldier payment,
then native keep worker35F15W bank157/100/114; two more normal spear
fees plus existing claim reserve75F65W retained, same native soldier
queue6s. Fifth field soldier and ninth villager born, latter1421;
baseline still eight population. Existing rules/cap/fees retained;
no new persisted fields. R218 legacy paired native logs exact
SHA6f3cdd6bbd142f32ec083f05a902afce3566d2f1b2c6659cab84cd8a87842a45.
No full natural match or this simultaneous queue save/restore
specific fixture, Web/iPhone/public claims.

### Native R102 6P paid infantry and cavalry technology

AgeII/III native routes already paid; exact native R102 lacked 4P-style
two-tier production research. Actual native paid barracks, disabled
AgeI research tile, paid AgeII80F60W30I completed393, pressed infantry
research tile paid40F25W12I at446, strict pending save/restore395,814B.
At actual completion646, existing paid queue head6.0→5.9s ordinary
time decrement (no shortening); future paid spear5.1s vs6.0 and
actual fifth troop born by756. Learned research state strict restore.
Separate actual native paid economy: productive farm yields24 food,
paid guild40I to AgeIII; infantry I/II 40/25/12 and65/45/30,
cavalry I/II45/20/15 and70/35/35, exact ready ticks,
future spear6→4.3s and horse9→6.1s. No resource injection,
no retroactive queue/fee changes. Prior real V1 six slot cold verified
title Continue paused exact digest and 60 ticks to92 unchanged.
New research applies exact native R102 only; AI not yet selecting
research, no R218/Web/iPhone/raster/public or full-match claim.

### Six-player authentic ridge material, deferred until actual discovery

Exact native R102 and R218 maps have 2,164 blocked ridge cells,
which lacked highland terrain material under plain landscape profile.
New R142 current-visible-only ground presentation, original 2048²
CC0 rock full mip texture + existing track soil, exact 337² R8 mask.
Corrected actual R102 title Start at tick2: no mask/rock allocation
or attempt. Real native scout id9 accepted order (39,-106)→(83,-102),
walked actual path, tick82 first authorized ridge (85,-96), deferred
stage binds same frame. Readback exactly 2,164 mask cells, zero
extra/missing, actual original mesh/pose, 18 routes/60 feeders,
R372 fog and source texture retained. No height/map/obstruction/
resource/visibility authority change. One cosmetic staging frame
reserved after native simulation and current aim publication.
Earlier eager R218 source binding passed but corrected deferred
R218 lifecycle not separately rerun; earlier unproven scout/frame
budget tests retained as HOLD. Extra decoded rock texture only on
first actual sight (~16MiB estimated), not measured GPU memory,
no screenshot/phone/public claim.

### Native six-player completed house authentic materials

Actual default R102 and native direct-private R218 paid45W housing
(115/110/24→115/65/24) completed148ticks, exact13 legal hex cells.
Existing licensed Tevy CC0 full R94 Timber Frame House source,
authored 11 material slots; eight structural slots totaling 2,006
triangles now admitted with authentic existing full2K C/N/ARM for
roof/timber/dressed/stone, plaster original2K diffuse and exact1K
aux maps (not whole-house2K claim). Same source geometry/poses,
layers/shadows/native contact/query/cell mask, other three slots
untouched. Actual camera away restore / return rebind both PASS.
No new model/asset files, resolution downgrade or game rule change.
Both native runtime exit0, no diagnostics; no Web/raster/phone.

### Native Duel true authored woodland

Actual default Duel baseline six own forest resources each 1,666
triangles alpha-card fallback, four visible, 25-cell full current.
Candidate native-only exact scope reuses bounded original-authenticated
five-beech mature woodland: two visible stocks1/7, 28,540 tris each,
25 exact cells each; other groves unchanged by cap. Original resource
mesh/pose/layers/query/fog/locations unchanged, camera retirement and
return reuse cached source, immediate scope-loss retirement confirmed.
Source budget accounted peak35,651,584 under36,350,636; source
work samples max61.113ms /127.456ms, first full grove 12.446s/9.25s
in independent native runs (variance, no FPS claim), min gap2 and
no incumbent frame overlap. Final sticky paid-house frame guard
parser pass, no separate paid-house clash run. Native only,
no Web/raster/iPhone/public claim.

### Native 4P/6P correct hall eligibility and larger six portraits

Actual baseline completed selected barracks incorrectly enabled cavalry
button; actual native callback rejected wrong building without debit.
Exact native 4P/6P presentation now disables incompatible unit and
shows required hall, retaining the existing real button, source portrait
and price. Actual 4P paid barracks245ticks then spear paid30F20W
[163,128,72]→[133,108,72]. Actual 6P barracks cavalry disabled
with stable requirement; paid stable84W [125,100,64]→[125,16,64],
completed254ticks; same stable cavalry native enabled, spear/bow
disabled requiring barracks, normal horse paid43F12W15I
[141,112,128]→[98,100,113], queue9s. Actual 6P 15 observed tile
instances across build/economy/train, 13 unique roles, same source
textures/price/callback; portraits28×28→42×42 logical, 2.25× displayed
area, contained within tile. Original 128/512 assets unchanged, not
new icons or resolution upgrade. Six actual native runs, two parsers
exit0/no diagnostics. AgeIII siege workshop not mounted; no physical
touch, Web/R218 or phone/raster/public claim.

### Combined second-batch native and private export gate

Combined exact changed/new source blob list before final documentation
append SHA-256 cf8a748ef5007ef55f6c160c331620aa7bba639075971e096ab236709fb92cc4,
unchanged after tests. Warm Godot4.6.3 import exit0 zero errors,
13 historical duplicate UID warnings. Actual combined native R102
title→paid AgeII→infantry research tile→pending save/restore→learned
state→actual next troop at tick756 passed, original FIFO head
6.0→5.9s and future spear5.1s; actual combined runtime exit0.
Private Web export exit0 zero errors, 13 historical duplicate UID
warnings, nine files totaling306,699,663 bytes. Documentation append
only after these tests. No new actual browser raster or iPhone test;
the previous runner screenshot is not this candidate. No publication.

### Third-batch native control, strategy, material, title and private Web gate

This grouped candidate starts at exact Main d4fdb61, whose canonical
check #34 had 12/12 actual passes. Existing native R102 and 4P modes
remain the default; original R218 private Web route is kept.

- Native repeat construction: actual 4P and R102 6P at requested
  844x390 (native 1168x540 logical) expose a toggle with the ordinary
  per-site 45W cost. Two separate legitimate touch releases paid
  45W each (142->97->52W), distinct builders1/2, with blocked road
  preview and mixed second touch uncharged. Explicit stop kept both
  paid sites, completed174/141 ticks respectively on combined code.
- Native R102 existing army shortcut selected real spear8/bow9.
  Direct touch move created paths22/29. New ordinary Stop callback
  (79x54 logical) cleared paths/goal to idle and preserved bank/tick,
  selection and HP. Six actual ticks held position; reissued direct
  move advanced both; switching to worker hid Stop. No new model
  authority outside exact native scope; attack-mode Stop not tested.
- Native AI exact combined R46 policy candidate: actual ordinary
  cavalry I paid45F20W15I and horse9->7.2 seconds; separate mature
  TierII actual field9, 8 employed, worker already paid35F15W at2457,
  worker ready2577 unchanged. Optional cavalryII paid70F35W35I at2470,
  preserved reserve153F128W55I, completed2810 horse7.2->6.1 seconds,
  next paid43F12W15I horse born2871. Strict active worker/research
  roundtrip exact408469 characters with scheduler chronology. Normal
  2x40F->30W and 1x40F->15I paid market deliveries verified. The
  market-heavy separate case with depleted resources and 9 idle
  workers correctly refused unsafe research (HOLD), not a full-match
  pass. R218 paired native result byte-identical; final infantry I
  not repeated independently after the additional cavalry policy.
- Native 4P middle zoom six visible groves: two five-tree source
  groups (57080 triangles) -> three three-tree groups (51372),
  near maximum unchanged, furthest original cards restored, genuine
  same donor/pose/material/fog footprint. At size75 gradual zoom,
  five -> nine full source trees, not guaranteed instant jump. No
  raster or phone FPS proof. 4P four existing authorized detailed
  workers use original AmbientCG CC0 2048 C/N/R for eight tunic/cap
  source roles (24528 clothing triangles). Worker/spear/archer hold
  same texture instances; original body, rig, dye, tools and
  geometry cap preserved. Near actual worker20.09px, zoom60 retires
  details, return reuses cache; no cavalry/raster/mobile claim.
- Native title replaces opaque mode cards on supported landscape
  with a compact translucent command rail, actual source title art
  unchanged, right clear width 40.8->54.9% at requested844x390 and
  38.3->54.9% at 1280x720 / 1350x1080. Native actual six layout
  tests on combined code passed, same control instances,
  choose2/6/4, records open/close, actual 4P Start; portrait remains
  original responsive path. Simulated CSS scaling is arithmetic,
  not physical iPhone or rendered browser verification.
- Existing single canonical job extends its actual native 6P smoke
  (same 90s stage and 10m job timeout) to paid45W housing (110->65),
  manual save, actual return title/Verify/Continue exact paused
  tick4 canonical match, paid site/bank/fog unchanged, saved bytes
  untouched, Resume tick5. Integrated local actual script and
  exact Python receipt PASS, saved40432 bytes. No additional workflow
  or job; no test-only source injected into gameplay.
- Private explicit R402 R102 fresh-only browser gate keeps default
  Web and R218 unchanged. On manual owner-only `r102-range`, one
  private export + one fresh browser R102 route requires exact model
  and geometry, real tickzero resources and same view/router/epoch,
  no save/research, actual ticks and title+field PNG. Existing
  `range`/ `full` options still 4P+R218. Report and actual screenshots
  only, 7 days; matching metadata without actual PNGs is HOLD.
  Native gate/identity and negative receipt checks passed separately.
  No new public entry, no dispatch. Actual Web R102 still HOLD;
  native save/research do not imply Web capability.

Combined exact changed/new file manifest before this documentation
append SHA-256 2f594e4aa89dbc4cdd6b8126825e8689f33777a8c1460834b17e653131b501a8
matched after tests. Godot4.6.3 warm import and private Web export
exit0/no errors, 13 existing duplicate UID warnings each. Nine
export files 306,724,603 bytes; PCK 268,573,836 bytes SHA-256
d0630bb2451e34d3a1cdf3bf963c959307d41db9e2e7c4332b527147df6c2797.
First import attempted without writable home had environment errors
and is not counted; exact source retested successfully with writable
isolated HOME/XDG directories. Actual four/R218/R102 private packaging
all passed original hash/argv validation; unchanged source original,
no actual Chrome run or new rendered screenshot. YAML/Bash/JS/Python
syntax passed. No new public deployment, no asset downsampling/deletion,
no physical iPhone, full-match, GPU or FPS validation.

### Fourth-batch native strategy, combat, private large battlefield and saves

Source starting Main 80fb179, canonical #35 12/12 actual checks,
including real native 6P paid housing/Save/Continue. Seventeen
qualified candidate patches applied sequentially, then two narrow
integration regression fixes. No extra CI workflow, no public release.

- Actual native R102 late industry: when all ten home natural piles
  exhausted and 9 workers idle, ordinary paid first woodlot45F8I,
  second farm100W, existing reseeds20F4I (generation 2/3/4), real
  managed deposits96W and added farm192F by5900, 5 active vs2 at5200,
  paid recruits field9->12. Strict recovered industry save 463445
  characters exact. Actual healthy AgeIII settled economy then
  ordinary paid bow20F38W tick5031 and spear30F20W tick5096, waits
  until enough genuine funds, house45W tick6864, completed native
  capacity20, paid bow7098 and spear7163; field12->16 by7280,
  equal eleven workers, real 1576F/208W deposits, bank1351/202/47,
  retained full reserves. Strict 491716-character session exact
  and next tick7913. Integrated corrected model test exit0 and logs
  byte-identical to qualified predecessor.
- Actual native tower assault: normal AI paid workshop100W30I/crew
  45F65W30I, enemy actual tower paid80W25I. Baseline unarmed hostile
  worker caused all four escorts to leave and tower remained220HP;
  corrected native exact R102 maintains escorts, genuine four
  hits220->100, stopped when actual military approached radius4.
  Actual allied defense: supported allied keep only when currently
  attacked/visible and insufficient existing guards, one normally
  paid bow inflicted 95->70.3 HP, retained home three actors and
  resources, own attack still first. Both integrated clean logs
  identical to separate proofs, R218 actual 105 ticks byte-identical.
  No full AI-versus-AI match or phone FPS claim.
- Native 4P/6P two tactical groups stored from actual army and paid
  reinforcement (id40/id60). Camera-offscreen recall selects exact
  living members, no free orders or cost, actual subsequent movement.
  Actual enemy killed native member, pruned to survivor; forged
  enemy/worker/dead ID refused. Optional group checkpoint absent
  preserves previous bytes. Guarded advance uses ordinary movement
  and visible enemy in range, resumes exact destination, no chase
  into fog. Real 4P combined barracks70W/reinforcement30F20W,
  two stored groups, guarded contact; real Save/Verify/Continue
  slot57616B tick492, exact active plans and both groups, bank/HP/
  focus/tick/site unchanged; actual Resume/recall, enemy HP70.3->0,
  bow goal(52,-23) at580. Actual 6P same real flow slot45156B
  tick525, resumed contact70.3->45.6, bow goal(51,-139) at593 as
  hostile retreated, no pursuit. All 2709 source files matched
  integrated original before/after; no selection/orders on restore.
- Native animations: actual 4P villager cancel work then direct move,
  historical model work retained but stale harvest no longer plays;
  all observed move Walk, settled Idle, genuine gather_wood and
  cargo carry on reissue. Native6 real three committed bow hits
  ticks67/77/87, HP95->70.3->45.6->20.9 unchanged, authored attack
  2/10->10/10 sampled ticks, target hit0->5/10, yaw faces actual
  visible target; initial hidden rejection preserved. Actual native
  paid horse84W stable and43F12W15I horse, 12/12 movement heading
  dot -1->+1, actual hits18 ticks381/391 same, lance faces target,
  source rig/fees/pose preserved. Combined first horse test had
  one Idle among twelve move samples from same-frame wallclock
  expiry; exact scoped Boolean now reused by donor in same process
  frame. Final exact agent fixture and parsers pass12/12 Walk;
  unchanged damage, angles and idle on arrival. No fabricated
  authored mounted thrust (not in current licensed source).
- Actual private native optional 389 hex battlefield with distinct
  geometry/model/manifest: equal per seat660F840W240I, six keeps,
  54 actors, 5 AI, 151321 fog cells vs113569, +33.24% grid,
  +35.03% walkable area and per-seat land11713.9m2. Actual paid
  scout reached beyond old radius and paid45W built house. Existing
  337 normal and R218 unchanged. Key106 with exact native flag
  remains no-save; separate key107 with explicit native
  `--vc-large-six-native-save-research` admits distinct strict
  model/session/view/storage namespace only, no 389 Web or normal
  admission. Actual title Start, paid house126->81W, real Save
  tick274 and separate fresh process Verify/Continue exact paused
  bank163/153/72, house, both151321 fog masks and canonical, Resume275,
  Return real hub, original record bytes unchanged. Prior 337
  active guard+group in same isolated data exact Save t15 and
  Continue/Resume21, actual recall8/9, old absent model/view bytes
  identical and 389 record unchanged. Larger mode rejects unadmitted
  group/guard metadata and old storage readers reject its wire.
  First integrated large negative assertion expected a deeper
  error than real schema reject, test harness exit10; valid saved
  record preserved and subsequent actual fresh continuation plus
  detached model explicit rejection pass, no repeat Start/Save.
  Original no-save key106 route previously tested; not rerun on
  exact combined batch. Normal noarg title layout/Start and native
  337 canonical six paid housing traditional Save/Continue pass.
- Private native 389 minimap exact existing incremental source
  updates reuse dirty mask: actual same 54 actors, same seed6
  tick2->62 8-cell route, 668 new explored; full16384 source
  RGB samples->75 changed pixels, same128x128 and exact full raw
  cache oracle, current/explored/presentation/coverage hashes
  and immediate headless texture readback equal baseline/candidate.
  Single native sample fog refresh28.244->16.088ms with about
  720KB CPU reverse/cache; no lowered detail. Both had same
  immediate headless palette oracle/readback mismatch (baseline
  harness exit4 on that assertion), not physical raster proof.
  389 currently does not load all exact 337-specific HD material
  bindings: not an equal-art memory or speed comparison, no
  iPhone or GPU performance claim.
- Real native R102 terminal result: three living keeps820->0
  only at ticks946/1489/2059, actual player defeat and freeze,
  six rows and new winner-first two team summaries with genuine
  kept/civic/army/resource counts. Five requested narrow/portrait
  logical sizes no horizontal overlap; actual Rematch new exact
  R102 no old slot mutation + live tick, separate true Return to
  title. Combined 6P end-to-end passed. Actual Duel terminal
  detected duplicate team cards (old conditional plus new);
  remove exactly legacy duplicate and rerun actual paid opposing
  spear/army, keep820->0 tick999, 2 real seats and 2 team cards,
  844x390/375x667 geometry and actual Return pass. No 4P terminal
  full match proof or physical iPhone/raster claim.

Combined before supplemental fixes 27-source Git blob manifest
SHA 06bb1fe2aa6a5b022075154b43bbfb24c9283c9c6bb6b7befba17b44c553263f
and exact root warm import4.6.3 exit0, 13 existing duplicate UID
warnings, zero errors. Integrated canonical native 6P actual paid
housing/Save/Continue and real title six layout tests + real six
terminal/rematch all exit0. Two exact tested supplemental fixes
applied (one debrief line, three mounted same-frame files); final
28-source manifest a79648011ac363498333c8bc36cb429ef843c6f5f6af2c098d6948b8b188cec1
matched after final private Web export4.6.3 exit0 no errors, 13
historical duplicate UID warnings. Nine files 306848059 bytes,
PCK268697292 bytes SHA256 4fbddaf6eba8a80109b04e40848a658cae2d5d9853de7b30588c78d88368ee44.
All three exact private stages four/R218/R102 prepared with
unchanged originals and only intended arguments. No actual browser
run of this candidate, no physical iPhone, no new rendered screenshot.
Private R402 R102 fresh-only Web gate unchanged, Web save/research
still closed pending actual browser evidence, and 389 remains native
private only. No public deployment, asset deletion or downgrade.

### 2027-01-01 fifth private integration (after 79ea9a2)

- Actual native private 389 HD restore: four original 2K terrain maps,
  authored masks and identical immutable ground atlases fresh/restored.
  Real wood76->0 (6 gathers,19 released cells), paid house126->81W,
  Save423, exact paused Verify/Continue with both151321-cell fog masks,
  Resume424; exhausted wood remains hidden, original record unchanged.
- Actual normal native 4P/6P paid Age II repeat watchtowers, two each
  at80W25I, distinct builders, 18/26 physical blocked cells; cap2 and
  protected-road reject without extra fee; 132/91-step actual routes
  avoid both towers, strict model restore bank/sites/route identical.
- Actual native wall UI: direct worker touch, real 30W paid wall,
  three-cell preview; genuine Pause/Save tick17 (40728B), exact paused
  Verify/Continue, Resume18, completed HP160 tick136. Licensed CC0
  406-triangle original mesh and two original 2048 material sets.
  Enemy actual hits160->148->0 t253/383, hidden/unpickable wall and
  all3 collision cells freed; original saved record unchanged.
- Real native ranged effects on R51/R102/Duel: committed hits and
  timing equal prior qualified logs byte-for-byte; bounded tracer,
  contact, fog/death cleanup, Duel attack10/10 and recoil5/10.
- Actual five-AI practice selection and compact title: physical
  844x390 and logical landscape/portrait/rotation targets tested;
  normal five bots each10 away vs practice each10 home, both live.
  Real normal paid45W house record40428B t4 verified unchanged
  after practice, no-save practice rejects save, normal re-entry works.
  Normal6 opening guide genuine deposit8, paid70W barracks, paid
  spear, direct ground move then auto-hide; guide absent in practice
  and native private389 mode106, both live. No 389/practice Web route.

Root warm import4.6.3 exit0, zero errors and 13 historical duplicate
UID warnings. Initial parallel test processes exited137 externally
before receipts (cause unverified), two other starts interrupted130
for resource coordination; retained original logs and serial retries
all actual PASS. After native tests and final private Web export,
24 modified/new source blobs (including two generated script UID
files) exact manifest SHA256
 e02dea3f075e9f3c7a71665ec85d04cdbf323f7081db6877cdf8dacbd9ecfc13.
Web export exit0 in21 seconds, zero errors, 13 same old UID warnings;
nine files306886611 bytes, PCK268735844 bytes SHA256
6c852fa327a27bf390241a8b88c6a41810a88a2c1380ffcdc6b1f3c620587ea3.
Private four/R218/R102 stages exact artifact hash and intended argv
verified; no actual browser test/screenshot or physical iPhone test
for this candidate. Private R102 fresh-only Web guard unchanged;
no public deployment, no asset deletion/downgrade.

### 2027-01-01 sixth private integration (after 71aca421)

- Native actual paid gate45W: three real cells closed until build,
  original licensed CC0 1368-triangle arch with two genuine 2048
  material sets, allied passage and hostile detour. Exact root
  practice108 combined gate/pause/profiles proof: completed tick161
  HP200, worker carrying8 crosses real center, live process freezes
  tick304 before save and after restore. Actual dedicated40900B
  practice file, title Verify/Continue, exact new paused actor/gate/
  cargo/bank/fog/camera/AI timers, Resume305/deposit8 tick312. All
  three prior normal slots unchanged, cross-profile reject.
- Actual root gate foundation inspector: paid45W, real portrait and
  remaining time; hostile attack kills builder HP30->0 in27 ticks,
  stopped12.2 seconds unchanged, direct successor3 resumes no extra
  fee/reset. 163 ticks completed, card cleared, own center pass,
  hostile deny and global blockers unchanged. Earlier genuine
  independent 4P/6P housing inspection tests also passed.
- Native pause folio shows actual paused battlefield behind left
  command panel; actual normal4/6 Save, Resume, cancel/confirm title
  tested independently. Root practice Save/Continue and real freeze
  passed; four viewport sizes estimated CSS targets52/50/44.53/52,
  no overlap, existing one-signal callbacks; not physical touch or
  raster proof. Quality callback retained, not separately toggled.
- Private native389 key107 original HD keep: authentic donor15600
  triangles, retained8570 query,60 footprint cells, original 2K
  masonry. Root real paid house134->89W, Save297, verified exact
  paused Continue bank163/161/80 and151321 fog, Resume299. Immutable
  fresh/restored material/pose/geometry receipt1581B SHA256
  9afeb753dd0b4c36cc92f0e082c9d3ba692803691e45413af2676db7b3338434.
- Actual combined Duel transient wounded infantry bar: identical six
  committed bow hits166/182/194/215/225/235 and HP66->53->40->27->14->1->0,
  attack10/10 recoil5/10; first true53/66 ratio in 30x5 logical bar,
  one noninteractive overlay, expiry/offscreen/fog/death clear.
- Actual nearby AI counterforce: two visible committed keep attackers
  at475, paid bow56 attacks otherwise uncovered enemy17 instead of
  leaving home. Genuine damage95->70.3 at486; unchanged normal bank,
  payments and distant orders, exact strict328610B model save restored.
  Prospective model baseline/single-attacker/R218 105-tick parity pass;
  paid facility/castle-specific trigger not separately validated.
- Prospective exact23 real bounded natural five AI versus passive
  seat0, no injected resources/direct orders: 3000 ticks294.9s exit0,
  all AgeII by900 and AgeIII by2100, one keep destroyed, no winner.
  At3000 live timber bank39/4/43/14 despite food418/301/268/334;
  no woodlots/markets and only two workshops under construction,
  no siege crew/research. Observed shortage, not a proved cause;
  no unqualified economic or late-force change in this integration.

Nine candidate patches exactly matched the preflight23 blob manifest
3fdc69c83ebe6980d4af19d395d864fc2cc0e8c322d5ef5698519842054f2771;
removed one trailing blank EOF line from the R102 model (whitespace
only), root warm import4.6.3 exit0 with 13 historical duplicate UID
warnings and zero errors, added generated folio .gd.uid. All 24
modified/new source blobs survived root native tests and final export
unchanged, manifest SHA256
c53add60c0f0f163eae42fc2cfe62a8cd72846912145483a30e0c5286f490749.
Private Web export25s exit0, zero errors and the same13 warnings,
nine files306926899 bytes, PCK268776132 bytes SHA256
fed35908ed7a59d832afbc8c401347f4ac141c208e421847f249db78f8a9e788.
Exact four/R218/R102 private stages prepared, original pins and intended
argv checked. No actual Web browser game screenshot or physical iPhone
for this candidate; R102 fresh-only Web guard remains, no private
practice/389 Web admission or public deployment. No asset deletion or
downgrade.

### 2027-01-01 seventh private integration (after 1e080c53)

- Real native paid fort repair: wall30W and gate45W, actual enemy
  ordinary damage wall160->148 t319/gate200->188 t415; true selected
  worker tap and repair inspector show next8HP/2W, then4HP/1W.
  Paid wall repairs t349/379, actual gate partial repair t445 then
  Pause/Save42736B, Title Verify/Continue exact paused gate/actor/
  bank/blocked/fog/original file, Resume final4HP/1W t475 bank182->181,
  HP200. Own passage/hostile detour/global collision unchanged.
  The attacker uses actual ordinary model route and damage, not a
  claimed AI strategic test. Earlier fixture fixed-site-ID failures
  preserved and corrected in the test only.
- Private native389 original authored Beech woodland: real key107
  title Start, visible own wood1 with140 wood/19 cells, previous1666
  triangles -> five original trees28540 triangles,15 source parts,
  original2048 leaf/1024x2048 bark maps and native query intact.
  Actual camera away restores old mesh, return reuses exact source/
  texture and query; stock/solid/fog/visible state/tick2 unchanged.
  First root title-only HOLD with old viewport preserved; corrected
  test1280x720+12-frame settle passed, no source change. Cap2 groves,
  one actual verified; private native only.
- Native title strategic charts use actual source coordinates, not
  synthetic team formation. Actual 2/4 model keeps/team/neutral
  centers exact (2/3,4/5), authenticated six/practice6/7,16 choices
  across four real title layouts including portrait/rotation, no
  overlap, estimated CSS targets44.78/44.44/44.14/44.78. Large chart
  in landscape, compact chart in portrait. Real4 Start canonical
  stage exact positions tick0, record predicate/copy checked (not
  record readback in this fixture; actual prior practice restore
  tested separately). Schematic, not a screenshot.
- Actual native timber candidate: same genuine natural t2575
  checkpoint with five wood workers/five finite slots, bank222F/2W/
  162I, real idle villager99. Normal paid woodlot t2640 costs45F/0W/
  8I (238/2/162->193/2/154), real first +8 wood delivered t2999.
  Paired520 ticks baseline ending[366,38,132] vs candidate[321,46,124],
  identical field6. Terminal strict save at tick3095 exactly future
  AI boundary failed; retained log, one corrected425-tick harness
  reproduced payments and output, stable tick3000, next_tick3004,
  strict save/roundtrip845320B SHA256
  7701d774b5cd940cc287711428fa0b1b45612b6da1d32518de9d348d6060f265.
  No model/validator change. R218 parity105t. Exact prospective
  seventh11 source natural3000-tick run293.45s vs exact sixth baseline:
  all samples300..2400 identical; actual seat5+1 woodlot/+8 wood,
  bank334/14/132->289/22/124, exact fee, other armies/ages/worker
  counts/defeat/winner same. This proves timber output, not broad
  military outcome or full match. A later genuine replay through3450
  showed both normal paid workshops completed, seat5 siege crew
  spawned3444, seat3 queue2s left; no construction bug/patch.
- Actual normal4/6 AgeIII UI: prior baseline tile disabled despite
  paid farm; new visible-owned-farm navigation no payment/model order,
  true prerequisites and UI AgeII80F60W30I, farm100W, delivered24 crop
  through normal model operations, actual guild button pays40I,
  displayed24s progress, no-fee navigation back, AgeIII t1210/1147.
- Actual default4 R51 cavalry: paid stable84W and horse43F12W15I,
  original56-bone/10444-triangle donor, 12 walking samples all forward
  dot+1 vs baseline-1, same-frame Walk instead of erroneous Idle.
  True attacks522/532 HP95->77->59, same damage/cooldowns/payment/
  event rows, correct lance direction .999887, saddle error<2um,
  hidden target rejected. No authored attack clip claim.

Six exact preflight patches applied in order, all11 candidate source
blobs matched (only manifest delimiter normalization). Root warm
import4.6.3 exit0,13 historical duplicate UID warnings, zero errors.
All11 source blobs unchanged across root native tests and final Web
export, manifest SHA256
28bf0e5e191bdfd78171f8551e5587168c72bf2102b6179eb2f041f132cfb3a3.
Private Web export31s exit0, zero errors, same13 historical warnings;
nine files306940739 bytes, PCK268789972 bytes SHA256
e28f5e56ef3ff4d59e72bed1a05342b8b9636a2f0b988c6992c77774b9e41735.
Exact private four/R218/R102 stage source hashes and intended argv
verified, not actual browser run. No new raster screenshot, physical
iPhone test or public deployment; no private389/practice Web
admission and no R102 save/research admission. No asset deletion or
downgrade.

### 2027-01-01 eighth private integration (after caf931d1)

The previous seventh title regression is fixed on main: Godot's
unconfigured 64x64 headless dummy window is not a physical canvas.
The unchanged six-player native smoke reproduced exit1 before the
fix, then exit0, with explicit 844/667/375/844 layout checks still
passing. Canonical #40 on caf931d1 succeeded (12/12 actual checks).
No workflow weakening or native/Web physical measurement change.

- Six-player wall chain: normal explicit touch re-arm and actual
  individual workers 1/2/3 pay 30W each, bank110->80->50->20;
  centers(45,-127)/(48,-127)/(51,-127), nine authoritative continuous
  occupied cells, three visible sections at160HP tick155. Invalid
  overlap did not charge. Strict active model save round trip exact.
  Maximum six separately validated sections; full six-section cap,
  full title Continue and busy/insufficient-worker edge not separately
  qualified in this receipt. Native only.
- Standard 4P and 6P roadside landmarks preserve the original 168
  triangles (96 masonry/72 timber) and use the original shared
  2048-square stone C/N/ARM maps; exact timber material, banner,
  placement, layers/shadows and query/authority unchanged. Actual 4P
  flag1(36,36) tick80 and 6P flag2(0,-90) tick96: camera away fallback
  and return reuse identical source objects. Central landmark geometry
  parity checked, not separately approached in the live matches.
- Actual ordinary paid 4P workshop and siege crew: original 7,304
  triangles, five surfaces and four rigid wheel bones; positions,
  indices, UVs/materials exact, normal/tangent repack maximum measured
  error0.000145823 (not bitwise equality). Actual 12 movement increments
  roll the wheels by the expected signed distance; real stationary
  damage at ticks2154/2169, enemy95->91->87; hidden targeting rejected.
  No new damage calculation, forged animation clip or Web admission.

Combined root native fixtures all exit0, zero diagnostics. Receipt
SHA256 wall `9c9ff605aa0399f5668b1551397f6e10dc6016764a3af415aca8edab18554392`,
landmark4 `79313a98df2c95a4ca10192bf849233a7c23d5c567c086f322cfded3ccafffd8`,
landmark6 `479c6ed97c5ace5bafc3d3e09b349982b0790e108226008eac8be961a6e1d0d0`,
ram `2b4ea983ea6c462754bc8324be6e44f728db5ddcc0cd7019de07bd530049692f`.
Godot 4.6.3 warm import exit0,13 historical duplicate UID warnings,
no errors. Private exact-source Web export19s exit0, nine files
306955111 bytes, PCK268804344 bytes SHA256
`ab55af8af5b87f1358b7ae45b462d0c4cb48af1af341b480adb5d4e08e8f9a99`,
zero export errors, same13 historical warnings. All six source blobs
(including generated ram script UID) exact before/after export;
manifest SHA256 `7382b7b6a5813b4e9ea427700dbb444ae8bcb63776989822f446bda43e1505a1`.
No actual browser or physical iPhone, raster screenshot, public
release, asset deletion or downgrade.

### 2027-01-01 ninth private integration (after 99d9cfc1)

- Actual normal native 4P and 6P paid selected barracks FIFO:
  spear/bow/spear/bow, four reserved slots. The selected queue uses the
  existing real role portraits (128/512-source dimensions), remaining
  time, and count; noninteractive strip is inside the safe layout and
  does not overlap command buttons. Full 4/4 disables both training
  buttons; actual first birth reopens one slot. Global reservation 14/14
  (13 alive + one in other hall) disables training even with funds;
  rejected action does not charge. Ordinary paid house increases cap
  14->20, real paid training becomes available again. Actual model
  authority, prices and queue order unchanged.
- Standard native6 real market: ordinary barracks70W, AgeII80F60W30I,
  paid market90W25I at (39,-112), 19 physical footprint cells, original
  494-triangle body/query retained until complete. Actual authored
  9,130 source triangles, original licensed wood diffuse2048x2048 and
  auxiliary1024 maps, original fabric2048x2052 and normal1024x1026,
  exact original pattern/atlas preserved. Actual selection hit, roof,
  footprint, current fog and authority unchanged. Camera away/return
  reuses exact source materials/maps/query; semantic cache bounded4.
  Earlier independent renderer diagnostic was fixed in this integrated
  patch by retaining original material resources; combined rerun clean.

All three combined actual native fixtures exit0, zero diagnostics;
capacity4 log SHA256 `cb67018f9e0b9dd2825d2bae763c3d92057cb61e1e4357c38c63c82631b5af4d`,
capacity6 `48429723e90b97cc9b690e093530460ab471f5998ba23668194a7405a7a8066c`,
market6 `ebb6c394421cfe302dfe7b80448b8f7a2ecb47ffe873b05ed70bfcbba73f1efa`.
Godot4.6.3 warm import exit0,13 historical duplicate UID warnings,
zero errors. Private exact-source Web export22s exit0, nine files
306961063 bytes, PCK268810296 bytes SHA256
`879fc1b97571125bc08da2d5ad2e0cb52400b9a2ade83004f3550a9e44f31a05`,
zero errors,13 historical warnings. Actual five Git source blobs before
and after export exact; manifest SHA256
`d6883ce95433deec59e041ec99b75e5c83566796c7de606a9e18138bae573c0e`.
No actual browser, iPhone, raster screenshot or public deployment.
No new assets, deletion or quality downgrade.

### 2027-01-01 tenth private integration (after ed329085)

- Standard native 6P normal paid military: three ordinary spear
  payments (30F20W each), actual one-finger box selection and direct
  ground click, four actors 8/9/60/61. Avoid an occupied friendly cell;
  four distinct destination cells and four actual arrivals at tick459.
  Strict active cohort checkpoint restored exactly (155704 bytes).
- Standard native 6P paid four-melee group attacked an actual enemy
  paid 30W wall. Old predicted cells had only three distinct contact
  goals; new command assigned all four distinct goals without changing
  attack prices or damage authority. Actual wall HP160->112 at tick790;
  not a comparative DPS claim or a 4P acceptance result.
- Standard native 6P actual paid AgeIII forge: original 2,053 triangles
  replaced in the view by the existing authored 9,334 triangles,
  fitting the exact 31-cell physical footprint. Seven cached semantic
  materials and 15 source textures, including original 2048-square
  stone/timber diffuse, normal and ARM maps; original gameplay/query
  geometry retained. Actual point selection and away/return verified,
  same material source objects and authority at tick1308.

All three combined actual native fixtures exit0, zero warnings/errors.
Formation log SHA256
`b131f08f355422e215c2f32629df17c3b9241e6e8ec785c854d1671017b7ed68`,
frontage `10df73ba079e965e6a763a28a1d9d7c497fa5a076d4d2880a675e7ac654db5c9`,
forge `937b6e50233bb2b69aae86f52309f24e4934ef9873106a8da8258585e8663187`.
Godot 4.6.3 warm import exit0, 13 existing duplicate UID warnings and
zero errors. Web export not repeated for this native-only batch;
browser, raster screenshot, physical iPhone and public release not
verified. No new asset file, asset deletion, or quality downgrade.

### 2027-01-01 eleventh private integration (after f4370c12)

- Actual standard native 4P/6P enemy spear and bow deaths: existing
  original role GLBs and their 1.5s death clip, measured pelvis motion
  0.798928m. Real lethal hits: 4P ticks270/560, 6P ticks97/163.
  The actor is removed from gameplay and collision immediately at
  zero HP; visual-only corpse expires after15 ticks or is retired
  offscreen without replay. Four actual casualties verified. No
  staged invented animation; rapid fog changes, tower lethal and
  own HD body selection were not separately qualified.
- Actual 4P/6P build affordability: two ordinary paid houses45W each,
  wood110->65->20. Third precise legal plot is rejected for insufficient
  funds without a charge, shows 欠25木 / 並非地點不可建, keeps already paid
  works, and resumes normal paid construction at the same plot after
  actual collection20->52 wood. Third payment leaves7 wood, and
  authoritative footprint checks remain unchanged (9/13 cells).
- Actual standard native 4P compact command palette: maximum logical
  button height75 (previous isolated baseline150); real 44x44 portraits
  and original prices/status/callbacks. Three responsive checks at
  844x390,667x375,844x390 yield estimated minimum touch targets54.17,
  44.44,54.17 CSS-equivalent pixels; not measured on a phone. Real
  70W barracks, four paid30F20W spear queues and full-queue rejection
  preserve population and costs. Actual locked AgeIII workshop label
  matches authoritative reason and price100W30I across all three
  tested layouts. No 6P palette claim.

Combined root six native fixtures all exit0 with zero warnings/errors.
Log SHA256: death4
`1d2ee5f28025603332931777aebc5b5fc8f490948c957ee94dd73d796735e82e`,
death6 `d2d44cf12dc8992334abb91aa618730745c67a3990238257667f002b2c2f00a1`,
afford4 `58ff156563d8fb3e820b944d9dda36cf4e103ce6291ecc75bb4a03b9d9a1fef5`,
afford6 `4e0bcb58f79db6b43cbe85f4236b28b236c79fc828cfc31df2accd4219953e33`,
palette4 `7fb0b66a04d13cb6f51bc5c57cc917afcab520bc212368248d4d98284fd58a52`,
ageiii4 `d366f02a95118910ad5a99cd6d35d5dc5ac64079c5e95d498c6fab84c41769ae`.
Godot 4.6.3 warm import exit0, 13 historical duplicate UID warnings,
zero errors; the new helper UID is the actual imported UID.
Web export not repeated for this native-only batch; browser,
physical iPhone, raster screenshot and public release unverified.
No new art file, asset deletion or quality downgrade.

### 2027-01-01 twelfth private integration (after 38b88161)

- Actual standard native6 paid frontier hub: secured outer flag,
  native 31-cell unpaid preview and ordinary confirmed foundation
  costing50F70W20I (124/199/114->74/129/94, founder1, site6 tick622).
  The normal 18s/190HP building hires locally for35F15W; actual home
  and local workers55/56 born under the shared population limit,
  actual local iron delivery8 at tick853. Real 12/12 limit rejects
  both queues without extra fee; actual contest holds remaining
  job, departure resumes, flag loss and destruction cancel local
  pending with no refund/ghost blocker (HP0 tick1132).
  Actual native UI Pause/Save804/Title Verify/Continue restored
  canonical exact paused state, Resume and ordinary birth at923;
  named slot original bytes untouched. Original no-hub wire219590
  bytes at tick2575 remains byte-identical, SHA256
  `4f0ec0c517c8b5fd0034953d324d4f98f01bf730d4ba1427703c27722f63ab7d`.
  Unadmitted practice state rejected. AI hub construction policy is
  NOT included; no Web/admission bypass.
- Actual normal native4/6 fresh Start loading folio uses existing
  authored1599x900 title art, no invented percentage or new 3D
  viewport. Cover verified through real router transitions and
  removed upon confirmed live battle; genuine Return and rejected
  records entry verified. No load-time or raster claim.
- Actual Chronicle verified record summaries: standard4 tick6 bank
  [115,110,24], standard6 tick32 bank[115,65,24], private389 tick274
  bank[163,153,72], exact true map/seat/objective metadata, no retained
  full payload, actual saved-slot Verify/Continue exact paused new
  model then actual Resume. Original record bytes unchanged. Four
  responsive contexts844x390,667x375,375x667,844x390 show safe geometry
  and estimated44 CSS-equivalent minimum target (not actual phone).
  389 key107 requires the exact private save-research argument:
  initial harness without it correctly held card (exit2); corrected
  same fixture with argument passed, original gate untouched.
  Corrupt-slot and eight-record upper limit not separately tested.

Combined root Godot4.6.3 warm import exit0, 13 existing duplicate
UID warnings, zero errors. Nine corrected actual fixtures exit0 and
zero warnings/errors each. Log SHA256:
legacy `8e3dd1decdea7213e963d6fafd16cdf85911cee86e2ab8e035916ca3b09bb56c`,
hub-ui `8ff97a15a20cd6332348a08b2d01f3c0b054a52faccccd664be22c055ef20281`,
hub-slot `17c06faae854c9d5b4f14178cd8d759fa136483569389b7620e78471f6fee8e2`,
hub-cap `f38c61b50c9e276ee586a681a20c68fe98cfdc80274deccda55d4bc944c39db1`,
hub-loss `a61bdc7435e1346756a50fe7ce77d38f7478fc24b83aa1930e6e5e3eaf3122fa`,
loading `0151eb596c584f1b8c031201914068902d854a1e76d46750d92f565af69ee546`,
chronicle4 `71d910c158de186aedb8d2ac9d86213fd9e938d5acc597dd0eb9167af0429e84`,
chronicle6 `88542c942fb8bf528d01faa6876faf7d8783dc248a12d8384e4c64932888b392`,
chronicle389-correct `c100570f8e6346dc5c25bdc3f877a149299635a8b4746bced8fb87c7fe54d80d`;
initial omitted-argument HOLD log
`184d25eea5789e40ad3834f45be5dd15191f673e8abc49eaad1a570871d32090`.
No repeat Web export for native-only batch, browser, physical iPhone,
raster screenshot or public release verified. No new asset file,
asset deletion or quality downgrade.

### 2027-01-01 thirteenth private integration (after 5c843c03)

- Actual standard native4 and native6 tactical minimap: single
  touch tap and drag on compact and expanded map moves the camera
  to the exact target, preserves selected actor8, model, fog, marks,
  zoom and camera checkpoint memory. Expanded map shares the
  original bitmap and Return closes it. Second finger cancels a
  map drag, no leaking world command or stale pointer IDs.
  Actual target4(10.88,21.76) and6(14.28,24.73369);
  no actual phone touch or raster claim.
- Optional native4/6 operational feedback, default off: one voice,
  low -22dB / normal -14dB, existing four original nonmusical UI
  cues. New canonical paths use byte-identical existing
  game/assets/audio/*.wav Git blobs, source notice preserved;
  generated Godot WAV import metadata and helper UID come from
  actual import. No external recordings, music, new license, or
  source alteration. True selection, paid70W barracks, paid spear
  and committed attack each trigger exactly one cue in both
  actual fixtures; rapid repeated hit suppressed, mute works,
  other-owner build/hire silent. Actual attack reduces95->70.3HP
  and continues while muted. Headless Dummy audio driver only;
  actual audible quality, iPhone audio behavior and Web not tested.

Combined root four native fixtures all exit0 and zero warnings/errors.
Log SHA256 minimap4
`285926d27cb60f0d806662e0b39f6e464954b8c9f59c7db6c42ff9e9b98298ec`,
minimap6 `63677da02a456afab0e13183753580a444cca2db40dcc00a02297e226119946b`,
feedback4 `6877ee86aec84c36d2916770429dff54829b61ef201694f10a9a21f091249bdd`,
feedback6 `c2aa9977f4b993b7d098bfb0d224f5fc5118f4063ea073ac25246af701fa29c8`.
Godot4.6.3 warm import exit0, 13 existing duplicate UID warnings,
zero errors. No repeat Web export for native-only batch, browser,
physical iPhone, raster screenshot or public release verified.
Four original nonmusical cue copies only; no asset deletion or
quality downgrade.

### 2027-01-01 fourteenth private integration (after d7fd8199)

- Normal native 337 six-player ground restore: four original
  2048-square diffuse/normal bindings and three immutable atlas
  byte hashes match fresh and verified resumed play. Actual six
  assignments depleted wood stock1 from108 to0, reclaimed19 cells,
  kept108 live masks vs109 immutable masks. Actual paid house45W,
  manual Save tick300, title Verify/Continue to new canonical
  paused model (bank139/221/56, fog113569, original record intact),
  Resume advances to302. Direct unverified, ordinary late and
  wrong-large original-ground binds denied.
- Paid six-player barracks70W and stable84W get local workyard
  surfaces using already licensed original 2K maps (five each);
  19/31 actual occupied support cells and 114/186 triangles,
  exact original query geometry and authoritative state.
  Actual away/return reuses slots and meshes/materials;
  Save436/Verify/Continue/Resume rebinds both yard receipts
  without serializing temporary artwork. No clear gate support:
  gate remains intentionally unchanged. No new external asset.
- Actual native4/6 group selection role cards show portraits,
  numbers and true HP for living selected roles. Actual casualty
  drops dead role; five-role selection after normal paid AgeII,
  stable, cavalry and armour shows worker30, spear95, bow66,
  horse116, armour145 HP. Four logical viewport sizes, actual
  expanded 4P / collapsed 6P deck; no clipping/overlap or
  out-of-safe-area targets in fixtures. Six-player expanded and
  actual siege sixth-role cases not verified. No speculative
  footer patch: existing 11/11 logical footer cases pass both
  maps.

Combined root actual Godot 4.6.3: eight fixtures exit0 with zero
warnings/errors. Warm import exit0, 13 historical duplicate UID
warnings, zero errors; both new workyard script/shader UIDs from
actual editor import. Native headless only, no physical touch,
raster, Web export or browser acceptance, or public release.
ground `16132adc9127b458e958da81db760edbc9f7d231f355437fb1ef5fea54bd6112`
workyard `26977dcea375761f52a0721dde86e44f53a04b0295e2a516518de5117f4376e9`
muster4 `7d07c31b4c2a7eb1f828fec89bc606ee0013bc5cff55a571f58cb7f8dc350a25`
muster6 `aac8e68208bcc7b11c159be6ef9e76b74f39436372911ffe77c947f725fdbed4`
five4 `d491b6ab3f09dab531ff53a57071cc5f41ac154751b12ea8437fc5eb70275ac3`
five6 `45c98d6435270a5ecccf1252db1664f2d15d09be888a521458e91f127375f9a6`
footer4 `74319428cd36082b6179c8c7b4a20c596d8e61ea03c2d8080d1534a1f8d03aae`
footer6 `d369eb8700470726c2ab2749a38cda25e4baa3f6461ca8b805fbb4f224b06852`

### 2027-01-02 fifteenth private integration (after 799eacdf)

- Normal native 337 six-player own-keep villager refuge. Empty-handed
  villagers physically approach an available keep contact before
  shelter; actual hostile bow reduces worker1 HP30->17 while exposed
  at tick145, entry at153 prevents further damage and hidden target
  selection. Capacity5 includes reservations; sixth denied, normal
  move cancels reservation, exit returns same actor ID and HP/population,
  no healing, extra fee or imaginary resource deposit. Strict model
  approach/inside/mixed captures and old historical checkpoint
  (tick2575,219590 bytes) re-encode byte-identically.
- Actual native touch/command interface: paid house45W complete148,
  Refuge touch168->enter177; inside worker visual marker, selection,
  minimap and idle locator retire, fog matches authoritative model.
  Mixed inside/approaching villagers in manual Save195, title Verify,
  new paused canonical Continue, Resume196, actual own keep Exit
  returns same legal actor/HP/population/bank without altering record.
  Native logical 1168x540 mapped to requested844x390, no actual phone
  CSS acceptance or raster claim.
- Occupancy/defeat lifecycle: existing normal actors occupy all30/30
  legal keep contacts at216. Actual exit denies transactionally;
  worker7 ordinary movement frees one, same actor exits at221 and
  re-enters. Six actual opposing troops attack from legal contacts;
  keep820HP->0 at865; sheltered villager stays alive until keep loss,
  then actual death, no resurrect/refund/population/ID inconsistency.
  Strict post-loss canonical wire, practice route rejects refuge
  without state changes. No forced positions/deposit/HP/resource edits.

Three combined root Godot4.6.3 actual native fixtures exit0, zero
warnings/errors. Warm import exit0, 13 historical duplicate UID
warnings, zero errors. No new UID, art deletion, or quality change.
R218/389/Web runtime, physical iPhone, actual render and other
orientations not tested; no Web export or public release.
model `91687913bec9df4a07f6f4e60312634df1c8b196890957c26880bb9785512e1a`
ui-slot `c670c02b07b7aa78a4d678f3b0765d33ec7f5a30c1e41f9d39b7db461cff03b9`
loss-blocked `98b811cb58eb99bbbcddf5700f5a9fc7465689092261debd225842a5fbb7bc45`
