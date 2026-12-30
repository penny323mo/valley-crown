from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path('vc-r316-six-placement-footprint-preview-prep');A=Path('vc-r314-integrated-private-source');P=A/'project/frontier_r46_parallel_fronts_view.gd';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(A/'actual-import-receipt.json')=='4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2'
old=P.read_text()
marker='func _r291_native_touch_state(ids:Array)->Dictionary:'
block='''# R316: exact current visible native placement footprint. Amber means
# locally clear only (not an approval); red marks actual known blockers.
# Pure presentation/readback, never reserves, searches, charges or moves.
const R316Footprint=preload("res://frontier_team_role_occupancy.gd")
class R316PlacementInk extends Node2D:
	var polygons:Array=[]
	func _draw():
		for row:Dictionary in polygons:
			var polygon:PackedVector2Array=row.polygon
			var blocked:bool=row.blocked
			var fill:=Color(.88,.19,.12,.32) if blocked else Color(.97,.73,.27,.17)
			var edge:=Color(1.,.31,.24,.94) if blocked else Color(.98,.81,.44,.90)
			draw_colored_polygon(polygon,fill)
			var outline:PackedVector2Array=polygon.duplicate();outline.append(polygon[0])
			draw_polyline(outline,edge,1.6,true)
var r316_ink:R316PlacementInk
var r316_attempt_kind:=""
var r316_attempt_cell:=Vector2i.ZERO
var r316_cache_key:Array=[]
var r316_cached_preview:Dictionary={}

func _r316_local_placement(kind:String,center:Vector2i,workers:Array)->Dictionary:
	if not _r289_current_aim_ready() or not placement_ui_kind(kind) or pending!=kind:return {}
	if not visible_now(center) or not sim._visible(seat,center):return {}
	# Exact reserved pads have different native footprint/authority.
	if kind in ["barracks","stable"] and center in sim.map.seats[seat].yards:return {}
	var footprint:Array[Vector2i]=sim.site_footprint(kind,center)
	if footprint.is_empty() or footprint.size()>128 or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return {}
	var cells:Array=[];var road:Array=[];var blocked_count:int=0
	for c:Vector2i in footprint:
		var causes:Array[String]=[]
		if sim.map.artery_cells.has(c):causes.append("reserved_road");road.append([c.x,c.y])
		if not sim.map.can_walk(c):causes.append("terrain_or_stock")
		elif not sim._free(c) or sim.live_flag_stock_at(c):causes.append("fixture")
		for a:Dictionary in sim.people.values():
			if a.hp>0. and a.pos==c:causes.append("occupied");break
		if not causes.is_empty():blocked_count+=1
		cells.append({"cell":[c.x,c.y],"blockers":causes})
	var reason:Dictionary=_r305_open_build_reason(kind,center,workers)
	# Objective collars and other-home protection are conservatively omitted
	# from suggested candidates; no hidden status/contested query.
	var public_guard:bool=false
	for flag:Dictionary in sim.outposts:
		if visible_now(flag.pos) and sim._visible(seat,flag.pos) and sim.map.distance(center-flag.pos)<=sim.map.yard_radius+2:public_guard=true;break
	for player:Dictionary in sim.players:
		if player.seat!=seat and visible_now(player.entry) and sim._visible(seat,player.entry) and sim.map.distance(center-player.entry)<=sim.map.yard_radius+1:public_guard=true;break
	var projection:Vector2=camera.unproject_position(where(center))
	return {"kind":kind,"cell":[center.x,center.y],"point":[projection.x,projection.y],"actual_native_footprint":cells,"footprint_count":cells.size(),"actual_static_road_cells":road,"known_blocked_cells":blocked_count,"known_reason_short":reason.get("short",""),"known_reason_detail":reason.get("detail",""),"native_local_clear_only":blocked_count==0 and reason.is_empty() and not public_guard,"full_current_visible":true,"native_legal_permission_claimed":false}

func _r316_update_placement_ink():
	if not _r289_current_aim_ready() or pending.is_empty() or pending!=r316_attempt_kind or touch.positions.size()>1:
		if is_instance_valid(r316_ink):r316_ink.hide()
		if pending!=r316_attempt_kind:r316_attempt_kind="";r316_cache_key.clear();r316_cached_preview.clear()
		return
	var key:Array=[sim.get_instance_id(),sim.ticks,pending,r316_attempt_cell,picked_units().duplicate()]
	if key!=r316_cache_key:
		r316_cache_key=key
		r316_cached_preview=_r316_local_placement(pending,r316_attempt_cell,picked_units())
	if r316_cached_preview.is_empty():
		if is_instance_valid(r316_ink):r316_ink.hide()
		return
	if not is_instance_valid(r316_ink):
		r316_ink=R316PlacementInk.new();r316_ink.name="R316NativePlacementFootprint";add_child(r316_ink)
	var tile:Array[Vector2]=R316Footprint.vertices(sim.map);var polygons:Array=[]
	for row:Dictionary in r316_cached_preview.actual_native_footprint:
		var c:=Vector2i(row.cell[0],row.cell[1]);var center:Vector3=where(c)
		var polygon:=PackedVector2Array()
		for v:Vector2 in tile:polygon.append(camera.unproject_position(center+Vector3(v.x,.03,v.y)))
		polygons.append({"polygon":polygon,"blocked":not row.blockers.is_empty()})
	r316_ink.polygons=polygons;r316_ink.show();r316_ink.queue_redraw()

func _r316_current_placement_candidates(exclusions:Array)->Dictionary:
	if not _r289_current_aim_ready() or not placement_ui_kind(pending):return {}
	var workers:Array=picked_units();var actor:Dictionary={}
	for id:int in workers:
		var a:Dictionary=sim._actor(seat,id,true)
		if not a.is_empty() and a.mode!="build":actor=a;break
	if actor.is_empty():return {}
	var origin:Vector2i=r316_attempt_cell if r316_attempt_kind==pending else actor.pos
	var candidates:Array=[];var vp:Rect2=get_viewport().get_visible_rect()
	# Tiny bounded current local scan. Every proposed cell still needs the
	# original authoritative build command; no path preflight or retries.
	for radius:int in [3,6,9]:
		for direction:Vector2i in sim.map.HEX_DIRS:
			var c:Vector2i=origin+direction*radius
			if not visible_now(c) or camera.is_position_behind(where(c)):continue
			var at:Vector2=camera.unproject_position(where(c))
			if not vp.has_point(at) or exclusions.any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at)):continue
			var preview:Dictionary=_r316_local_placement(pending,c,workers)
			if preview.get("native_local_clear_only",false):candidates.append(preview)
			if candidates.size()>=3:break
		if candidates.size()>=3:break
	return {"schema":"vc-r316-visible-footprint-local-preview/1","tick":sim.ticks,"kind":pending,"actual_candidate_scan_limit":18,"candidates":candidates,"last_native_touch_preview":r316_cached_preview.duplicate(true),"native_legal_permission_claimed":false}

'''
assert old.count(marker)==1;new=old.replace(marker,block+marker)
before='\tvar prefix:Dictionary={"serial":serial,'
assert new.count(before)==1
new=new.replace(before,'\tvar preview:Dictionary={}\n\tif not ground_cell.is_empty() and placement_ui_kind(pending) and not rally_mode and construction_retreat_actor<0:\n\t\tpreview=_r316_local_placement(pending,Vector2i(ground_cell[0],ground_cell[1]),picked_units())\n'+before)
before='\tprefix["r312_native_paid_transition"]=_r312_native_paid_transition(prefix,prior_site_count)\n'
assert new.count(before)==1
new=new.replace(before,before+'''\tprefix["r316_native_visible_placement_footprint"]=preview
	if placement_ui_kind(String(prefix.before.pending)):
		if e.canceled or pending.is_empty() or touch.positions.size()>1:
			r316_attempt_kind="";r316_cache_key.clear();r316_cached_preview.clear()
		elif not preview.is_empty() and (e.pressed or prefix.after.placement_state=="rejected"):
			r316_attempt_kind=prefix.before.pending;r316_attempt_cell=Vector2i(preview.cell[0],preview.cell[1]);r316_cache_key.clear()
		_r316_update_placement_ink()
		prefix["r316_actual_native_placement_feedback_detail"]=placement_ui_feedback.get("detail","")
''')
before='func refresh(delta:float):\n\tsuper.refresh(delta)\n\tr142_keep.r263_tick(self)\n'
assert new.count(before)==1
new=new.replace(before,before+'\t_r316_update_placement_ink()\n')
# Add compact candidate readback in the existing exact six observer without changing old fields.
before='\t\tresult.merge(_r122_observe_current_native_input(input_ready),true)\n'
assert new.count(before)==1
new=new.replace(before,before+'\t\tif input_ready:result["r316_native_local_placement"]=_r316_current_placement_candidates(result.get("world_input_exclusions",[]))\n')
out=D/P.name;out.write_text(new)
for tag,a,b,pre,post in [('forward',old,new,P,out),('inverse',new,old,out,P)]:
 q=D/f'r316-{tag}.patch';q.write_text(''.join(difflib.unified_diff(a.splitlines(keepends=True),b.splitlines(keepends=True),fromfile='a/rebuild/'+P.name,tofile='b/rebuild/'+P.name)))
 assert subprocess.check_output(['patch','--silent','-o','-','-i',str(q),str(pre)])==post.read_bytes()
pins={x:sha(A/'project'/x) for x in ['frontier_team_match.gd','frontier_team_role_occupancy.gd','frontier_compact_storehouse_match.gd','frontier_v9_pocket_console_restore_base.gd','candidate-layout-balanced-r218.json']}
r={'schema':'vc-r316-native-six-visible-footprint-preview-source-only/1','actual_r314_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'static_r315_audit_sha256':sha(D/'static-audit.json'),'path':'rebuild/'+P.name,'before_sha256':sha(P),'after_sha256':sha(out),'forward_sha256':sha(D/'r316-forward.patch'),'inverse_sha256':sha(D/'r316-inverse.patch'),'exact_forward_inverse':True,'unchanged_native_authority_sources':pins,'scope':'Exact existing private 6P Web admitted route only. Real current full visible footprint preview/red known road, terrain, obstruction, actor; amber only local clearance not guaranteed legality. Overlay shown by actual touch and native rejected attempt, cleared on accepted/canceled/new pending/multi-touch; no input receiver, no commands, no rules changed. Current small bounded 18 local candidate scan up to3, full native visibility, no hidden contested/path inference; real native paid command remains only permission. R291 event includes actual target footprint and native detailed refusal. 2/4 and native economy/fog/roads unchanged.','actual_parser':False,'actual_runtime':False,'actual_import':False,'actual_export':False,'actual_public':False}
(D/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('R316_SOURCE',sha(D/'receipt.json'),sha(P),sha(out))
