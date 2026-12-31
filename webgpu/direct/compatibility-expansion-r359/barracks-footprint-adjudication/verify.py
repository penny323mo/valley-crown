from pathlib import Path
from math import sqrt,sin,cos,pi,hypot
import json,hashlib
base=Path('vc-r354-integrated-private-source/project')
d=Path('vc-r359-barracks-footprint-hold-adjudication')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipt=Path('vc-r354-six-paid-barracks-spear-browser-proof/receipt.json')
source=base/'frontier_team_role_occupancy.gd'
s=source.read_text()
assert 'Vector2(1.54,0.92)' in s and 'Vector2(4.70,2.50)' in s and 'settlement in ["production_halls","production_halls_combat"]' in s
assert 'return Vector2(4.0,3.0) if estate and kind=="farm" else 2.0*HALF[kind]' in s
assert 'requested_settlement!=VALLEY_COMPACT_HALL_COMBAT' in (base/'frontier_v45_civic_parallel_fronts_match_candidate.gd').read_text()
assert 'const VALLEY_COMPACT_HALL_COMBAT:="valley_compact_hall_combat"' in (base/'frontier_team_match.gd').read_text()
def sat(a,b):
 for poly in (a,b):
  for i,p in enumerate(poly):
   q=poly[(i+1)%len(poly)]; x,y=-(q[1]-p[1]),q[0]-p[0]; norm=hypot(x,y); x/=norm;y/=norm
   aa=[x*i+y*j for i,j in a]; bb=[x*i+y*j for i,j in b]
   if max(aa)<min(bb)-1e-5 or max(bb)<min(aa)-1e-5:return False
 return True
def offsets(half):
 h,z=.85*.5,.85/sqrt(3)
 tile=[(0,-z),(h,-z*.5),(h,z*.5),(0,z),(-h,z*.5),(-h,-z*.5)]
 x,y=half
 corners=[(-x,-y),(x,-y),(x,y),(-x,y)]
 rots=[[(i*cos(k*pi/3)-j*sin(k*pi/3),i*sin(k*pi/3)+j*cos(k*pi/3)) for i,j in corners] for k in range(6)]
 out=[]
 for y in range(-4,5):
  for x in range(-4,5):
   if max(abs(x),abs(y),abs(x+y))>4:continue
   center=((x+.5*y)*.85,sqrt(3)*.5*y*.85)
   if any(sat([(i+center[0],j+center[1]) for i,j in tile],r) for r in rots):out.append([x,y])
 return out
compact=offsets((1.54,.92)); enlarged=offsets((2.35,1.25))
assert len(compact)==19 and len(enlarged)==43
R=json.loads(receipt.read_text()); assert R['blocked_phase']=='actual_native_visible_barracks_ground_candidates' and R['actual_barracks_armed'] and not R['actual_native_locally_clear_candidate_observed'] and not R['actual_paid_barracks_dispatch_pass']
rows=[]
for key in ['actual_native_barracks_armed','actual_R354_product_visual_before','actual_R354_product_visual_after']:
 q=R['receipts'][key]; n=q['n'];r=q['r']; assert n['pending']=='barracks' and n['picked']==[1] and r['native_identity']=='v218_parallel_fronts_equal_service_model_v1'
 assert q['groundCandidates']==[]
 for c in n['r316_native_local_placement']['candidates']:
  expected=[[i+c['cell'][0],j+c['cell'][1]] for i,j in compact]
  assert c['footprint_count']==19 and c['full_current_visible'] and c['native_local_clear_only'] and not c['native_legal_permission_claimed'] and c['known_blocked_cells']==0 and not c['actual_static_road_cells']
  assert [x['cell'] for x in c['actual_native_footprint']]==expected and all(not x['blockers'] for x in c['actual_native_footprint'])
  rows.append({'tick':n['tick'],'current_bank':n['bank'],'cell':c['cell'],'actual_native_cells_exactly_equal_source19':True,'actual_candidate_locally_clear_only':True,'actual_browser_filter_rejected':True,'actual_footprint_count':19})
assert len(rows)==9
harness=Path('vc-r354-next-six-paid-barracks-spear-visual-witness-prep')
expected_old=json.loads((harness/'native-source-semantics.json').read_text())['barracks_43_native_hex_mask_offsets_source_exact_sat']
assert sorted(enlarged)==sorted(expected_old)
files=['observe.js','compact.js','capture_once.py','native-source-semantics.json','seal_witness_pins.py']
out={'schema':'vc-r359-actual-r354-barracks-compact-footprint-hold-adjudication/1','actual_r354_receipt_sha256':h(receipt),'actual_hold_phase':R['blocked_phase'],'actual_native_worker_selection_and_arm':True,'actual_paid_build_attempted':False,'actual_native_placement_authority_result':None,'actual_prior_harness_rejection_reason':'hardcoded 43 enlarged hall occupancy filters all exact current native compact19 cells; native never received placement command','actual_compact_settlement':'valley_compact_hall_combat','native_source_dims':[3.08,1.84],'native_source_full_compact_hex_offsets':compact,'wrong_enlarged_hall_settlement_only_dims':[4.70,2.50],'wrong_enlarged_hex_offsets':enlarged,'wrong_harness_enlarged_offset_set_exact_match':True,'actual_current_candidate_rows':rows,'source_sha256':{n:h(base/n) for n in ['frontier_map_layout.gd','frontier_team_role_occupancy.gd','frontier_team_match.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r46_parallel_fronts_view.gd']},'old_harness_pins':{n:h(harness/n) for n in files},'next_witness_requirement':'derive exact compact native mask from source profile, require full 19 translated cells matching each current native row and same clear/no-road/visible gates, no fixed prior candidate, only one real native touch. Re-pin observation, preflight, seal and paid event site count; do not alter native model footprint or terrain/collision authorities. No retry in completed R354 run.','actual_raster_or_runtime_repeated':False}
(d/'receipt.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print('compact',compact,'rows',len(rows),h(d/'receipt.json'))
