extends SceneTree
# QA only: ordinary noargs menu routes, actual controls, exact typed slot,
# genuine legal paid construction. No renderer, state injection or user save.
const Launch=preload("res://frontier_realm_launch.tscn")
const Scene=preload("res://frontier_v14_civic_product_title.tscn")
const Route=preload("res://frontier_v14_civic_product_route_gate.gd")
const Scope=preload("res://frontier_v14_civic_product_save_scope.gd")
const Slot=preload("res://frontier_v14_civic_product_slot.gd")
const Codec=preload("res://frontier_v14_civic_product_view_checkpoint.gd")
const Model=preload("res://frontier_v14_civic_scale_match_v2.gd")
const Regional=preload("res://frontier_v10_regional_product_route_gate.gd")
const Royal=preload("res://frontier_v10_regional_royal_product_route_gate.gd")
const River=preload("res://frontier_v12_meandering_product_route_gate.gd")
const High=preload("res://frontier_v13_high_marches_product_route_gate.gd")
const Forward=preload("res://frontier_v13_high_marches_frontier_settlement_product_route_gate.gd")
const LegacyView=preload("res://frontier_v10_regional_product_view_checkpoint.gd")
var h
var v
var g
var n:=int(OS.get_environment("VC_N"))
var w:=int(OS.get_environment("VC_W"))
var cold:=OS.get_environment("VC_PHASE")=="cold"
var checks:=0
var failures:Array=[]
var facts:Dictionary={}
var raw_receipts:Array=[]
var before:Dictionary={}
var expected_old:Dictionary={}
func _initialize():run.call_deferred()
func check(ok:bool,msg:String)->bool:
	checks+=1
	print("CIVIC_NOARGS ","PASS " if ok else "HOLD ",msg)
	if not ok:failures.append(msg)
	return ok
func frames(k:int=5):
	for i:int in k:await process_frame
func wait_for(f:Callable,k:int=700)->bool:
	for i:int in k:
		if f.call():return true
		await process_frame
	return false
func hashes()->Dictionary:
	var d:Dictionary={}
	var dir:=DirAccess.open("user://")
	if dir!=null:
		for fn:String in dir.get_files():
			if fn.ends_with(".json") or fn.ends_with(".tmp"):d[fn]=FileAccess.get_sha256("user://"+fn)
	return d
func untouched_other_routes()->bool:
	return not Regional.ordinary_active() and not Royal.ordinary_active() and not River.ordinary_active() and not High.ordinary_active() and not Forward.ordinary_active()
func box(c:Control)->Rect2:
	return root.get_stretch_transform()*c.get_global_rect()
func geometry(c:Button,label:String)->bool:
	if not check(is_instance_valid(c) and c.is_visible_in_tree(),"visible actual "+label):return false
	var r:=box(c)
	var ok:=check(minf(r.size.x,r.size.y)>=43.9 and Rect2(Vector2.ZERO,Vector2(root.size)).encloses(r),"44 CSS and safe bounds "+label+" "+str(r))
	var font:=c.get_theme_font("font")
	for ch:String in c.text:
		if not ch.strip_edges().is_empty():ok=check(font.has_char(ch.unicode_at(0)),"font "+label+" "+ch) and ok
	return ok
func nonoverlap(names:Array)->bool:
	var bs:Array=[]
	var ok:=true
	for name_:String in names:
		var b:=v.find_child(name_,true,false) as Button
		ok=geometry(b,name_) and ok
		if is_instance_valid(b):bs.append(b)
	for i:int in bs.size():
		for j:int in range(i+1,bs.size()):
			ok=check(not box(bs[i]).intersects(box(bs[j])),"no overlap "+str(bs[i].name)+" / "+str(bs[j].name)) and ok
	return ok
func raw(name_:String)->bool:
	var b:=v.find_child(name_,true,false) as Button
	if not geometry(b,name_):return false
	if not check(not b.disabled,"real enabled "+name_):return false
	var r:=box(b)
	raw_receipts.append({"name":name_,"text":b.text,"box":str(r),"raw_physical":str(r.get_center())})
	for down:bool in [true,false]:
		var e:=InputEventScreenTouch.new()
		e.index=0;e.position=r.get_center();e.pressed=down
		Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
	await frames(4)
	return true
func selector()->bool:
	await frames(5)
	if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
		if not await raw("TitleCompactV5"):return false
	var names:Array=["CompactV5CivicProduct","CompactV5HighMarchesProduct","CompactV5RegionalProduct","CompactV5MeanderingProduct","CompactV5Back"]
	for k:int in [2,4,6]:
		names.append("CompactV5New%d"%k);names.append("CompactV5Continue%d"%k)
	if is_instance_valid(v.find_child("CompactV5History",true,false)):names.append("CompactV5History")
	return nonoverlap(names)
func enter()->bool:
	if not await selector():return false
	var old_id:int=v.get_instance_id()
	if not await raw("CompactV5CivicProduct"):return false
	if not check(await wait_for(func():return Route.ordinary_active() and h.match_view.get_instance_id()!=old_id),"actual bound independent Civic view"):return false
	v=h.match_view
	await frames(7)
	if not check(v.title_active and Route.ordinary_active_for(v) and Scope.enabled() and untouched_other_routes(),"only exact Civic route active"):return false
	var names:Array=["RegionalBackToMaps"]
	for k:int in [2,4,6]:
		names.append("NewPockets%d"%k);names.append("ContinuePockets%d"%k)
	return nonoverlap(names)
func back()->bool:
	var old_id:int=v.get_instance_id()
	if not await raw("RegionalBackToMaps"):return false
	if not check(await wait_for(func():return not Route.ordinary_active() and h.match_view.get_instance_id()!=old_id),"actual Return to maps and capability cleared"):return false
	v=h.match_view
	await frames(6)
	return check(not Scope.enabled() and untouched_other_routes() and v.title_active,"old ordinary selector returned without new Civic authority")
func wait_clear()->bool:
	return await wait_for(func():return not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty(),1200)
func paid_barracks()->int:
	var kind:="barracks"
	var cost:Array=g._building_spec(kind).cost
	for i:int in 1200:
		if range(3).all(func(k):return g.bank(0)[k]>=cost[k]):break
		v.advance_one()
	var centers:Array=g.map.seats[0].yards.duplicate()
	for c:Vector2i in g.map.area(g.players[0].keep,17):
		if c not in centers:centers.append(c)
	for c:Vector2i in centers:
		var mask:Array=g.site_footprint(kind,c)
		if not mask.all(func(q):return g._visible(0,q) and g._free(q)):continue
		if g.people.values().any(func(a):return a.pos in mask and g._visible(0,a.pos) and a.hp>0.):continue
		for worker:int in g.players[0].worker_ids:
			var bank:Array=g.bank(0).duplicate()
			var idx:int=g.sites.size()
			if not g.build_open(0,worker,kind,c):continue
			check(g.bank(0)==[bank[0]-cost[0],bank[1]-cost[1],bank[2]-cost[2]],"exact ordinary paid barracks")
			facts.paid={"before":bank,"after":g.bank(0).duplicate(),"cost":cost,"site":idx,"position":str(c)}
			for i:int in 900:
				if g.sites[idx].done:break
				v.advance_one()
			if check(g.sites.size()>idx and g.sites[idx].done and g.sites[idx].owner==0 and g.sites[idx].kind==kind,"actual completed paid nonlegacy building"):return idx
			return -1
	return -1
func finish():
	if is_instance_valid(h):h.queue_free();await frames(5)
	check(not Route.ordinary_active() and not Scope.enabled() and untouched_other_routes(),"all route capability cleared at teardown")
	var now:=hashes()
	if now.has(Slot.new(n).slot_path().get_file()):now.erase(Slot.new(n).slot_path().get_file())
	check(now==expected_old,"all pre-existing genuine QA sibling bytes exact")
	var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
	if f!=null:
		f.store_string(JSON.stringify({"checks":checks,"failures":failures,"count":n,"viewport":str(root.size),"cold":cold,"facts":facts,"raw":raw_receipts,"prior_sibling_hashes":expected_old}, "  "));f.close()
	print("TOTAL CIVIC NOARGS ",checks," HOLD ",not failures.is_empty())
	quit(0 if failures.is_empty() else 1)
func mesh_info(m:Variant)->Dictionary:
	if not m is Mesh:return {}
	var rows:Array=[];var triangles:int=0
	for i in range(m.get_surface_count()):
		var a:Array=m.surface_get_arrays(i);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var vs:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var count:int=int((ix.size() if not ix.is_empty() else vs.size())/3);triangles+=count
		var mat:Material=m.surface_get_material(i)
		rows.append({"verts":vs.size(),"triangles":count,"material":str(mat.resource_path) if mat!=null else ""})
	return {"id":str(m.get_instance_id()),"surfaces":m.get_surface_count(),"tris":triangles,"aabb":str(m.get_aabb()),"rows":rows}
func observe_stock4(label:String)->Dictionary:
	var s:Dictionary=g.stock[4];var cells:Array=g.map.stock_mask[s.pos]
	var model_full:bool=cells.all(func(c):return g._visible(v.seat,c));var view_full:bool=cells.all(func(c):return v.visible_now(c))
	var records:Array=[]
	for piece:Node in v.resource_views[4]:
		if not piece is MeshInstance3D:continue
		var row:Dictionary={"visible":piece.visible,"visible_tree":piece.is_visible_in_tree(),"world":str(piece.global_transform),"mesh":mesh_info(piece.mesh),"material_override":str(piece.material_override),"metadata":piece.get_meta_list()}
		for key:String in ["belt_photo_mesh","belt_original_mesh","v9_original_photo_mesh","r043_prior_photo","r043_crown"]:
			row[key]=mesh_info(piece.get_meta(key)) if piece.has_meta(key) else {}
		var r:Dictionary=piece.get_meta("r117_actual",{});row["r117"]={"present":not r.is_empty(),"mesh":mesh_info(r.get("mesh",null)),"baseline":mesh_info(r.get("baseline",null)),"tris":r.get("tris",0),"expanded":r.get("expanded",0),"groups":r.get("groups",0)}
		var volume:Dictionary=piece.get_meta("v9_volume_record",{});row["volume"]={"present":not volume.is_empty(),"mesh":mesh_info(volume.get("mesh",null)),"folds":volume.get("folds",0)}
		records.append(row)
	var d:Dictionary={"label":label,"tick":g.ticks,"stock_id":4,"left":s.left,"pos":str(s.pos),"mask_count":cells.size(),"model_full":model_full,"view_full":view_full,"focus":str(v.focus),"zoom":v.camera.size,"center_projected":str(v.camera.unproject_position(v.where(s.pos))),"camera_transform":str(v.camera.global_transform),"r040":v._r040_scope(),"landscape":v.product_landscape!=null,"landscape_attempted":v.product_landscape_attempted,"console_active":v.console_active,"transition_pending":v.transition_pending,"paused":v.match_paused,"bots_valid":Scope.controller(g,v.bots),"volume_count":v.lab_console_volume_count,"volume_original_count":v.lab_console_original_count,"pieces":records}
	print(JSON.stringify(d));return d
func run():
	if n!=4 or w!=844 or not cold or DisplayServer.get_name()!="headless" or not OS.get_cmdline_user_args().is_empty():quit(2);return
	root.size=Vector2i(844,390);await frames()
	var slot:=Slot.new(4);var seed:=OS.get_environment("VC_SEED")
	var frozen:=FileAccess.get_file_as_bytes(seed)
	if not check(frozen.size()==29976 and FileAccess.get_sha256(seed)=="06ef361d633faccac5a66fab11906dec2471b450dd8be3b9232c0f9c57b027b5" and hashes().is_empty() and not FileAccess.file_exists(slot.slot_path()),"exact archived genuine browser slot, isolated fresh QA only"):quit(2);return
	var f:=FileAccess.open(slot.slot_path(),FileAccess.WRITE)
	if f==null:quit(2);return
	f.store_buffer(frozen);f.close()
	before=hashes();expected_old=before.duplicate();expected_old.erase(slot.slot_path().get_file())
	h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
	if not await enter():await finish();return
	var prior:Dictionary=slot.read_slot()
	if not check(prior.ok and not prior.text.is_empty() and hashes()==before,"real typed archived slot available"):await finish();return
	if not await raw("ContinuePockets4") or not await wait_clear():check(false,"actual cold raw Continue");await finish();return
	if not check(v._lab_scope() and v.match_paused and v.is_processing() and v.sim.get_script()==Model and Scope.controller(v.sim,v.bots),"actual cold paused exact controller"):await finish();return
	g=v.sim
	if not check(g.ticks==128 and g.bank(0)==[139,142,40] and v.focus.is_equal_approx(Vector3(48.36382293701172,0.,-18.275514602661133)) and is_equal_approx(v.camera.size,29.) and g.stock[4].pos==Vector2i(76,-8) and g.stock[4].left==124,"exact genuine seed tick, bank, camera, stock"):await finish();return
	var saved:Dictionary=JSON.parse_string(JSON.parse_string(prior.text).body)
	check(v.sight_now.hex_encode()==saved.current and v.sight_then.hex_encode()==saved.explored,"exact saved current/explored before any manual refresh")
	facts.initial=observe_stock4("cold actual untouched paused")
	var p0:Dictionary=facts.initial.pieces[0]
	check(p0.r117.present and p0.volume.present and p0.mesh.id==p0.r117.mesh.id and p0.mesh.tris==2562 and p0.mesh.surfaces==3,"actual initially visible canonical R117")
	check(p0.r043_prior_photo.id==p0.volume.mesh.id and p0.v9_original_photo_mesh.id!=p0.volume.mesh.id and p0.r117.expanded==172 and p0.r117.groups==245,"actual RecoveryWood source before candidate latch")
	check(facts.initial.model_full and facts.initial.view_full and facts.initial.mask_count==25,"same actual stock4 full authority")
	await create_timer(.3).timeout
	facts.natural=observe_stock4("paused wallclock unchanged")
	check(g.ticks==128,"natural pause frozen")
	v.refresh(0.)
	facts.after_refresh=observe_stock4("explicit normal presentation refresh only")
	check(facts.natural.pieces[0].mesh.id==p0.mesh.id and facts.after_refresh.pieces[0].mesh.id==p0.mesh.id,"actual initial, natural and refresh candidate identity exact")
	facts.loaded_overlay_source_sha=FileAccess.get_sha256("res://frontier_v14_civic_forest_canopy.gd")
	check(g.ticks==128 and g.bank(0)==[139,142,40] and hashes()==before and slot.read_slot().text==prior.text,"presentation does not change tick, bank or prior bytes")
	await finish()
