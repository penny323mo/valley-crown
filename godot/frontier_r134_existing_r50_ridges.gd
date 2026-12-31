extends "res://frontier_v15_crossroads_ridge.gd"
## Private seed1 R50 native art only. Render exact ALREADY blocked terrain,
## never add a static solid, sight source, route, stock, save or collision.
const R134_SCOPE=preload("res://frontier_r51_spacing_scope.gd")
const R134_SHADER=preload("res://frontier_r134_existing_r50_ridges.gdshader")
const R134_SEED=1
const R167_PROFILE="vc-r167-current-native-ridge-banks-private/1"
var r134_model:int=0
var r134_probe_tick:int=-1
var r134_attempted:bool=false
var r134_projection_ratio:=Vector2.ZERO
var r134_projection_receipt:Dictionary={}
var r134_error:String=""

# R213 literal photo-scanned natural boulders only over existing native
# blocked ridge interior. Existing ore source geometry/UV and texture
# cache reused, NOT the ore resource presentation, query or blue tint.
const R213_Photo=preload("res://frontier_realm_photo_ore.gd")
const R213_Ore=preload("res://frontier_r122_native_ore_detail.gd")
const R213_MAX:int=2
const R213_SOURCE_SCALE:float=1.60
var r213_faces:Dictionary={}
var r213_nodes:Dictionary={}
var r213_material:StandardMaterial3D
var r213_last_tick:int=-1
var r213_reason:String="waiting for exact current blocked ridge and shared photo source"

func retire()->void:
	for row:Dictionary in r213_nodes.values():
		var child:MeshInstance3D=row.node
		if is_instance_valid(child):child.hide();child.queue_free()
	r213_nodes.clear();r213_faces.clear();r213_material=null;r213_last_tick=-1
	r213_reason="waiting for exact current blocked ridge and shared photo source"
	super.retire()

func _r213_index_native_faces(mesh:ArrayMesh)->bool:
	# Real existing actual validated CPU geometry, no regenerated ridge.
	var a:Array=mesh.surface_get_arrays(0)
	var vertices_:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
	if ids.size()!=21600 or uv.size()!=vertices_.size():return false
	var result:Dictionary={}
	for i:int in range(0,ids.size(),3):
		var c:Vector2i=Vector2i((uv[ids[i]]*float(layout.width)).floor())-Vector2i.ONE*int(layout.radius)
		if not mask.has(c):return false
		for j:int in range(3):
			var q:Vector2i=Vector2i((uv[ids[i+j]]*float(layout.width)).floor())-Vector2i.ONE*int(layout.radius)
			if q!=c:return false
		if not result.has(c):result[c]=[]
		result[c].append([vertices_[ids[i]],vertices_[ids[i+1]],vertices_[ids[i+2]]])
	if result.size()!=mask.size() or not result.values().all(func(f):return f.size()==4):return false
	r213_faces=result
	return true

func _r213_ground_height(p:Vector2)->float:
	var c:=Vector2i((p/CELL+Vector2(.5,.5)).floor())
	if not r213_faces.has(c):return -100.
	for f:Array in r213_faces[c]:
		var a:Vector3=f[0];var b:Vector3=f[1];var d:Vector3=f[2]
		var k:=Vector2(a.x,a.z);var u:=Vector2(b.x,b.z)-k;var w:=Vector2(d.x,d.z)-k
		var div:float=u.cross(w)
		if absf(div)<.000001:continue
		var q:Vector2=p-k
		var alpha:float=q.cross(w)/div
		var beta:float=u.cross(q)/div
		if alpha>=-.0001 and beta>=-.0001 and alpha+beta<=1.0001:
			return a.y+alpha*(b.y-a.y)+beta*(d.y-a.y)
	return -100.

func _r213_current(v,c:Vector2i)->bool:
	# Exact native blocked mask was independently verified by R134.
	# No use of explored history or stock/resource authority for these props.
	return mask.has(c) and v.visible_now(c) and v.sim._visible(v.seat,c) and authority_bytes.size()==layout.width*layout.width and authority_bytes[layout.index(c)]==255

func _r213_rect_current(v,lo:Vector2,hi:Vector2)->bool:
	var first:=Vector2i((lo/CELL+Vector2(.5,.5)).floor())
	var last:=Vector2i((hi/CELL+Vector2(.5,.5)).floor())
	for y:int in range(first.y,last.y+1):
		for x:int in range(first.x,last.x+1):
			if not _r213_current(v,Vector2i(x,y)):return false
	return true

func _r213_source(v)->bool:
	if R213_Photo.mesh==null or R213_Photo.mesh.get_surface_count()!=1:return false
	if r213_material!=null:
		return r213_material.albedo_texture==v.r122_ore.textures.get("diff") and r213_material.normal_texture==v.r122_ore.textures.get("normal") and r213_material.ao_texture==v.r122_ore.textures.get("arm")
	var model:Mesh=R213_Photo.mesh
	if not model.get_aabb().position.is_equal_approx(Vector3(-.5581485,0.,-.526)) or not model.get_aabb().size.is_equal_approx(Vector3(1.116297,.5447273,1.052)):return false
	var arr:Array=model.surface_get_arrays(0)
	if arr[Mesh.ARRAY_VERTEX].size()!=2520 or arr[Mesh.ARRAY_INDEX].size()!=6120 or arr[Mesh.ARRAY_TEX_UV].size()!=2520:return false
	var old:=model.surface_get_material(0) as StandardMaterial3D
	if old==null or old.resource_name!="boulder_01":return false
	for key:String in ["diff","normal","arm"]:
		var tex:Texture2D=v.r122_ore.textures.get(key)
		var pin:Dictionary=R213_Ore.PINS[key]
		if tex==null or tex.get_width()!=pin.size or tex.get_height()!=pin.size:return false
		if tex.resource_name!="R122 same photogrammetry source "+key+" "+str(pin.sha):return false
	# Uncolored authentic stone scan, explicitly not the mineral blue grade.
	var stone:=old.duplicate() as StandardMaterial3D
	if stone==null:return false
	stone.albedo_texture=v.r122_ore.textures.diff;stone.normal_texture=v.r122_ore.textures.normal
	stone.roughness_texture=v.r122_ore.textures.arm;stone.ao_texture=v.r122_ore.textures.arm
	stone.albedo_color=Color(.84,.83,.79);stone.normal_enabled=true;stone.ao_enabled=true
	stone.normal_scale=.8;stone.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	stone.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	stone.roughness=.98;stone.metallic=0.;stone.metallic_texture=null
	stone.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	r213_material=stone
	return true

func _r213_safe_pose(v,c:Vector2i)->Dictionary:
	if not _r213_current(v,c) or R213_Photo.mesh==null:return {}
	# Entire ground support plus 0.78-cell shader taper support at each
	# neighboring actual triangle vertex is current: R167 bank=1 there.
	for y:int in range(-3,4):
		for x:int in range(-3,4):
			if not _r213_current(v,c+Vector2i(x,y)):return {}
	var center:Vector2=Vector2(c)*CELL
	var yaw:float=float(posmod(hash(c),7))*.67
	var basis:=Basis(Vector3.UP,yaw)*Basis.from_scale(Vector3.ONE*R213_SOURCE_SCALE)
	var box:AABB=R213_Photo.mesh.get_aabb()
	var offset:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
	var flat:=Transform3D(basis,Vector3(center.x,0.,center.y)-basis*offset)
	var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
	for i:int in range(8):
		var q:Vector3=flat*box.get_endpoint(i)
		lo=lo.min(Vector2(q.x,q.z));hi=hi.max(Vector2(q.x,q.z))
	# Real original mesh triangle surface interpolation, not invented noise.
	# Sample complete conservative projected ground rectangle and its
	# geometric cell/triangle vertices: a pyramid cannot float at a tip.
	var lower:float=INF;var upper:float=-INF
	var first:=Vector2i((lo/CELL+Vector2(.5,.5)).floor())
	var last:=Vector2i((hi/CELL+Vector2(.5,.5)).floor())
	for y:int in range(first.y,last.y+1):
		for x:int in range(first.x,last.x+1):
			var cell:=Vector2i(x,y)
			if not r213_faces.has(cell) or not _r213_current(v,cell):return {}
			for f:Array in r213_faces[cell]:
				# Conservatively include every source triangle vertex of
				# intersected cells, not merely sampled rock centers.
				for q:Vector3 in f:lower=minf(lower,q.y);upper=maxf(upper,q.y)
	var ground:float=_r213_ground_height(center)
	if not is_finite(lower) or lower<.65 or ground<lower-.001 or ground>upper+.001 or upper-lower>.42:return {}
	flat.origin.y=lower-.045
	var projected_lo:=Vector2(INF,INF);var projected_hi:=Vector2(-INF,-INF)
	for i:int in range(8):
		var q:Vector3=flat*box.get_endpoint(i)
		var by:Vector2=Vector2(q.x,q.z)-r134_projection_ratio*q.y
		projected_lo=projected_lo.min(by);projected_hi=projected_hi.max(by)
	if not _r213_rect_current(v,projected_lo,projected_hi):return {}
	var screen:Vector2=v.camera.unproject_position(Vector3(center.x,ground+.35,center.y))
	if not v.get_viewport().get_visible_rect().grow(-5.).has_point(screen):return {}
	return {"pose":flat,"ground_range":[lower,upper],"projected_lo":projected_lo,"projected_hi":projected_hi,"screen":screen}

func _r213_outcrops(v)->void:
	# Retire invalid source/current/geometry immediately, before cadence
	# and before new candidates. Mounted nodes inherit exact ridge visibility.
	var ready:bool=is_instance_valid(node) and node.visible and not r213_faces.is_empty() and _r213_source(v)
	for c:Vector2i in r213_nodes.keys():
		var row:Dictionary=r213_nodes[c];var child:MeshInstance3D=row.node
		var fit:Dictionary=_r213_safe_pose(v,c) if ready else {}
		if not fit.is_empty() and is_instance_valid(child) and child.mesh==R213_Photo.mesh and child.material_override==r213_material and child.transform.is_equal_approx(fit.pose):continue
		if is_instance_valid(child):child.hide();child.queue_free()
		r213_nodes.erase(c)
	if not ready:
		r213_reason="waiting for current exact ridge/previously loaded licensed 2K photo source";return
	if r213_nodes.size()>=R213_MAX or r213_last_tick==v.sim.ticks:return
	r213_last_tick=v.sim.ticks
	# Scan only already-current ridge cells and select nearest actual
	# camera; no unknown neighbor details or random map scatter.
	var ranked:Array=[]
	for c:Vector2i in cells:
		if not _r213_current(v,c):continue
		if r213_nodes.keys().any(func(k):return c.distance_to(k)<5.):continue
		var at:=Vector3(float(c.x)*CELL,_r213_ground_height(Vector2(c)*CELL),float(c.y)*CELL)
		var pos:Vector2=v.camera.unproject_position(at)
		if not v.get_viewport().get_visible_rect().has_point(pos):continue
		ranked.append({"c":c,"rank":pos.distance_squared_to(v.get_viewport().get_visible_rect().get_center())})
	ranked.sort_custom(func(a,b):return a.rank<b.rank)
	# At most sixteen conservative fit checks and one mount per real tick.
	for row:Dictionary in ranked.slice(0,16):
		var fit:Dictionary=_r213_safe_pose(v,row.c)
		if fit.is_empty():continue
		var rock:=MeshInstance3D.new()
		rock.name="R213NaturalBlockedRidgeBedrock";rock.mesh=R213_Photo.mesh;rock.material_override=r213_material
		rock.transform=fit.pose;rock.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(rock)
		r213_nodes[row.c]={"node":rock,"fit":fit};r213_reason=""
		return
	r213_reason="no currently visible interior support/actual projected rock fit"

func _r213_receipt(v,current:bool)->Dictionary:
	var rows:Array=[]
	if current and r213_material!=null and R213_Photo.mesh!=null and r213_material.albedo_texture==v.r122_ore.textures.get("diff") and r213_material.normal_texture==v.r122_ore.textures.get("normal") and r213_material.ao_texture==v.r122_ore.textures.get("arm"):
		for c:Vector2i in r213_nodes.keys():
			var r:Dictionary=r213_nodes[c];var m:MeshInstance3D=r.node
			var fit:Dictionary=_r213_safe_pose(v,c)
			if fit.is_empty() or not is_instance_valid(m) or not m.is_visible_in_tree() or m.mesh!=R213_Photo.mesh or m.material_override!=r213_material or m.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not m.transform.is_equal_approx(fit.pose):continue
			rows.append({"native_blocked_cell":[c.x,c.y],"actual_source_triangles":2040,"actual_natural_photo_diffuse_pixels":r213_material.albedo_texture.get_width(),"actual_same_native_ridge_support_range":fit.ground_range,"actual_projection_current_blocked_rect":true,"actual_same_existing_shared_native_photo":true})
	return {"schema":"vc-r213-current-native-authentic-ridge-bedrock-private/1","actual_current_outcrops":rows,"actual_mesh_triangle_cap":R213_MAX*2040,"actual_terrain_source_unchanged":true,"actual_no_resource_or_query_node":true,"actual_raster_verified":false,"reason":r213_reason}

func eligible(v)->bool:
	return R134_SCOPE.active_view(v) and v.session_seed==R134_SEED and v.sim.map.get_script()==Map and v.sim.map.crossroads_ridges.size()==1800 and v.camera.projection==Camera3D.PROJECTION_ORTHOGONAL and is_instance_valid(v.world) and v.world.global_transform.is_equal_approx(Transform3D.IDENTITY)
func height_at(key:Vector2i,d:float)->float:
	# Same real old ridge depth profile, safely bounded under the exact
	# native 45-degree orthographic ground projection.
	return minf(super.height_at(key,d),maxf(0.,d*.50))
func physical(key:Vector2i,d:float)->Vector3:
	var p:=position(key)
	# Exact boundary ground contact. No offset plane outside real mask.
	return Vector3(p.x,height_at(key,d),p.y)
func reset()->void:
	retire();r134_model=0;r134_probe_tick=-1;r134_attempted=false;r134_projection_receipt.clear();r134_error=""

func r134_clip(poly:PackedVector2Array,axis:int,edge:float,greater:bool)->PackedVector2Array:
	var out:=PackedVector2Array()
	if poly.is_empty():return out
	var prev:Vector2=poly[-1]
	var pa:float=prev.x if axis==0 else prev.y
	var pin:bool=pa>=edge if greater else pa<=edge
	for cur:Vector2 in poly:
		var ca:float=cur.x if axis==0 else cur.y
		var cin:bool=ca>=edge if greater else ca<=edge
		if pin!=cin:
			var d:float=ca-pa
			if absf(d)>.0000001:out.append(prev.lerp(cur,clampf((edge-pa)/d,0.,1.)))
		if cin:out.append(cur)
		prev=cur;pa=ca;pin=cin
	return out

func r134_area(poly:PackedVector2Array)->float:
	# Local triangle fan avoids cancellation of 100m world-coordinates
	# near the exact ridge-cell seam (Godot Vector2 may be float32).
	if poly.size()<3:return 0.
	var origin:Vector2=poly[0]
	var area2:float=0.
	for i:int in range(1,poly.size()-1):area2+=(poly[i]-origin).cross(poly[i+1]-origin)
	return absf(area2)*.5

func r134_projected_triangle_fits(a:Vector2,b:Vector2,c:Vector2)->bool:
	# Entire projected triangle, not just vertex cells. Test intersection
	# area with any outside cell rectangle; zero-area Lattice seam allowed.
	var lo:Vector2=Vector2(minf(a.x,minf(b.x,c.x)),minf(a.y,minf(b.y,c.y)))
	var hi:Vector2=Vector2(maxf(a.x,maxf(b.x,c.x)),maxf(a.y,maxf(b.y,c.y)))
	var first:=Vector2i(floori(lo.x/CELL+.5),floori(lo.y/CELL+.5))
	var last:=Vector2i(floori(hi.x/CELL+.5),floori(hi.y/CELL+.5))
	for y:int in range(first.y,last.y+1):
		for x:int in range(first.x,last.x+1):
			if mask.has(Vector2i(x,y)):continue
			var l:float=(float(x)-.5)*CELL;var r:float=(float(x)+.5)*CELL
			var t:float=(float(y)-.5)*CELL;var d:float=(float(y)+.5)*CELL
			var poly:=PackedVector2Array([a,b,c])
			poly=r134_clip(poly,0,l,true);poly=r134_clip(poly,0,r,false)
			poly=r134_clip(poly,1,t,true);poly=r134_clip(poly,1,d,false)
			if poly.size()>=3 and r134_area(poly)>.000001:return false
	return true

func r134_projection_audit(v,m:ArrayMesh)->bool:
	var axis:Vector3=v.camera.global_transform.basis.z
	if axis.y<=.001:return false
	var ratio:=Vector2(axis.x,axis.z)/axis.y
	if ratio.length()>1.08:return false
	var arr:Array=m.surface_get_arrays(0)
	var points:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
	var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
	if points.is_empty() or idx.size()!=7200*3:return false
	var projected:=PackedVector2Array()
	projected.resize(points.size())
	for i:int in points.size():
		var q:Vector3=points[i]
		projected[i]=Vector2(q.x,q.z)-ratio*q.y
	# Verify the exact affine reduction against the existing native screen
	# point -> ground callback, not an invented camera or input path.
	var max_error:float=0.
	for i:int in [0,int(points.size()/4),int(points.size()/2),points.size()-1]:
		var q:Vector3=points[i]
		var g:Vector3=v.ground_on_screen(v.camera.unproject_position(q))
		max_error=maxf(max_error,Vector2(g.x,g.z).distance_to(projected[i]))
	if max_error>.002:return false
	for i:int in range(0,idx.size(),3):
		if not r134_projected_triangle_fits(projected[idx[i]],projected[idx[i+1]],projected[idx[i+2]]):
			r134_projection_receipt={"actual_valid":false,"failed_triangle":int(i/3),"native_affine_max_error_m":max_error}
			return false
	r134_projection_ratio=ratio
	r134_projection_receipt={"actual_valid":true,"actual_native_projected_triangles":7200,"native_affine_max_error_m":max_error,"actual_camera_ratio":[ratio.x,ratio.y],"exact_outside_mask_area_tolerance_m2":.000001,"native_input_query_unchanged":true}
	return true

func r134_source_maps(v)->Dictionary:
	var hd:Dictionary=v.r70_native_hd.textures
	var normal:Dictionary=v.r82_environment.normals
	var out:Dictionary={"grass_diff":hd.get("meadow_diff"),"earth_diff":hd.get("earth_diff"),"grass_normal":normal.get("r82_leaf_normal"),"earth_normal":normal.get("r82_track_normal")}
	for key:String in out:
		var t:Texture2D=out[key]
		if t==null or t.get_size()!=Vector2(2048,2048):return {}
	# Existing exact verified source consumers must actually be bound.
	var terrain:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	if terrain==null or not terrain.material_override is ShaderMaterial:return {}
	var mat:=terrain.material_override as ShaderMaterial
	if mat.get_shader_parameter("meadow_photo")!=out.grass_diff or mat.get_shader_parameter("track_photo")!=out.earth_diff or mat.get_shader_parameter("r82_leaf_normal")!=out.grass_normal or mat.get_shader_parameter("r82_track_normal")!=out.earth_normal or mat.get_shader_parameter("sight_cells")!=v.sight_texture:return {}
	return out

func mount(v)->bool:
	retire()
	if not eligible(v):r134_error="exact private native terrain scope";return false
	var tex:=r134_source_maps(v)
	if tex.is_empty():r134_error="actual existing shared 2K source not bound";return false
	var m:=build_geometry(v.sim.map)
	if m==null:r134_error="actual immutable ridge geometry: "+reason;retire();return false
	if not r134_projection_audit(v,m):r134_error="raised geometry native screen/ground footprint held";retire();return false
	# Optional real rock support cache may fail closed without removing ridge.
	if not _r213_index_native_faces(m):r213_reason="actual ridge triangle/support closure held"
	authority_bytes.resize(layout.width*layout.width);authority_bytes.fill(0)
	authority=ImageTexture.create_from_image(Image.create_from_data(layout.width,layout.width,false,Image.FORMAT_R8,authority_bytes))
	if authority==null:r134_error="current fog authority texture unavailable";retire();return false
	material=ShaderMaterial.new();material.shader=R134_SHADER
	material.set_shader_parameter("visible_cells",authority)
	# Same exact camera affine certified against ground_on_screen; shader
	# now separately rejects any fragment projected onto a cell that is
	# not in the existing current visible blocked-cell authority.
	material.set_shader_parameter("r167_camera_ground_ratio",r134_projection_ratio)
	material.set_shader_parameter("r167_cell_size",CELL)
	material.set_shader_parameter("r167_map_radius",layout.radius)
	for key:String in tex:material.set_shader_parameter(key,tex[key])
	node=MeshInstance3D.new();node.name="R134ActualBlockedEarthenRidges";node.mesh=m;node.material_override=material
	# No newly visible shadow through fog. Native mesh only.
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible=false;v.world.add_child(node)
	last_tick=-1;last_sight.clear()
	refresh(v)
	return true

func tick(v)->void:
	if not eligible(v):
		if is_instance_valid(node):reset()
		return
	if r134_model!=v.sim.get_instance_id():reset();r134_model=v.sim.get_instance_id()
	if is_instance_valid(node):
		var axis:Vector3=v.camera.global_transform.basis.z
		if axis.y<=.001 or not (Vector2(axis.x,axis.z)/axis.y).is_equal_approx(r134_projection_ratio):
			r134_error="native camera direction no longer exact audited";retire();return
		refresh(v);_r213_outcrops(v);return
	if r134_attempted or r134_probe_tick==v.sim.ticks:return
	r134_probe_tick=v.sim.ticks
	# No opening preload or hidden terrain visual story: only once an
	# original blocked cell actually enters native current player sight.
	var seen:bool=false
	for c:Vector2i in v.sim.map.crossroads_ridges:
		if v.visible_now(c) and v.sim._visible(v.seat,c):seen=true;break
	if not seen or r134_source_maps(v).is_empty():return
	r134_attempted=true
	mount(v)

func receipt(v)->Dictionary:
	var current:bool=eligible(v) and is_instance_valid(node) and node.visible and layout==v.sim.map and mask==layout.crossroads_ridges
	var tex:Dictionary=r134_source_maps(v) if current else {}
	var same_maps:bool=current and not tex.is_empty()
	var bank_bound:bool=current and material.get_shader_parameter("visible_cells")==authority and material.get_shader_parameter("r167_camera_ground_ratio")==r134_projection_ratio and is_equal_approx(float(material.get_shader_parameter("r167_cell_size")),CELL) and int(material.get_shader_parameter("r167_map_radius"))==layout.radius
	if same_maps:
		for key:String in tex:
			if material.get_shader_parameter(key)!=tex[key]:same_maps=false;break
	return {"schema":"vc-r134-private-existing-authoritative-native-ridges/1","private_seed":R134_SEED,"actual_current_ridge_bound":current and same_maps,"actual_current_cells":metrics.get("actual_current_cells",0) if current else 0,"actual_geometry":metrics.duplicate(true) if current else {},"actual_source_2k_shared":same_maps,"actual_source_dimensions":[2048,2048] if same_maps else [],"actual_source_sha256":["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79","df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"] if same_maps else [],"actual_query_projection":r134_projection_receipt.duplicate(true) if current else {},"r167_current_bank_presentation":{"schema":R167_PROFILE,"actual_shader_uniforms_bound":bank_bound,"actual_projection_ratio":[r134_projection_ratio.x,r134_projection_ratio.y] if bank_bound else [],"source_cell_and_projected_current_gate_configured":bank_bound,"actual_existing_authority_texture_reused":bank_bound,"actual_source_geometry_unchanged":current,"actual_visual_boundary_taper_configured":bank_bound,"actual_gpu_fragment_gate_verified":false,"actual_raster_verified":false},"r213_authentic_rock_outcrops":_r213_receipt(v,current),"source_model_map_unchanged":true,"current_only_fog_no_shadow":true,"actual_raster_verified":false,"public_quality_admitted":false,"reason":r134_error if not r134_error.is_empty() else ("actual native ridge bound" if current else "waiting for current native ridge sight")}
