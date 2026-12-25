extends "res://frontier_team_terrain.gd"
## Exact inherited terrain and material helpers; replace only scoped atlas factory.
const RegionalAtlas=preload("res://frontier_v13_high_marches_frontier_settlement_product_civic_atlas.gd")
func build(map_layout,scale_unit:float,sight_cells:Texture2D=null,civic_landscape:bool=false,civic_soft_fog:bool=false,realm_atmosphere:bool=false,realm_meadow_photo:bool=false,mature_roads:bool=false,town_court:bool=false,paid_court:bool=false,worn_route_profile:bool=false)->Node3D:
	layout=map_layout
	cell_size=scale_unit
	civic_landscape_enabled=false;civic_atlas=null;civic_grass=null;civic_earth=null
	if civic_landscape and layout.profile_id in ["spacious","stronghold"]:
		civic_grass=load("res://art/civic/civic_grass.png") as Texture2D
		civic_earth=load("res://art/civic/civic_earth.png") as Texture2D
		if civic_grass!=null and civic_earth!=null:
			civic_atlas=RegionalAtlas.new()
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

