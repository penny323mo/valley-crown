extends RefCounted
const Surface=preload("res://frontier_recovery_pond_art.gdshader")
# Full water/shore geometry stays strictly within actual blocked pond cells.
# None of this changes sim, fog textures, stock, or legal move/build masks.
const CELL=.85
static func nearest(layout,p:Vector2)->Vector2i:
	var y:float=p.y/CELL/(sqrt(3.0)*.5) if layout.hex else p.y/CELL
	var x:float=p.x/CELL-.5*y if layout.hex else p.x/CELL
	var q:=Vector2i(roundi(x),roundi(y));var best:=q;var d:=INF
	for c in layout.area(q,1):
		var w:Vector2=layout.world_position(c,CELL)
		var dist:=w.distance_squared_to(p)
		if dist<d:d=dist;best=c
	return best
static func corners(hex:bool)->Array[Vector2]:
	var a:Array[Vector2]=[]
	if hex:
		for i in 6:
			var th:=PI/6+TAU*i/6.
			a.append(Vector2(cos(th),sin(th))*CELL/sqrt(3.))
	else:
		var h:=CELL*.5
		a=[Vector2(-h,-h),Vector2(h,-h),Vector2(h,h),Vector2(-h,h)]
	return a
static func build(layout,sight:Texture2D)->MeshInstance3D:
	if layout.pond_cells.is_empty():return null
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var polys:=corners(layout.hex)
	# For elongated river segments compute true grid distance from the
	# legal shoreline, rather than radial pond depth around one point.
	var river:bool=layout.landscape_profile=="river"
	var water_depth:Dictionary={}
	if river:
		var dirs:Array=preload("res://frontier_map_layout.gd").HEX_DIRS if layout.hex else preload("res://frontier_map_layout.gd").SQUARE_DIRS
		var frontier:Array[Vector2i]=[]
		for c:Vector2i in layout.pond_cells:
			if dirs.any(func(d):return not layout.pond_cells.has(c+d)):
				water_depth[c]=0;frontier.append(c)
		var cursor:=0
		while cursor<frontier.size():
			var c:=frontier[cursor];cursor+=1
			for d:Vector2i in dirs:
				var next:=c+d
				if layout.pond_cells.has(next) and not water_depth.has(next):
					water_depth[next]=water_depth[c]+1;frontier.append(next)
		if water_depth.size()!=layout.pond_cells.size():return null
	# Count exact shared polygon corners. An exterior corner is any corner
	# with fewer than all legal adjacent cells. This is geometry-only, not sight.
	var corner_use:Dictionary={}
	var corner_depth:Dictionary={}
	for occupied:Vector2i in layout.pond_cells:
		var center:Vector2=layout.world_position(occupied,CELL)
		for point:Vector2 in polys:
			var key:=Vector2i(roundi((center.x+point.x)*10000.),roundi((center.y+point.y)*10000.))
			corner_use[key]=int(corner_use.get(key,0))+1
			if river:corner_depth[key]=float(corner_depth.get(key,0.0))+clampf((float(water_depth[occupied])+.50)/2.45,0.,1.)
	for c in layout.pond_cells.keys():
		var center:Vector2=layout.world_position(c,CELL)
		for i in polys.size():
			var a:Vector2=polys[i];var b:Vector2=polys[(i+1)%polys.size()]
			var seat:int=layout.pond_cells[c]
			var origin:Vector2=layout.world_position(layout.pond_centers[seat],CELL)
			var angle:float=layout.seat_turns(seat)*(TAU/(6. if layout.hex else 4.))
			# Smooth continuous shore depth, exact actual occupied-cell union.
			# The entire outer blocked ring appears as damp bank, never ordinary dry land.
			for q:Vector2 in [Vector2.ZERO,a,b]:
				var local:Vector2=(center+q-origin).rotated(-angle)
				var radial:=Vector2(local.x/(3.4*CELL),local.y/(2.8*CELL)).length()
				var dep:float=clampf(1.0-radial,0.,1.)
				if river:dep=clampf((float(water_depth[c])+.50)/2.45,0.,1.)
				var edge:=1.0
				if q!=Vector2.ZERO:
					var key:=Vector2i(roundi((center.x+q.x)*10000.),roundi((center.y+q.y)*10000.))
					edge=1.0 if int(corner_use[key])==(3 if layout.hex else 4) else 0.0
					if river:dep=float(corner_depth[key])/float(3 if layout.hex else 4)
				st.set_normal(Vector3.UP);st.set_color(Color(dep,edge,0,1))
				st.add_vertex(Vector3(center.x+q.x,.035,center.y+q.y))
	st.index()
	var mesh:=MeshInstance3D.new();mesh.name="RealStaticVillageLake";mesh.mesh=st.commit()
	var m:=ShaderMaterial.new();m.shader=Surface;m.set_shader_parameter("hex_layout",layout.hex);m.set_shader_parameter("atlas_radius",float(layout.radius));m.set_shader_parameter("cell_size",CELL);m.set_shader_parameter("sight_cells",sight)
	mesh.material_override=m;mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mesh
