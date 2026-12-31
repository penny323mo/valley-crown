extends "res://frontier_team_terrain.gd"
## Exact inherited terrain and material helpers; replace only scoped atlas factory.
const RegionalAtlas=preload("res://frontier_v12_meandering_river_civic_atlas.gd")
const RiverSurface=preload("res://frontier_v12_meandering_river_surface.gd")
const RiverGround=preload("res://frontier_v11_river_marches_ground.gdshader")
var river:=RiverSurface.new()
var river_static_fields:Array=[]
var river_ready:=false
var river_failure:=""
var ground_vertices:PackedVector3Array=[]
var ground_height_misses:=0
func configure_static_fields(records:Array)->void:river_static_fields=records.duplicate(true)

func build(map_layout,scale_unit:float,sight_cells:Texture2D=null,civic_landscape:bool=false,civic_soft_fog:bool=false,realm_atmosphere:bool=false,realm_meadow_photo:bool=false,mature_roads:bool=false,town_court:bool=false,paid_court:bool=false,worn_route_profile:bool=false)->Node3D:
	layout=map_layout
	cell_size=scale_unit
	river_ready=false;river_failure="";ground_height_misses=0;ground_vertices.clear()
	if not river.prepare(layout,cell_size,sight_cells) or river_static_fields.size()!=5*layout.player_count:
		river_failure="actual River surface "+river.failure
		return Node3D.new()
	civic_landscape_enabled=false;civic_atlas=null;civic_grass=null;civic_earth=null
	if civic_landscape and layout.profile_id in ["spacious","stronghold"]:
		civic_grass=load("res://art/civic/civic_grass.png") as Texture2D
		civic_earth=load("res://art/civic/civic_earth.png") as Texture2D
		if civic_grass!=null and civic_earth!=null:
			civic_atlas=RegionalAtlas.new()
			civic_atlas.river_static_fields=river_static_fields.duplicate(true)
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
	var ground:=root.get_node_or_null("ContinuousLandscape") as MeshInstance3D
	if ground==null or ground.mesh==null:
		river_failure="actual original ground mesh missing";return root
	ground_vertices=ground.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	if ground_vertices.size()!=1+ANGLES*RINGS:
		river_failure="actual original radial vertex topology";return root
	_create_water(root)
	_create_scatter(root)
	if not civic_landscape_enabled or not realm_meadow_photo_enabled or (mature_roads and not mature_roads_enabled):
		river_failure="actual River reflected civic/meadow/road gate";return root
	if not river.mount(root,ground_height_at) or ground_height_misses!=0:
		river_failure="actual channel ground boundary sampling "+river.failure+" misses "+str(ground_height_misses);return root
	river_ready=true
	return root


func _material(is_water:bool=false,decor:bool=false)->ShaderMaterial:
	var surface:=super._material(is_water,decor)
	if is_water or decor:return surface
	var values:Dictionary={}
	for item:Dictionary in surface.shader.get_shader_uniform_list():
		var key:String=item.name
		var value:Variant=surface.get_shader_parameter(key)
		if value!=null:values[key]=value
	surface.shader=RiverGround
	for key:String in values:surface.set_shader_parameter(key,values[key])
	surface.set_shader_parameter("river_authority",river.authority)
	return surface
func _actual_vertex(row:int,angle:int)->Vector3:
	return ground_vertices[0] if row==0 else ground_vertices[1+(row-1)*ANGLES+posmod(angle,ANGLES)]
func _triangle_height(p:Vector2,a:Vector3,b:Vector3,c:Vector3)->Variant:
	var u:=Vector2(b.x-a.x,b.z-a.z);var v:=Vector2(c.x-a.x,c.z-a.z);var q:=p-Vector2(a.x,a.z)
	var det:=u.cross(v)
	if absf(det)<1.e-10:return null
	var x:=q.cross(v)/det;var y:=u.cross(q)/det
	if x<-.00001 or y<-.00001 or x+y>1.00001:return null
	return a.y+x*(b.y-a.y)+y*(c.y-a.y)
func ground_height_at(p:Vector2)->float:
	# Actual generated indexed radial mesh barycentric lookup. No procedural
	# height approximation, no lowering unrelated walkable terrain.
	if ground_vertices.is_empty():ground_height_misses+=1;return 0.
	if p.length_squared()<1.e-12:return ground_vertices[0].y
	var a:=posmod(floori(fposmod(p.angle(),TAU)*ANGLES/TAU),ANGLES)
	for angle in [a,posmod(a-1,ANGLES),posmod(a+1,ANGLES)]:
		var j:=posmod(angle+1,ANGLES)
		var va3:=_actual_vertex(RINGS,angle);var vb3:=_actual_vertex(RINGS,j)
		var va:=Vector2(va3.x,va3.z);var vb:=Vector2(vb3.x,vb3.z);var det:=va.cross(vb)
		if absf(det)<1.e-10:continue
		var t:float=p.cross(vb)/det+va.cross(p)/det
		var row:=clampi(floori(t*RINGS),0,RINGS-1)
		for r in [row,row-1,row+1]:
			if r<0 or r>=RINGS:continue
			var first:=_actual_vertex(r,angle);var second:=_actual_vertex(r+1,angle);var third:=_actual_vertex(r,j)
			var h:Variant=_triangle_height(p,first,second,_actual_vertex(1,j) if r==0 else third)
			if h!=null:return h
			if r>0:
				h=_triangle_height(p,third,second,_actual_vertex(r+1,j))
				if h!=null:return h
	ground_height_misses+=1
	return 0.
