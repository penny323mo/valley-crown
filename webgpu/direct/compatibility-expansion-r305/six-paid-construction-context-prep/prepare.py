from pathlib import Path
import hashlib,json,difflib,subprocess
W=Path('.'); D=W/'vc-r305-six-paid-construction-context-prep'; A=W/'vc-r302-integrated-private-source'; P=A/'project'/'frontier_v9_pocket_console_restore_base.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(A/'actual-import-receipt.json')=='34395ec61e4e4fcef038cfb1db6629d9796ee244345696f7940e667bc72b4840'
assert sha(P)=='f91c765668fcda31cff163db21edcbfbeb41948859b5f5f6653f1529008a2216'
old=P.read_text(); assert '\nfunc point(' not in old and '\nfunc refresh_realm_card(' not in old
block='''
# R305 six-only contextual paid work. Existing native selection, build,
# queue/rally handlers and all model rules remain the sole authority.
# This shared ancestor changes behavior only for the exact R218 six view.
func _r305_six_paid_context()->bool:
	return get_script()!=null and get_script().resource_path=="res://frontier_r46_parallel_fronts_view.gd" and _lab_scope() and sim!=null and sim.has_method("r218_identity") and sim.r218_identity() and sim.players.size()==6 and seat==0 and not staff_overview and not title_active and not transition_pending and not orientation_suspended and not match_paused and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and is_instance_valid(camera)

func _r305_rejection(short:String,detail:String)->Dictionary:
	return {"short":short,"detail":detail}

func _r305_open_build_reason(kind:String,cell:Vector2i,workers:Array)->Dictionary:
	# ONLY after a real rejected exact open-ground native attempt with no
	# bank/site change. Never call a mutating validation, path search or pay.
	if not visible_now(cell) or not sim._visible(seat,cell):return _r305_rejection("先開視野","地點目前不可見")
	var footprint:Array[Vector2i]=sim.site_footprint(kind,cell)
	if footprint.is_empty() or not footprint.all(func(q):return sim.map.distance(q)<sim.map.radius and visible_now(q) and sim._visible(seat,q)):
		return _r305_rejection("先開視野","地基未完全可見或超出地圖")
	var eligible:Array=[]
	for id:int in workers:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode!="build":eligible.append(a)
	if eligible.is_empty():return _r305_rejection("選空閒村民","需要未在施工嘅村民")
	var spec:Dictionary=sim._building_spec(kind)
	if spec.is_empty():return _r305_rejection("未解鎖","該建築尚未解鎖")
	var bank:Array=sim.bank(seat);var cost:Array=spec.cost
	var names:Array[String]=["糧食","木材","鐵礦"];var missing:Array[String]=[]
	for i:int in mini(3,mini(bank.size(),cost.size())):
		if bank[i]<cost[i]:missing.append("%s差%d"%[names[i],cost[i]-bank[i]])
	if not missing.is_empty():return _r305_rejection("資源不足","資源不足："+ "、".join(missing))
	if kind in ["farm","market","watchtower","storehouse"] and sim.players[seat].age<2:return _r305_rejection("第二時代","需要第二時代")
	if kind=="housing" and sim.housing_count(seat)>=sim.GRAND_MAX_HOUSES:return _r305_rejection("房屋已滿","房屋已達數量上限")
	if kind=="farm" and sim.farm_count(seat)>=sim.MAX_FARMS:return _r305_rejection("農田已滿","農田已達數量上限")
	if kind=="market" and sim.market_count(seat)>=1:return _r305_rejection("市場已滿","市場已達數量上限")
	if kind=="watchtower" and sim.watchtower_count(seat)>=sim.WATCHTOWER_MAX:return _r305_rejection("塔已滿","瞭望塔已達數量上限")
	if kind=="storehouse":
		if not sim.storehouse_enabled():return _r305_rejection("未解鎖","倉庫尚未解鎖")
		if sim.storehouse_count(seat)>=sim.STOREHOUSE_MAX:return _r305_rejection("倉庫已滿","倉庫已達數量上限")
		if eligible.all(func(a):return a.cargo>0):return _r305_rejection("先交貨","建倉庫前村民要先交貨")
		if not sim._visible_source_near(seat,cell):return _r305_rejection("靠近資源","倉庫需靠近自己現時可見嘅資源")
	if kind=="woodlot" and not sim.woodlot_available(seat):return _r305_rejection("未解鎖","未符合林場解鎖條件")
	if kind=="siege_workshop" and not sim.siege_workshop_available(seat):return _r305_rejection("未解鎖","未符合攻城工場解鎖條件")
	if sim.map.profile_id in ["spacious","stronghold"] and footprint.any(func(q):return sim.map.artery_cells.has(q)):
		return _r305_rejection("避開道路","地基覆蓋保留道路；向旁邊移")
	if sim.map.distance(cell-sim.players[seat].entry)<=sim.map.yard_radius+1 and not sim._clears_home_drive(sim.players[seat],footprint):
		return _r305_rejection("避開城門","地基覆蓋主城出入通道")
	if footprint.any(func(q):return not sim.map.can_walk(q)):return _r305_rejection("地形阻擋","地基有不可通行地形或資源")
	if footprint.any(func(q):return not sim._free(q) or sim.live_flag_stock_at(q)):return _r305_rejection("地基有障礙","地基與現有障礙重疊")
	for a:Dictionary in sim.people.values():
		if a.hp>0. and a.pos in footprint:return _r305_rejection("單位擋路","可見地基有單位佔用，請移開")
	# Unknown path/contact/neutral territory constraints remain generic:
	# never guess a hidden obstruction or suggest a restricted build radius.
	return {}

func point(screen:Vector2):
	var kind:String=str(pending)
	var inspect:bool=_r305_six_paid_context() and placement_ui_kind(kind) and not rally_mode and construction_retreat_actor<0
	var cell:=Vector2i.ZERO;var workers:Array=[];var count:int=0;var bank:Array=[]
	if inspect:
		cell=cell_at(ground_on_screen(screen))
		workers=picked_units().duplicate();count=sim.sites.size();bank=sim.bank(seat)
		# Reserved pad route has separate native semantics and feedback.
		if kind in ["barracks","stable"] and cell in sim.map.seats[seat].yards:inspect=false
	super.point(screen)
	if not inspect or not _r305_six_paid_context() or sim.sites.size()!=count or sim.bank(seat)!=bank or pending!=kind or placement_ui_feedback.get("state","")!="rejected":return
	var reason:Dictionary=_r305_open_build_reason(kind,cell,workers)
	if reason.is_empty():return
	status=reason.detail+"。未付款。"
	placement_ui_feedback["short"]="未付款｜"+reason.short
	placement_ui_feedback["detail"]=status

func refresh_realm_card(summary:String):
	super.refresh_realm_card(summary)
	if not _r305_six_paid_context() or not pending.is_empty() or rally_mode or construction_retreat_actor>=0 or not resource_inspection_info.is_empty() or not is_instance_valid(realm_card) or not realm_card.is_visible_in_tree() or not is_instance_valid(realm_card_hint):return
	# Existing native cards already show active queue head on 4P. Give the
	# exact six player the paid slot count even when empty, and the current
	# actual rally setting, without replacing or arming the existing button.
	if selected_facility>=0 and selected_facility<sim.sites.size():
		var s:Dictionary=sim.sites[selected_facility]
		if s.owner!=seat or s.kind not in ["barracks","stable","siege_workshop"] or not s.done or not sim.can_edit_rally(seat,selected_facility) or not visible_now(s.pos) or not sim._visible(seat,s.pos) or s.queue.size()>4:return
		var head_text:String="待訓練"
		if not s.queue.is_empty():
			var item:Dictionary=s.queue[0]
			head_text=unit_name(item.kind)+" "+(str(ceili(item.left))+"秒" if item.left>0. else "待出兵")
		var rally_text:String="集合點已設" if s.has("rally") else "未設集合點"
		hint_label.text=head_text+"｜"+str(s.queue.size())+"/4\\n"+rally_text
		sync_realm_card_hint()
		realm_card_hint.tooltip_text=head_text+"；實際已付款隊列 "+str(s.queue.size())+"/4。"+rally_text+"。"
		return
	if picked_units().size()!=1 or selected_facility>=0:return
	var worker:Dictionary=sim._actor(seat,int(picked_units()[0]),true)
	if worker.is_empty() or worker.mode!="build" or worker.job<0 or worker.job>=sim.sites.size():return
	var s:Dictionary=sim.sites[worker.job]
	if s.owner!=seat or s.done or s.get("replanting",false) or s.get("hp",1.)<=0. or s.builder!=worker.id or not visible_now(s.pos) or not sim._visible(seat,s.pos):return
	var spec:Dictionary=sim._building_spec(s.kind)
	var duration:float=float(spec.get("seconds",0.));var left:float=float(s.get("remaining",-1.))
	if duration<=0. or left<0. or left>duration:return
	var percent:int=floori(clampf(1.-left/duration,0.,1.)*100.)
	var phase:String="交貨後施工" if worker.cargo>0 else ("前往工地" if worker.pos!=worker.goal else "施工中")
	# Remaining work time is not travel ETA; actual native progress only.
	hint_label.text=facility_name(s.kind)+" "+str(percent)+"%\\n"+phase+"｜餘"+str(ceili(left))+"秒工程"
	sync_realm_card_hint()
	realm_card_hint.tooltip_text="已付款。"+facility_name(s.kind)+" "+str(percent)+"%。"+phase+"；實際剩餘工程 "+str(ceili(left))+"秒（不含路程）。"
'''
new=old+block
out=D/P.name;out.write_text(new)
for tag,a,b,pre,post in [('forward',old,new,P,out),('inverse',new,old,out,P)]:
 q=D/f'r305-{tag}.patch';q.write_text(''.join(difflib.unified_diff(a.splitlines(keepends=True),b.splitlines(keepends=True),fromfile='a/rebuild/'+P.name,tofile='b/rebuild/'+P.name)))
 assert subprocess.check_output(['patch','--silent','-o','-','-i',str(q),str(pre)])==post.read_bytes()
pins={x:sha(A/'project'/x) for x in ['frontier_team_match.gd','frontier_compact_storehouse_match.gd','frontier_r46_parallel_fronts_view.gd','frontier_r301_six_native_hud.gd','frontier_r301_six_field_skin.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r51_spacing_view.gd']}
r={'schema':'vc-r305-six-context-native-paid-work-source-only/1','actual_r302_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'path':'rebuild/'+P.name,'before_sha256':sha(P),'after_sha256':sha(out),'forward_sha256':sha(D/'r305-forward.patch'),'inverse_sha256':sha(D/'r305-inverse.patch'),'exact_forward_inverse':True,'unchanged_source_pins':pins,'scope':'Exact R218 six only, all other ancestor callers inherit original point/card. Real rejected open-ground command with unchanged bank/sites, same pending, actual rejected state and complete current visible footprint receives known reason. Existing actual selected builder paid-site construction percent/remaining work (not travel estimate), actual owned finished production queue 0–4/4 and existing rally state in old real card; no new HUD nodes or actions. Exact reserved pads preserved; no retry, fake button, hidden knowledge, model/fee/route/authority changes. Existing owners and live model checks stay. R301 UI untouched.','actual_source_deficiency':'Shared native six ancestor receives generic placement_ui_attempt denied message only; R281 detailed denial exists only R51 sibling. Existing native card only shows a non-empty production head; no idle slot or rally state, no active paid builder progress except generic previous status. Both exact view scopes preserved.','new_assets':0,'new_imports':0,'actual_parser':False,'actual_runtime':False,'actual_raster':False,'actual_public':False}
(D/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('R305_SOURCE',sha(D/'receipt.json'),sha(out))
