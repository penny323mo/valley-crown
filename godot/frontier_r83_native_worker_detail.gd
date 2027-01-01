extends RefCounted
## Genuine authored high-detail worker geometry on the actual native rig.
## No replacement skeleton, animation, input, actor, transform or rules.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const ASSET="res://art/native-r83-workers/vinish-farmer-detail-body.glb"
const ASSET_SHA="7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca"
const FOLDER="res://art/native-r83-workers/"
const MAPS={"diff":{"name":"rough_linen_neutral_diff_r55_2k.png.bin","sha":"7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682","bytes":2957222,"size":Vector2i(2048,2052)},"normal":{"name":"rough_linen_nor_gl_r83_1k.jpg.bin","sha":"90d3f590a8a132c78537c8a44b8288a442a351997d2d14266b1dae3fe61fc661","bytes":897534,"size":Vector2i(1024,1026)}}
const R115_FOLDER="res://art/native-r115-worker-clothing/"
const R115_PINS={"leather_diff":{"file":"brown_leather_albedo_2k.jpg.bin","sha":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","bytes":2137518,"size":[2048,2048],"png":false},"leather_normal":{"file":"brown-leather-normal-derived-1k.png.bin","sha":"d6952c93e58ca2b5e226f34e6bee61351bf93cf0a47ec2f8d07c45f35202d3b1","bytes":1925295,"size":[1024,1024],"png":true},"leather_rough":{"file":"brown-leather-rough-derived-1k.png.bin","sha":"76974f412228745d78e23aff2ef62a979df2d38ebc5a9d0c66143bf1a5f99a9f","bytes":1716924,"size":[1024,1024],"png":true},"wool_diff":{"file":"caban-neutral-derived-2k.png.bin","sha":"b9ce3f2be3b03f401da6d4eb59a6c7addbb618a34fb5b5bbb28b54e1bd9b0937","bytes":3125374,"size":[2048,2043],"png":true},"wool_normal":{"file":"caban_nor_gl_1k.jpg.bin","sha":"27cd0f98d833648c43d2c85db2e23a151b1ec2b74feaf56964a16b6c0c892f84","bytes":616486,"size":[1024,1021],"png":false},"wool_arm":{"file":"caban_arm_1k.jpg.bin","sha":"3b224cc489ae7ed5a5e3c2e4e3c3310ffb974e872b852f9acc12f6ad3ef17add","bytes":1197680,"size":[1024,1021],"png":false}}
const R115_ROLES={"Leather_Brown":{"triangles":1128,"band":"leather","repeat":8.490931510925293,"target_repeat":2.5,"aux":"rough","scale":0.29443177074073046},"Wool_Brown":{"triangles":1476,"band":"wool","repeat":15.88361930847168,"target_repeat":3.6543554650449845,"aux":"arm","scale":0.2300707032871217}}
const R115_MIN_PROJECTED=24.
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
var bound:Dictionary={}
var body_mesh_checks:Dictionary={}
var r115_textures:Dictionary={}
var r115_materials:Dictionary={}
var r115_repeats:Dictionary={}
var r115_failures:Dictionary={}
const R193WorkerWool=preload("res://frontier_r193_native_worker_wool.gd")
var r193_worker_wool=R193WorkerWool.new()
const R224WorkerLeather=preload("res://frontier_r224_native_worker_leather.gd")
var r224_worker_leather=R224WorkerLeather.new()

func _restore(row:Dictionary)->void:
	r224_worker_leather.restore(row)
	r193_worker_wool.restore(row)
	var body:MeshInstance3D=row.body
	if not is_instance_valid(body) or body.mesh!=detail_mesh:return
	for i:int in body.mesh.get_surface_count():body.set_surface_override_material(i,null)
	body.mesh=row.old_mesh
	for i:int in row.old_overrides.size():body.set_surface_override_material(i,row.old_overrides[i])

func reset()->void:
	for row:Dictionary in bound.values():_restore(row)
	bound.clear();cloth_materials.clear();cloth_textures.clear();body_mesh_checks.clear()
	r193_worker_wool.reset()
	r224_worker_leather.reset()
	r115_textures.clear();r115_materials.clear();r115_repeats.clear();r115_failures.clear()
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
	# R102 mature dye hierarchy: deep woad / madder on the large authored
	# tunic, a warm neutral cap in Warden, dark chestnut cap in Riders.
	# Original material UVs, skin, cloth geometry and verified linen unchanged.
	m.albedo_color=(Color("#526e7c") if team==0 else Color("#925b49")) if role=="Wool_Cream" else (Color("#b19870") if team==0 else Color("#604636"))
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
	for i:int in body.mesh.get_surface_count():body.set_surface_override_material(i,null)
	body.mesh=detail_mesh
	for i:int in body.mesh.get_surface_count():body.set_surface_override_material(i,null)
	for i in replacements:body.set_surface_override_material(i,replacements[i])
	body.set_surface_override_material(9,row.tools)
	row.cloth=replacements
	if body.mesh!=detail_mesh or body.skin!=row.skin or body.skeleton!=row.skeleton or body.transform!=row.pose or body.get_active_material(9)!=row.tools or actor.get_meta("rig_anim")!=row.anim:
		_restore(row);return false
	for i in replacements:
		if body.get_active_material(i)!=replacements[i]:_restore(row);return false
	bound[id]=row
	return true

# Optional clothing art runs ONLY AFTER the original current worker
# detail body has already mounted. One exact raw upload per process frame;
# failure of a role leaves the original authored texture in place.
func _r115_load(key:String)->bool:
	var pin:Dictionary=R115_PINS[key]
	var path:String=R115_FOLDER+pin.file
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
	var im:=Image.new()
	var decoded:Error=im.load_png_from_buffer(raw) if pin.png else im.load_jpg_from_buffer(raw)
	var expected:=Vector2i(pin.size[0],pin.size[1])
	if decoded!=OK or im.get_size()!=expected or im.generate_mipmaps(key.ends_with("_normal"))!=OK:return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or Vector2i(tex.get_width(),tex.get_height())!=expected:return false
	tex.resource_name="R115 actual photographic clothing "+key+" "+str(pin.sha)
	r115_textures[key]=tex
	return true

func _r115_rest_repeat(slot:int)->float:
	# Actual authored detail rest-model coordinates (human metres), not
	# tactical world miniature scale or stretched deformed animation pose.
	var a:Array=detail_mesh.surface_get_arrays(slot)
	var p=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX]
	if p==null or uv==null or ix==null or uv.size()!=p.size() or ix.size()%3!=0:return -1.
	var area:float=0.;var tiles:float=0.
	for k:int in range(0,ix.size(),3):
		var i:int=ix[k];var j:int=ix[k+1];var l:int=ix[k+2]
		var e:Vector3=p[j]-p[i];var f:Vector3=p[l]-p[i]
		var q:Vector2=uv[j]-uv[i];var r:Vector2=uv[l]-uv[i]
		area+=e.cross(f).length()*.5
		tiles+=absf(q.cross(r))*.5
	return sqrt(tiles/area) if area>.0000001 and tiles>0. else -1.

func _r115_material(role:String,slot:int)->StandardMaterial3D:
	if r115_materials.has(role):return r115_materials[role]
	var spec:Dictionary=R115_ROLES[role]
	var band:String=spec.band
	var original:=detail_mesh.surface_get_material(slot) as StandardMaterial3D
	if original==null or original.resource_name!=role or _triangles(detail_mesh,slot)!=spec.triangles or original.albedo_texture==null or original.albedo_texture.get_size()!=Vector2(256,256) or original.uv1_triplanar or not original.uv1_scale.is_equal_approx(Vector3.ONE):return null
	var actual:float=_r115_rest_repeat(slot)
	if actual<=0. or absf(actual-float(spec.repeat))>.03:return null
	var scale:float=float(spec.target_repeat)/actual
	if absf(scale-float(spec.scale))>.002:return null
	var m:=original.duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=r115_textures[band+"_diff"]
	m.normal_texture=r115_textures[band+"_normal"]
	m.roughness_texture=r115_textures[band+"_"+spec.aux]
	m.normal_enabled=true;m.normal_scale=.32 if band=="leather" else .38
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED if band=="leather" else BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	# Leather photo is itself brown. Wool neutral luminance preserves
	# the actual original trouser material's dye, not the faction tunic/cap.
	if band=="leather":
		m.albedo_color=Color.WHITE;m.ao_enabled=false;m.ao_texture=null
	else:
		m.ao_texture=m.roughness_texture;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED;m.ao_enabled=true
	m.uv1_scale=Vector3(scale,scale,1.)
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	r115_materials[role]=m
	r115_repeats[role]=actual
	return m

func _r115_current_body(row:Dictionary,b:MeshInstance3D)->bool:
	return is_instance_valid(b) and b.mesh==detail_mesh and b.skin==row.skin and b.skeleton==row.skeleton and b.transform==row.pose and b.get_active_material(9)==row.tools and row.actor.get_meta("rig_anim")==row.anim

func _r115_step(chosen:Array,frame:int)->bool:
	var eligible:Array=[]
	for a:Dictionary in chosen:
		if not bound.has(a.id):continue
		var row:Dictionary=bound[a.id]
		var b:MeshInstance3D=row.body
		if a.body!=b or not _r115_current_body(row,b):continue
		if not row.has("r115_clothing"):row["r115_clothing"]={}
		if a.height<R115_MIN_PROJECTED:
			# Retire this optional presentation only below its own threshold;
			# original donor mesh and existing R102 dress colors remain.
			for slot:int in row.r115_clothing.keys():
				if b.get_active_material(slot)==row.r115_clothing[slot]:b.set_surface_override_material(slot,null)
			row.r115_clothing.clear()
		else:eligible.append(a)
	if eligible.is_empty():return false
	for role:String in R115_ROLES:
		# Exact new private full-original leather owns only this one role.
		# Any HOLD restores original then ordinary R115 fallback can bind.
		if role=="Leather_Brown" and r224_worker_leather.owns_role():continue
		if r115_failures.has(role):continue
		var spec:Dictionary=R115_ROLES[role]
		var band:String=spec.band
		for suffix:String in ["diff","normal",String(spec.aux)]:
			var key:String=band+"_"+suffix
			if r115_textures.has(key):continue
			last_load_frame=frame
			if not _r115_load(key):
				r115_failures[role]="exact source bytes/decode/mips held: "+key
				for old:String in ["diff","normal",String(spec.aux)]:r115_textures.erase(band+"_"+old)
			return true
		var slot:int=body_material_slots.find(role)
		if slot<0:r115_failures[role]="role not present";continue
		var m:=_r115_material(role,slot)
		if m==null:r115_failures[role]="exact role/UV/material source held";continue
		for a:Dictionary in eligible:
			var row:Dictionary=bound[a.id]
			var b:MeshInstance3D=row.body
			if row.r115_clothing.has(slot):continue
			if not _r115_current_body(row,b) or b.get_active_material(slot)!=detail_mesh.surface_get_material(slot):continue
			last_load_frame=frame
			b.set_surface_override_material(slot,m)
			if not _r115_current_body(row,b) or b.get_active_material(slot)!=m:
				b.set_surface_override_material(slot,null)
				r115_failures[role]="actual optional assignment held"
			else:row.r115_clothing[slot]=m
			return true
	return false

func _r115_receipt(row:Dictionary,b:MeshInstance3D,height:float)->Array:
	var live:Array=[]
	if height<R115_MIN_PROJECTED or not row.has("r115_clothing") or not _r115_current_body(row,b):return live
	for slot:int in row.r115_clothing:
		var role:String=body_material_slots[slot]
		if not R115_ROLES.has(role):continue
		var spec:Dictionary=R115_ROLES[role]
		var band:String=spec.band
		var m:StandardMaterial3D=row.r115_clothing[slot]
		if b.get_active_material(slot)!=m or m.albedo_texture!=r115_textures.get(band+"_diff") or m.normal_texture!=r115_textures.get(band+"_normal") or m.roughness_texture!=r115_textures.get(band+"_"+spec.aux) or not m.normal_enabled:continue
		var maps:Dictionary={}
		for suffix:String in ["diff","normal",String(spec.aux)]:
			var key:String=band+"_"+suffix
			var tex:Texture2D=r115_textures[key]
			var pin:Dictionary=R115_PINS[key]
			if tex.get_width()!=pin.size[0] or tex.get_height()!=pin.size[1]:continue
			maps[suffix]={"pixels":[tex.get_width(),tex.get_height()],"sha256":pin.sha}
		if maps.size()!=3 or not r115_repeats.has(role) or absf(float(r115_repeats[role])*m.uv1_scale.x-float(spec.target_repeat))>.01:continue
		live.append({"role":role,"slot":slot,"triangles":spec.triangles,"actual_maps":maps,"same_native_source_mesh_skin_animations_tools":true,"original_rest_uv_repeats":r115_repeats[role],"actual_uv_scale":m.uv1_scale.x,"physical_target_repeat":spec.target_repeat,"actual_visible_projected_height":height})
	return live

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
	if not Scope.active_view(v) or v.staff_overview:
		if r193_worker_wool.default_native_four_admitted:reset()
		return
	if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
	var native_four:bool=not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty()
	r193_worker_wool.default_native_four_admitted=native_four
	# Actual current visibility, ownership and projected body retirements
	# happen before every source stage or idle probe gate. Keep the original
	# existing four-worker geometry cap and exact body/skin/tool authority.
	if native_four:
		for id:int in bound.keys():
			var row:Dictionary=bound[id];var live:=_current(v,id,true)
			if v.orientation_suspended or live.is_empty() or live.actor!=row.actor or live.body!=row.body or not _r115_current_body(row,row.body):
				_restore(row);bound.erase(id)
			elif v.sim.people[id].seat!=v.seat or live.height<R193WorkerWool.MIN_PROJECTED:
				r193_worker_wool.restore(row)
		if v.orientation_suspended or v.match_paused or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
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
	if native_four and (v.r82_environment.forest_work_frame==frame or v.r82_native_architecture.last_upload_frame==frame):return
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
	var wool_chosen:Array=chosen.filter(func(a):return v.sim.people[a.id].seat==v.seat) if native_four else chosen
	if r193_worker_wool.step(v,self,wool_chosen,frame):last_load_frame=frame;return
	if r224_worker_leather.step(v,self,chosen,frame):last_load_frame=frame;return
	if _r115_step(chosen,frame):return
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
			var new_wool:Array=r193_worker_wool.current(self,r,current.height)
			var ok:=true
			for i in r.cloth:
				var m:StandardMaterial3D=r.cloth[i]
				if new_wool.size()==2:
					if not r.has("r193_cloth") or b.get_active_material(i)!=r.r193_cloth.get(i):ok=false
				elif b.get_active_material(i)!=m or m.albedo_texture!=cloth_textures.diff or m.normal_texture!=cloth_textures.normal:ok=false
			if not ok:continue
			var dye:Dictionary={}
			for i in r.cloth:
				var m:StandardMaterial3D=r.cloth[i]
				dye[str(body_material_slots[i])]=m.albedo_color.to_html(false)
			var animator:AnimationPlayer=r.anim
			rows.append({"id":id,"team":r.team,"real_source_sha256":ASSET_SHA,"old_body_triangles":5150,"authored_detail_body_triangles":16816,"native_tool_triangles":264,"same_native_skin_animation_and_body_transform":true,"exact_native_anatomy_binds":17,"existing_native_total_binds":20,"native_clip":str(animator.current_animation),"native_phase":animator.current_animation_position,"photographed_cloth_source_dimensions":[] if new_wool.size()==2 else [2048,2052],"cloth_normal_dimensions":[2048,2048] if new_wool.size()==2 else [1024,1026],"r193_actual_current_wool":new_wool,"projected_height":current.height,"r102_actual_dye_roles":dye,"r115_actual_current_optional_clothing":_r115_receipt(r,b,current.height),"r224_actual_current_original_leather":r224_worker_leather.current(self,r,current.height)})
	return {"schema":"vc-r83-native-worker-detail/1","current_onscreen_worker_rows":rows,"bounded_detail":MAX_DETAIL,"error":error,"r115_optional_source_errors":r115_failures.duplicate(),"r115_min_projected_height":R115_MIN_PROJECTED,"r193_enabled":r193_worker_wool.enabled(),"r193_min_projected_height":R193WorkerWool.MIN_PROJECTED,"r193_source_error":r193_worker_wool.error,"r224_enabled":r224_worker_leather.enabled(),"r224_min_projected_height":R224WorkerLeather.MIN_PROJECTED,"r224_original_source_error":r224_worker_leather.error,"actual_raster_verified":false,"actual_phone_verified":false}
