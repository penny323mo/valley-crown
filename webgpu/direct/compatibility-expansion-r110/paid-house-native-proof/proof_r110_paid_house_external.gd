extends SceneTree
## External one-shot native paid house/actual material-binding proof.
## No game data writes, fake resources, fake construction state or imports.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const TownArt=preload("res://frontier_stronghold_town_art.gd")
const HouseSource="res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn"
const Architecture=preload("res://frontier_r82_native_architecture.gd")
const Expected={"timber-frame-house/body_daub#0":520,"timber-frame-house/body_dressed#0":24,"timber-frame-house/body_oak#0":964,"timber-frame-house/body_plank#0":32,"timber-frame-house/body_stone#0":30,"timber-frame-house/body_stone#1":60,"R94StaticWoodCombined#0":92,"timber-frame-house/body_thatch#0":284}
const ThatchSHA=["dd544436986e9be6ae80996fbd132c67b38c81e8ed1b7c4384a961efe87460b7","e7b71772b830fb1a45f82cb796ace9233e5c331f4c3410aba142d8c69a8710e0","1d843bd2cf4476d1ae00c55a5d43a8a29a2dbc6e2215779bb51cee957f5893e7"]
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	if is_instance_valid(v) and Scope.active_view(v):
		evidence["architecture_final"]=v.r82_native_architecture.receipt(v)
		evidence["architecture_internal_errors"]=v.r82_native_architecture.errors.duplicate()
		evidence["native_tick"]=v.sim.ticks
		evidence["actual_site_count"]=v.sim.sites.size()
	evidence.merge({"schema":"vc-r110-native-paid-house-material-actual/1","pass":failures.is_empty(),"failures":failures,"native_only":true,"fixture_bank":false,"fixture_actor_or_site":false,"actual_raster":false,"phone":false,"public":false,"quality_admitted":false})
	print("R110_NATIVE_PAID_HOUSE_PROOF "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func xy(c:Vector2i)->Array:return [c.x,c.y]
func state(g)->Dictionary:
	return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"sites":g.sites.duplicate(true),"bank":g.bank(0).duplicate(),"blockers":g.blockers.duplicate(true),"tick":g.ticks}
func candidate(g)->Dictionary:
	var entry:Vector2i=g.players[0].entry
	var cells:Array=g.map.area(entry,18)
	cells.sort_custom(func(a,b):
		var da:int=g.map.distance(a-entry);var db:int=g.map.distance(b-entry)
		return da<db if da!=db else (a.x<b.x if a.x!=b.x else a.y<b.y))
	var surveys:int=0
	for id:int in g.players[0].worker_ids:
		var a:Dictionary=g._actor(0,id,true)
		if a.is_empty() or a.hp<=0. or a.mode=="build" or a.cargo!=0:continue
		for q:Vector2i in cells:
			if g.map.distance(q-entry)<g.map.yard_radius+2 or q in g.map.seats[0].yards:continue
			if g.outposts.any(func(r):return g.map.distance(q-r.pos)<=g.map.yard_radius+2):continue
			if g.players.any(func(p):return p.seat!=0 and g.map.distance(q-p.entry)<=g.map.yard_radius+1):continue
			var mask:Array=g.site_footprint("housing",q)
			# Conservative home survey restriction even when forward construction is allowed.
			if mask.is_empty() or not g.home_survey[0].has(q) or not mask.all(func(c):return g._visible(0,c) and g.home_survey[0].has(c) and g._free(c) and not g.live_flag_stock_at(c) and not g.map.artery_cells.has(c)):continue
			if g.people.values().any(func(b):return b.hp>0. and b.pos in mask):continue
			var extra:Dictionary={}
			for c:Vector2i in mask:extra[c]=true
			if not g._preview_barracks_path_exists(a.pos,g.site_contact("housing",q),extra):continue
			surveys+=1
			if surveys>12:return {}
			if not g._preview_barracks_routes_survive(entry,0,extra):continue
			return {"id":id,"cell":q,"footprint":mask,"route_previews":surveys}
	return {}
func native_query(h:Node3D,points:Array,ray:Vector3)->Array:
	var result:Array=[]
	for point:Vector3 in points:
		result.append({"facility":v.facility_at(point,ray),"body_hit":TownArt.hit(h,point,ray)})
	return result
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"real scoped 4P Timber opening"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v) and v.seat==0 and v.sim.players[0].team==0,"actual Warden four-player route"):finish();return
	if not check(v.r53_refresh_actual_landscape(),"actual native landscape"):finish();return
	v.refresh(0.)
	var g=v.sim
	# Select one read-only known legal candidate and one real purchase. No retry.
	var before_scan:=state(g)
	var plan:=candidate(g)
	if not check(not plan.is_empty() and state(g)==before_scan,"unchanged native state during conservative visible candidate search"):finish();return
	var id:int=plan.id
	var plot:Vector2i=plan.cell
	var mask:Array=plan.footprint
	var cost:Array=g._building_spec("housing").cost
	var before:Array=g.bank(0)
	var index:int=g.sites.size()
	if not check(cost==[0,45,0] and before[1]>=45,"ordinary opening bank affords actual native house cost"):finish();return
	if not check(g.build_open(0,id,"housing",plot),"one actual native paid open-ground housing order"):finish();return
	if not check(g.sites.size()==index+1 and g.bank(0)==[before[0],before[1]-45,before[2]],"single real 45 wood debit and one foundation"):finish();return
	var site:Dictionary=g.sites[index]
	var start:int=g.ticks
	var first_remaining:float=site.remaining
	var prior_remaining:float=first_remaining
	var first_work:int=-1
	var prev:Vector2i=g.people[id].pos
	var violations:Array=[]
	evidence["purchase"]={"site":index,"worker":id,"plot":xy(plot),"cost":cost,"bank_before":before,"bank_immediate":g.bank(0),"footprint_cells":mask.size(),"placement_route_previews":plan.route_previews,"initial_seconds":first_remaining}
	for _t:int in range(400):
		if site.done:break
		g.advance_ticks(1)
		var a:Dictionary=g.people[id]
		if site.pos!=plot or site.owner!=0 or site.kind!="housing" or site.builder!=id or g.sites.size()!=index+1:violations.append("paid site identity changed")
		if g.map.distance(a.pos-prev)>1:violations.append("noncontiguous real movement")
		if not mask.all(func(c):return g.blockers.has(c)):violations.append("paid footprint lost")
		if site.remaining<prior_remaining-.00001:
			if first_work<0:first_work=g.ticks
			if a.pos!=site.exit or a.pos not in g.site_contact("housing",plot) or prior_remaining-site.remaining>g.DT+.00001:violations.append("remote or accelerated work")
		prior_remaining=site.remaining;prev=a.pos
	if not check(violations.is_empty() and site.done and site.remaining<=.00001 and first_work>start and site.hp>0. and g.ticks-start<=400,"same actual paid site built by ordinary native movement/time"):evidence["violations"]=violations;finish();return
	evidence["completion"]={"tick":g.ticks,"first_work_tick":first_work,"elapsed_ticks":g.ticks-start,"actual_contact":xy(site.exit),"hp":site.hp,"bank_at_finish":g.bank(0)}
	# Real camera pan only; no simulated world edits. Site becomes visible in native viewport.
	v.pan(v.where(plot)-v.focus)
	v.refresh(0.)
	if not check(v.facilities.has(index),"real native facility model mounted on completed site"):finish();return
	var holder:Node3D=v.facilities[index].model
	var body:=holder.get_node_or_null("StrongholdHouseBody") as Node3D
	if not check(body!=null and body.scene_file_path==HouseSource and FileAccess.get_sha256(HouseSource)==Architecture.R109_HOUSE_SHA and body.global_transform.basis.get_scale().is_equal_approx(Vector3.ONE*.2688) and body.is_visible_in_tree(),"exact actual current imported Warden housing body and fit"):finish();return
	if not check(mask.all(func(c):return v.visible_now(c) and g._visible(0,c)) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(holder.global_position)),"actual full current paid cells and on-screen facility"):finish();return
	var query_nodes:Array=TownArt.meshes(holder).duplicate()
	var kept:Array=[]
	for n:MeshInstance3D in query_nodes:
		kept.append({"node":n,"mesh":n.mesh,"pose":n.global_transform,"layers":n.layers,"shadow":n.cast_shadow})
	var shadow:=body.get_node_or_null("R94ExactAllSurfaceShadow") as MeshInstance3D
	if not check(shadow!=null and shadow.mesh!=null and shadow.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY and shadow.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()==2054*3,"actual original 2054-triangle shadow proxy"):finish();return
	var sh_mat:Material=shadow.get_active_material(0)
	var shingle:=body.get_node_or_null("timber-frame-house/body_shingle") as MeshInstance3D
	if not check(shingle!=null and shingle.mesh!=null and shingle.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()==36,"separate 12-triangle shingle remains exact"):finish();return
	var shingle_mat:Material=shingle.get_active_material(0)
	var points:Array=[v.where(plot)]
	for key:String in Expected:
		var pin:Dictionary=Architecture.R109_HOUSE_ROLES[key]
		var n:=body.get_node_or_null(NodePath(pin.node)) as MeshInstance3D
		if not check(n!=null and n in query_nodes and n.mesh.resource_path==pin.mesh_path,"actual old body query mesh "+key):finish();return
		var p:Vector3=n.to_global(n.mesh.get_aabb().get_center())
		points.append(v.ground_on_screen(v.camera.unproject_position(p)))
	var ray:Vector3=-v.camera.global_transform.basis.z
	var q0:=native_query(holder,points,ray)
	if not check(q0[0].facility==index and q0.any(func(r):return r.body_hit),"actual native facility pick and roof query before new material binding"):finish();return
	var stable:=state(g)
	var arch=v.r82_native_architecture
	var live:Dictionary={}
	var frames:int=0
	for i:int in range(64):
		await process_frame;frames+=1
		v.refresh(0.)
		if not check(state(g)==stable,"native bank, stock, actor, paid site, blockers and tick unchanged by material refresh"):finish();return
		var receipt:Dictionary=arch.receipt(v)
		for row:Dictionary in receipt.current_onscreen_paid_halls:
			if row.site==index and row.kind=="housing":live=row;break
		if not live.is_empty() or arch.errors.has(index):break
	evidence["bounded_material_frames"]=frames
	evidence["actual_house_material_readback"]=live
	if not check(not live.is_empty() and live.owner==0 and live.same_paid_source_mesh_and_transform and live.material_slots.size()==8,"actual current 8 native paid house material roles: "+str(arch.errors.get(index,""))):finish();return
	var found:Dictionary={}
	for rec:Dictionary in live.material_slots:
		var key:String=rec.r109_source_node+"#"+str(rec.slot)
		if not check(Expected.has(key) and not found.has(key) and rec.triangles==Expected[key] and rec.r109_actual_warden_packed_house_material_role,"exact unique live material role "+key):finish();return
		var pin:Dictionary=Architecture.R109_HOUSE_ROLES[key]
		var n:=body.get_node_or_null(NodePath(pin.node)) as MeshInstance3D
		var m:=n.get_active_material(rec.slot) as StandardMaterial3D
		if not check(m!=null and n.mesh.resource_path==pin.mesh_path and m.albedo_texture==arch.textures[pin.band+"_diff"] and m.normal_texture==arch.textures[pin.band+"_normal"] and m.roughness_texture==arch.textures[pin.band+"_arm"] and m.ao_texture==m.roughness_texture and m.normal_enabled and m.ao_enabled and m.metallic==0. and m.metallic_texture==null and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and m.texture_filter==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC,"actual native bound PBR map identities "+key):finish();return
		var aux:int=2048 if pin.band=="thatch" else 1024
		if not check(m.albedo_texture.get_size()==Vector2(2048,2048) and m.normal_texture.get_size()==Vector2(aux,aux) and m.ao_texture.get_size()==Vector2(aux,aux) and rec.diffuse_pixels==2048 and rec.normal_pixels==aux and rec.arm_pixels==aux and absf(rec.r109_native_actual_target_repeats-float(pin.target))<.001,"actual dimensions and physical UV scale "+key):finish();return
		if pin.band=="thatch":
			if not check(rec.r110_actual_photographic_thatch_slot and absf(rec.r110_native_physical_tile_m-.54)<.0001 and absf(m.normal_scale-.65)<.0001 and rec.old_diffuse_pixels==128 and [rec.diffuse_sha256,rec.normal_sha256,rec.arm_sha256]==ThatchSHA,"real original 2K photographic thatch triplet and original 128px identity"):finish();return
		found[key]=true
	check(found.size()==8 and TownArt.meshes(holder)==query_nodes and native_query(holder,points,ray)==q0,"all original query nodes and native hit outcomes retained after art")
	for old:Dictionary in kept:
		var n:MeshInstance3D=old.node
		check(is_instance_valid(n) and n.mesh==old.mesh and n.global_transform==old.pose and n.layers==old.layers and n.cast_shadow==old.shadow,"original mesh/query/pose/shadow unchanged "+str(n.name))
	check(shadow.get_active_material(0)==sh_mat and shingle.get_active_material(0)==shingle_mat,"shadow and separate old shingle material untouched")
	check(state(g)==stable and mask.all(func(c):return g.blockers.has(c)),"exact final paid site and native state retained")
	evidence["query_before_after"]=q0
	evidence["query_meshes"]=query_nodes.size()
	finish()
