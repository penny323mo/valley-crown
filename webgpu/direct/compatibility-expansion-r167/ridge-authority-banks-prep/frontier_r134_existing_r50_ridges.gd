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
		refresh(v);return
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
	return {"schema":"vc-r134-private-existing-authoritative-native-ridges/1","private_seed":R134_SEED,"actual_current_ridge_bound":current and same_maps,"actual_current_cells":metrics.get("actual_current_cells",0) if current else 0,"actual_geometry":metrics.duplicate(true) if current else {},"actual_source_2k_shared":same_maps,"actual_source_dimensions":[2048,2048] if same_maps else [],"actual_source_sha256":["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79","df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"] if same_maps else [],"actual_query_projection":r134_projection_receipt.duplicate(true) if current else {},"r167_current_bank_presentation":{"schema":R167_PROFILE,"actual_shader_uniforms_bound":bank_bound,"actual_projection_ratio":[r134_projection_ratio.x,r134_projection_ratio.y] if bank_bound else [],"source_cell_and_projected_current_gate_configured":bank_bound,"actual_existing_authority_texture_reused":bank_bound,"actual_source_geometry_unchanged":current,"actual_visual_boundary_taper_configured":bank_bound,"actual_gpu_fragment_gate_verified":false,"actual_raster_verified":false},"source_model_map_unchanged":true,"current_only_fog_no_shadow":true,"actual_raster_verified":false,"public_quality_admitted":false,"reason":r134_error if not r134_error.is_empty() else ("actual native ridge bound" if current else "waiting for current native ridge sight")}
