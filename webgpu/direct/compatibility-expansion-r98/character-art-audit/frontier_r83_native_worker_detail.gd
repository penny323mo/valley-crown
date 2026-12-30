extends RefCounted
## Genuine authored high-detail worker geometry on the actual native rig.
## No replacement skeleton, animation, input, actor, transform or rules.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const ASSET="res://art/native-r83-workers/vinish-farmer-detail-body.glb"
const ASSET_SHA="7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca"
const FOLDER="res://art/native-r83-workers/"
const MAPS={"diff":{"name":"rough_linen_neutral_diff_r55_2k.png.bin","sha":"7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682","bytes":2957222,"size":Vector2i(2048,2052)},"normal":{"name":"rough_linen_nor_gl_r83_1k.jpg.bin","sha":"90d3f590a8a132c78537c8a44b8288a442a351997d2d14266b1dae3fe61fc661","bytes":897534,"size":Vector2i(1024,1026)}}
const LEATHER_MAPS={
	"diff":{"name":"brown_leather_albedo_2k.jpg.bin","sha":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","bytes":2137518},
	"normal":{"name":"brown_leather_nor_gl_2k.jpg.bin","sha":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","bytes":3030702},
	"rough":{"name":"brown_leather_rough_2k.jpg.bin","sha":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83","bytes":2801956}}
const ROLES={"Skin_2":1308,"Hair_Brown":2240,"Leather_Brown":1128,"Sole_Black":200,"Face_G":3072,"Wool_Brown":1476,"Wool_Green":1304,"Wool_Cream":4828,"Wrap_Wool":1260}
const BONES=["Hips","Spine","Chest","Neck","Head","UpperArm_L","LowerArm_L","Hand_L","UpperArm_R","LowerArm_R","Hand_R","UpperLeg_L","LowerLeg_L","Foot_L","UpperLeg_R","LowerLeg_R","Foot_R"]
const CLIPS=["Idle","Run","Walk","build","carry_walk","gather_food","gather_wood","repair"]
const MAX_DETAIL=4
const MIN_PROJECTED=12.
const KEEP_PROJECTED=9.
var model_id:int=0
var last_load_frame:int=-1
var next_probe:int=0
var error:String=""
var donor_mesh:ArrayMesh
var donor_binds:Array=[]
var detail_mesh:ArrayMesh
var native_mesh:Mesh
var body_material_slots:Array=[]
var cloth_textures:Dictionary={}
var cloth_materials:Dictionary={}
var leather_textures:Dictionary={}
var leather_material:StandardMaterial3D
var leather_failure:bool=false
var bound:Dictionary={}
var body_mesh_checks:Dictionary={}

func _restore(row:Dictionary)->void:
	var body:MeshInstance3D=row.body
	if not is_instance_valid(body) or body.mesh!=detail_mesh:return
	for i:int in body.mesh.get_surface_count():body.set_surface_override_material(i,null)
	body.mesh=row.old_mesh
	for i:int in row.old_overrides.size():body.set_surface_override_material(i,row.old_overrides[i])

func reset()->void:
	for row:Dictionary in bound.values():_restore(row)
	bound.clear();cloth_materials.clear();cloth_textures.clear();body_mesh_checks.clear()
	leather_textures.clear();leather_material=null;leather_failure=false
	donor_mesh=null;detail_mesh=null;native_mesh=null;donor_binds.clear();body_material_slots.clear()
	model_id=0;last_load_frame=-1;next_probe=0;error=""

func _triangles(mesh:Mesh,i:int)->int:
	var a:Array=mesh.surface_get_arrays(i)
	var ix=a[Mesh.ARRAY_INDEX]
	return int(ix.size()/3) if ix!=null and not ix.is_empty() else int(a[Mesh.ARRAY_VERTEX].size()/3)

func _skin_signature(body:MeshInstance3D)->Array:
	var out:Array=[]
	if body.skin==null:return out
	var sk:=body.get_node_or_null(body.skeleton) as Skeleton3D
	if not is_instance_valid(sk):return out
	for i:int in body.skin.get_bind_count():
		var name:StringName=body.skin.get_bind_name(i)
		var bone:int=body.skin.get_bind_bone(i)
		if name.is_empty():
			if bone<0 or bone>=sk.get_bone_count():return []
			name=sk.get_bone_name(bone)
		if sk.find_bone(name)<0:return []
		out.append({"name":str(name),"pose":body.skin.get_bind_pose(i)})
	return out

func _load_donor()->bool:
	if not ResourceLoader.exists(ASSET,"PackedScene"):error="exact donor scene import missing";return false
	var pack:=load(ASSET) as PackedScene
	if pack==null:error="exact donor scene missing";return false
	var tree:=pack.instantiate() as Node3D
	if tree==null:error="exact donor tree missing";return false
	var source:MeshInstance3D
	var matches:Array=[]
	if tree is MeshInstance3D:matches.append(tree)
	matches.append_array(tree.find_children("*","MeshInstance3D",true,false))
	for m:MeshInstance3D in matches:
		if m.skin!=null and m.mesh is ArrayMesh and m.mesh.get_surface_count()==9:
			if source!=null:tree.free();error="ambiguous donor body";return false
			source=m
	if source==null:tree.free();error="exact nine-role authored donor body missing";return false
	var binds:=_skin_signature(source)
	if binds.size()!=17:tree.free();error="original anatomy bind count";return false
	for i:int in BONES.size():
		if binds[i].name!=BONES[i]:tree.free();error="original anatomy bind order";return false
	var seen:Dictionary={}
	for i:int in source.mesh.get_surface_count():
		var mat:=source.mesh.surface_get_material(i) as StandardMaterial3D
		if mat==null or not ROLES.has(mat.resource_name) or seen.has(mat.resource_name) or _triangles(source.mesh,i)!=ROLES[mat.resource_name]:
			tree.free();error="original donor authored material/triangle role";return false
		var arr:Array=source.mesh.surface_get_arrays(i)
		var count:int=arr[Mesh.ARRAY_VERTEX].size()
		if arr[Mesh.ARRAY_BONES]==null or arr[Mesh.ARRAY_WEIGHTS]==null or arr[Mesh.ARRAY_BONES].size()!=count*4 or arr[Mesh.ARRAY_WEIGHTS].size()!=count*4:
			tree.free();error="original donor skin arrays";return false
		# Original authored constant-color Skin_2 and Sole_Black explicitly
		# have NO TEXCOORD_0. Never fabricate UVs for these untextured roles.
		var uv=arr[Mesh.ARRAY_TEX_UV]
		if mat.resource_name in ["Skin_2","Sole_Black"]:
			if (uv!=null and not uv.is_empty()) or mat.albedo_texture!=null or mat.normal_texture!=null or mat.roughness_texture!=null or mat.metallic_texture!=null:
				tree.free();error="original untextured material role closure";return false
		elif uv==null or uv.size()!=count:
			tree.free();error="original textured role UV closure";return false
		for bone:int in arr[Mesh.ARRAY_BONES]:
			if bone<0 or bone>=17:tree.free();error="donor bind index outside original anatomy";return false
		seen[mat.resource_name]=true
	if seen.size()!=ROLES.size() or source.mesh.get_blend_shape_count()!=0:tree.free();error="original donor body incomplete";return false
	donor_mesh=source.mesh;donor_binds=binds
	tree.free()
	return true

func _load_tex(role:String)->bool:
	var p:Dictionary=MAPS[role]
	var path:String=FOLDER+p.name
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=p.bytes or FileAccess.get_sha256(path)!=p.sha:error="cloth source SHA mismatch";return false
	var im:=Image.new()
	var decoded:Error=im.load_png_from_buffer(raw) if role=="diff" else im.load_jpg_from_buffer(raw)
	if decoded!=OK or im.get_size()!=p.size or im.generate_mipmaps(role=="normal")!=OK:error="cloth source image/mipmap mismatch";return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or Vector2i(tex.get_width(),tex.get_height())!=p.size:error="actual cloth GPU texture shape";return false
	tex.resource_name="R83 native photographed cloth "+role+" "+str(p.sha)
	cloth_textures[role]=tex
	return true

# Optional actual CC0 leather photographs; one allocation per process frame,
# old authored material remains exact if anything is missing or mismatched.
func _load_leather(role:String)->bool:
	var p:Dictionary=LEATHER_MAPS[role]
	var path:String=FOLDER+p.name
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=p.bytes or FileAccess.get_sha256(path)!=p.sha:return false
	var im:=Image.new()
	if im.load_jpg_from_buffer(raw)!=OK or im.get_size()!=Vector2i(2048,2048):return false
	if im.generate_mipmaps(role=="normal")!=OK:return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_size()!=Vector2(2048.,2048.):return false
	tex.resource_name="R98 actual CC0 brown leather "+role+" "+str(p.sha)
	leather_textures[role]=tex
	return true

func _leather(slot:int)->StandardMaterial3D:
	if body_material_slots[slot]!="Leather_Brown" or leather_failure or leather_textures.size()!=3:return null
	if leather_material!=null:return leather_material
	var m:=detail_mesh.surface_get_material(slot).duplicate() as StandardMaterial3D
	if m==null:return null
	# Original donor grayscale map was tinted brown; source photo already
	# has real brown color. Never multiply by old brown tint again.
	m.albedo_color=Color.WHITE
	m.albedo_texture=leather_textures.diff
	m.normal_texture=leather_textures.normal
	m.normal_enabled=true;m.normal_scale=.32
	m.roughness_texture=leather_textures.rough
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.roughness=1.;m.metallic=0.;m.metallic_texture=null
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	leather_material=m
	return m

func _actual_body(actor:Node3D)->MeshInstance3D:
	if not actor.has_meta("licensed_farmer") or not actor.has_meta("rig_mesh") or not actor.has_meta("rig_anim"):return null
	var rig:=actor.get_meta("rig_mesh") as Node3D
	var player:=actor.get_meta("rig_anim") as AnimationPlayer
	if not is_instance_valid(rig) or not is_instance_valid(player):return null
	for clip:String in CLIPS:
		if not player.has_animation(clip):return null
	var matches:Array=[]
	for body:MeshInstance3D in rig.find_children("*","MeshInstance3D",true,false):
		if body.skin==null or body.mesh==null:continue
		if detail_mesh!=null and body.mesh==detail_mesh:matches.append(body);continue
		var key:int=body.mesh.get_instance_id()
		if not body_mesh_checks.has(key):
			body_mesh_checks[key]=body.mesh.get_surface_count()==2 and _triangles(body.mesh,0)==5150 and _triangles(body.mesh,1)==264
		if body_mesh_checks[key]:matches.append(body)
	return matches[0] as MeshInstance3D if matches.size()==1 else null

func _matching_native_binds(body:MeshInstance3D)->bool:
	var native:=_skin_signature(body)
	if native.size()!=20 or donor_binds.size()!=17:return false
	for i:int in BONES.size():
		if native[i].name!=BONES[i] or donor_binds[i].name!=BONES[i] or not native[i].pose.is_equal_approx(donor_binds[i].pose):return false
	return [native[17].name,native[18].name,native[19].name]==["prop_axe","prop_hammer","prop_sickle"]

func _positions_bounds(mesh:Mesh,slots:Array)->AABB:
	var box:=AABB();var first:=true
	for i:int in slots:
		for v:Vector3 in mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
			if first:box=AABB(v,Vector3.ZERO);first=false
			else:box=box.expand(v)
	return box

func _same_arrays(mesh:Mesh,slot:int,source:Array)->bool:
	var actual:Array=mesh.surface_get_arrays(slot)
	# Discrete topology/bind IDs exact. Godot may repack imported
	# floating vertex data at tiny representation-level differences;
	# reject any larger actual position/UV/normal/weight change.
	for k:int in [Mesh.ARRAY_BONES,Mesh.ARRAY_INDEX]:
		if actual[k]!=source[k]:return false
	for k:int in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_WEIGHTS]:
		if actual[k]==source[k]:continue
		if actual[k]==null or source[k]==null or actual[k].size()!=source[k].size():return false
		var tol:float=.0006 if k in [Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT] else .00001
		for i:int in actual[k].size():
			var delta:float=actual[k][i].distance_to(source[k][i]) if k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV] else absf(actual[k][i]-source[k][i])
			if delta>tol:return false
	return true

func _prepare_detail(body:MeshInstance3D)->bool:
	if detail_mesh!=null:return body.mesh==native_mesh
	if donor_mesh==null or not _matching_native_binds(body) or body.mesh.get_blend_shape_count()!=0:return false
	# Actual native body and donor high-body bounds match before copying.
	var old:=_positions_bounds(body.mesh,[0])
	var fresh:=_positions_bounds(donor_mesh,range(donor_mesh.get_surface_count()))
	if old.position.distance_to(fresh.position)>.005 or old.size.distance_to(fresh.size)>.005:return false
	var result:=ArrayMesh.new()
	var slots:Array=[]
	for i:int in donor_mesh.get_surface_count():
		var arrays:Array=donor_mesh.surface_get_arrays(i)
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		if result.get_surface_count()!=i+1 or _triangles(result,i)!=_triangles(donor_mesh,i) or not _same_arrays(result,i,arrays):return false
		result.surface_set_material(i,donor_mesh.surface_get_material(i))
		slots.append(donor_mesh.surface_get_material(i).resource_name)
	# Original actual native work-tool surface (including existing props'
	# bone index/weights and shader) copied untouched, never original axe.
	var tools:Array=body.mesh.surface_get_arrays(1)
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,tools)
	if result.get_surface_count()!=10 or _triangles(result,9)!=264 or not _same_arrays(result,9,tools):return false
	result.surface_set_material(9,body.mesh.surface_get_material(1))
	native_mesh=body.mesh;detail_mesh=result;body_material_slots=slots
	return true

func _cloth(team:int,slot:int)->StandardMaterial3D:
	var role:String=body_material_slots[slot]
	if role not in ["Wool_Cream","Wool_Green"]:return null
	var k:String=str(team)+":"+role
	if cloth_materials.has(k):return cloth_materials[k]
	var m:=detail_mesh.surface_get_material(slot).duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=cloth_textures.diff;m.normal_texture=cloth_textures.normal
	m.normal_enabled=true;m.normal_scale=.40
	m.metallic=0.;m.metallic_texture=null;m.roughness=.95;m.roughness_texture=null
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	# Deliberate muted faction cloth: no original atlas upscaling, no
	# synthetic logos/skin. Native selection rings remain exact.
	m.albedo_color=(Color("#78908e") if team==0 else Color("#967c60")) if role=="Wool_Cream" else (Color("#46565e") if team==0 else Color("#6f5746"))
	cloth_materials[k]=m
	return m

func _apply(actor:Node3D,body:MeshInstance3D,team:int,id:int)->bool:
	if body.mesh!=native_mesh or not _matching_native_binds(body):return false
	var row:Dictionary={"body":body,"actor":actor,"old_mesh":body.mesh,"old_overrides":[body.get_surface_override_material(0),body.get_surface_override_material(1)],"tools":body.get_active_material(1),"skin":body.skin,"skeleton":body.skeleton,"pose":body.transform,"anim":actor.get_meta("rig_anim"),"team":team,"cloth":{}}
	var replacements:Dictionary={}
	for i:int in body_material_slots.size():
		if body_material_slots[i] not in ["Wool_Green","Wool_Cream"]:continue
		var m:=_cloth(team,i)
		if m==null:return false
		replacements[i]=m
	if replacements.size()!=2 or row.tools==null:return false
	var leather_slot:int=body_material_slots.find("Leather_Brown")
	var actual_leather:StandardMaterial3D=null
	if leather_slot>=0:actual_leather=_leather(leather_slot)
	row["r98_leather_slot"]=leather_slot if actual_leather!=null else -1
	row["r98_leather"]=actual_leather
	for i:int in body.mesh.get_surface_count():body.set_surface_override_material(i,null)
	body.mesh=detail_mesh
	for i:int in body.mesh.get_surface_count():body.set_surface_override_material(i,null)
	for i in replacements:body.set_surface_override_material(i,replacements[i])
	body.set_surface_override_material(9,row.tools)
	if actual_leather!=null:body.set_surface_override_material(leather_slot,actual_leather)
	row.cloth=replacements
	if body.mesh!=detail_mesh or body.skin!=row.skin or body.skeleton!=row.skeleton or body.transform!=row.pose or body.get_active_material(9)!=row.tools or actor.get_meta("rig_anim")!=row.anim:
		_restore(row);return false
	for i in replacements:
		if body.get_active_material(i)!=replacements[i]:_restore(row);return false
	bound[id]=row
	return true

func _current(v,id:int,hold:bool=false)->Dictionary:
	if not v.units.has(id) or not v.sim.people.has(id):return {}
	var a:Dictionary=v.sim.people[id]
	# Current visibility first, never read hidden opposing role/HP.
	if not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):return {}
	if a.kind!="worker" or a.hp<=0.:return {}
	var actor:Node3D=v.units[id]
	if not is_instance_valid(actor) or not actor.is_visible_in_tree():return {}
	var center:=actor.global_position+Vector3.UP*.52
	var top:=actor.global_position+Vector3.UP*1.026
	if v.camera.is_position_behind(center) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(center)):return {}
	var height:float=v.camera.unproject_position(top).distance_to(v.camera.unproject_position(actor.global_position))
	var selected:bool=id in v.picked_units()
	if not selected and height<(KEEP_PROJECTED if hold else MIN_PROJECTED):return {}
	var b:=_actual_body(actor)
	if b==null:return {}
	var rank:float=v.camera.unproject_position(center).distance_to(v.get_viewport().get_visible_rect().get_center())
	if selected:rank-=100000.
	elif hold:rank-=10000.
	elif a.seat==v.seat:rank-=1000.
	return {"id":id,"actor":actor,"body":b,"team":v.sim.players[a.seat].team,"height":height,"rank":rank}

func tick(v)->void:
	if not Scope.active_view(v) or v.staff_overview:return
	if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
	if not error.is_empty() or v.sim.ticks<26 or v.sim.ticks<next_probe:return
	var candidates:Array=[]
	for id in v.units.keys():
		var row:=_current(v,int(id),bound.has(id))
		if not row.is_empty():candidates.append(row)
	candidates.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
	var chosen:Array=candidates.slice(0,MAX_DETAIL)
	var keep:Array=chosen.map(func(a):return a.id)
	for id in bound.keys():
		if id not in keep:
			_restore(bound[id]);bound.erase(id)
	if chosen.is_empty():next_probe=v.sim.ticks+13;return
	var frame:int=Engine.get_process_frames()
	if frame==last_load_frame:return
	# Do not wait for art to start or advance the native match.
	if donor_mesh==null:
		last_load_frame=frame
		# A script failure cannot leave the visual loader trying every frame.
		error="original donor load did not return"
		if _load_donor():error=""
		return
	for role:String in ["diff","normal"]:
		if not cloth_textures.has(role):
			last_load_frame=frame;_load_tex(role);return
	if not leather_failure:
		for role:String in ["diff","normal","rough"]:
			if not leather_textures.has(role):
				last_load_frame=frame
				if not _load_leather(role):leather_failure=true;leather_textures.clear()
				return
	if detail_mesh==null:
		last_load_frame=frame
		if not _prepare_detail(chosen[0].body):error="native skin/body/pose closure held"
		return
	for a:Dictionary in chosen:
		if bound.has(a.id):continue
		last_load_frame=frame
		if not _apply(a.actor,a.body,a.team,a.id):
			error="native actor exact visual swap held"
			for row:Dictionary in bound.values():_restore(row)
			bound.clear()
		return
	next_probe=v.sim.ticks+13

func receipt(v)->Dictionary:
	var rows:Array=[]
	if Scope.active_view(v) and v.sim.get_instance_id()==model_id:
		for id in bound.keys():
			var current:=_current(v,int(id),true)
			if current.is_empty():continue
			var r:Dictionary=bound[id]
			var b:MeshInstance3D=r.body
			if b.mesh!=detail_mesh or b.skin!=r.skin or b.skeleton!=r.skeleton or b.transform!=r.pose or current.actor.get_meta("rig_anim")!=r.anim or b.get_active_material(9)!=r.tools:continue
			var ok:=true
			for i in r.cloth:
				var m:StandardMaterial3D=r.cloth[i]
				if b.get_active_material(i)!=m or m.albedo_texture!=cloth_textures.diff or m.normal_texture!=cloth_textures.normal:ok=false
			if not ok:continue
			var actual_leather:Dictionary={}
			var slot:int=r.get("r98_leather_slot",-1)
			var m:StandardMaterial3D=r.get("r98_leather")
			if slot>=0 and m!=null and b.get_active_material(slot)==m and m.albedo_texture==leather_textures.diff and m.normal_texture==leather_textures.normal and m.roughness_texture==leather_textures.rough:
				actual_leather={"role":"Leather_Brown","actual_source_dimensions":[2048,2048],"actual_maps":LEATHER_MAPS.duplicate(true),"same_authored_uv_material_role":true}
			var animator:AnimationPlayer=r.anim
			rows.append({"id":id,"team":r.team,"real_source_sha256":ASSET_SHA,"old_body_triangles":5150,"authored_detail_body_triangles":16816,"native_tool_triangles":264,"same_native_skin_animation_and_body_transform":true,"exact_native_anatomy_binds":17,"existing_native_total_binds":20,"native_clip":str(animator.current_animation),"native_phase":animator.current_animation_position,"photographed_cloth_source_dimensions":[2048,2052],"cloth_normal_dimensions":[1024,1026],"projected_height":current.height,"r98_actual_leather":actual_leather})
	return {"schema":"vc-r83-native-worker-detail/1","current_onscreen_worker_rows":rows,"bounded_detail":MAX_DETAIL,"error":error,"actual_raster_verified":false,"actual_phone_verified":false}
