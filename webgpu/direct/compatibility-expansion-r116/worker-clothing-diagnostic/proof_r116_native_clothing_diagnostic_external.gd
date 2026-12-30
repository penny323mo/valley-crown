extends SceneTree
## Distinct R116 diagnostic after R115 composite guard HOLD. Ordinary native ticks and real
## camera callbacks only, no forged native actor, body or eligibility.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Detail=preload("res://frontier_r83_native_worker_detail.gd")
const EXPECT={"Leather_Brown":{"tris":1128,"color":[2048,2048],"aux":[1024,1024],"pins":{"diff":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","normal":"d6952c93e58ca2b5e226f34e6bee61351bf93cf0a47ec2f8d07c45f35202d3b1","rough":"76974f412228745d78e23aff2ef62a979df2d38ebc5a9d0c66143bf1a5f99a9f"}},"Wool_Brown":{"tris":1476,"color":[2048,2043],"aux":[1024,1021],"pins":{"diff":"b9ce3f2be3b03f401da6d4eb59a6c7addbb618a34fb5b5bbb28b54e1bd9b0937","normal":"27cd0f98d833648c43d2c85db2e23a151b1ec2b74feaf56964a16b6c0c892f84","arm":"3b224cc489ae7ed5a5e3c2e4e3c3310ffb974e872b852f9acc12f6ad3ef17add"}}}
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	if is_instance_valid(v) and Scope.active_view(v):
		evidence["actual_detail_final"]=v.r83_worker_detail.receipt(v)
		evidence["actual_native_tick"]=v.sim.ticks
		evidence["actual_camera_size"]=v.camera.size
	evidence.merge({"schema":"vc-r116-actual-native-clothing-diagnostic/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"fixture_actor":false,"forged_eligibility":false,"actual_physical_input":false,"actual_raster":false,"phone":false,"public":false,"quality_admitted":false})
	print("R116_NATIVE_CLOTHING_DIAGNOSTIC "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func state(g)->Dictionary:
	return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"sites":g.sites.duplicate(true),"bank":g.bank(v.seat).duplicate(),"blockers":g.blockers.duplicate(true),"tick":g.ticks}
func _vec(p:Vector3)->Array:return [p.x,p.y,p.z]
func _basis(b:Basis)->Array:return [_vec(b.x),_vec(b.y),_vec(b.z)]
func _state_changes(before:Dictionary,after:Dictionary)->Array:
	var changes:Array=[]
	for key:String in before:
		if before[key]!=after.get(key):changes.append(key)
	return changes
func _actor_model_summary(id:int)->Dictionary:
	if not v.sim.people.has(id):return {"exists":false}
	var a:Dictionary=v.sim.people[id]
	return {"exists":true,"seat":a.seat,"id":a.id,"kind":a.kind,"hp":a.hp,"pos":[a.pos.x,a.pos.y],"mode":a.mode,"current_view":v.visible_now(a.pos),"current_native":v.sim._visible(v.seat,a.pos)}
func _expected_position(id:int)->Vector3:
	# Exact existing team-view refresh target. delta=0 sets position to
	# this native cell plus ONLY the existing shared-entry visual offset.
	var a:Dictionary=v.sim.people[id]
	var target:Vector3=v.where(a.pos)
	if a.pos==v.sim.players[a.seat].entry:
		var angle:float=float(a.id%7)*TAU/7.
		target+=Vector3(cos(angle),0.,sin(angle))*.72
	return target
func _refresh_diagnostic(stable:Dictionary,id:int,actor:Node3D,old_pose:Transform3D,frame:int)->bool:
	var actual:=state(v.sim)
	var changes:=_state_changes(stable,actual)
	var owner_ok:bool=current(id)
	var same_actor:bool=is_instance_valid(actor) and v.units.get(id)==actor
	var target:Vector3=_expected_position(id) if v.sim.people.has(id) else Vector3.ZERO
	var now:Transform3D=actor.transform if same_actor else Transform3D.IDENTITY
	var basis_ok:bool=same_actor and now.basis.is_equal_approx(old_pose.basis)
	var target_error:float=now.origin.distance_to(target)
	var initial_error:float=old_pose.origin.distance_to(target)
	var position_ok:bool=same_actor and target_error<=.0001
	var info:Dictionary={"frame":frame,"native_tick_before":stable.tick,"native_tick_after":actual.tick,"state_exact_equal":stable==actual,"state_key_changes":changes,"model_same_actor":same_actor,"owner_current":owner_ok,"target_actor":_actor_model_summary(id),"old_exact_pose_equal":now==old_pose,"old_position":_vec(old_pose.origin),"actual_position":_vec(now.origin),"native_expected_local_position":_vec(target),"initial_native_target_error":initial_error,"actual_native_target_error":target_error,"actual_old_pose_position_delta":now.origin.distance_to(old_pose.origin),"old_basis":_basis(old_pose.basis),"actual_basis":_basis(now.basis),"basis_approx_equal":basis_ok,"target_position_ok":position_ok,"actor_global_position":_vec(actor.global_position) if same_actor else [],"viewport":[v.get_viewport().get_visible_rect().size.x,v.get_viewport().get_visible_rect().size.y],"actual_projected_height":projected(actor) if same_actor else 0.}
	if stable.get("people")!=actual.get("people"):
		var prev:Dictionary=stable.people;var next:Dictionary=actual.people
		var changed_ids:Array=[]
		for aid in prev:
			if prev[aid]!=next.get(aid):changed_ids.append(aid)
		for aid in next:
			if not prev.has(aid):changed_ids.append(aid)
		info["authoritative_people_changed_ids"]=changed_ids
		if prev.has(id) and next.has(id):
			info["target_actor_changed_fields"]=_state_changes(prev[id],next[id])
	if not evidence.has("refresh_diagnostics"):evidence["refresh_diagnostics"]=[]
	evidence.refresh_diagnostics.append(info)
	# Never accept a changed authoritative model. Presentation transform
	# may differ bitwise only if it remains on the exact native target
	# and has not changed its basis beyond floating representation.
	var ok:bool=true
	if not check(stable==actual and changes.is_empty(),"authoritative state exact, changed keys: "+str(changes)):ok=false
	if not check(same_actor and owner_ok,"actual same actor identity/seat/current visibility"):ok=false
	if not check(basis_ok,"actual native actor basis stable, tolerance only"):ok=false
	if not check(position_ok,"actual visual actor on exact native target, error "+str(target_error)):ok=false
	return ok
func projected(a:Node3D)->float:
	return v.camera.unproject_position(a.global_position+Vector3.UP*1.026).distance_to(v.camera.unproject_position(a.global_position))
func current(id:int)->bool:
	if not v.sim.people.has(id) or not v.units.has(id):return false
	var a:Dictionary=v.sim.people[id]
	return a.seat==v.seat and a.kind=="worker" and a.hp>0. and v.visible_now(a.pos) and v.sim._visible(v.seat,a.pos) and is_instance_valid(v.units[id]) and v.units[id].is_visible_in_tree()
func _rest_world_repeat(b:MeshInstance3D,slot:int,material:StandardMaterial3D)->float:
	var a:Array=b.mesh.surface_get_arrays(slot)
	var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var area:float=0.;var tiles:float=0.
	for k:int in range(0,ix.size(),3):
		var i:int=ix[k];var j:int=ix[k+1];var l:int=ix[k+2]
		var e:Vector3=b.global_transform.basis*(positions[j]-positions[i])
		var f:Vector3=b.global_transform.basis*(positions[l]-positions[i])
		var q:Vector2=(uv[j]-uv[i])*Vector2(material.uv1_scale.x,material.uv1_scale.y)
		var r:Vector2=(uv[l]-uv[i])*Vector2(material.uv1_scale.x,material.uv1_scale.y)
		area+=e.cross(f).length()*.5
		tiles+=absf(q.cross(r))*.5
	return sqrt(tiles/area) if area>.0000001 and tiles>0. else -1.
func _prior_clips(anim:AnimationPlayer)->Dictionary:
	var r:Dictionary={}
	for clip:String in Detail.CLIPS:
		if not anim.has_animation(clip):return {}
		var a:Animation=anim.get_animation(clip)
		if a==null or a.length<=0. or a.get_track_count()<=0:return {}
		r[clip]={"res":a,"tracks":a.get_track_count(),"length":a.length}
	return r
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual four-player native route"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v) and v.seat==0,"exact active native Warden seat"):finish();return
	if not check(v.r53_refresh_actual_landscape(),"real native landscape mount"):finish();return
	v.refresh(0.)
	# R83 art's real admission begins at tick 26, not an invented tick.
	v.sim.advance_ticks(26)
	v.refresh(0.)
	var h=v.r83_worker_detail
	var ids:Array=v.sim.players[v.seat].worker_ids.duplicate()
	ids.sort()
	var id:int=-1
	var b:MeshInstance3D
	for q:int in ids:
		if not current(q):continue
		var a:Node3D=v.units[q]
		var exact:MeshInstance3D=h._actual_body(a)
		if exact==null or exact.mesh.get_surface_count()!=2 or h.bound.has(q):continue
		id=q;b=exact;break
	if not check(id>=0 and b!=null,"real current own worker with original native pre-detail body"):finish();return
	var actor:Node3D=v.units[id]
	var old_native_mesh:Mesh=b.mesh;var old_skin:Skin=b.skin
	var old_skeleton:NodePath=b.skeleton;var old_body_pose:Transform3D=b.transform
	var old_tools:Material=b.get_active_material(1)
	var anim:AnimationPlayer=actor.get_meta("rig_anim")
	var clips:=_prior_clips(anim)
	var sig:Array=h._skin_signature(b)
	if not check(clips.size()==8 and sig.size()==20 and h._triangles(old_native_mesh,0)==5150 and h._triangles(old_native_mesh,1)==264 and old_tools!=null,"actual original native rig, body, eight authored clips and tool slot"):finish();return
	var stable:=state(v.sim)
	var old_actor_pose:Transform3D=actor.transform
	evidence["r115_previous_hold"]={"raw_log_sha256":"8d494af2f89630ccb73a35e50a8de590b7cfc6ae81c58255db2fe18ac50931cc","actual_tick":26,"projected_height":33.1653747558594,"unknown_composite_conjunct":true,"no_details_or_optional_rows":true}
	# The real camera pan method and existing native wheel callback only.
	# No changes to actor/model transform, selection, viewport or sizing gate.
	var before_zoom:float=v.camera.size
	var focus_delta:Vector3=actor.global_position-v.focus
	focus_delta.y=0.
	v.pan(focus_delta)
	var zoom_steps:int=0
	for i:int in range(12):
		if projected(actor)>=Detail.R115_MIN_PROJECTED+1. or v.camera.size<=12.0001:break
		var ev:=InputEventMouseButton.new()
		ev.button_index=MOUSE_BUTTON_WHEEL_UP;ev.pressed=true;ev.position=v.get_viewport().get_visible_rect().get_center()
		var old_size:float=v.camera.size
		v._unhandled_input(ev)
		if not is_equal_approx(v.camera.size,clampf(old_size*.88,12.,145.)):break
		zoom_steps+=1
	var height:=projected(actor)
	evidence["camera"]={"original_size":before_zoom,"actual_size":v.camera.size,"actual_zoom_steps":zoom_steps,"actual_projected_height":height,"viewport":[v.get_viewport().get_visible_rect().size.x,v.get_viewport().get_visible_rect().size.y],"worker":id}
	if not check(current(id) and height>=Detail.R115_MIN_PROJECTED and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(actor.global_position+Vector3.UP*.52)) and state(v.sim)==stable,"real native zoom reaches current >=24px worker without gameplay state mutation"):finish();return
	var prior_materials:Dictionary={}
	var prior_detail:Mesh
	var seen_prior:bool=false
	var live:Dictionary={}
	var frames:int=0
	for i:int in range(48):
		await process_frame;frames+=1
		v.refresh(0.)
		if not _refresh_diagnostic(stable,id,actor,old_actor_pose,frames):finish();return
		if h.bound.has(id) and not seen_prior:
			var rr:Dictionary=h.bound[id]
			if not check(rr.body==b and b.mesh==h.detail_mesh and b.mesh.get_surface_count()==10 and rr.old_mesh==old_native_mesh and rr.skin==old_skin and rr.skeleton==old_skeleton and rr.pose==old_body_pose and rr.anim==anim and rr.tools==old_tools and rr.get("r115_clothing",{}).is_empty(),"original rig and exact pre-optional actual detail body mounted"):finish();return
			prior_detail=b.mesh
			for slot:int in range(10):
				prior_materials[slot]=b.get_active_material(slot)
			seen_prior=true
		for rec:Dictionary in h.receipt(v).current_onscreen_worker_rows:
			if rec.id==id and rec.r115_actual_current_optional_clothing.size()==2:live=rec;break
		if not live.is_empty() or not h.error.is_empty() or not h.r115_failures.is_empty():break
	evidence["bounded_frames"]=frames
	evidence["actual_selected_worker_readback"]=live
	if not check(seen_prior and not live.is_empty(),"same actual current worker has both optional material rows: "+str(h.r115_failures)):finish();return
	var roles:Dictionary={}
	var scale:Vector3=b.global_transform.basis.get_scale()
	if not check(scale.is_finite() and minf(scale.x,minf(scale.y,scale.z))>0.,"actual native body rest-world fit"):finish();return
	for rec:Dictionary in live.r115_actual_current_optional_clothing:
		var role:String=rec.role
		if not check(EXPECT.has(role) and not roles.has(role) and rec.triangles==EXPECT[role].tris and rec.actual_visible_projected_height>=Detail.R115_MIN_PROJECTED,"actual exact current material role "+role):finish();return
		var slot:int=rec.slot
		var m:=b.get_active_material(slot) as StandardMaterial3D
		var spec:Dictionary=Detail.R115_ROLES[role]
		var band:String=spec.band
		if not check(h.body_material_slots[slot]==role and h._triangles(b.mesh,slot)==spec.triangles and m!=null and m!=prior_materials[slot] and m.albedo_texture==h.r115_textures[band+"_diff"] and m.normal_texture==h.r115_textures[band+"_normal"] and m.roughness_texture==h.r115_textures[band+"_"+spec.aux] and m.normal_enabled and m.metallic==0. and m.metallic_texture==null,"actual source texture objects on exact authored material slot "+role):finish();return
		var dims:Array=[m.albedo_texture.get_width(),m.albedo_texture.get_height()]
		var aux:Array=[m.normal_texture.get_width(),m.normal_texture.get_height()]
		if not check(dims==EXPECT[role].color and aux==EXPECT[role].aux and [m.roughness_texture.get_width(),m.roughness_texture.get_height()]==aux and m.texture_filter==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC,"actual original dimensions and native mip filtering "+role):finish();return
		for suffix:String in EXPECT[role].pins:
			if not check(rec.actual_maps.has(suffix) and rec.actual_maps[suffix].sha256==EXPECT[role].pins[suffix] and rec.actual_maps[suffix].pixels==(dims if suffix=="diff" else aux) and h.r115_textures[band+"_"+suffix].resource_name.contains(EXPECT[role].pins[suffix]),"actual exact verified map source identity "+role+"/"+suffix):finish();return
		if band=="wool":
			if not check(m.ao_enabled and m.ao_texture==m.roughness_texture and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.albedo_color==prior_materials[slot].albedo_color,"actual wool ARM and original trouser dye"):finish();return
		else:
			if not check(not m.ao_enabled and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and m.albedo_color==Color.WHITE,"actual dielectric leather source without duplicate dye"):finish();return
		var physical_repeat:float=h._r115_rest_repeat(slot)*m.uv1_scale.x
		if not check(absf(physical_repeat-float(spec.target_repeat))<.01 and m.uv1_scale.is_equal_approx(Vector3(m.uv1_scale.x,m.uv1_scale.x,1.)),"actual authored-rest UV physical repeat "+role):finish();return
		var world_repeat:float=_rest_world_repeat(b,slot,m)
		if not check(world_repeat>0. and is_finite(world_repeat),"actual rest geometry with native world basis and material UV repeats "+role):finish();return
		roles[role]={"slot":slot,"actual_source_row":rec,"native_body_global_scale":[scale.x,scale.y,scale.z],"actual_rest_model_repeat_per_m":physical_repeat,"actual_rest_world_equivalent_repeat_per_m":world_repeat,"not_animated_surface_metric":true}
	for slot:int in range(10):
		var role:String="native_tools" if slot==9 else String(h.body_material_slots[slot])
		if EXPECT.has(role):continue
		check(b.get_active_material(slot)==prior_materials[slot],"original protected material unchanged "+role)
	for i:int in range(9):
		check(h._same_arrays(b.mesh,i,h.donor_mesh.surface_get_arrays(i)),"actual source topology/UV/skin arrays unchanged "+String(h.body_material_slots[i]))
	check(h._same_arrays(b.mesh,9,old_native_mesh.surface_get_arrays(1)),"actual original native tool geometry/UV/skin arrays unchanged")
	check(b.mesh==prior_detail and b.skin==old_skin and b.skeleton==old_skeleton and b.transform==old_body_pose and b.get_active_material(9)==old_tools and h._skin_signature(b)==sig and actor.get_meta("rig_anim")==anim and _prior_clips(anim)==clips,"same actual native body rig and animation resources; natural playback not forced")
	check(state(v.sim)==stable and current(id) and projected(actor)>=Detail.R115_MIN_PROJECTED and actor.position.distance_to(_expected_position(id))<=.0001 and actor.transform.basis.is_equal_approx(old_actor_pose.basis),"same current owned native actor, source exact position and fixed model state")
	evidence["roles"]=roles
	evidence["original_animation_clip_resources_retained"]=clips.keys()
	finish()
