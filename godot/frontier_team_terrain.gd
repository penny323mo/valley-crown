extends RefCounted
## Presentation-only. Never changes topology, reservations or simulation coordinates.
## Terrain grid, water and paired instanced rock/woodland batches.
const Ground=preload("res://frontier_team_terrain.gdshader")
const CivicAtlas=preload("res://frontier_spacious_civic_atlas.gd")
const TownStone=preload("res://frontier_realm_stone_forecourt.gd")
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
var civic_landscape_enabled:=false
var civic_soft_fog_enabled:=false
var realm_atmosphere_enabled:=false
var cloud_bank_shape:Texture2D
var cloud_shroud_enabled:=false
var realm_meadow_photo_enabled:=false
var mature_roads_enabled:=false
var worn_route_profile_enabled:=false
var town_court_ground_enabled:=false
# Exact current completed production sites only; dynamic material atlas
# on the original terrain, never additional build reservations.
const PAID_COURT_SUBDIVISION:=3
var paid_court_enabled:=false
var paid_court_authority:ImageTexture
var paid_court_atlas:ImageTexture
var paid_court_signature:Array=[]
var paid_court_uploads:=0
var town_pavers:Texture2D
var town_pavers_normal:Texture2D
var town_pavers_arm:Texture2D
var highland_mask:ImageTexture
var highland_rock:Texture2D
var highland_soil:Texture2D
var meadow_photo:Texture2D
var track_photo:Texture2D
var civic_atlas:RefCounted
var civic_grass:Texture2D
var civic_earth:Texture2D

func build(map_layout,scale_unit:float,sight_cells:Texture2D=null,civic_landscape:bool=false,civic_soft_fog:bool=false,realm_atmosphere:bool=false,realm_meadow_photo:bool=false,mature_roads:bool=false,town_court:bool=false,paid_court:bool=false,worn_route_profile:bool=false)->Node3D:
	layout=map_layout
	cell_size=scale_unit
	civic_landscape_enabled=false;civic_atlas=null;civic_grass=null;civic_earth=null
	if civic_landscape and layout.profile_id in ["spacious","stronghold"]:
		civic_grass=load("res://art/civic/civic_grass.png") as Texture2D
		civic_earth=load("res://art/civic/civic_earth.png") as Texture2D
		if civic_grass!=null and civic_earth!=null:
			civic_atlas=CivicAtlas.new()
			civic_landscape_enabled=civic_atlas.build(layout,cell_size)
			if not civic_landscape_enabled:civic_atlas=null
	civic_soft_fog_enabled=civic_landscape_enabled and civic_soft_fog
	realm_atmosphere_enabled=realm_atmosphere and sight_cells!=null
	cloud_shroud_enabled=false;cloud_bank_shape=null
	realm_meadow_photo_enabled=false;meadow_photo=null;track_photo=null;mature_roads_enabled=false;worn_route_profile_enabled=false
	if realm_meadow_photo and civic_landscape_enabled and sight_cells!=null:
		meadow_photo=load("res://art/civic/meadow_photo.jpg") as Texture2D
		track_photo=load("res://art/civic/track_photo.jpg") as Texture2D
		realm_meadow_photo_enabled=meadow_photo!=null and track_photo!=null
		if mature_roads and realm_meadow_photo_enabled:mature_roads_enabled=civic_atlas.build_mature_roads(worn_route_profile)
	worn_route_profile_enabled=worn_route_profile and mature_roads_enabled and realm_meadow_photo_enabled and sight_cells!=null and civic_atlas.projected_wheel_atlas!=null
	town_court_ground_enabled=false;town_pavers=null;town_pavers_normal=null;town_pavers_arm=null
	if town_court and realm_meadow_photo_enabled and TownStone.ready():
		town_pavers=load(TownStone.COURT_DIFF) as Texture2D
		town_pavers_normal=load(TownStone.COURT_NORMAL) as Texture2D
		town_pavers_arm=load(TownStone.COURT_ARM) as Texture2D
		town_court_ground_enabled=town_pavers!=null and town_pavers_normal!=null and town_pavers_arm!=null
	paid_court_enabled=false;paid_court_authority=null;paid_court_atlas=null
	paid_court_signature.clear();paid_court_uploads=0
	if paid_court and town_court_ground_enabled and sight_cells!=null:
		var width:int=layout.width
		var fine:int=width*PAID_COURT_SUBDIVISION
		var auth:=Image.create_empty(width,width,false,Image.FORMAT_R8)
		auth.fill(Color.BLACK)
		var detail:=Image.create_empty(fine,fine,false,Image.FORMAT_RG8)
		detail.fill(Color.BLACK)
		paid_court_authority=ImageTexture.create_from_image(auth)
		paid_court_atlas=ImageTexture.create_from_image(detail)
		paid_court_enabled=paid_court_authority!=null and paid_court_atlas!=null
	# Exact immutable authored blocked Highland cells; no actor/stock data.
	highland_mask=null;highland_rock=null;highland_soil=null
	if realm_meadow_photo_enabled and layout.landscape_profile=="highlands":
		highland_mask=ImageTexture.create_from_image(highland_image(layout))
		highland_rock=load("res://art/landscape/photo-ore-cluster_boulder_01_diff_1k.jpg") as Texture2D
		highland_soil=load("res://art/landscape/forest.jpg") as Texture2D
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

static func highland_image(map_layout)->Image:
	if map_layout.landscape_profile!="highlands":return null
	var im:=Image.create_empty(map_layout.width,map_layout.width,false,Image.FORMAT_R8);im.fill(Color.BLACK)
	for c:Vector2i in map_layout.highland_cells:im.set_pixelv(c+Vector2i.ONE*map_layout.radius,Color.WHITE)
	return im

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
	# The river reuses the actual blocked central ridge as a water basin.
	# Flatten only those authored water cells so the real shoreline is not buried.
	if layout.landscape_profile=="river" and layout.pond_cells.has(grid):return 0.0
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
	if civic_landscape_enabled:return civic_atlas.road_at(p,_cell(p))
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

func clear_paid_court()->bool:
	if paid_court_authority==null or paid_court_atlas==null:return false
	var width:int=layout.width;var fine:int=width*PAID_COURT_SUBDIVISION
	var auth:=Image.create_empty(width,width,false,Image.FORMAT_R8);auth.fill(Color.BLACK)
	var art:=Image.create_empty(fine,fine,false,Image.FORMAT_RG8);art.fill(Color.BLACK)
	paid_court_authority.update(auth);paid_court_atlas.update(art)
	paid_court_signature.clear();paid_court_uploads+=1
	return false

func update_paid_court(descriptors:Array)->bool:
	if not paid_court_enabled:return false
	if paid_court_signature==descriptors:return true
	var width:int=layout.width
	var fine:int=width*PAID_COURT_SUBDIVISION
	var authority:=PackedByteArray();authority.resize(width*width);authority.fill(0)
	var art:=PackedByteArray();art.resize(fine*fine*2);art.fill(0)
	for item:Dictionary in descriptors:
		if item.kind not in ["barracks","stable"] or item.cells.is_empty():return clear_paid_court()
		var mask:Dictionary={}
		var low:Vector2i=item.cells[0];var high:Vector2i=low
		for c:Vector2i in item.cells:
			if layout.distance(c)>=layout.radius:return clear_paid_court()
			mask[c]=true;authority[layout.index(c)]=255
			low=low.min(c);high=high.max(c)
		# Sample the actual authored geometry's door-facing yard in continuous
		# axial coordinates at 3× resolution. Exact nearest occupied cell
		# membership is tested again before a pixel can receive any paint.
		var start:Vector2i=(low+Vector2i.ONE*layout.radius-Vector2i.ONE)*PAID_COURT_SUBDIVISION
		var end:Vector2i=(high+Vector2i.ONE*layout.radius+Vector2i.ONE*2)*PAID_COURT_SUBDIVISION
		for y in range(maxi(0,start.y),mini(fine,end.y)):
			for x in range(maxi(0,start.x),mini(fine,end.x)):
				var axial:Vector2=(Vector2(x+.5,y+.5)/PAID_COURT_SUBDIVISION)-Vector2.ONE*(layout.radius+.5)
				var p:Vector2=Vector2(axial.x+.5*axial.y,.8660254038*axial.y)*cell_size if layout.hex else axial*cell_size
				if not mask.has(_cell(p)):continue
				var local:Vector3=item.inverse*Vector3(p.x,0.,p.y)
				var z:float=local.z
				var radial:float=0.
				var cover:float=0.
				if item.kind=="barracks":
					# Original stone portal +Z: rounded drill forecourt and
					# tapered gate approach, not a full rectangular foundation.
					radial=Vector2(local.x/1.62,(z-1.05)/1.18).length()
					cover=1.-smoothstep(.48,1.02,radial)
					art[(y*fine+x)*2]=maxi(int(art[(y*fine+x)*2]),roundi(cover*255.))
				else:
					# Original real +Z 3 stall openings: broader rounded
					# packed-earth apron, no extra road or stock token.
					radial=Vector2(local.x/2.00,(z-1.08)/1.05).length()
					cover=1.-smoothstep(.44,1.02,radial)
					art[(y*fine+x)*2+1]=maxi(int(art[(y*fine+x)*2+1]),roundi(cover*255.))
	paid_court_authority.update(Image.create_from_data(width,width,false,Image.FORMAT_R8,authority))
	paid_court_atlas.update(Image.create_from_data(fine,fine,false,Image.FORMAT_RG8,art))
	paid_court_signature=descriptors.duplicate(true);paid_court_uploads+=1
	return true

func update_soft_sight(image:Image):
	if soft_visibility!=null:soft_visibility.update(image)

# Qualification-only: genuine loaded data texture. No production caller;
# original appearance closed by default, no extra allocation until opt-in.
func set_cloud_shroud(enabled:bool)->bool:
	if enabled and (not realm_atmosphere_enabled or visibility==null):return false
	if enabled and cloud_bank_shape==null:
		cloud_bank_shape=load("res://art/atmosphere/cloud_bank_shape.res") as Texture2D
		if cloud_bank_shape==null:return false
	cloud_shroud_enabled=enabled
	for material in art_materials:
		material.set_shader_parameter("cloud_bank_shape",cloud_bank_shape)
		material.set_shader_parameter("realm_cloud_shroud",enabled)
	return true

func set_staff_overview(enabled:bool):
	for surface in art_materials:surface.set_shader_parameter("staff_overview",enabled)

func _material(is_water:bool=false,decor:bool=false)->ShaderMaterial:
	var surface:=ShaderMaterial.new()
	surface.shader=Ground
	surface.set_shader_parameter("water",is_water)
	surface.set_shader_parameter("realm_atmosphere",realm_atmosphere_enabled)
	surface.set_shader_parameter("decor",decor)
	surface.set_shader_parameter("fog_enabled",visibility!=null)
	surface.set_shader_parameter("sight_cells",visibility)
	surface.set_shader_parameter("sight_soft",soft_visibility)
	surface.set_shader_parameter("cell_size",cell_size)
	surface.set_shader_parameter("atlas_radius",float(layout.radius))
	surface.set_shader_parameter("hex_layout",layout.hex)
	if not is_water and not decor:
		if civic_landscape_enabled:
			surface.set_shader_parameter("civic_landscape",true)
			if realm_meadow_photo_enabled:
				surface.set_shader_parameter("realm_meadow_photo",true)
				surface.set_shader_parameter("realm_landcover",true)
				surface.set_shader_parameter("meadow_photo",meadow_photo)
				surface.set_shader_parameter("track_photo",track_photo)
				if mature_roads_enabled:
					surface.set_shader_parameter("realm_mature_roads",true)
					surface.set_shader_parameter("mature_road_atlas",civic_atlas.mature_atlas)
					if worn_route_profile_enabled:
						surface.set_shader_parameter("realm_worn_route_profile",true)
						surface.set_shader_parameter("projected_wheel_atlas",civic_atlas.projected_wheel_atlas)
				if highland_mask!=null and highland_rock!=null and highland_soil!=null:
					surface.set_shader_parameter("realm_highlands",true)
					surface.set_shader_parameter("highland_mask",highland_mask)
					surface.set_shader_parameter("highland_soft",highland_mask)
					surface.set_shader_parameter("highland_rock",highland_rock)
					surface.set_shader_parameter("highland_soil",highland_soil)
			surface.set_shader_parameter("civic_soft_fog",civic_soft_fog_enabled)
			surface.set_shader_parameter("civic_atlas",civic_atlas.atlas)
			surface.set_shader_parameter("civic_legal",civic_atlas.legal_mask)
			surface.set_shader_parameter("civic_grass",civic_grass)
			surface.set_shader_parameter("civic_earth",civic_earth)
		var centers:=PackedVector2Array()
		centers.resize(6)
		for i in layout.seats.size():
			centers[i]=layout.world_position(layout.seats[i].keep,cell_size)
		surface.set_shader_parameter("home_centers",centers)
		surface.set_shader_parameter("home_count",layout.seats.size())
		if paid_court_enabled:
			surface.set_shader_parameter("realm_paid_workcourt",true)
			surface.set_shader_parameter("paid_court_authority",paid_court_authority)
			surface.set_shader_parameter("paid_court_atlas",paid_court_atlas)
		if town_court_ground_enabled:
			# Public authored static entry axes only; no enemy model, alive,
			# allocation, action or remembered-state inputs.
			var entry_axes:=PackedVector2Array();entry_axes.resize(6)
			for i in layout.seats.size():entry_axes[i]=layout.world_position(layout.seats[i].entry-layout.seats[i].keep,cell_size).normalized()
			surface.set_shader_parameter("realm_town_court",true)
			surface.set_shader_parameter("town_entry_axes",entry_axes)
			surface.set_shader_parameter("town_keep_radius",float(layout.keep_radius))
			surface.set_shader_parameter("town_pavers",town_pavers)
			surface.set_shader_parameter("town_pavers_normal",town_pavers_normal)
			surface.set_shader_parameter("town_pavers_arm",town_pavers_arm)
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
