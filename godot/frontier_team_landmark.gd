extends RefCounted
## Presentation-only authored flag landmarks for the team battlefield.
## Caller owns world position, fog visibility, actual target position and flag ownership.
const LandmarkFourScope=preload("res://frontier_r51_spacing_scope.gd")
const LandmarkSixScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const LANDMARK_HD_MAX=2
var hd_meshes:Dictionary={}
var hd_proofs:Dictionary={}
var hd_rows:Dictionary={}
var hd_material:StandardMaterial3D
var hd_model_id:int=0
var hd_frame:int=-1
var stone_meshes:Dictionary={}
var banner_meshes:Dictionary={}
var stone_material:StandardMaterial3D
var banners:Dictionary={}

func create(central:bool, outward:Vector2=Vector2(0,-1))->Node3D:
	var root:=Node3D.new()
	root.name="CrownCourt" if central else "RoadsideMoot"
	if not outward.is_zero_approx():
		root.rotation.y=atan2(outward.x,outward.y)
	var stage:=MeshInstance3D.new()
	stage.name="MasonryAndTimber"
	stage.mesh=_stone(central)
	if stone_material==null:
		stone_material=StandardMaterial3D.new()
		stone_material.vertex_color_use_as_albedo=true
		stone_material.vertex_color_is_srgb=true
		stone_material.roughness=0.97
	stage.material_override=stone_material
	root.add_child(stage)
	var banner:=MeshInstance3D.new()
	banner.name="Pennant"
	banner.mesh=_banner(central)
	banner.material_override=_banner_material(Color("#b8a380"))
	banner.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(banner)
	return root

func set_color(root:Node3D,tint:Color):
	var banner:=root.get_node("Pennant") as MeshInstance3D
	banner.material_override=_banner_material(tint)

func _banner_material(tint:Color)->StandardMaterial3D:
	if not banners.has(tint):
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=tint
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=true
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		mat.roughness=1.0
		banners[tint]=mat
	return banners[tint]

func _surface()->SurfaceTool:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st

func _tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,n:Vector3,col:Color):
	var points:=[a,b,c] if (c-a).cross(b-a).dot(n)>0.0 else [a,c,b]
	for p in points:
		st.set_color(col)
		st.set_normal(n)
		st.add_vertex(p)

func _quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,n:Vector3,col:Color):
	_tri(st,a,b,c,n,col)
	_tri(st,a,c,d,n,col)

func _masonry(st:SurfaceTool,p:Vector3,w:float,d:float,h:float,c:Color,yaw:=0.0,bevel:=0.055):
	# Chamfered corners and battered side courses read clearly with local shadows.
	var cut:=minf(bevel,minf(w,d)*0.24)
	var ring:=[Vector2(-w/2+cut,-d/2),Vector2(w/2-cut,-d/2),
		Vector2(w/2,-d/2+cut),Vector2(w/2,d/2-cut),Vector2(w/2-cut,d/2),
		Vector2(-w/2+cut,d/2),Vector2(-w/2,d/2-cut),Vector2(-w/2,-d/2+cut)]
	var lower:Array[Vector3]=[]
	var upper:Array[Vector3]=[]
	for pt in ring:
		var r:Vector2=pt.rotated(yaw)
		lower.append(p+Vector3(r.x,0,r.y))
		upper.append(p+Vector3(r.x*0.94,h,r.y*0.94))
	for i in 8:
		var j:=(i+1)%8
		var mid:=(lower[i]+lower[j])*0.5-p
		var n:=Vector3(mid.x,0,mid.z).normalized()
		_quad(st,lower[i],lower[j],upper[j],upper[i],n,c.darkened(0.06))
		_tri(st,p+Vector3.UP*h,upper[i],upper[j],Vector3.UP,c.lightened(0.09))


func _arc_point(theta:float,r:float,z:float)->Vector3:
	return Vector3(cos(theta)*r,0.83+sin(theta)*r,z)

func _arch(s:SurfaceTool,stone:Color):
	# Real open relief, nine individually bevel-spaced voussoirs and a
	# light keystone. The slot underneath is not a painted doorway.
	var z_front:=-0.57
	var z_back:=-0.84
	for i in 9:
		var a:=PI*float(i)/9.0+0.013
		var b:=PI*float(i+1)/9.0-0.013
		var top:=0.796 if i==4 else 0.774
		var shade:=stone.lightened(0.21 if i==4 else 0.035*float((i*7)%3))
		var f0:=_arc_point(a,0.551,z_front)
		var f1:=_arc_point(b,0.551,z_front)
		var f2:=_arc_point(b,top,z_front)
		var f3:=_arc_point(a,top,z_front)
		var drop:=Vector3(0,0,z_back-z_front)
		_quad(s,f0,f1,f2,f3,Vector3.BACK,shade)
		_quad(s,f0+drop,f3+drop,f2+drop,f1+drop,Vector3.FORWARD,shade.darkened(0.16))
		var mid:=(a+b)*0.5
		var nave:=Vector3(cos(mid),sin(mid),0)
		_quad(s,f2,f2+drop,f3+drop,f3,nave,shade.lightened(0.09))
		_quad(s,f0,f0+drop,f1+drop,f1,-nave,shade.darkened(0.24))
		_quad(s,f1,f1+drop,f2+drop,f2,Vector3(-sin(b),cos(b),0),shade.darkened(0.20))
		_quad(s,f0,f3,f3+drop,f0+drop,Vector3(sin(a),-cos(a),0),shade.darkened(0.14))

func _ellipse(theta:float,rx:float,rz:float,y:float)->Vector3:
	return Vector3(cos(theta)*rx,y,sin(theta)*rz)

func _crown_court(s:SurfaceTool,dark:Color,ash:Color,pale:Color,wood:Color,timber:SurfaceTool):
	var slate:=Color("#625c4d")
	var trim:=Color("#9b8868")
	# Broad, dark paved oval reads as a plaza distinct from the light dirt
	# roads. Radial slab seams are kept a few wide vanes, not tiny bricks.
	for i in 12:
		var t0:=TAU*float(i)/12.0
		var t1:=TAU*float(i+1)/12.0
		var a:=t0+0.019
		var b:=t1-0.019
		var p:=_ellipse(t0,1.21,1.46,0.025)
		var q:=_ellipse(t1,1.21,1.46,0.025)
		var r:=_ellipse(t1,1.19,1.42,0.115)
		var u:=_ellipse(t0,1.19,1.42,0.115)
		var angle:=(t0+t1)*0.5
		_quad(s,p,q,r,u,Vector3(cos(angle),0,sin(angle)),dark)
		_tri(s,Vector3(0,0.113,0),u,r,Vector3.UP,dark.lightened(0.08))
		var f0:=_ellipse(a,1.15,1.38,0.13)
		var f1:=_ellipse(b,1.15,1.38,0.13)
		var f2:=_ellipse(b,1.02,1.23,0.13)
		var f3:=_ellipse(a,1.02,1.23,0.13)
		_quad(s,f0,f1,f2,f3,Vector3.UP,trim.darkened(0.047*float(i%3)))
		_quad(s,f3,f2,_ellipse(b,0.44,0.56,0.135),_ellipse(a,0.44,0.56,0.135),Vector3.UP,slate.lightened(0.05*float(i%3)))
		_tri(s,Vector3(0,0.136,0),_ellipse(a,0.44,0.56,0.135),_ellipse(b,0.44,0.56,0.135),Vector3.UP,
			ash.darkened(0.12 if i%2==0 else 0.19))
	# Broken shoulders retain the two wide ground-level approach gaps.
	for v in [Vector3(-0.49,0,1.45),Vector3(0.48,0,1.49),Vector3(-0.51,0,-1.42),Vector3(0.49,0,-1.48)]:
		_masonry(s,v,0.63,0.37,0.17,ash,0.21*v.x)
		_masonry(s,v+Vector3(0,0.171,-0.013),0.47,0.28,0.18,ash.darkened(0.08),0.43*v.x)
	# Paired battered piers set behind the neutral stage; hold no new collision.
	for side:float in [-1.0,1.0]:
		var plinth:=Vector3(side*0.635,0.12,-0.705)
		_masonry(s,plinth,0.43,0.41,0.17,dark)
		for row in 3:
			var shift:=0.027*float(row%2)*side
			_masonry(s,plinth+Vector3(shift,0.172+float(row)*0.179,0),0.345,0.34,0.171,ash.darkened(0.075*float(row%2)),0.025*side)
		_masonry(s,plinth+Vector3(0,0.699,0),0.45,0.40,0.082,pale)
	_arch(s,ash)
	_masonry(s,Vector3(0,0.13,0.035),0.32,0.28,0.23,dark)
	_masonry(timber,Vector3(0,0.36,0.035),0.098,0.11,2.79,wood,0.0,0.017)
	_masonry(timber,Vector3(0,2.97,0.035),1.40,0.076,0.081,wood,0.0,0.012)

func _stone(central:bool,partitioned:bool=false)->ArrayMesh:
	var cache:Dictionary=hd_meshes if partitioned else stone_meshes
	if cache.has(central):return cache[central]
	var s:=_surface()
	# The exact same authored calls write timber into a distinct surface
	# only for the optional material lane. Legacy source stays one mesh.
	var timber:SurfaceTool=_surface() if partitioned else s
	var dark:=Color("#514d40")
	var ash:=Color("#817660")
	var pale:=Color("#988876")
	var wood:=Color("#5d4930")
	if central:
		_crown_court(s,dark,ash,pale,wood,timber)
	else:
		# Outlying sites have small standing boundary stones and a wooden
		# fingerpost; silhouette is intentionally subordinate to the court.
		_masonry(s,Vector3(0.00,0.02,0.00),0.96,0.79,0.16,dark,0.08)
		_masonry(s,Vector3(0.00,0.17,0.00),0.65,0.55,0.16,ash,0.08)
		_masonry(s,Vector3(-0.71,0.01,0.26),0.24,0.24,0.67,pale,-0.12)
		_masonry(s,Vector3(0.62,0.01,0.33),0.27,0.29,0.42,ash,0.19)
		_masonry(timber,Vector3(0,0.33,0.00),0.11,0.11,2.12,wood,0.0,0.022)
		_masonry(timber,Vector3(-0.22,0.93,0.07),0.68,0.13,0.18,wood,0.11,0.028)
		_masonry(timber,Vector3(0.33,2.30,0.00),0.76,0.065,0.067,wood,0.0,0.012)
	s.index()
	var result:=s.commit()
	if partitioned:
		timber.index()
		timber.commit(result)
	cache[central]=result
	return cache[central]


func _cloth_point(t:float,y:float)->Vector3:
	var fold:=cos(t*TAU*2.0)*0.070
	var width:=lerpf(1.28,1.15,y)
	return Vector3((t-0.5)*width,2.964-y*0.942,0.105+y*0.345+fold)

func _crown_banner(s:SurfaceTool):
	var heavy:=Color("#988370")
	var seam:=Color("#d9cdb3")
	var high:=Color("#eadfc7")
	# Broad raised four-panel canvas, angled to remain legible in a view
	# from overhead and carrying a true split tail rather than a square.
	for i in 6:
		var a:=float(i)/6.0
		var b:=float(i+1)/6.0
		var color:=heavy.lightened(0.12*float((i+2)%3))
		if i in [2,3]:color=high
		for row in 3:
			var t0:=float(row)/3.0
			var t1:=float(row+1)/3.0
			var face:=color.lightened(0.066*float((row+i)%2))
			_quad(s,_cloth_point(a,t0),_cloth_point(b,t0),_cloth_point(b,t1),_cloth_point(a,t1),Vector3.BACK,face)
		if i in [0,1,4,5]:
			var tip:=_cloth_point((a+b)*0.5,1.0)+Vector3(-0.071 if i<2 else 0.071,-0.189,0.042)
			_tri(s,_cloth_point(a,1.0),_cloth_point(b,1.0),tip,Vector3.BACK,seam.darkened(0.09*float(i%2)))

func _banner(central:bool)->ArrayMesh:
	if banner_meshes.has(central):return banner_meshes[central]
	var s:=_surface()
	if central:
		_crown_banner(s)
		s.index()
		banner_meshes[true]=s.commit()
		return banner_meshes[true]
	var top:=2.29
	var w:=0.60
	var h:=0.62
	var x:=0.045
	var z:=0.105
	var shadow:=Color("#a19b89")
	var light:=Color("#e6dec8")
	var border:=Color("#b8b19c")
	var tl:=Vector3(x,top,z)
	var t2:=Vector3(x+w*0.55,top,z+0.063)
	var tr:=Vector3(x+w,top,z)
	var bl:=tl-Vector3.UP*(h*0.78)
	var b2:=t2-Vector3.UP*(h*0.71)
	var br:=tr-Vector3.UP*(h*0.78)
	_quad(s,tl,t2,b2,bl,Vector3.FORWARD,light)
	_quad(s,t2,tr,br,b2,Vector3.FORWARD,shadow)
	_tri(s,bl,b2,bl+Vector3(w*0.19,-h*0.18,0.0),Vector3.FORWARD,border)
	_tri(s,b2,br,br-Vector3(w*0.19,h*0.18,0.0),Vector3.FORWARD,shadow)
	s.index()
	banner_meshes[central]=s.commit()
	return banner_meshes[central]


# Native standard 4P/6P only. A visible landmark is a presentation,
# never an added occupancy/flag/query/collision object.
func _hd_scope(v)->bool:
	if OS.has_feature("web") or not is_instance_valid(v) or v.get_tree().current_scene!=v:return false
	if LandmarkFourScope.active_view(v):return true
	return LandmarkSixScope.active_view(v) and v.sim.open_identity==LandmarkSixScope.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity() and not v.sim.large_identity() and not v.r_native_six_practice_mode()

func _hd_source(v)->Array[Texture2D]:
	var keep=v.r78_detailed_keep if LandmarkFourScope.active_view(v) else v.r142_keep
	var d:Texture2D=v.r70_native_hd.textures.get("fort_wall_diff")
	var n:Texture2D=keep.r263_textures.get("normal")
	var a:Texture2D=keep.r263_textures.get("arm")
	if d==null or n==null or a==null or d.get_size()!=Vector2(2048,2048) or n.get_size()!=Vector2(2048,2048) or a.get_size()!=Vector2(2048,2048):return []
	if not d.resource_name.contains(v.r70_native_hd.PINS.fort_wall_diff.sha) or not n.resource_name.contains(keep.R263_MAPS.normal.sha) or not a.resource_name.contains(keep.R263_MAPS.arm.sha):return []
	return [d,n,a]

func _hd_signatures(mesh:Mesh)->Array[String]:
	var result:Array[String]=[]
	for slot:int in mesh.get_surface_count():
		var arrays:Array=mesh.surface_get_arrays(slot)
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var colors:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		if vertices.size()!=normals.size() or vertices.size()!=colors.size() or indices.is_empty() or indices.size()%3!=0:return []
		for i:int in range(0,indices.size(),3):
			var row:Array=[]
			for j:int in 3:
				var at:int=indices[i+j]
				if at<0 or at>=vertices.size():return []
				row.append([vertices[at],normals[at],colors[at]])
			var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(var_to_bytes(row));result.append(h.finish().hex_encode())
	result.sort()
	return result

func _hd_partition(central:bool)->Mesh:
	if hd_proofs.has(central):return hd_meshes.get(central) if hd_proofs[central].ok else null
	var original:Mesh=_stone(central)
	var candidate:Mesh=_stone(central,true)
	var before:Array[String]=_hd_signatures(original)
	var after:Array[String]=_hd_signatures(candidate)
	var ok:bool=original.get_surface_count()==1 and candidate.get_surface_count()==2 and original.get_aabb().is_equal_approx(candidate.get_aabb()) and not before.is_empty() and before==after
	hd_proofs[central]={"ok":ok,"triangles":before.size(),"triangle_sha":str(before).sha256_text(),"stone_triangles":int(candidate.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3) if ok else 0,"timber_triangles":int(candidate.surface_get_arrays(1)[Mesh.ARRAY_INDEX].size()/3) if ok else 0}
	return candidate if ok else null

func _hd_current(v,id:int,mesh:MeshInstance3D)->bool:
	if not is_instance_valid(mesh) or not mesh.is_visible_in_tree() or mesh.get_parent()!=v.flags[id] or v.camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:return false
	var center:Vector2i=v.sim.outposts[id].pos
	if not v.visible_now(center) or not v.sim._visible(v.seat,center) or v.camera.is_position_behind(mesh.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(mesh.global_position+Vector3.UP*.5)):return false
	# The complete conservative physical AND screen-ground projection
	# envelope, not only the flag cell, must be in current sight.
	var reach:int=0
	for i:int in 8:
		var point:Vector3=mesh.global_transform*mesh.mesh.get_aabb().get_endpoint(i)
		if v.camera.is_position_behind(point):return false
		for q:Vector3 in [point,v.ground_on_screen(v.camera.unproject_position(point))]:
			reach=maxi(reach,v.sim.map.distance(v.cell_at(q)-center))
	if reach>8:return false
	for c:Vector2i in v.sim.map.area(center,reach+1):
		if not v.visible_now(c) or not v.sim._visible(v.seat,c):return false
	return true

func _hd_restore(id:int):
	var row:Dictionary=hd_rows[id]
	var stage:MeshInstance3D=row.stage
	if is_instance_valid(stage) and stage.mesh==row.partition:
		stage.set_surface_override_material(0,null)
		stage.set_surface_override_material(1,null)
		stage.mesh=row.original
		stage.material_override=row.old_material
	hd_rows.erase(id)

func refresh_native_hd(v):
	var scoped:bool=_hd_scope(v)
	if not scoped or hd_model_id!=v.sim.get_instance_id():
		for id:int in hd_rows.keys():_hd_restore(id)
		hd_material=null;hd_model_id=0;hd_frame=-1
		if not scoped:return
		hd_model_id=v.sim.get_instance_id()
	var maps:=_hd_source(v)
	for id:int in hd_rows.keys():
		var row:Dictionary=hd_rows[id]
		if maps.size()!=3 or not v.flags.has(id) or not _hd_current(v,id,row.stage) or row.stage.mesh!=row.partition or not row.stage.global_transform.is_equal_approx(row.pose) or row.stage.layers!=row.layers or row.stage.cast_shadow!=row.shadow or row.stage.get_active_material(0)!=row.material or row.material.albedo_texture!=maps[0] or row.material.normal_texture!=maps[1] or row.material.ao_texture!=maps[2]:_hd_restore(id)
	if maps.size()!=3 or hd_rows.size()>=LANDMARK_HD_MAX or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return
	var frame:int=Engine.get_process_frames()
	if frame==hd_frame:return
	var choices:Array=[]
	for id:int in v.flags:
		if hd_rows.has(id) or id<0 or id>=v.sim.outposts.size():continue
		var root:Node3D=v.flags[id]
		if not is_instance_valid(root) or root.get_parent()!=v.world or not root.global_position.is_equal_approx(v.where(v.sim.outposts[id].pos)):continue
		var stage:=root.get_node_or_null("MasonryAndTimber") as MeshInstance3D
		if not is_instance_valid(stage) or stage.mesh!=_stone(id==0) or stage.material_override!=stone_material or stage.get_surface_override_material(0)!=null or stage.layers==0 or not stage.transform.is_equal_approx(Transform3D.IDENTITY) or not _hd_current(v,id,stage):continue
		choices.append({"id":id,"stage":stage,"rank":v.camera.unproject_position(root.global_position).distance_squared_to(v.get_viewport().get_visible_rect().get_center())})
	if choices.is_empty():return
	choices.sort_custom(func(a,b):return a.id<b.id if is_equal_approx(a.rank,b.rank) else a.rank<b.rank)
	var id:int=choices[0].id
	var stage:MeshInstance3D=choices[0].stage
	var partition:Mesh=_hd_partition(id==0)
	hd_frame=frame
	if partition==null:return
	if hd_material==null or hd_material.albedo_texture!=maps[0] or hd_material.normal_texture!=maps[1] or hd_material.ao_texture!=maps[2]:
		hd_material=stone_material.duplicate() as StandardMaterial3D
		hd_material.albedo_texture=maps[0];hd_material.normal_texture=maps[1];hd_material.normal_enabled=true
		hd_material.roughness_texture=maps[2];hd_material.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		hd_material.ao_enabled=true;hd_material.ao_texture=maps[2];hd_material.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		hd_material.uv1_triplanar=true;hd_material.uv1_world_triplanar=true;hd_material.uv1_scale=Vector3.ONE*.8
		hd_material.normal_scale=.27;hd_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var row:Dictionary={"stage":stage,"original":stage.mesh,"partition":partition,"old_material":stage.material_override,"material":hd_material,"pose":stage.global_transform,"layers":stage.layers,"shadow":stage.cast_shadow}
	stage.material_override=null;stage.mesh=partition
	stage.set_surface_override_material(0,hd_material);stage.set_surface_override_material(1,stone_material)
	hd_rows[id]=row
	if stage.get_active_material(0)!=hd_material or stage.get_active_material(1)!=stone_material or not stage.global_transform.is_equal_approx(row.pose) or stage.layers!=row.layers or stage.cast_shadow!=row.shadow:_hd_restore(id)

func hd_receipt(v)->Dictionary:
	var rows:Array=[]
	if _hd_scope(v) and hd_model_id==v.sim.get_instance_id():
		var maps:=_hd_source(v)
		for id:int in hd_rows:
			var row:Dictionary=hd_rows[id]
			var n:MeshInstance3D=row.stage
			if maps.size()==3 and _hd_current(v,id,n) and n.mesh==row.partition and n.get_active_material(0)==row.material and n.get_active_material(1)==stone_material and row.material.albedo_texture==maps[0] and row.material.normal_texture==maps[1] and row.material.roughness_texture==maps[2] and row.material.ao_texture==maps[2]:
				rows.append({"flag":id,"partition":hd_proofs[id==0].duplicate(true),"map_pixels":[2048,2048,2048],"exact_shared_source":true,"original_timber_material":true,"same_node_pose_layers_shadows":n.global_transform.is_equal_approx(row.pose) and n.layers==row.layers and n.cast_shadow==row.shadow})
	return {"actual_current_landmarks":rows,"max":LANDMARK_HD_MAX,"new_texture_uploads":0,"native_query_or_collision_changed":false,"actual_raster_verified":false}
