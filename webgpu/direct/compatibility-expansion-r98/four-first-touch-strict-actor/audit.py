#!/usr/bin/env python3
"""Static exact predicates only; not native runtime/physical touch proof."""
import itertools,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'frontier_team_view.gd').read_text()
old=Path('/workspace/scratch/539b1a9434de/vc-r97-native-hud-art/overlay/frontier_team_view.gd').read_text()
view=(p/'frontier_r51_spacing_view.gd').read_text()
# All changed lines limited to flag/hook, release dispatch, halo predicate.
assert s.replace('''# R98 only changes the ordinary actor halo for a verified native first
# physical TAP fallback. Synchronous dispatch flag, never a stored target.
var r98_initial_touch_strict_actor:bool=false
func r98_native_first_touch_strict_actor()->bool:return false
''','',1).replace('''				# With no captured direct intent, only the actual current strict
				# direct actor can win an initial touch; no wide halo retarget.
				r98_initial_touch_strict_actor=r98_native_first_touch_strict_actor()
''','',1).replace('				r98_initial_touch_strict_actor=false\n','',1).replace(' and not r98_initial_touch_strict_actor','',1)==old
assert 'return r90_compact_aim.native_surface(self) and preview_first_worker_tap_active()' in view
# Predicate-only truth table. Nearest search strictly <22 is inherited.
count=changed=0
for strict,active,production,keep,hall,tower,friendly in itertools.product([False,True],repeat=7):
 for radius in [3.,5.,8.]:
  for best in [0.,2.9,3.,3.1,5.,7.9,8.,8.1,21.9,22.]:
   if best>=22.:continue
   permissive=not any((active,production,keep,hall,tower))
   before=friendly and (permissive or best<=radius)
   after=friendly and ((permissive and not strict) or best<=radius)
   assert (before!=after)==(strict and friendly and permissive and best>radius)
   assert not (after and not before)
   if before!=after:changed+=1
   count+=1
out={'schema':'vc-r98-static-halo-predicate-audit/1','cases':count,'changed_cases':changed,'only_removed_first_touch_broad_friendly_halo':True,'direct_threshold_unchanged':True,'actual_native_runtime':False,'actual_browser':False}
(p/'static-audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(out)
