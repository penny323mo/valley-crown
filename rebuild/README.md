# Valley Crown — rebuild, not a patch to the old game

The existing GitHub Pages release and its saves are unchanged. This isolated
Godot project is an original playable **mechanics prototype**, not the visual
style target or a public release. Its 2D board makes the game logic observable
before work on the 3D presentation.

## First playable slice

Two sides compete for three finite resource sites. Assign five workers to food,
wood and iron; paying to claim an uncontested site requires a unit physically
nearby. Train a timed army, choose between immediate troops, Age II cavalry and
forward expansion, then attack the rival keep or hold two frontier sites continuously for 120 seconds. Spear, bow and cavalry counter
different targets. Enemy production and expansion spend the same resources as
the player. Choose a faction and start a new match:
- Stoneward starts with cheaper, tougher camps, but cavalry requires Age II.
- Ash Riders can field faster-to-train cavalry in Age I, but their camps cost
  more and fall faster. Both sides can win by either objective.

### What would make the next slice worth playing

- **Reconnaissance and expansion:** information costs time; no free reveal or
  remote build. Losing an outpost should force rerouting, not end the match.
- **Asymmetric factions:** distinct openings and production trees, a unit or
  ability on each side that changes positioning, and at least two viable routes
  to contest the central site. Current cost, tech and durability differences are only the first step.
  Witness a real player-vs-AI loss and win before calling it balanced.
- **Mobile input:** one-finger drag box; two-finger map and pinch; tap targets
  with contextual intent and no command mode. Preserve readable objectives,
  costs and placement feedback in narrow landscape.
- **Art:** original Godot gameplay footage only. Use reference imagery to judge
  shaped daylight, matte material breakup and foreground/background separation,
  not to copy assets or introduce cinematic blur into play. First art target:
  one believable stone-and-timber settlement readable at actual phone zoom.
  Use matching camera, simulation state and resolution in before/after evidence.
- **Release:** a newly designed public build is optional only after a real
  complete match and mobile Web playtest. Never overwrite existing saves or
  silently switch away from GitHub Pages.

Run from this directory:
```sh
godot --path .
godot --headless --path . --script tests/skirmish_contract.gd
```

## 3D first session

`realm.tscn` is now the rebuild entry point. The older 2D board remains
available as `prototype.tscn` for debugging. The original 3D scene provides
a faction briefing, settlement and river crossing, contextual ground orders,
a live objective/HUD, resource allocation, paid production and clear-land
placement with timed cottage construction. No legacy files or public Pages
build are replaced. The landscape currently constrains placement, not unit
pathfinding; the 3D slice is not ready for mobile or release.

`godot --headless --path . --script tests/realm_contract.gd` checks the 3D
entry and gameplay hooks. It is not a phone playtest.

### Settlement and field controls

The 3D entry separates cottage population, barracks infantry and stable
cavalry. A paid, timed production building unlocks its unit queue; recruits
spawn from its exit. Stoneward's stable needs Age II, Ash Riders can build
one at Age I. Barracks completion is required for the human player's Age II;
the 3D AI must likewise fund and finish military buildings before training. The separate 2D debugging simulator keeps its original scenario rules.

The field has stock-linked food, timber and iron props, custom timber-and-stone
buildings and instanced meshes for the pine variants. `bash rebuild/tools/stage_units.sh .`
from checkout root reuses this project's existing CC0 actor derivatives and
copies their preserved notices; import before playing. Selected cavalry uses an original mounted
model with articulated gait. Drag one finger to select, tap context, two fingers to pan
and pinch; physical iPhone verification is still required.

### Scouting and replay

The 3D scenario limits enemy intel to the player’s current reconnaissance;
terrain persists as remembered, but new hostile activity stays hidden.
The scouting overlay uses one low-resolution mask, with allied troops, labor
and owned sites supplying vision. The sandbox AI does not yet share the same
fog intelligence restrictions. The Web workflow produces an ordinary game
export and separately replays the instrumented QA variant. Neither is a Pages
deployment.
