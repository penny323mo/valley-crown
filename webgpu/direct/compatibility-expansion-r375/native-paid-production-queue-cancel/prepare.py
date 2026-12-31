import hashlib,json,difflib
from pathlib import Path
D=Path(__file__).resolve().parent
W=D.parent
BASE=W/'vc-r366-integrated-private-source/project'
M=W/'vc-r368-native-economy-prep/frontier_team_match.gd'
V=BASE/'frontier_team_view.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(M)=='fce6e49a90471a4d4e15c988182fd49d4645be85b9c4ac6a7f2fd40666525c49'
assert sha(V)=='e4a798f85f94be66b06ce58dae74529131bde3d5c904e01b4613fddb484e93b2'
def once(s,old,new):
 assert s.count(old)==1,old[:100]
 return s.replace(old,new)
m=M.read_text()
model='''# R375: retract the last NOT STARTED order from the actual paid FIFO.
# Current human product scope only; never alter the active head, give a
# free unit, cancel an opponent, or refund a destroyed production site.
func r375_waiting_training_offer(seat:int,facility:int)->Dictionary:
	if not r348_military_stop_scope(seat) or facility<0 or facility>=sites.size():return {}
	var s:Dictionary=sites[facility]
	if s.owner!=seat or s.kind not in ["barracks","stable","siege_workshop"] or not s.done or s.get("hp",0.)<=0. or not _live_hall_site(s):return {}
	var queue:Array=s.queue
	if queue.size()<2 or queue.size()>4 or not _visible(seat,s.pos):return {}
	var footprint:Array=site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	if footprint.is_empty() or not footprint.all(func(c):return _visible(seat,c)):return {}
	var tail:Dictionary=queue.back()
	var kind:String=String(tail.get("kind",""))
	var spec:Dictionary=unit_spec(kind)
	# Paid unit prices are the fixed native UNIT/ARMOUR/SIEGE specs; military
	# research changes training speed, not price. A waiting entry was never
	# processed by _train_tick (which solely advances queue[0]).
	if spec.is_empty() or spec.get("facility","")!=s.kind or not is_finite(float(tail.get("left",-1.))) or float(tail.left)<=0. or tail.has("retry_at"):return {}
	return {"facility":facility,"queue_count":queue.size(),"tail":tail,"kind":kind,"cost":spec.cost.duplicate(),"model":get_instance_id()}

func r375_cancel_waiting_training(seat:int,facility:int,expected_count:int,expected_tail:Dictionary)->Dictionary:
	var offer:=r375_waiting_training_offer(seat,facility)
	if offer.is_empty() or offer.queue_count!=expected_count or not is_same(offer.tail,expected_tail):return {}
	# Revalidation and removal are one synchronous transaction. An old touch
	# cannot cancel a newly queued unit even with identical kind/price/time.
	var s:Dictionary=sites[facility]
	s.queue.pop_back()
	for i:int in 3:players[seat].bank[i]+=int(offer.cost[i])
	return {"kind":offer.kind,"cost":offer.cost,"facility":facility,"queue_count":s.queue.size()}
'''
m=once(m,'func _deployment_routes()->Dictionary:',model+'\nfunc _deployment_routes()->Dictionary:')
v=V.read_text()
v=once(v,'var r348_military_stop_button:Button\n','var r348_military_stop_button:Button\nvar r375_training_cancel_button:Button\nvar r375_training_cancel_snapshot:Dictionary={}\n')
ui='''# The cancel tile consumes a real native button press. No hit area is
# inserted into the battlefield or into the draw-only work plaques.
func _r375_training_cancel_offer()->Dictionary:
	if not is_instance_valid(compact_action_grid) or not compact_grid_retract_enabled() or not has_method("_r334_exact_native_product_count") or int(call("_r334_exact_native_product_count"))==0:return {}
	if not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d or title_active or staff_overview or orientation_suspended or match_paused or transition_pending or debrief!=null or match_menu_open() or expanded_map_open() or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or selected_facility<0 or deck_category!="train":return {}
	if OS.has_feature("web") and sim.players.size()==6 and (not has_method("r272_web_route_gate_valid") or not bool(call("r272_web_route_gate_valid",false))):return {}
	if get_script().resource_path=="res://frontier_r51_spacing_view.gd" and bool(get("r252_loading")):return {}
	var row:Dictionary=sim.r375_waiting_training_offer(seat,selected_facility)
	if row.is_empty() or not facilities.has(selected_facility):return {}
	var site:Dictionary=sim.sites[selected_facility]
	var footprint:Array=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	if not visible_now(site.pos) or not footprint.all(func(c):return visible_now(c)):return {}
	var holder:Node3D=facilities[selected_facility].get("model") as Node3D
	if not is_instance_valid(holder) or not holder.is_visible_in_tree():return {}
	return row

func _r375_retire_training_cancel():
	if is_instance_valid(r375_training_cancel_button):
		r375_training_cancel_button.hide();r375_training_cancel_button.disabled=true;r375_training_cancel_button.queue_free()
	r375_training_cancel_button=null
	r375_training_cancel_snapshot={}

func _r375_refresh_training_cancel():
	var row:=_r375_training_cancel_offer()
	if row.is_empty():_r375_retire_training_cancel();return
	var old:=r375_training_cancel_snapshot
	if not is_instance_valid(r375_training_cancel_button) or r375_training_cancel_button.get_parent()!=compact_action_grid or old.is_empty() or old.model!=row.model or old.facility!=row.facility or old.queue_count!=row.queue_count or not is_same(old.tail,row.tail):
		_r375_retire_training_cancel()
		var button:=order_button("取消候補","r375_cancel_waiting_training")
		# Remove the generic callback; bind exact button, model, site and
		# native array entry identity. Even a queued old signal is inert.
		button.pressed.disconnect(command.bind("r375_cancel_waiting_training"))
		button.name="R375CancelWaitingTraining"
		button.custom_minimum_size=Vector2(132.,116.)
		button.icon=rally_icon(true)
		button.expand_icon=true
		button.add_theme_constant_override("icon_max_width",25)
		button.pressed.connect(_r375_cancel_training_from_button.bind(button,row))
		compact_grid_add(button,compact_action_grid)
		button.add_theme_font_size_override("font_size",17)
		r375_training_cancel_button=button
		r375_training_cancel_snapshot=row
	var fee_text:String="%d糧 %d木 %d鐵"%row.cost
	var compact_refund:PackedStringArray=[]
	for i:int in 3:
		if int(row.cost[i])>0:compact_refund.append(str(row.cost[i])+["糧","木","鐵"][i])
	r375_training_cancel_button.text="取消候補\\n"+unit_name(row.kind)+"\\n退"+" ".join(compact_refund)
	r375_training_cancel_button.tooltip_text="取消最後一個未開始訓練嘅訂單；原額退回 "+fee_text+"。正在訓練／等待出兵嘅首位不變。"
	r375_training_cancel_button.show()

func _r375_cancel_training_from_button(button:Button,snapshot:Dictionary):
	if not is_instance_valid(button) or button!=r375_training_cancel_button or not button.is_visible_in_tree() or button.disabled or not touch.positions.is_empty():return
	var row:=_r375_training_cancel_offer()
	if row.is_empty() or row.model!=snapshot.model or row.facility!=snapshot.facility or row.queue_count!=snapshot.queue_count or not is_same(row.tail,snapshot.tail):return
	var result:Dictionary=sim.r375_cancel_waiting_training(seat,row.facility,row.queue_count,row.tail)
	if result.is_empty():return
	status="已取消候補"+unit_name(result.kind)+"｜退回%d糧 %d木 %d鐵。"%result.cost
	compact_grid_want_open=true
	_r375_retire_training_cancel()
	refresh_deck()

'''
v=once(v,'func _r348_stop_icon()->ImageTexture:',ui+'func _r348_stop_icon()->ImageTexture:')
v=once(v,'\t_r348_refresh_military_context()\n\trefresh_deck_art()','\t_r348_refresh_military_context()\n\t_r375_refresh_training_cancel()\n\trefresh_deck_art()') if '\t_r348_refresh_military_context()\n\trefresh_deck_art()' in v else once(v,'\tcompact_grid_context(can_rally,market_context)\n\t_r348_refresh_military_context()','\tcompact_grid_context(can_rally,market_context)\n\t_r348_refresh_military_context()\n\t_r375_refresh_training_cancel()')
# Explicitly remove dynamic control on world reset. Subsequent deck refresh reconstructs it only for current paid queue.
v=once(v,'\ttraining_buttons.clear()\n','\ttraining_buttons.clear()\n\t_r375_retire_training_cancel()\n')
files={'frontier_team_match.gd':(M,m),'frontier_team_view.gd':(V,v)}
patch=''
rows={}
for name,(orig,after) in files.items():
 target=D/name
 target.write_text(after)
 patch+=''.join(difflib.unified_diff(orig.read_text().splitlines(True),after.splitlines(True),fromfile='a/'+name,tofile='b/'+name))
 rows[name]={'before':sha(orig),'after':sha(target),'from':str(target.relative_to(W))}
p=D/'r375-cancel-paid-waiting-training.patch';p.write_text(patch)
print(json.dumps({'files':rows,'patch_sha256':sha(p)},indent=2))
