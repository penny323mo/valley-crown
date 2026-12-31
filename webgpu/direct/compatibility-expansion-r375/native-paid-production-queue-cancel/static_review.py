from pathlib import Path
import hashlib,json,re,subprocess
D=Path(__file__).resolve().parent; W=D.parent
P=W/'vc-r366-integrated-private-source/project'
M=W/'vc-r368-native-economy-prep/frontier_team_match.gd'
V=P/'frontier_team_view.gd'
C=D/'frontier_team_match.gd'; U=D/'frontier_team_view.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=M.read_text(); c=C.read_text(); v=V.read_text(); u=U.read_text()
def block(src,name):
 start=src.index('func '+name+'('); ls=src[start:].splitlines(); out=[ls[0]]
 for line in ls[1:]:
  if line and not line[0].isspace():break
  out.append(line)
 return '\n'.join(out).rstrip()
checks={}
def check(name,ok):
 checks[name]=bool(ok);assert ok,name
check("fixed costs original UNIT ARMOUR SIEGE native table unchanged", all(re.search(r'^const '+k+r'\b.*',m,re.M).group()==re.search(r'^const '+k+r'\b.*',c,re.M).group() for k in ['UNIT','ARMOUR_SPEC','SIEGE_CREW_SPEC']))
check("original pay/train/deploy/destruction functions identical",all(block(c,k)==block(m,k) for k in ['_pay','train','_train_tick','_destroy_production_hall','_lose_keep','unit_spec','training_seconds']))
check("exact current model scope retained",block(c,'r348_military_stop_scope')==block(m,'r348_military_stop_scope'))
check("R368 gather handoff retained",block(c,'_r368_continue_home_material')==block(m,'_r368_continue_home_material'))
check("known unit spec only one actual declaration",len([p for p in P.glob('*.gd') if re.search(r'^func unit_spec\(',p.read_text(),re.M)])==1)
offer=block(c,'r375_waiting_training_offer'); action=block(c,'r375_cancel_waiting_training')
check("human/current scope plus selected owner/existing complete alive production", all(x in offer for x in ['r348_military_stop_scope(seat)','facility<0','facility>=sites.size()','s.owner!=seat','not s.done','s.get("hp",0.)<=0.','not _live_hall_site(s)']))
check("native current whole footprint required", all(x in offer for x in ['not _visible(seat,s.pos)','site_footprint','not footprint.all(func(c):return _visible(seat,c))']))
check("only queued not-active last index and cap", all(x in offer for x in ['queue.size()<2','queue.size()>4','queue.back()','float(tail.left)<=0.','tail.has("retry_at")']))
check("immutable cost taken from actual fixed native spec", 'spec:Dictionary=unit_spec(kind)' in offer and 'spec.get("facility","")!=s.kind' in offer and '"cost":spec.cost.duplicate()' in offer)
check("revalidates exact waiting entry reference and count before sole mutation",action.index('not is_same(offer.tail,expected_tail)')<action.index('s.queue.pop_back()') and action.index('offer.queue_count!=expected_count')<action.index('s.queue.pop_back()') and action.index('s.queue.pop_back()')<action.index('bank[i]+=int(offer.cost[i])'))
check("no active timer/retry/rally/model actor change in cancellation",all(k not in action for k in ['pop_front','_spawn','_pay','retry_at','rally','.left=','players[seat].deposited']))
check("no new save schema/state fields or altered existing train payload",all('var '+name not in c for name in ['r375_training_cancel_button','r375_training_cancel_snapshot']) and 's.queue.append({"kind":kind,"left":training_seconds(seat,kind)})' in block(c,'train'))
vo=block(u,'_r375_training_cancel_offer'); btn=block(u,'_r375_refresh_training_cancel'); cb=block(u,'_r375_cancel_training_from_button')
check("actual product scene/input/selection modal gating",all(x in vo for x in ['_r334_exact_native_product_count','gui_disable_input','disable_3d','title_active','staff_overview','orientation_suspended','match_paused','transition_pending','debrief!=null','match_menu_open()','expanded_map_open()','not pending.is_empty()','rally_mode','construction_retreat_actor>=0','selected_facility<0','deck_category!="train"','r272_web_route_gate_valid','r252_loading']))
check("native and current view whole footprint plus visible model",all(x in vo for x in ['sim.r375_waiting_training_offer','facilities.has(selected_facility)','footprint.all(func(c):return visible_now(c))','holder.is_visible_in_tree()']))
check("real button in compact deck not battlefield",all(x in btn for x in ['order_button(','button.pressed.disconnect','button.pressed.connect','compact_grid_add(button,compact_action_grid)','Vector2(132.,116.)','unit_name(row.kind)','compact_refund']))
check("stale/old touch callback incapable of affecting new queue",all(x in cb for x in ['button!=r375_training_cancel_button','button.is_visible_in_tree()','button.disabled','not touch.positions.is_empty()','row.model!=snapshot.model','row.facility!=snapshot.facility','row.queue_count!=snapshot.queue_count','not is_same(row.tail,snapshot.tail)','sim.r375_cancel_waiting_training','_r375_retire_training_cancel()']))
check("original military stop behavior intact",block(u,'_r348_issue_military_stop')==block(v,'_r348_issue_military_stop'))
check("refresh hook and world reset retire integrated exactly once",u.count('\t_r375_refresh_training_cancel()\n')==1 and '\ttraining_buttons.clear()\n\t_r375_retire_training_cancel()\n' in u)
check("new source indent uses tabs only",not any(re.match(r'^ +\t|^\t+ ',x) for x in (offer+'\n'+action+'\n'+vo+'\n'+btn+'\n'+cb).splitlines()))
# Independent arithmetic/identity examples for contract only (not GDScript).
cost={'spear':(30,20,0),'bow':(20,38,0),'horse':(43,12,15),'armour':(55,18,32),'siege_crew':(45,65,30)}
def scenario(head,tail):
 queue=[head,tail]; bank=[100,100,60]; fee=cost[tail['kind']]
 for i,x in enumerate(fee):bank[i]-=x
 before=bank.copy(); expected=tail; stale=dict(tail)
 assert stale==expected and stale is not expected
 assert len(queue)==2 and queue[-1] is not stale
 def attempt(n, item):
  if len(queue)<2 or n!=len(queue) or queue[-1] is not item:return False
  previous=queue.pop()
  for i,x in enumerate(cost[previous['kind']]):bank[i]+=x
  return True
 assert not attempt(2,stale) and bank==before
 assert attempt(2,expected) and bank==[100,100,60] and queue==[head]
 assert not attempt(2,expected) and queue==[head] and bank==[100,100,60]
for kind in cost:scenario({'kind':'spear','left':1.2},{'kind':kind,'left':4.})
check("five synthetic arithmetic/identity replay counterexamples, explicitly not native runtime",True)
# exact reversible patch representation against two selected predecessors
patch=D/'r375-cancel-paid-waiting-training.patch'
rows={'frontier_team_match.gd':{'before':sha(M),'after':sha(C),'from':str(C.relative_to(W))},'frontier_team_view.gd':{'before':sha(V),'after':sha(U),'from':str(U.relative_to(W))}}
r={'status':'SOURCE_ONLY_STATIC_REVIEW_PASS','checks':checks,'check_count':len(checks),'runtime':False,'browser':False,'actual_iPhone':False,'new_screenshot':False,'source_files':rows,'patch_sha256':sha(patch),'prepare_sha256':sha(D/'prepare.py'),'static_review_script_sha256':sha(D/'static_review.py'),'base_dependency':'exact R368 native economy lane must be integrated before this model patch, no first-match broad apply','base_r368_source_receipt_sha256':sha(W/'vc-r368-native-economy-prep/source-receipt.json'),'base_r366_actual_import_receipt_sha256':sha(W/'vc-r366-integrated-private-source/actual-import-receipt.json'),'scope':'2/4/R218 balanced6 human current exact model, native selected complete owned visible training FIFO with waiting entry only','economy':'fixed already paid native cost refund from UNIT/ARMOUR/SIEGE. No active head cancellation/progress modification, no new train/stock/deposit/actor/save/AI changes','limits':'layout mobile/actual parser/click/native operation unverified. Synthetic examples are arithmetic/identity only.'}
(D/'static-review.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
receipt={**r,'static_review_sha256':sha(D/'static-review.json'),'patch':str(patch.relative_to(W))}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
lane={'lane':'R375 cancel final unstarted native paid queue order with exact fee refund and current context button','source_only':True,'files':rows,'patch':str(patch.relative_to(W)),'patch_sha256':sha(patch),'receipt':str((D/'source-receipt.json').relative_to(W)),'receipt_sha256':sha(D/'source-receipt.json'),'requires_first':{'R368_native_economy':r['base_r368_source_receipt_sha256']},'base_actual_import_sha256':r['base_r366_actual_import_receipt_sha256'],'next_base_expected':'R374 integrated actual exact base: check these two before bytes before composing.'}
(D/'integration-lane.json').write_text(json.dumps(lane,indent=2,sort_keys=True)+'\n')
print(json.dumps(lane,indent=2));print('static checks:',len(checks))
