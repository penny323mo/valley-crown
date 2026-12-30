extends SceneTree
## One actual current worker bind, no synthetic actor or forced eligibility.
## Native private scene only; no browser/raster/GPU/phone claim.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Detail=preload("res://frontier_r83_native_worker_detail.gd")
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"schema":"vc-r224-actual-current-native-worker-leather/1","pass":failures.is_empty(),"failures":failures,"fixture_actor":false,"actual_native_raster":false,"actual_phone":false,"visual_quality_admitted":false,"public":false})
	print("R224_ACTUAL_WORKER_LEATHER "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual fresh four-player route"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v) and v.seat==0,"actual owned model and controller"):finish();return
	var h=v.r83_worker_detail
	var newer=h.r224_worker_leather
	var spear=v.r130_armored_spear
	var provider=spear.r133_leather
	if not check(newer.enabled() and spear.enabled() and provider.enabled() and not h.r193_worker_wool.enabled(),"exact R224 and shared provider private opt-in, no other wool pilot in this narrow run"):finish();return
	var prior:Dictionary={}
	for id:int in v.sim.players[v.seat].worker_ids:
		var a:Dictionary=v.sim._actor(v.seat,id,true)
		if a.is_empty() or not v.units.has(id) or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):continue
		var actor:Node3D=v.units[id]
		var body:MeshInstance3D=h._actual_body(actor)
		if body==null or body.mesh.get_surface_count()!=2:continue
		var anim:AnimationPlayer=actor.get_meta("rig_anim")
		if anim==null:continue
		var clips:Dictionary={}
		for name:String in Detail.CLIPS:
			if anim.has_animation(name):
				var clip:Animation=anim.get_animation(name)
				clips[name]=[clip,clip.get_track_count(),clip.length]
		if clips.size()!=8:continue
		prior[id]={"body":body,"skin":body.skin,"skeleton":body.skeleton,"body_local":body.transform,"tools":body.get_active_material(1),"mesh":body.mesh,"anim":anim,"clips":clips,"binds":h._skin_signature(body)}
	if not check(not prior.is_empty(),"at least one actual owned original current native worker rig and authored clip roster"):finish();return
	# Advance real native model, then update actual presentation once. Do
	# not compare pre-refresh actor interpolation pose against later pose.
	v.sim.advance_ticks(26)
	v.refresh(0.)
	var stable_people:Dictionary=v.sim.people.duplicate(true)
	var stable_bank:Array=v.sim.bank(v.seat).duplicate()
	var stable_tick:int=v.sim.ticks
	var rows:Array=[]
	for id:int in prior:
		var current:Dictionary=h._current(v,id,false)
		if not current.is_empty():rows.append({"id":id,"height":current.height})
	evidence["actual_prebind_current_worker_candidates"]=rows
	if not check(not rows.is_empty(),"actual opening native camera has current eligible own worker, no forced zoom"):finish();return
	if not check(spear.model_id==v.sim.get_instance_id(),"actual shared R133 provider current model"):finish();return
	var found:Dictionary={}
	var frames:int=0
	for i:int in range(24):
		await process_frame;frames+=1
		# Only actual worker-admission helper, on distinct real process frames.
		# No repeated whole scene refresh, no artificial actor/pose/fog/slot.
		h.tick(v)
		if not h.error.is_empty() or not newer.error.is_empty():break
		for row:Dictionary in h.receipt(v).current_onscreen_worker_rows:
			if prior.has(row.id) and not row.r224_actual_current_original_leather.is_empty():
				found=row;break
		if not found.is_empty():break
	evidence["actual_process_frames"]=frames
	evidence["actual_worker_source_error"]=h.error
	evidence["actual_r224_source_error"]=newer.error
	evidence["actual_texture_cache_mode"]=newer.cache_mode
	evidence["actual_current_worker_detail"]=found
	if not check(not found.is_empty(),"actual current original leather mounted in fixed bounded presentation window"):finish();return
	var id:int=found.id
	var old:Dictionary=prior[id]
	var row:Dictionary=h.bound[id]
	var b:MeshInstance3D=row.body
	var p:Dictionary=found.r224_actual_current_original_leather
	var slot:int=row.r224_leather.slot
	var actor:Dictionary=v.sim._actor(v.seat,id,true)
	var m:=b.get_active_material(slot) as ShaderMaterial
	var src:=h.detail_mesh.surface_get_material(slot) as StandardMaterial3D
	var actual_current:Dictionary=h._current(v,id,true)
	check(v.sim.ticks==stable_tick and v.sim.people==stable_people and v.sim.bank(v.seat)==stable_bank,"actual material-only refresh unchanged native people, bank, tick")
	check(not actor.is_empty() and actor.kind=="worker" and actor.seat==v.seat and v.visible_now(actor.pos) and v.sim._visible(v.seat,actor.pos) and not actual_current.is_empty() and actual_current.height>=newer.MIN_PROJECTED,"actual owned current visible native bound worker")
	check(b==old.body and b.mesh==h.detail_mesh and row.old_mesh==old.mesh and b.skin==old.skin and b.skeleton==old.skeleton and b.transform==row.pose and b.get_active_material(9)==old.tools and row.anim==old.anim and h._skin_signature(b)==old.binds,"actual same native body, skin, skeleton, tool and bind references")
	check(h.body_material_slots[slot]=="Leather_Brown" and h._triangles(b.mesh,slot)==1128 and src==newer.source_material and m==newer.material,"actual exact authored role 1128 triangles and current native material")
	check(m!=null and src!=null and m.get_shader_parameter("original_color")==src.albedo_texture and m.get_shader_parameter("original_normal")==src.normal_texture and m.get_shader_parameter("source_tint")==Vector3(src.albedo_color.r,src.albedo_color.g,src.albedo_color.b),"actual original dye/color/normal retained in shader")
	if m!=null:
		check(absf(float(m.get_shader_parameter("physical_scale"))*h._r115_rest_repeat(slot)-2.5)<.01,"actual original native authored UV scale .4m tile")
		for pin:Dictionary in newer.PINS:
			var tex:=m.get_shader_parameter("leather_"+pin.key) as Texture2D
			check(tex!=null and tex==newer.textures.get(pin.key) and tex==provider.textures.get(pin.key) and tex.get_size()==Vector2(2048.,2048.) and tex.resource_name.contains(pin.sha),"actual shared exact original 2K "+pin.key)
	check(p.actual_cache_mode=="shared_exact_R133","actual shared provider no duplicate textures")
	for name:String in Detail.CLIPS:
		var prior_clip:Array=old.clips[name]
		var clip:Animation=row.anim.get_animation(name)
		check(clip==prior_clip[0] and clip.get_track_count()==prior_clip[1] and clip.length==prior_clip[2],"actual unchanged authored clip "+name)
	evidence["actual_native_tick"]=v.sim.ticks
	evidence["actual_projected_height"]=actual_current.get("height",0.)
	finish()
