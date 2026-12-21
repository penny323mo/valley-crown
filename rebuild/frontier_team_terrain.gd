extends RefCounted
## Presentation-only. Never changes topology, reservations or simulation coordinates.
## Terrain grid, water and paired instanced rock/woodland batches.
const Ground=preload("res://frontier_team_terrain.gdshader")
const RINGS:=55
const ANGLES:=132
const SOIL:=Color("#655646")
const GRASS:=Color("#374732")
const FIELD:=Color("#596044")
const STONE:=Color("#554f45")
const SAND:=Color("#746852")
const CANOPY:=Color("#344638")

var layout
var cell_size:float
var lanes:Array[Vector2]=[]
var extent:PackedFloat32Array=[]
var facing:PackedVector2Array=[]
var visibility:Texture2D
var soft_visibility:ImageTexture
var art_materials:Array[ShaderMaterial]=[]

func build(map_layout,scale_unit:float,sight_cells:Texture2D=null)->Node3D:
	layout=map_layout
	cell_size=scale_unit
	visibility=sight_cells
	soft_visibility=ImageTexture.create_from_image(visibility.get_image()) if visibility!=null else null
	art_materials.clear()
	lanes.clear(); extent.clear(); facing.clear()
	for seat in layout.seats:
		lanes.append(layout.world_position(seat.keep,cell_size))
	for angle_id in ANGLES:
		var t:=float(angle_id)*TAU/ANGLES
		var v:=Vector2(cos(t),sin(t))
		facing.append(v)
		var ratio:=_radial(v)
		extent.append((layout.radius-0.3)*cell_size/ratio)
	var root:=Node3D.new()
	root.name="FrontierLandscape"
	_create_ground(root)
	_create_water(root)
	_create_scatter(root)
	return root

func _radial(world_in_cells:Vector2)->float:
	if not layout.hex:return maxf(absf(world_in_cells.x),absf(world_in_cells.y))
	var r:=world_in_cells.y/(sqrt(3.0)*0.5)
	var q:=world_in_cells.x-0.5*r
	return maxf(maxf(absf(q),absf(r)),absf(-q-r))

func _cell(p:Vector2)->Vector2i:
	var w:=p/cell_size
	if not layout.hex:return Vector2i(roundi(w.x),roundi(w.y))
	var r:=w.y/(sqrt(3.0)*0.5)
	var q:=w.x-r*0.5
	var s:=-q-r
	var rounded:=Vector3(roundf(q),roundf(r),roundf(s))
	var d:=(rounded-Vector3(q,r,s)).abs()
	if d.x>d.y and d.x>d.z:rounded.x=-rounded.y-rounded.z
	elif d.y>d.z:rounded.y=-rounded.x-rounded.z
	return Vector2i(int(rounded.x),int(rounded.y))

func _ridge(p:Vector2)->float:
	var grid:=_cell(p)
	if absi(layout.distance(grid)-layout.inner_ring)>2 or layout.can_walk(grid):return 0.0
	for seat in layout.seats:
		if layout.distance(grid-seat.keep)<=3:return 0.0
		for node in seat.resources:
			if layout.distance(grid-node.cell)<=3:return 0.0
	var gate:=mini(absi(grid.x),absi(grid.y))
	if layout.hex:gate=mini(gate,absi(grid.x+grid.y))
	var shoulder:=float(layout.central_gate_half_width)
	return smoothstep(0.0,1.8,2.8-absf(_radial(p/cell_size)-layout.inner_ring)) * smoothstep(shoulder+.2,shoulder+2.6,float(gate))

func _land_at(angle_id:int)->float:
	var a:=float(angle_id)*TAU/ANGLES
	return extent[angle_id]+7.5+2.6*sin(7.0*a+0.3)+1.9*sin(11.0*a+0.9)+1.3*sin(17.0*a)

func _nearest_segment(p:Vector2,a:Vector2,b:Vector2)->float:
	var line:=b-a
	var t:=clampf((p-a).dot(line)/maxf(0.01,line.length_squared()),0.0,1.0)
	return p.distance_to(a+line*t)

func _dirt_signal(p:Vector2)->Vector2:
	# Central approaches read as well-used routes; the perimeter network is
	# thinner, curves around its neutral junction, and never paints the ridge.
	var jitter:=0.23*sin(p.y*0.53)+0.14*sin(p.x*0.43+p.y*0.38)
	var dist_main:=1000.0
	var dist_trail:=1000.0
	for i in lanes.size():
		var a:=lanes[i]
		dist_main=minf(dist_main,_nearest_segment(p,Vector2.ZERO,a))
		if lanes.size()>2:
			var b:=lanes[(i+1)%lanes.size()]
			var meet:=(a+b)*0.50
			# Route joins each existing neutral at its real midpoint. Its two
			# legs bow slightly outward, staying off the inner blocked bank.
			var outer_dir:=meet.normalized()
			var first:=a.lerp(meet,0.53)+outer_dir*2.5
			var last:=meet.lerp(b,0.47)+outer_dir*2.5
			dist_trail=minf(dist_trail,_nearest_segment(p,a,first))
			dist_trail=minf(dist_trail,_nearest_segment(p,first,meet))
			dist_trail=minf(dist_trail,_nearest_segment(p,meet,last))
			dist_trail=minf(dist_trail,_nearest_segment(p,last,b))
	return Vector2(1.0-smoothstep(0.85,2.25,dist_main+jitter),1.0-smoothstep(0.33,1.42,dist_trail+jitter))

func _sample(p:Vector2,dy:float,exterior:float)->Color:
	# Broad variation (not 1px dots) keeps unit silhouettes legible over the
	# brightest fields. Track shoulders are muted ochre, not lines of light.
	var broad:=0.5+0.15*sin(p.x*0.109+p.y*0.137)+0.12*cos(p.y*0.209-p.x*0.15)+0.06*sin(p.x*0.30)*cos(p.y*0.31)
	var grass:=GRASS.lerp(FIELD,clampf(broad,0.0,1.0))
	var tracks:=_dirt_signal(p)*(1.0-dy)
	var center:float=p.length()
	if center<6.0:tracks.x=maxf(tracks.x,0.70*(1.0-smoothstep(2.0,5.7,center)))
	var approach:=0.0
	for entry in lanes:
		approach=maxf(approach,1.0-smoothstep(2.1,6.7,p.distance_to(entry)))
	var dirt:=SOIL.lerp(SAND,0.19+0.09*sin((p.x+p.y)*0.15))
	grass=grass.lerp(dirt,0.32*approach)
	grass=grass.lerp(dirt.darkened(0.08),tracks.y*0.64)
	grass=grass.lerp(dirt,tracks.x*0.89)
	grass=grass.lerp(STONE,dy*0.72)
	grass=grass.lerp(CANOPY,smoothstep(0.0,3.4,exterior)*0.62)
	return grass.lerp(SAND,smoothstep(3.4,9.0,exterior)*0.26)

func _vertex(st:SurfaceTool,angle_id:int,row:int):
	var base:=extent[angle_id]
	var max_land:=_land_at(angle_id)
	var frac:=float(row)/RINGS
	var distance:=frac*max_land
	var p:=facing[angle_id]*distance
	var ridge:=_ridge(p)
	var beyond:=maxf(0.0,distance-base)
	var shore:=max_land-distance
	var bank:=ridge*(0.44+0.24*(sin(p.x*0.51+p.y*0.41)+1.0))
	var h:=bank + smoothstep(1.0,4.5,beyond)*0.50
	if shore<2.0:h=lerpf(-0.67,h,smoothstep(0.0,2.0,shore))
	var tint:=_sample(p,ridge,beyond)
	# Blue-grey wet-rock band grounds the contour into the basin with the
	# existing shared vertices and no transparent overlay or extra surfaces.
	tint=tint.lerp(Color("#485857"), (1.0-smoothstep(0.38,2.45,shore))*0.76)
	st.set_color(tint)
	st.set_uv(p)
	st.add_vertex(Vector3(p.x,h,p.y))

func update_soft_sight(image:Image):
	if soft_visibility!=null:soft_visibility.update(image)

func set_staff_overview(enabled:bool):
	for surface in art_materials:surface.set_shader_parameter("staff_overview",enabled)

func _material(is_water:bool=false,decor:bool=false)->ShaderMaterial:
	var surface:=ShaderMaterial.new()
	surface.shader=Ground
	surface.set_shader_parameter("water",is_water)
	surface.set_shader_parameter("decor",decor)
	surface.set_shader_parameter("fog_enabled",visibility!=null)
	surface.set_shader_parameter("sight_cells",visibility)
	surface.set_shader_parameter("sight_soft",soft_visibility)
	surface.set_shader_parameter("cell_size",cell_size)
	surface.set_shader_parameter("atlas_radius",float(layout.radius))
	surface.set_shader_parameter("hex_layout",layout.hex)
	if not is_water and not decor:
		var centers:=PackedVector2Array()
		centers.resize(6)
		for i in layout.seats.size():
			centers[i]=layout.world_position(layout.seats[i].keep,cell_size)
		surface.set_shader_parameter("home_centers",centers)
		surface.set_shader_parameter("home_count",layout.seats.size())
	art_materials.append(surface)
	return surface

func _create_ground(root:Node3D):
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_vertex(st,0,0)
	for row in range(1,RINGS+1):
		for a in ANGLES:_vertex(st,a,row)
	for a in ANGLES:
		st.add_index(0);st.add_index(1+a);st.add_index(1+(a+1)%ANGLES)
	for row in range(1,RINGS):
		var start:=1+(row-1)*ANGLES
		for a in ANGLES:
			var j:=(a+1)%ANGLES
			for vertex in [start+a,start+a+ANGLES,start+j,start+j,start+a+ANGLES,start+j+ANGLES]:
				st.add_index(vertex)
	st.generate_normals()
	var terrain:=MeshInstance3D.new()
	terrain.name="ContinuousLandscape"
	terrain.mesh=st.commit()
	terrain.material_override=_material()
	terrain.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(terrain)

func _create_water(root:Node3D):
	var w:=PlaneMesh.new()
	var dimension:float=layout.radius*cell_size*5.5
	w.size=Vector2(dimension,dimension)
	var lake:=MeshInstance3D.new()
	lake.name="RiverBasin"
	lake.position.y=-0.37
	lake.mesh=w
	lake.material_override=_material(true)
	lake.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(lake)

func _primitive_batch(root:Node3D,title:String,mesh:Mesh,transforms:Array[Transform3D],colors:Array[Color]):
	if transforms.is_empty():return
	var batch:=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.use_colors=true
	batch.mesh=mesh
	batch.instance_count=transforms.size()
	for i in transforms.size():
		batch.set_instance_transform(i,transforms[i])
		batch.set_instance_color(i,colors[i])
	var view:=MultiMeshInstance3D.new()
	view.name=title
	view.multimesh=batch
	view.material_override=_material(false,true)
	view.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(view)

func _create_scatter(root:Node3D):
	var rng:=RandomNumberGenerator.new()
	rng.seed=5829+layout.player_count
	var tree_t:Array[Transform3D]=[]
	var tree_c:Array[Color]=[]
	var rock_t:Array[Transform3D]=[]
	var rock_c:Array[Color]=[]
	var trunk_t:Array[Transform3D]=[]
	var trunk_c:Array[Color]=[]
	for a in range(0,ANGLES,2):
		for _j in 3:
			var outside:=rng.randf_range(1.7,5.0)
			var radial:=extent[a]+outside
			if _land_at(a)-radial<1.9:continue
			var p:=facing[a]*radial+facing[a].orthogonal()*rng.randf_range(-0.75,0.75)
			if _radial(p/cell_size)<layout.radius+0.5:continue
			var freq:=sin(float(a)*0.23)+cos(float(a)*0.43)
			if freq>0.10 and rng.randf()<=0.88:
				var v:=rng.randf_range(0.74,1.24)
				var pos:=Vector3(p.x,0.22,p.y)
				var tint:=Color("#455737").lerp(Color("#787f4d"),rng.randf_range(0.0,0.77))
				trunk_t.append(Transform3D(Basis.IDENTITY.scaled(Vector3(0.15,1.12,0.15)*v),pos+Vector3.UP*0.45*v))
				trunk_c.append(Color("#665039"))
				for layer in 3:
					var width:=1.38-float(layer)*0.26
					var basis:=Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(width,1.18,width)*v)
					tree_t.append(Transform3D(basis,pos+Vector3.UP*(1.12+float(layer)*0.49)*v))
					tree_c.append(tint.lightened(float(layer)*0.035))
			elif rng.randf()<0.40:
				_add_rock(p,0.28,rng,rock_t,rock_c)
	# Tuck individual boulders only onto the existing blocked banks, never lanes, plots or thinning resource edges.
	for y in range(-layout.inner_ring-3,layout.inner_ring+4,2):
		for x in range(-layout.inner_ring-3,layout.inner_ring+4,2):
			var c:=Vector2i(x,y)
			if layout.can_walk(c) or absi(layout.distance(c)-layout.inner_ring)>1:continue
			var p:Vector2=layout.world_position(c,cell_size)
			var h:=_ridge(p)
			if h<0.7 or rng.randf()>0.27:continue
			_add_rock(p,0.45,rng,rock_t,rock_c)
	var fir:=CylinderMesh.new()
	fir.top_radius=0.02
	fir.bottom_radius=0.52
	fir.height=1.15
	fir.radial_segments=7
	var trunk:=CylinderMesh.new()
	trunk.top_radius=0.32
	trunk.bottom_radius=0.57
	trunk.radial_segments=5
	trunk.height=1.0
	var rock:=SphereMesh.new()
	rock.radial_segments=7
	rock.rings=4
	_primitive_batch(root,"ShoreFirs",fir,tree_t,tree_c)
	_primitive_batch(root,"ShoreTrunks",trunk,trunk_t,trunk_c)
	_primitive_batch(root,"BankRocks",rock,rock_t,rock_c)

func _add_rock(p:Vector2,h:float,rng:RandomNumberGenerator,transforms:Array[Transform3D],colors:Array[Color]):
	var scale:=Vector3(rng.randf_range(0.95,1.73),rng.randf_range(0.7,1.5),rng.randf_range(0.80,1.42))
	var basis:=Basis(Vector3.UP,rng.randf()*TAU).scaled(scale)
	transforms.append(Transform3D(basis,Vector3(p.x,h+scale.y*0.12,p.y)))
	colors.append(Color("#686551").lerp(Color("#7e7969"),rng.randf()))
