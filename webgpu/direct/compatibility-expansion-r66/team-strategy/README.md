# R66 local tactical reform — product source candidate only

The exact R56 post-export and R62 native lease proof projects share the same AI, model, map and 13 inspected dependency files byte-for-byte (source-proof.json). Existing AI already uses paid training/civic reserves, team-shared visibility, guarded satellite hauls, public sector scouting, flag investment and castle attack gates. It has a regroup response only inside the late keep-pressure branch. The ordinary expansion path independently sends each actor into local engagements, even when the local army is materially outmatched. This addition addresses that tactical gap, not a cosmetic scripted event.

## Behavior

- Runs ONLY when the existing exact four-player Timber controller chooses expansion, not human actions, home defense, existing mustering or qualified siege assault.
- Reads only currently visible hostile contacts and actual existing native HP/unit specs, with local radius 8 and nearby visible support radius 10. A healthy force is not diverted by a single scout. Two or more enemy combatants, actual weighted enemy advantage of at least 0.85 and a 1.35× ratio are needed to trigger.
- The mobile group withdraws to the closest current-visible safe owned/allied flag or its own home entry. Rally anchor and separate visible native walkable formation slots must be outside an actual currently visible hostile safety radius of 8; no enemy goal forecasting or hidden position access for planning. Tie ordering is seat-local mirrored; slot coordinates use native seat transforms.
- Friendly support decreases the apparent disadvantage; protected satellite guard and reserved castle supply guard are not redirected. The module commands only own live military actors, via ordinary native order_move. Every accepted order is logged using inherited _op_record.
- Real separate accepted move slots and safe existing idle placements are retained, no repeated replacement unless existing command or safety changes. A changed/lost rally is re-evaluated. Reacts to genuine opponent movement without fabricating an attack, free unit, health regeneration, bank credit, resource spawn, or victory.
- Holds a clustered army for 26 quiet ticks, then yields to the existing expansion policy; timeout at 156 ticks and cooldown 39 prevent an infinite retry. A decision can make at most 8 path probes. If no real native retreat move or safe position is obtained, immediately yields to inherited policy. Entry into a different inherited doctrine cancels only the retreat intention, not any live model order.
- Diagnostic receipts are bounded (256), observations only, and not an AI decision input.

## Composition

Overlay the two .gd files onto a fresh private copy of the exact R56/R62 project after checking frozen file hashes. Existing frontier_r51_spacing_scope.gd insists on exact controller script identity res://frontier_r51_spacing_ai.gd, so the isolated replacement retains that path, original extends clause and model gate; helper is additive frontier_r66_tactical_regroup.gd. No edits to original base, rules/state, maps, save codecs, bridge, UI, or economy. Do not mix with unrelated model identities by broadening the exact gate.

Actual Godot qualification not run. Required later product checks: native project parses, no-contacts/one-contact results unchanged, visible stronger enemy versus exposed low-strength mobile reaction accepted, hidden enemy does not cause retreat, own/ally support decreases disadvantage, no protected guard/human actor command, retreat orders do not debit or credit bank, mirrored local slots, rally hostile/lost/blocked recovery, quiet-bound return to existing expansion, and paid construction/economy/core win path remain valid. No screenshot/render or public deployment claim.
