from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r361-integrated-private-source/project'
old=(B/'frontier_team_match.gd').read_text();new=(D/'frontier_team_match.gd').read_text()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks={}
def check(name,v):
 checks[name]=bool(v);assert v,name
def func(body,name):
 lines=body[body.index('func '+name+'('):].splitlines()
 selected=[lines[0]]
 for line in lines[1:]:
  if line and not line.startswith('\t'):break
  selected.append(line)
 return '\n'.join(selected).rstrip()
helper=func(new,'_r368_continue_home_material')
old_food=func(old,'_continue_home_food')
new_food=func(new,'_continue_home_food')
marker='\tif a.seat!=home_food_handoff_seat'
check('old_food_execution_exact',old_food[old_food.index(marker):]==new_food[new_food.index(marker):])
check('wood_iron_branch_only','if target.kind in [1,2]:return _r368_continue_home_material(a,target)' in new_food)
check('existing_human_scope_unchanged',func(old,'r348_military_stop_scope')==func(new,'r348_military_stop_scope'))
check('exact_current_model_identity_scope',all(v in func(new,'r348_military_stop_scope') for v in ['home_food_handoff_seat!=seat','players.size()==2','players.size()==4','players.size()==6','r218_identity','throughput_scope']))
check('helper_invokes_existing_current_human_scope','if not r348_military_stop_scope(seat):return false' in helper)
check('actual_only_own_live_unloaded_gatherer','a.id not in p.worker_ids' in helper and 'a.mode!="gather"' in helper and 'a.phase!="seek"' in helper and 'a.cargo!=0' in helper)
check('exhausted_original_owned_finite_home','old_node not in p.stocks' in helper and 'target.owner!=seat' in helper and 'target.source>=0' in helper and 'target.kind not in [1,2]' in helper and 'target.left>0' in helper)
check('target_current_visibility_before_material_read',helper.index('not _visible(seat,target.pos)')<helper.index('target.owner!=seat'))
check('candidate_current_visibility_before_material_read',helper.index('not _visible(seat,n.pos)')<helper.index('n.id!=id'))
check('candidate_same_kind_own_finite_only','n.owner!=seat or n.kind!=target.kind or n.source>=0 or n.left<=0 or n.has("farm_site") or n.has("woodlot_site")' in helper)
check('candidate_no_hidden_route','not _visible(seat,found.goal)' in helper and 'found.cells.all(func(c):return home_survey[seat].has(c) and _visible(seat,c))' in helper)
check('native_bounded_command_only','R368_HOME_MATERIAL_PROBES:=3' in new and 'candidates.slice(0,R368_HOME_MATERIAL_PROBES)' in helper and helper.count('if not gather(seat,a.id,id):continue')==1)
check('native_observation_after_acceptance',helper.index('if not gather(seat,a.id,id):continue')<helper.index('r368_home_material_handoff_committed.emit'))
for name in ['gather','_work_gather','_deposit_cargo','_forward_delivery_tick','_keep_path','_home_gather_route_seat','enable_home_food_handoff']:
 check('native_original_exact_'+name,func(old,name)==func(new,name))
check('actual_economic_constants_unchanged',re.findall(r'^const (?:LOAD|BUNDLE|GRAND_BUNDLE|WORKER_COST|GRAND_HOUSE|WORKER_SPEED|CLAIM_PRICE).*$',old,re.M)==re.findall(r'^const (?:LOAD|BUNDLE|GRAND_BUNDLE|WORKER_COST|GRAND_HOUSE|WORKER_SPEED|CLAIM_PRICE).*$',new,re.M))
check('r366_expected_base_unmodified', 'frontier_team_match.gd' not in json.loads((W/'vc-r366-integrated-product-prep/source-receipt.json').read_text())['changed_source'])
check('exact_patch_reverse_reproduces_base',h(D/'.patch-check/frontier_team_match.gd')==h(B/'frontier_team_match.gd'))
# Scope and rank arithmetic examples only, no simulation of Godot.
example=[{'id':12,'distance':4,'assigned':2},{'id':20,'distance':7,'assigned':0},{'id':15,'distance':7,'assigned':0}]
ordered=sorted(example,key=lambda r:(r['distance']+5*r['assigned'],r['id']))
assert [r['id'] for r in ordered]==[15,20,12]
# Confirm unchanged storehouse delivery also reaches this same helper.
store=(B/'frontier_compact_storehouse_match.gd').read_text()
check('existing_storehouse_native_delivery_calls_same_helper','if not gather(a.seat,a.id,node) and not _continue_home_food(a,pile):a.mode="idle"' in store)
print(json.dumps({'schema':'vc-r368-native-home-material-handoff-static-review/1','actual_parser':False,'actual_runtime':False,'checks':checks,'count':len(checks),'illustrative_rank_order_not_runtime':[r['id'] for r in ordered],'native_command_limit_per_handoff':3},sort_keys=True,indent=2))
