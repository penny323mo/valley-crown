extends RefCounted
## Actual original licensed rigid helmet in the native animated Head socket.
## No actor/weapon/armor stats/animation/selection change.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const DONOR="res://art/frontier_donor/man-at-arms.glb"
const RAW="res://art/native-r127-spear-helm/stone-kettle-helm.bin"
const RAW_SHA="53d98f63d3b8f711d8c90d34e973ff237f77ec3788a90b6c96c4aba2639ef521"
const DONOR_SHA="bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468"
const CURRENT_RIG_PATHS=["res://art/frontier_units/spearman.glb","res://art/frontier_units/spearman-role-art.glb"]
const HEAD_REST=Vector3(0.,1.5998001,-.017400058)
const COUNT=5520
const CAP=6
var mesh:ArrayMesh
var material:StandardMaterial3D
var bound:Dictionary={}
var error:=""
var model_id:int=0
var next_tick:int=0

func _tris(m:Mesh,slot:int)->int:
	var a:Array=m.surface_get_arrays(slot)
	var ix=a[Mesh.ARRAY_INDEX]
	return int(ix.size()/3) if ix!=null and not ix.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)

func _restore(row:Dictionary)->void:
	var old:MeshInstance3D=row.old
	if is_instance_valid(old) and old.mesh==mesh:
		old.set_surface_override_material(0,null);old.mesh=row.old_mesh;old.set_surface_override_material(0,row.old_override)

func reset()->void:
	for r:Dictionary in bound.values():_restore(r)
	bound.clear();mesh=null;material=null;error="";model_id=0;next_tick=0

func _load()->bool:
	# Existing licensed donor is already imported in native product; no
	# duplicate character/body asset in this new static geometry package.
	var pack:=load(DONOR) as PackedScene
	if pack==null:error="actual authored helmet material missing";return false
	var root:=pack.instantiate()
	var found:MeshInstance3D
	for m:MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		if m.skin!=null and m.mesh!=null and m.mesh.get_surface_count()==1 and _tris(m.mesh,0)==6199:found=m;break
	if found==null:root.free();error="actual licensed donor mesh mismatch";return false
	var src:=found.mesh.surface_get_material(0) as StandardMaterial3D
	if src==null or src.resource_name!="Mobile single PBR atlas" or src.albedo_texture==null or src.roughness_texture==null or src.normal_texture==null or src.albedo_texture.get_width()!=512 or src.albedo_texture.get_height()!=512 or src.roughness_texture.get_width()!=512 or src.roughness_texture.get_height()!=512 or src.normal_texture.get_width()!=512 or src.normal_texture.get_height()!=512:
		root.free();error="actual source PBR atlas mismatch";return false
	# Actual imported donor coordinates/UV convention must match the
	# offline original source. Count exact Head-exclusive constant swatch
	# triangles before we accept a rigid source mesh on the existing rig.
	var arrays:Array=found.mesh.surface_get_arrays(0)
	var bones:PackedInt32Array=arrays[Mesh.ARRAY_BONES];var weights:PackedFloat32Array=arrays[Mesh.ARRAY_WEIGHTS]
	var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	if bones.size()!=uv.size()*4 or weights.size()!=uv.size()*4 or found.skin.get_bind_count()!=17:
		root.free();error="donor bind/UV shape mismatch";return false
	var bname:StringName=found.skin.get_bind_name(4)
	var sk:=found.get_node_or_null(found.skeleton) as Skeleton3D
	if bname.is_empty() and is_instance_valid(sk) and found.skin.get_bind_bone(4)>=0:bname=sk.get_bone_name(found.skin.get_bind_bone(4))
	if bname!="Head":root.free();error="exact original Head bind mismatch";return false
	var selected:=0
	for i:int in range(0,ix.size(),3):
		var eligible:=true
		for k:int in 3:
			var v:int=ix[i+k];var w:float=0.
			for q:int in 4:
				if bones[v*4+q]==4:w+=weights[v*4+q]
			if w<=.999 or uv[v].distance_to(Vector2(.5078125,.2578125))>.0000001:eligible=false;break
		if eligible:selected+=1
	if selected!=1840:root.free();error="exact actual rigid source helmet triangle count";return false
	material=src.duplicate() as StandardMaterial3D
	root.free()
	if material==null:error="source material clone unavailable";return false
	# Constant steel atlas swatch has no UV derivatives, do not pretend
	# patterned high-resolution normal map. Preserve original color/metal
	# and roughness response; geometry/normals carry authentic silhouette.
	material.normal_enabled=false
	var raw:=FileAccess.get_file_as_bytes(RAW)
	if raw.size()!=198736 or FileAccess.get_sha256(RAW)!=RAW_SHA or raw.slice(0,8).get_string_from_ascii()!="VCHELM01" or raw.decode_u32(8)!=COUNT or raw.decode_u32(12)!=1840*3:
		error="exact rigid source geometry bytes mismatch";return false
	var pf:=raw.slice(16,16+COUNT*12).to_float32_array()
	var nf:=raw.slice(16+COUNT*12,16+COUNT*24).to_float32_array()
	var uf:=raw.slice(16+COUNT*24,16+COUNT*32).to_float32_array()
	var indices:=raw.slice(16+COUNT*32).to_int32_array()
	var vertices:=PackedVector3Array();var normals:=PackedVector3Array();var uvs:=PackedVector2Array()
	vertices.resize(COUNT);normals.resize(COUNT);uvs.resize(COUNT)
	for i:int in COUNT:
		vertices[i]=Vector3(pf[i*3],pf[i*3+1],pf[i*3+2]);normals[i]=Vector3(nf[i*3],nf[i*3+1],nf[i*3+2]);uvs[i]=Vector2(uf[i*2],uf[i*2+1])
	var a:Array=[];a.resize(Mesh.ARRAY_MAX);a[Mesh.ARRAY_VERTEX]=vertices;a[Mesh.ARRAY_NORMAL]=normals;a[Mesh.ARRAY_TEX_UV]=uvs;a[Mesh.ARRAY_INDEX]=indices
	var result:=ArrayMesh.new();result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	if result.get_surface_count()!=1 or _tris(result,0)!=1840:error="actual static original mesh construction failed";return false
	result.surface_set_material(0,material);mesh=result
	return true

func _current(v,id:int)->Dictionary:
	if not v.units.has(id) or not v.sim.people.has(id):return {}
	var a:Dictionary=v.sim.people[id]
	if not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):return {}
	if a.hp<=0. or a.kind!="spear" or v.sim.players[a.seat].team!=0:return {}
	var actor:Node3D=v.units[id]
	if not is_instance_valid(actor) or not actor.is_visible_in_tree() or actor.get_meta("visual_faction","")!="wardens":return {}
	var at:=actor.global_position+Vector3.UP*.52
	if v.camera.is_position_behind(at) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(at)):return {}
	var rig:=actor.get_meta("rig_mesh",null) as Node3D
	var animator:=actor.get_meta("rig_anim",null) as AnimationPlayer
	if not is_instance_valid(rig) or not is_instance_valid(animator) or rig.scene_file_path not in CURRENT_RIG_PATHS:return {}
	var selection:=actor.get_node_or_null("Selection") as MeshInstance3D
	if selection==null or not selection.mesh is TorusMesh:return {}
	for c:String in ["attack","death","hit","idle","walk"]:
		if not animator.has_animation(c):return {}
	var skels:=rig.find_children("*","Skeleton3D",true,false)
	if skels.size()!=1:return {}
	var sk:=skels[0] as Skeleton3D
	var bone:int=sk.find_bone("Head")
	if bone!=6 or sk.get_bone_global_rest(bone).origin.distance_to(HEAD_REST)>.0005:return {}
	var slot:=sk.get_node_or_null("Wardrobe_Head") as BoneAttachment3D
	if slot==null or slot.bone_name!="Head" or slot.get_child_count()!=1:return {}
	var old:=slot.get_child(0) as MeshInstance3D
	if old==null or old.mesh==null or old.mesh.get_surface_count()!=1:return {}
	if old.mesh!=mesh and _tris(old.mesh,0)!=316:return {}
	if not old.position.is_equal_approx(Vector3.ZERO) or not old.basis.is_equal_approx(sk.get_bone_global_rest(bone).basis.orthonormalized().inverse()):return {}
	return {"actor":actor,"rig":rig,"selection":selection,"old":old,"slot":slot,"anim":animator,"rank":v.camera.unproject_position(at).distance_to(v.get_viewport().get_visible_rect().get_center())}

func tick(v)->void:
	if not Scope.active_view(v) or v.staff_overview:
		if not bound.is_empty():reset()
		return
	if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
	if not error.is_empty() or v.sim.ticks<26 or v.sim.ticks<next_tick:return
	next_tick=v.sim.ticks+13
	var candidates:Array=[]
	for id in v.units.keys():
		var r:=_current(v,int(id))
		if not r.is_empty():r["id"]=id;candidates.append(r)
	candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
	var chosen:Array=candidates.slice(0,CAP)
	var ids:Array=chosen.map(func(r):return r.id)
	for id in bound.keys():
		if id not in ids:_restore(bound[id]);bound.erase(id)
	if chosen.is_empty():return
	if mesh==null:
		_load();return
	for r:Dictionary in chosen:
		if bound.has(r.id):continue
		var old:MeshInstance3D=r.old
		r["old_mesh"]=old.mesh;r["old_override"]=old.get_surface_override_material(0);r["transform"]=old.transform
		old.set_surface_override_material(0,null);old.mesh=mesh;old.set_surface_override_material(0,material)
		if old.mesh!=mesh or old.get_active_material(0)!=material or old.transform!=r.transform:
			_restore(r);error="actual same native Head socket mesh assignment failed";return
		bound[r.id]=r
		return

func receipt(v)->Dictionary:
	var result:Array=[]
	if Scope.active_view(v) and v.sim.get_instance_id()==model_id:
		for id in bound.keys():
			var now:=_current(v,int(id))
			if now.is_empty():continue
			var r:Dictionary=bound[id]
			if now.actor==r.actor and now.rig==r.rig and now.selection==r.selection and now.old==r.old and now.slot==r.slot and now.anim==r.anim and r.old.mesh==mesh and r.old.get_active_material(0)==material and r.old.transform==r.transform:
				result.append({"id":id,"actual_source_donor_sha256":DONOR_SHA,"actual_helmet_triangles":1840,"old_helmet_triangles":316,"actual_native_head_attachment":true,"actual_existing_clip":str(r.anim.current_animation),"actual_native_phase":r.anim.current_animation_position,"same_existing_socket_transform":true,"same_existing_native_actor_rig_and_selection_marker":true,"actual_existing_rig_path":r.rig.scene_file_path,"actual_source_metal_atlas_pixels":[material.albedo_texture.get_width(),material.albedo_texture.get_height()],"constant_source_atlas_steel_swatch":true,"true_hd_metal_texture_claim":false})
	return {"schema":"vc-r127-native-stone-spear-authored-helm/1","current_onscreen_rows":result,"error":error,"actual_raster_verified":false,"actual_phone_verified":false}
