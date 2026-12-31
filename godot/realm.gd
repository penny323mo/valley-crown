extends Node3D
const Village=preload("res://frontier_village.gd")
var village=Village.new()
const FrontierFlora=preload("res://frontier_flora.gd")
var flora=FrontierFlora.new()
const FrontierLocale=preload("res://frontier_locale.gd")
var locale=FrontierLocale.new()
const Match=preload("res://skirmish.gd")
const Settlement=preload("res://frontier_settlement.gd")
const FrontierArt=preload("res://frontier_art.gd")
const Rigs=preload("res://frontier_units.gd")
const Mobile=preload("res://frontier_mobile.gd")
const BridgeArt=preload("res://frontier_bridge.gd")
const FordWatch=preload("res://frontier_ford_watch.gd")
const FordArt=preload("res://frontier_ford.gd")
const Overview=preload("res://frontier_overview.gd")
const Scout=preload("res://frontier_scout.gd")
const Grid=preload("res://frontier_grid.gd")
const Construction=preload("res://front_construction.gd")
const Labor=preload("res://frontier_labor.gd")
const Footprints=preload("res://frontier_realm_footprints.gd")
const MATCH_LIMIT=720.0
const DRAW=2
const BUILD={
	"cottage":{"name":"民居","cost":45,"seconds":14.0,"radius":1.65},
	"barracks":{"name":"兵營","cost":70,"seconds":19.0,"radius":1.94},
	"stable":{"name":"馬廄","cost":84,"seconds":23.0,"radius":2.0}
}
const FORT_FILE="res://art/fort/fort.gltf"
const BattleFX=preload("res://frontier_battle_fx.gd")
const TERRAIN=preload("res://realm_terrain.gdshader")
const PALETTE=[Color("#507c84"),Color("#963f33")]
const IVORY=Color("#ded3b6")
const MUTED=Color("#a49f8a")
const GOLD=Color("#c8a66d")
var m=Match.new()
var route_grid=Grid.new(true)
var scout=Scout.new()
var fog_layer:MeshInstance3D
var map_props:Array=[]
var site_props:Array=[]
var known_owners=[]
var known_stock=[]
var active_foundations:Array=[]
var art_work=FrontierArt.new()
var settlement=Settlement.new()
var credits_menu:PanelContainer
var resource_views:Array=[]
var labor:RefCounted
var construction:RefCounted
var labor_views:Dictionary={}
var fort_pieces:Dictionary={}
var route_line:MeshInstance3D
var battle_fx:Node3D
var rng=RandomNumberGenerator.new()
var camera:Camera3D
var canvas:CanvasLayer
var title:Label
var treasury:Label
var objective:Label
var focus:Label
var feedback:Label
var start_menu:PanelContainer
var results_menu:PanelContainer
var results_title:Label
var results_reason:Label
var results_stats:Label
var results_labor:Label
var realm_faction="wardens"
var world_units:Node3D
var buildings:Node3D
var tags:Array[Label]=[]
var ford_tag:Label
var unit_views:Dictionary={}
var selected:Array=[]
var selected_workers:Array=[]
var cottages=[]
var construction_footprints:Array=[]
var facilities:Dictionary={}
var enemy_facilities:Dictionary={}
var next_enemy_foundation=0.2
var placement_kind="cottage"
var mobile:Control
var obstacles:Array[Vector3]=[]
var home_wood_anchor:=Vector3.INF
var waterways:Array=[]
var building_jobs:Array=[]
var deployed=false
var placement=false
var building_tags=[]
var selected_site=-1
var acc=0.0
var mat={}
var overview:Overview
var zoom=15.4
var pan=Vector2.ZERO
var pointer_start=Vector2.INF
var box:ReferenceRect
var hint="選擇陣營，部署部隊。"
var extra_workers=0

func _ready():
	rng.seed=883
	load_fort_parts()
	light_world()
	landscape()
	battle_fx=BattleFX.new();add_child(battle_fx)
	fog_layer=scout.overlay(self);fog_layer.hide()
	make_hud()
	refresh_hud()

func load_fort_parts():
	if not ResourceLoader.exists(FORT_FILE):return
	var packed=load(FORT_FILE) as PackedScene
	if packed==null:return
	var obj=packed.instantiate()
	for node in obj.get_children():
		if node is MeshInstance3D:
			fort_pieces[String(node.name)]={"mesh":node.mesh,"basis":node.transform.basis}
	obj.free()
func fort_piece(parent:Node3D,key:String,p:Vector3,angle:float,scale_vec:Vector3):
	var n=MeshInstance3D.new()
	n.mesh=fort_pieces[key].mesh
	var mode=OS.get_environment("VC_FORT_PROBE")
	if mode!="raw":
		for j in n.mesh.get_surface_count():
			n.set_surface_override_material(j,art_work.calm_scan(n.mesh.surface_get_material(j),mode))
	n.transform=Transform3D(Basis(Vector3.UP,angle)*Basis.from_scale(scale_vec)*fort_pieces[key].basis,p)
	parent.add_child(n)

func light_world():
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR;env.background_color=Color("#090b0d")
	env.fog_sky_affect=0.0
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.ambient_light_color=Color("#c1cbc9");env.ambient_light_energy=0.44
	env.fog_enabled=true;env.fog_light_color=Color("#99a99f");env.fog_density=0.003
	var we=WorldEnvironment.new();we.environment=env;add_child(we)
	var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-53,-32,0);sun.light_color=Color("#ffe7c7");sun.light_energy=1.02;sun.shadow_enabled=true
	sun.directional_shadow_max_distance=43.0;add_child(sun)
	camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=zoom
	camera.current=true;add_child(camera);frame_camera()

func frame_camera():
	var center=Vector3(pan.x,0,pan.y)
	camera.position=center+Vector3(0,16.2,18.0);camera.look_at(center)
	refresh_map_camera()

func refresh_map_camera():
	if not is_instance_valid(overview):return
	var vr=get_viewport().get_visible_rect()
	var a=position_from_pixel(vr.position)
	var b=position_from_pixel(vr.end)
	if a!=null and b!=null:
		var lo=board(a);var hi=board(b)
		overview.mark_camera(Rect2(lo,hi-lo).abs())

func map_recenter(point:Vector2):
	if not overview.visible or not point.is_finite():return
	var center=field(point)
	pan=Vector2(center.x,center.z).clamp(Vector2(-10,-7),Vector2(10,7))
	frame_camera()

func field(v:Vector2)->Vector3:return Vector3((v.x-480.0)/33.0,0,(v.y-255.0)/33.0)
func board(v:Vector3)->Vector2:return Vector2(v.x*33+480,v.z*33+255)

func material(hex:String)->StandardMaterial3D:
	if mat.has(hex):return mat[hex]
	var out=StandardMaterial3D.new();out.albedo_color=Color(hex);out.roughness=0.94;mat[hex]=out
	return out

func mesh(parent:Node3D,shape:Mesh,p:Vector3,color:String)->MeshInstance3D:
	var n=MeshInstance3D.new();n.mesh=shape;n.material_override=material(color)
	n.position=p;parent.add_child(n);return n

func block(parent:Node3D,p:Vector3,sz:Vector3,color:String)->MeshInstance3D:
	var shape=BoxMesh.new();shape.size=sz;return mesh(parent,shape,p,color)
func pillar(parent:Node3D,p:Vector3,r:float,h:float,color:String,top_ratio:float=1.0,sides:int=8)->MeshInstance3D:
	var shape=CylinderMesh.new();shape.top_radius=r*top_ratio;shape.bottom_radius=r;shape.height=h;shape.radial_segments=sides
	return mesh(parent,shape,p,color)

func roof(parent:Node3D,p:Vector3,w:float,d:float,h:float,color:String):
	var slope=atan2(h,w*0.5)
	for side in [-1,1]:
		var n=block(parent,p+Vector3(side*w*0.25,h*0.5,0),Vector3(sqrt(w*w*0.25+h*h)+0.08,0.12,d),color)
		n.rotation.z=-side*slope
		for i in range(8):
			var bat=block(parent,p+Vector3(side*w*0.245,h*0.5+0.068,-d*0.43+i*d*0.12),Vector3(sqrt(w*w*0.25+h*h),0.026,0.039),"#3d3931" if color=="#473f35" else "#643c2d")
			bat.rotation.z=-side*slope

func cottage(p:Vector3,parent:Node3D,tiled:bool=false,register:bool=true):
	if register:obstacles.append(p)
	if settlement.build(parent,p,"cottage",1 if tiled else 0)==null:
		art_work.structure(self,parent,p,"cottage",1 if tiled else 0)

const WatchGuardHall=preload("res://frontier_barracks.gd")
func production_building(kind:String,p:Vector3,parent:Node3D,team:int):
	if kind=="barracks" and m.sides[team].faction=="wardens":
		WatchGuardHall.new().place(parent,p,PALETTE[team])
		return
	var n=settlement.build(parent,p,kind,team)
	if n==null:art_work.structure(self,parent,p,kind,team);return
	var banner=PALETTE[team].to_html(false)
	pillar(n,Vector3(0.82,0.95,0.79),0.024,1.84,"#493829")
	block(n,Vector3(1.00,1.63,0.78),Vector3(0.37,0.28,0.021),banner)

func keep(at:Vector3,team:int):
	var n=Node3D.new();n.position=at;buildings.add_child(n)
	if team==0 and village.watch_compound(self,n):return
	if fort_pieces.has("wall_thin_gate_01") and fort_pieces.has("tower_round"):
		fort_piece(n,"wall_thin_gate_01",Vector3(-1.12,0,0.84),PI/2,Vector3(0.26,0.19,0.30))
		for x in [-1.28,1.28]:
			fort_piece(n,"tower_round",Vector3(x,0,0.38),0.3*team,Vector3(0.095,0.17,0.095))
		fort_piece(n,"wall_thin_straight_01",Vector3(-1.03,0,-1.1),PI/2,Vector3(0.21,0.13,0.14))
		if team==0:fort_piece(n,"wall_stairs_straight_01",Vector3(-0.33,0,-1.17),0,Vector3(0.14,0.13,0.093))
		else:fort_piece(n,"wall_thick_straight_01",Vector3(1.17,0,-0.96),0,Vector3(0.18,0.15,0.102))
		var pole=PALETTE[team].to_html(false)
		pillar(n,Vector3(0.82,2.28,0.45),0.031,1.00,"#56472d")
		block(n,Vector3(1.07,2.60,0.45),Vector3(0.49,0.35,0.03),pole)
		return
	block(n,Vector3(0,0.12,0),Vector3(2.86,0.24,2.14),"#776b58")
	block(n,Vector3(0,0.9,0),Vector3(2.31,1.67,1.65),"#aaa08a")
	for y in [0.28,0.58,0.88,1.18,1.48]:
		for i in range(5):
			var x=-0.91+0.46*i+(0.11 if int(y*10)%2 else 0.0)
			block(n,Vector3(x,y,0.832),Vector3(0.38,0.105,0.028),["#928670","#b6aa91","#a19783"][rng.randi_range(0,2)])
	for x in [-1.13,1.13]:
		pillar(n,Vector3(x,0.92,0.62),0.44,1.84,"#938876")
		pillar(n,Vector3(x,1.86,0.62),0.50,0.18,"#6b6250")
		for i in 6:
			var a=TAU*i/6
			block(n,Vector3(x+cos(a)*0.41,2.02,0.62+sin(a)*0.41),Vector3(0.19,0.28,0.19),"#a4977d")
	block(n,Vector3(0,0.49,0.875),Vector3(0.49,0.92,0.085),"#3b3024")
	roof(n,Vector3(0,1.73,-0.13),2.48,1.79,0.83,"#473f35" if team==0 else "#754a39")
	var flag=PALETTE[team].to_html(false);pillar(n,Vector3(0.66,2.80,0.12),0.03,1.24,"#56472d")
	block(n,Vector3(0.87,3.19,0.13),Vector3(0.43,0.28,0.035),flag)

func tree(p:Vector3):
	obstacles.append(p)
	var visual=flora.tree(self,p)
	if visual==null:visual=art_work.woodland(self,p)
	map_props.append({"visual":visual,"point":board(p)})

func resource_layout():
	var guide=Labor.new(m,route_grid)
	for site in Match.SITES.size():
		var pockets=[]
		for kind in 3:
			var team=1 if site in [3,4] else 0
			var pt=field(guide.gathering_point(team,site,kind))
			# A captured outpost uses the same spot for either owner.
			var obj=art_work.resource(self,buildings,pt,kind,Match.STOCK[site][kind])
			pockets.append(obj)
			# Keep the player's starting grove distinguishable from permanent
			# trees, stores and other deposits when validating a building plot.
			if site==0 and kind==1:home_wood_anchor=pt
			else:obstacles.append(pt)
		resource_views.append(pockets)
func reserved_home_meadow(p:Vector2)->bool:
	# Keep two broad shoulders off each home road free of blocking forest.
	# Resource deposits, keep, workshops and ford remain at their old anchors.
	for home in [0,4]:
		var inward:float=1.0 if home==0 else -1.0
		for flank in [-1.0,1.0]:
			var center:Vector2=Match.SITES[home]+Vector2(inward*95.0,flank*116.0)
			var rel:Vector2=(p-center)/Vector2(107.0,77.0)
			if rel.length_squared()<1.0:return true
	return false

func landscape():
	buildings=Node3D.new();add_child(buildings)
	world_units=Node3D.new();add_child(world_units)
	route_line=MeshInstance3D.new();route_line.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;add_child(route_line)
	var soil=ShaderMaterial.new();soil.shader=TERRAIN
	var detail=flora.ground()
	if detail:
		soil.set_shader_parameter("forest_floor",detail)
		soil.set_shader_parameter("has_forest_floor",true)
	var ground=block(self,Vector3(0,-0.25,0),Vector3(33,0.50,22),"#676a4c")
	ground.material_override=soil
	var bends=[Vector3(-1.0,0,-11),Vector3(0.1,0,-7),Vector3(-1.0,0,-3),Vector3(0.25,0,1),Vector3(1.0,0,3.8),Vector3(0.5,0,7),Vector3(2.9,0,11)]
	for i in range(bends.size()-1):
		waterways.append([bends[i],bends[i+1]])
	art_work.ribbon(self,bends,2.10,0.033,1)
	var road=[field(Match.SITES[0]),Vector3(-7,0,1),Vector3(-4,0,2.4),Vector3(-1.5,0,3.44),Vector3(2.2,0,3.45),Vector3(6,0,1.6),field(Match.SITES[4])]
	art_work.ribbon(self,road,1.03,0.028,0)
	var bridge=BridgeArt.new().make();add_child(bridge)
	map_props.append({"visual":bridge,"point":Match.SITES[2]})
	var shallow=FordArt.new().make(field(Grid.FORD));add_child(shallow)
	var ford_watch=FordWatch.new().make();shallow.add_child(ford_watch)
	# Preserve later forest and boulder positions from the old ford fixture.
	for i in 51:rng.randf()
	map_props.append({"visual":shallow,"point":Grid.FORD})
	# Child inherits the ford gate; its raised silhouette must also be
	# withheld until its own ground position is explored.
	map_props.append({"visual":ford_watch,"point":board(ford_watch.global_position)})
	for i in 126:
		var x=rng.randf_range(-15.7,15.7);var z=rng.randf_range(-10,10)
		if (absf(x)>12.1 or absf(z)>5.1 or (absf(x)>4.1 and z<-2.2)) and Match.SITES.all(func(v):return field(v).distance_to(Vector3(x,0,z))>1.7):
			if not reserved_home_meadow(board(Vector3(x,0,z))):tree(Vector3(x,0,z))
	for i in 39:
		var x=rng.randf_range(-15,15);var z=rng.randf_range(-9,9)
		if absf(x)>13 or absf(z)>6:
			var radius=rng.randf_range(0.28,0.68)
			var height=rng.randf_range(0.37,0.85)
			var yaw=rng.randf_range(0,TAU)
			if reserved_home_meadow(board(Vector3(x,0,z))):continue
			var rock=flora.boulder(self,Vector3(x,0,z),2.0*radius,i)
			if rock==null:
				rock=pillar(self,Vector3(x,0.11,z),radius,height,"#77796d",0.52,6)
				rock.rotation.y=yaw
			map_props.append({"visual":rock,"point":board(rock.position)})
	for i in Match.SITES.size():
		var p=field(Match.SITES[i]);var pre=buildings.get_child_count()
		art_work.yard(self,p,i)
		if i in [0,4]:
			keep(p,i/4)
			if i==0:village.stage_village(self,p)
			else:
				cottage(p+Vector3(-1.8,0,1.35),buildings,true)
				cottage(p+Vector3(1.7,0,-1.25),buildings,true)
				var stores=settlement.build(buildings,p+Vector3(-0.50,0,1.77),"storehouse",1)
				if stores!=null:obstacles.append(stores.position)
		else:
			for j in 5:
				var at=p+Vector3(-0.78+0.36*j,0.19,0.23+(j%2)*0.22)
				pillar(buildings,at,0.17,0.31,"#837d67",0.71,6)
			pillar(buildings,p+Vector3(-0.43,0.51,-0.39),0.039,1.05,"#594935")
			block(buildings,p+Vector3(-0.19,0.86,-0.39),Vector3(0.48,0.20,0.035),"#a28860")
		site_props.append(buildings.get_children().slice(pre))
	resource_layout()

func span(a:Vector3,b:Vector3,w:float,y:float,color:String):
	var seg=block(self,(a+b)*0.5+Vector3(0,y,0),Vector3(w,0.021,a.distance_to(b)+0.35),color)
	seg.rotation.y=atan2(b.x-a.x,b.z-a.z)

func panel_style(fill:Color,line:Color=Color("#6d5c42"))->StyleBoxFlat:
	var s=StyleBoxFlat.new();s.bg_color=fill;s.border_color=line
	s.set_border_width_all(1);s.set_corner_radius_all(4)
	s.content_margin_left=13;s.content_margin_right=13;s.content_margin_top=8;s.content_margin_bottom=8
	return s

func plate(parent:Node,p:Vector2,sz:Vector2)->Panel:
	var n=Panel.new();n.position=p;n.size=sz
	n.add_theme_stylebox_override("panel",panel_style(Color("#171d1ce9")))
	parent.add_child(n);return n

func label(parent:Node,value:String,p:Vector2,px:int,color:Color=IVORY)->Label:
	var n=Label.new();n.text=value;locale.label(n,"title" if px>=24 else "body");n.position=p;n.add_theme_font_size_override("font_size",px);n.modulate=color;n.mouse_filter=Control.MOUSE_FILTER_IGNORE;parent.add_child(n)
	return n

func button(parent:Node,value:String,p:Vector2,sz:Vector2,action:Callable)->Button:
	var b=Button.new();b.position=p;b.custom_minimum_size=sz;b.text=value;locale.button(b);b.add_theme_font_size_override("font_size",14)
	for k in ["normal","hover","pressed","focus"]:
		var fill=Color("#33352b") if k=="normal" else Color("#524637")
		b.add_theme_stylebox_override(k,panel_style(fill))
	b.add_theme_color_override("font_color",IVORY);b.pressed.connect(action);parent.add_child(b);return b

var hud_top:Panel
var hud_lower:Panel
var hud_reset:Button
var hud_credits:Button
var command_view:String="build"
var selection_context:String=""
var command_tabs:Dictionary={}
var stop_placement:Button
var placement_plate:Panel
var placement_title:Label
var placement_status:Label

func set_command_view(view:String):
	command_view=view
	mobile.set_command_view(view)
	for key in command_tabs:
		command_tabs[key].set_pressed_no_signal(key==view)

func cancel_construction_preview():
	if not placement:return
	placement=false
	placement_kind="cottage"
	hint="已取消選址。"
	refresh_hud()

func layout_hud():
	var frame=get_viewport().get_visible_rect().size
	hud_top.size.x=frame.x-36.0
	hud_lower.position.y=frame.y-133.0
	hud_lower.size.x=frame.x-34.0
	feedback.size.x=maxf(0.0,hud_lower.size.x-30.0)
	placement_plate.position.y=frame.y-93.0
	hud_reset.position.x=hud_top.size.x-23.0-hud_reset.size.x
	hud_credits.position.x=hud_reset.position.x-11.0-hud_credits.size.x
	overview.anchor(frame)
	refresh_map_camera()
	for panel in [start_menu,results_menu,credits_menu]:
		panel.position.x=roundf((frame.x-panel.size.x)*0.5)

func make_hud():
	canvas=CanvasLayer.new();add_child(canvas)
	var top=plate(canvas,Vector2(18,14),Vector2(924,55))
	hud_top=top
	title=label(top,"霧谷王旗　／　雙旗渡口",Vector2(14,7),15,GOLD)
	treasury=label(top,"",Vector2(260,15),16)
	var mission=plate(canvas,Vector2(18,77),Vector2(582,36))
	mission.mouse_filter=Control.MOUSE_FILTER_IGNORE
	objective=label(mission,"",Vector2(12,6),14)
	objective.add_theme_color_override("font_outline_color",Color("#1c251f"))
	objective.add_theme_constant_override("outline_size",7)
	var lower=plate(canvas,Vector2(17,407),Vector2(926,120))
	hud_lower=lower
	focus=label(lower,"",Vector2(15,2),14,GOLD)
	feedback=label(lower,"",Vector2(15,24),15)
	feedback.size.x=890
	feedback.clip_text=true
	mobile=Mobile.new();canvas.add_child(mobile)
	mobile.world_tap.connect(world_tap)
	mobile.world_box.connect(world_box)
	mobile.camera_gesture.connect(camera_gesture)
	mobile.action_requested.connect(dock_action)
	var entries=[]
	for item in [["spear","長矛兵","spearman"],["bow","弓兵","archer"],["horse","騎兵","cavalry"],["cottage","民居","house"],["barracks","兵營","barracks"],["stable","馬廄","stable"],["camp","佔據點",""],["age","升時代",""],["labor_food","採糧",""],["labor_wood","伐木",""],["labor_iron","採鐵",""]]:
		entries.append({"id":item[0],"label":item[1],"icon":null if item[2]=="" else load("res://ui/"+item[2]+".svg"),"hint":item[1]})
	mobile.install_actions(entries)
	for action in mobile.actions:
		var b:Button=mobile.actions[action]
		b.set_meta("qa_action",action)
		locale.button(b)
		b.add_theme_font_size_override("font_size",12)
		b.add_theme_stylebox_override("normal",panel_style(Color("#2b3029"),Color("#635943")))
		b.add_theme_stylebox_override("pressed",panel_style(Color("#524332"),GOLD))
	for i in 3:
		var mode:String=["build","army","labor"][i]
		var name_text:String=["建設","軍務","勞力"][i]
		var tab=button(lower,name_text,Vector2(15+i*82,53),Vector2(76,75),func():set_command_view(mode))
		tab.toggle_mode=true
		tab.set_meta("qa_action","tab_"+mode)
		command_tabs[mode]=tab
	placement_plate=plate(canvas,Vector2(17,447),Vector2(474,83))
	placement_plate.mouse_filter=Control.MOUSE_FILTER_IGNORE
	stop_placement=button(placement_plate,"取消選址",Vector2(4,4),Vector2(112,75),cancel_construction_preview)
	stop_placement.set_meta("qa_action","cancel_build")
	placement_title=label(placement_plate,"",Vector2(130,14),18,GOLD)
	placement_status=label(placement_plate,"",Vector2(130,44),15,IVORY)
	placement_status.size.x=328
	placement_status.clip_text=true
	placement_plate.hide()
	for kind in BUILD:
		var afford:Button=mobile.actions[kind]
		afford.text="%s  %d" % [BUILD[kind].name,BUILD[kind].cost]
		afford.tooltip_text="木材 %d，施工 %d 秒" % [BUILD[kind].cost,BUILD[kind].seconds]
	set_command_view("build")
	var reset=button(top,"戰役簡報",Vector2(790,7),Vector2(111,40),show_briefing)
	reset.tooltip_text="返回陣營選擇"
	hud_reset=reset
	for i in Match.SITES.size():
		var node=label(canvas,FrontierLocale.LOCATIONS[i],Vector2.ZERO,12)
		node.add_theme_color_override("font_outline_color",Color("#20261d"));node.add_theme_constant_override("outline_size",6)
		tags.append(node)
	ford_tag=label(canvas,"北面淺灘",Vector2.ZERO,12)
	ford_tag.add_theme_constant_override("outline_size",5)
	box=ReferenceRect.new();box.mouse_filter=Control.MOUSE_FILTER_IGNORE;box.editor_only=false;box.border_color=GOLD;canvas.add_child(box);box.hide()
	overview=Overview.new();overview.name="TacticalOverview";canvas.add_child(overview)
	overview.setup(scout.picture,route_grid,locale,Match.FIELD,"戰術地圖")
	overview.recenter.connect(map_recenter)
	start_menu=PanelContainer.new();start_menu.position=Vector2(190,116);start_menu.size=Vector2(580,293)
	start_menu.add_theme_stylebox_override("panel",panel_style(Color("#17201ff7"),GOLD));canvas.add_child(start_menu)
	var body=Control.new();body.custom_minimum_size=Vector2(554,269);start_menu.add_child(body)
	label(body,"戰役　01　／　渡河爭鋒",Vector2(8,4),12,MUTED)
	label(body,"雙旗渡口",Vector2(8,21),32,GOLD)
	label(body,"橋樑或北面淺灘。先探索，再決定從哪邊渡河。",Vector2(8,66),16)
	label(body,"連續守住兩個據點 120 秒，或攻陷敵堡，即可取勝。",Vector2(8,93),15,MUTED)
	var left_column=plate(body,Vector2(8,131),Vector2(260,133));left_column.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var right_column=plate(body,Vector2(284,131),Vector2(260,133));right_column.mouse_filter=Control.MOUSE_FILTER_IGNORE
	label(body,"石衛領",Vector2(22,142),19,GOLD)
	label(body,"灰原騎盟",Vector2(298,142),19,GOLD)
	label(body,"據點較便宜，防禦較強。",Vector2(22,178),14)
	label(body,"初期可建馬廄，據點較昂貴。",Vector2(298,178),14)
	button(body,"帶領石衛領",Vector2(22,215),Vector2(235,43),func():begin("wardens")).set_meta("qa_action","begin_wardens")
	button(body,"帶領灰原騎盟",Vector2(298,215),Vector2(235,43),func():begin("riders")).set_meta("qa_action","begin_riders")
	results_menu=PanelContainer.new()
	results_menu.position=Vector2(219,145);results_menu.size=Vector2(522,259)
	results_menu.add_theme_stylebox_override("panel",panel_style(Color("#17201ffa"),GOLD))
	canvas.add_child(results_menu)
	var result_body=Control.new();result_body.custom_minimum_size=Vector2(496,238);results_menu.add_child(result_body)
	results_title=label(result_body,"",Vector2(8,3),28,GOLD)
	results_reason=label(result_body,"",Vector2(8,50),16)
	results_stats=label(result_body,"",Vector2(8,92),15)
	results_labor=label(result_body,"",Vector2(8,120),15,MUTED)
	button(result_body,"再戰一場",Vector2(8,168),Vector2(220,48),func():begin(realm_faction))
	button(result_body,"更換陣營",Vector2(253,168),Vector2(226,48),show_briefing)
	results_menu.hide()
	hud_credits=button(top,"製作名單",Vector2(675,7),Vector2(104,40),func():credits_menu.visible=not credits_menu.visible)
	credits_menu=PanelContainer.new();credits_menu.position=Vector2(174,136)
	credits_menu.add_theme_stylebox_override("panel",panel_style(Color("#17201ffa"),GOLD))
	canvas.add_child(credits_menu)
	var credits=Control.new();credits.custom_minimum_size=Vector2(585,257);credits_menu.add_child(credits)
	label(credits,"美術與素材",Vector2(9,6),26,GOLD)
	label(credits,"民居：Mint，CC0。",Vector2(9,56),15)
	label(credits,"茅屋、兵營、馬廄、糧倉：Vinish.Dev，CC BY 4.0。",Vector2(9,84),15)
	label(credits,"原作資料：vinish.dev/free-3d-models/medieval-village",Vector2(9,114),14)
	label(credits,"城防構件：Rico Cilliers / Poly Haven，CC0。",Vector2(9,144),14)
	label(credits,"改動：比例、方向、材質與用途。完整授權見專案。",Vector2(9,174),14,MUTED)
	button(credits,"返回",Vector2(9,209),Vector2(103,39),func():credits_menu.hide())
	credits_menu.hide()
	get_viewport().size_changed.connect(layout_hud)
	layout_hud.call_deferred()

func show_briefing():
	overview.set_active(false)
	results_menu.hide();deployed=false;mobile.reset_gesture();battle_fx.clear();fog_layer.hide();start_menu.show();apply_fog()
	pan=Vector2.ZERO;zoom=15.4;camera.size=zoom;frame_camera()
func begin(key:String):
	overview.reset_input()
	realm_faction=key;results_menu.hide()
	selection_context="";set_command_view("build")
	m=Match.new(key);m.route_grid=route_grid;m.external_labor=true;m.production_gate=production_origin;m.player_can_see=func(point):return scout.state(point)==Scout.VISIBLE
	battle_fx.clear();m.strike_landed.connect(show_strike)
	labor=Labor.new(m,route_grid)
	construction=Construction.new(labor,route_grid);labor.construction=construction.worker_tick
	for worker in labor_views.values():worker.queue_free()
	labor_views.clear()
	route_line.mesh=null
	m.spawn(0,"spear");m.spawn(0,"bow")
	# Form up outside the gate; do not send freshly deployed troops back into the masonry.
	for i in m.troops.size():
		m.troops[i].pos=Match.SITES[0]+Vector2(92,14*(i*2-1))
		m.troops[i].goal=m.troops[i].pos
	for n in building_tags:n.queue_free()
	building_tags.clear();building_jobs.clear();active_foundations.clear();known_owners=[-1,-1,-1,-1,-1];known_stock=Match.STOCK.duplicate(true);facilities.clear();enemy_facilities.clear();next_enemy_foundation=0.2;cottages.clear();construction_footprints.clear();selected.clear();selected_workers.clear();extra_workers=0;selected_site=-1;placement=false
	for n in unit_views.values():n.queue_free()
	unit_views.clear()
	start_menu.hide();deployed=true;mobile.reset_gesture()
	# Start with the home economy and troops in view, not a survey of still-hidden territory.
	pan=Vector2(-5.5,2.4);zoom=12.8;camera.size=zoom;frame_camera()
	scout.reset();fog_layer.show();scan_front(0.0,true)
	hint="選取部隊探索據點，或建民居擴充勞力。";refresh_hud()
func train(kind:String):
	if not deployed or m.winner>=0 or credits_menu.visible:return
	var type="stable" if kind=="horse" else "barracks"
	if not facilities.has(type) or facilities[type].is_empty():
		hint="先建%s，方可訓練%s。" % [BUILD[type].name,FrontierLocale.TROOP[kind]]
		return
	if not m.enqueue(0,kind):
		hint="暫不能訓練：查看資源、時代與列隊。";return
	hint="%s正在訓練%s。" % [BUILD[type].name,FrontierLocale.TROOP[kind]]
func production_origin(team:int,kind:String)->Vector2:
	var type="stable" if kind=="horse" else "barracks"
	var completed=facilities if team==0 else enemy_facilities
	if not completed.has(type) or completed[type].is_empty():return Vector2.INF
	var at:Vector3=completed[type][-1]
	return board(at+Vector3(0,0,1.14))
func advance():
	if not deployed:return
	if not facilities.has("barracks"):hint="先建成兵營，才能進入第二時代。";return
	hint="已進入第二時代。" if m.age_up(0) else "升級需要糧食 65、木材 40、鐵礦 20。"
func capture_camp():
	if deployed:hint="已佔領據點；村民可就地交付喺度採集嘅資源。" if m.expand(0,selected_site) else "點選中立據點；必須有己方部隊在附近且沒有敵軍。"
func to_workers(base:Array):
	if not deployed:return
	var jobs=base.duplicate()
	jobs[jobs.find(jobs.max())]+=extra_workers
	m.sides[0].workers=jobs
	if labor!=null:labor.reset_player_orders()
	hint="已調整村民工作。"
func arm_cottage():
	arm_building("cottage")
func arm_building(kind:String):
	if not deployed or m.winner>=0 or not BUILD.has(kind):return
	if kind=="stable" and m.sides[0].faction!="riders" and m.sides[0].age<2:
		hint="石衛領至第二時代才可建馬廄。";return
	placement=true;placement_kind=kind
	hint="在空地興建%s，需要木材 %d。" % [BUILD[kind].name,BUILD[kind].cost]
func clear_plot(v:Vector3,kind_override:String="",team:int=0)->bool:
	if not Match.FIELD.grow(-24).has_point(board(v)):return false
	var kind:String=placement_kind if kind_override.is_empty() else kind_override
	var radius:float=BUILD[kind].radius
	if Match.SITES.any(func(p):return v.distance_to(field(p))<radius):return false
	if obstacles.any(func(p):return v.distance_to(p)<radius-0.42):return false
	if v.distance_to(home_wood_anchor)<radius-0.42 and not _known_cleared_home_wood(v,team):return false
	if cottages.any(func(p):return v.distance_to(p)<radius+0.32):return false
	if Footprints.conflicts(construction_footprints,v,kind,m.sides[team].faction):return false
	return not waterways.any(func(seg):return Geometry3D.get_closest_point_to_segment(v,seg[0],seg[1]).distance_to(v)<radius)
func _known_cleared_home_wood(plot:Vector3,team:int)->bool:
	# Reuse only the player-owned starting grove after actual empty stock
	# is observed directly. Never use an enemy or last-known fogged value.
	return team==0 and deployed and m.site_state[0].owner==0 \
		and scout.state(Match.SITES[0])==Scout.VISIBLE and scout.state(board(plot))==Scout.VISIBLE \
		and known_stock[0][1]<=0.001 and m.site_state[0].stock[1]<=0.001

func place(v:Vector3):
	var kind=placement_kind
	if kind=="stable" and m.sides[0].faction!="riders" and m.sides[0].age<2:hint="第二時代才可建馬廄。";return
	if not clear_plot(v):hint="此處有地形、樹木或建築阻擋。";return
	var recipe:Dictionary=BUILD[kind]
	if not m.pay(0,[0,recipe.cost,0]):hint="木材不足。";return
	add_foundation(v,kind,0)
	placement=false;placement_kind="cottage"
	hint="%s已放下地基，村民到場後需施工 %d 秒。" % [recipe.name,recipe.seconds]
func add_foundation(v:Vector3,kind:String,team:int):
	var recipe:Dictionary=BUILD[kind]
	var holder=Node3D.new();buildings.add_child(holder);building_tags.append(holder)
	block(holder,v+Vector3(0,0.15,0),Vector3(recipe.radius,0.24,1.03),"#746857")
	cottages.append(v)
	construction_footprints.append_array(Footprints.at(v,kind,m.sides[team].faction))
	building_jobs.append({"holder":holder,"position":v,"kind":kind,"team":team,"remaining":recipe.seconds})
	active_foundations.append({"holder":holder,"point":board(v),"team":team,"seen":team==0})
	apply_fog()
func enemy_economy():
	if not m.ai_enabled or m.now<next_enemy_foundation or m.winner>=0:return
	next_enemy_foundation=m.now+3.0
	var kind="stable" if enemy_facilities.has("barracks") else "barracks"
	if kind=="stable" and m.sides[1].faction!="riders" and m.sides[1].age<2:return
	if enemy_facilities.has(kind) or building_jobs.any(func(j):return j.team==1 and j.kind==kind):return
	for plot in [Vector3(7.9,0,2.5),Vector3(5.5,0,2.5),Vector3(7.5,0,0.5),Vector3(6.5,0,-1.8),Vector3(9.0,0,-2.5)]:
		if clear_plot(plot,kind,1):
			if kind=="stable" and not m.enemy_can_spend([0,BUILD[kind].cost,0],m.enemy_home_defense):return
			if m.pay(1,[0,BUILD[kind].cost,0]):add_foundation(plot,kind,1)
			return
func economy_tick(dt:float):
	enemy_economy()
	if construction!=null:
		construction.bind_jobs(building_jobs,board)
		labor.tick(dt)
	for job in building_jobs:
		if job.remaining<=0.0:
			var kind:String=job.kind
			if kind=="cottage":
				cottage(job.position,job.holder,false,false);extra_workers+=1
				m.sides[0].workers[1]+=1
				hint="民居落成，新村民已加入伐木。"
			else:
				production_building(kind,job.position,job.holder,job.team)
				var completed=facilities if job.team==0 else enemy_facilities
				if not completed.has(kind):completed[kind]=[]
				completed[kind].append(job.position)
				if job.team==0:hint="%s落成，可在此訓練部隊。" % BUILD[kind].name
	building_jobs=building_jobs.filter(func(b):return b.remaining>0.0)
func refresh_hud():
	var s=m.sides[0]
	treasury.text="糧食 %d　 木材 %d　 鐵礦 %d　 ／　 時代 %d" % [s.bank[0],s.bank[1],s.bank[2],s.age]
	var faction=FrontierLocale.HOUSE[m.sides[0].faction]
	var total=0.0 if labor==null else labor.delivered[0]
	var context="build" if not selected_workers.is_empty() else ("army" if not selected.is_empty() else "")
	if context!=selection_context:
		selection_context=context
		if not context.is_empty() and not placement:set_command_view(context)
	if not selected_workers.is_empty():
		var carried:float=0.0
		for worker in labor.units:
			if worker.id in selected_workers:carried+=worker.carry
		focus.text="村民 %d　／　攜帶 %.0f　／　已交付 %d" % [selected_workers.size(),carried,total]
	elif not selected.is_empty():
		focus.text="部隊 %d　／　點地面行軍、點敵人攻擊" % selected.size()
	else:
		focus.text="%s　／　村民 %d　／　已交付 %d" % [faction,5+extra_workers,total]
	var placing:bool=placement and deployed and m.winner<0
	hud_lower.visible=not placing
	mobile.dock.visible=not placing
	placement_plate.visible=placing
	stop_placement.visible=placing
	overview.set_active(deployed and not placing and m.winner<0 and not credits_menu.visible)
	if placing:
		var recipe:Dictionary=BUILD[placement_kind]
		placement_title.text="興建%s　／　木材 %d" % [recipe.name,recipe.cost]
		placement_status.text="點選可建造的空地。" if hint.begins_with("在空地興建") else hint
	for tab in command_tabs.values():tab.disabled=placing or not deployed or m.winner>=0
	var enemy_hp="未偵察"
	if not deployed or scout.state(Match.SITES[4])==Scout.VISIBLE:
		enemy_hp="%d 生命" % maxf(m.sides[1].hp,0)
	var remaining=maxi(0,ceili(MATCH_LIMIT-m.now))
	# The global victory countdown is public. Do not expose which camps the
	# other side holds, their stocks, or the occupants behind fog.
	var contested:bool=deployed and m.territory_hold[1]>0.0
	var hold_status:String="據點計時 %d／%d 秒" % [m.territory_hold[0],Match.HOLD_SECONDS]
	if contested:
		hold_status="敵軍守點　尚餘 %d 秒" % maxi(0,ceili(Match.HOLD_SECONDS-m.territory_hold[1]))
	objective.text="%s　　敵堡 %s　　剩餘 %02d:%02d" % [hold_status,enemy_hp,remaining/60,remaining%60]
	objective.modulate=Color("#ffd18b") if contested else IVORY
	ford_tag.position=camera.unproject_position(field(Grid.FORD)+Vector3(0,0.1,0.62))-Vector2(ford_tag.size.x/2,0)
	ford_tag.visible=not deployed or scout.state(Grid.FORD)!=Scout.UNKNOWN
	var queue_status:Array=m.active_production(0).slice(0,2).map(func(job):return "%s %d秒" % [FrontierLocale.TROOP[job.kind],ceili(job.left)])
	for i in resource_views.size():
		for kind in 3:
			resource_views[i][kind].visible=not deployed or (known_stock[i][kind]>0.1 and scout.state(Match.SITES[i])!=Scout.UNKNOWN)
	feedback.text=(hint if queue_status.is_empty() else "%s　｜　%s" % [hint,"　".join(queue_status)]).left(103)
	if m.winner>=0:feedback.text="和局" if m.winner==DRAW else ("勝利" if m.winner==0 else "戰敗")
	for i in tags.size():
		var position=camera.unproject_position(field(Match.SITES[i])+Vector3(0,0.52,0.9))
		tags[i].position=position-Vector2(tags[i].size.x/2.0,-4)
		tags[i].visible=not deployed or scout.state(Match.SITES[i])!=Scout.UNKNOWN
		var owner=m.site_state[i].owner if not deployed else known_owners[i]
		tags[i].modulate=Color("#fbebcb") if owner<0 else PALETTE[owner].lightened(0.43)

func unit_model(u:Dictionary)->Node3D:
	var visual=Rigs.build(u.kind,u.team,world_units,m.sides[u.team].faction)
	if visual!=null:return visual
	var n=Node3D.new();world_units.add_child(n)
	var color=PALETTE[u.team].to_html(false)
	pillar(n,Vector3(0,0.53,0),0.107,0.44,color,0.75)
	pillar(n,Vector3(0,0.82,0),0.11,0.14,"#898577",0.71)
	for x in [-0.065,0.065]:
		block(n,Vector3(x,0.23,0),Vector3(0.073,0.36,0.08),"#493b2e")
	if u.kind=="spear":
		pillar(n,Vector3(0.145,0.61,0.10),0.021,1.26,"#5e472a")
		block(n,Vector3(-0.145,0.47,0.11),Vector3(0.18,0.32,0.05),color)
	elif u.kind=="bow":
		var b=block(n,Vector3(0.15,0.52,0.11),Vector3(0.035,0.39,0.026),"#87663c");b.rotation.z=0.18
	else:
		block(n,Vector3(0,0.31,0),Vector3(0.34,0.39,0.65),"#5a4232")
		block(n,Vector3(0,0.51,-0.37),Vector3(0.22,0.31,0.23),"#5a4232")
	var mark=pillar(n,Vector3(0,0.029,0),0.30,0.024,"#e8d994",1.0,15);mark.name="Selection";mark.hide()
	return n
func show_strike(attacker:Dictionary,target:Vector2,target_kind:String,_amount:float):
	if not deployed:return
	# Never expose an attacker, tracer or impact through the fog.
	if scout.state(attacker.pos)!=Scout.VISIBLE or scout.state(target)!=Scout.VISIBLE:return
	var striker:Node3D=unit_views.get(attacker.id)
	var toward:Vector2=target-attacker.pos
	if is_instance_valid(striker) and toward.length_squared()>1.0:
		striker.rotation.y=atan2(-toward.x,-toward.y)
	battle_fx.strike(field(attacker.pos),field(target),attacker.kind,target_kind,attacker.team)

func draw_units():
	var live=[]
	for u in m.troops:
		var id=u.id;live.append(id)
		if not unit_views.has(id):unit_views[id]=unit_model(u)
		var n:Node3D=unit_views[id];n.position=field(u.pos)
		Rigs.update_troop(n,u,n.position)
		n.visible=scout.can_show_mobile(u.team,u.pos)
		n.get_node("Selection").visible=id in selected
		var v:Vector2=u.goal-u.pos
		if v.length()>2.0 and u.wait<=0.72:n.rotation.y=atan2(-v.x,-v.y)
	for id in unit_views.keys():
		if id not in live:unit_views[id].queue_free();unit_views.erase(id)
	selected=selected.filter(func(id):return id in live)

func labor_model()->Node3D:
	var n=Node3D.new();world_units.add_child(n)
	pillar(n,Vector3(0,0.43,0),0.112,0.42,"#9a8161",0.68)
	pillar(n,Vector3(0,0.67,0),0.072,0.14,"#ba9165",0.87)
	for x in [-0.055,0.055]:block(n,Vector3(x,0.17,0),Vector3(0.068,0.27,0.07),"#584839")
	var sack=pillar(n,Vector3(0,0.47,0.125),0.12,0.24,"#d4ab62",0.76)
	sack.name="Cargo";return n
func draw_labor():
	if labor==null:return
	var live={}
	for p in labor.units:
		live[p.id]=true
		if not labor_views.has(p.id):
			var visual=Rigs.build("labor",p.team,world_units,m.sides[p.team].faction)
			labor_views[p.id]=visual if visual!=null else labor_model()
		var n:Node3D=labor_views[p.id]
		n.visible=scout.can_show_mobile(p.team,p.pos)
		n.position=field(p.pos)
		Rigs.update_labor(n,p,n.position)
		if n.has_node("Cargo"):n.get_node("Cargo").visible=p.carry>0.0
		if n.has_node("Selection"):n.get_node("Selection").visible=p.id in selected_workers
		if not p.route.is_empty():
			var v:Vector2=p.route[0]-p.pos
			if v.length()>1.5:n.rotation.y=atan2(-v.x,-v.y)
	for id in labor_views.keys():
		if not live.has(id):
			labor_views[id].queue_free()
			labor_views.erase(id)
	selected_workers=selected_workers.filter(func(id):return live.has(id))
func update_route(point:Vector2):
	var starts=m.troops.filter(func(u):return u.team==0 and (selected.is_empty() or u.id in selected))
	if starts.is_empty():return
	var here:Vector3=field(starts[0].pos)+Vector3.UP*0.12
	var mesh_line=ImmediateMesh.new()
	var tint=StandardMaterial3D.new();tint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;tint.albedo_color=GOLD
	mesh_line.surface_begin(Mesh.PRIMITIVE_LINE_STRIP,tint);mesh_line.surface_add_vertex(here)
	for xy in route_grid.route(starts[0].pos,point):mesh_line.surface_add_vertex(field(xy)+Vector3.UP*0.12)
	mesh_line.surface_end();route_line.mesh=mesh_line
func scan_front(dt:float,force:bool=false):
	if not force and scout.elapsed+dt<Scout.TICK:
		scout.elapsed+=dt;return
	var sources=[]
	for i in Match.SITES.size():
		if m.site_state[i].owner==0:sources.append({"pos":Match.SITES[i],"radius":224.0 if i==0 else 119.0})
	for u in m.troops:
		if u.team==0:sources.append({"pos":u.pos,"radius":139.0 if u.kind=="horse" else 112.0})
	if labor!=null:
		for u in labor.units:
			if u.team==0:sources.append({"pos":u.pos,"radius":59.0})
	if scout.step(dt,sources,force):apply_fog()
func apply_fog():
	for prop in map_props:prop.visual.visible=not deployed or scout.state(prop.point)!=Scout.UNKNOWN
	for i in site_props.size():
		var disclose=not deployed or scout.state(Match.SITES[i])!=Scout.UNKNOWN
		for n in site_props[i]:
			n.visible=disclose
		if deployed and scout.state(Match.SITES[i])==Scout.VISIBLE:
			known_owners[i]=m.site_state[i].owner
			known_stock[i]=m.site_state[i].stock.duplicate()
	if deployed:overview.inspect(self)
	for f in active_foundations:
		if scout.state(f.point)==Scout.VISIBLE:f.seen=true
		f.holder.visible=not deployed or f.seen
func check_session_result():
	if m.winner<0 and m.now>=MATCH_LIMIT-0.001:
		var friendly=m.frontier_count(0);var hostile=m.frontier_count(1)
		if friendly==hostile:
			m.winner=DRAW;m.victory_reason="time_draw"
		else:
			m.winner=0 if friendly>hostile else 1;m.victory_reason="time_camps"
	if m.winner<0 or results_menu.visible:return
	mobile.reset_gesture()
	results_title.text="渡口僵持" if m.winner==DRAW else ("奪下渡口" if m.winner==0 else "渡口失利")
	match m.victory_reason:
		"territory":results_reason.text="一方連續守住兩個前線據點達兩分鐘。"
		"keep":results_reason.text="一方的主堡已被攻陷。"
		"time_camps":results_reason.text="時間結束，控制較多據點的一方取勝。"
		_:results_reason.text="時間結束，雙方控制的據點數相同。"
	results_stats.text="據點　我方 %d ／ 敵方 %d　　對戰時間　%02d:%02d" % [m.frontier_count(0),m.frontier_count(1),int(m.now)/60,int(m.now)%60]
	results_labor.text="已交付資源 %d　　已完成軍事建築 %d" % [labor.delivered[0] if labor!=null else 0,facilities.size()]
	battle_fx.clear()
	results_menu.show()
func _process(dt:float):
	if deployed and m.winner<0 and not credits_menu.visible:
		acc=minf(acc+dt,0.25)
		while acc>=0.05:
			m.step(0.05);economy_tick(0.05);check_session_result();acc-=0.05
			if m.winner>=0:acc=0.0;break
		scan_front(dt)
		draw_units();draw_labor()
		battle_fx.advance(dt,func(at:Vector3):return scout.state(board(at))==Scout.VISIBLE)
	refresh_hud()
func position_from_pixel(p:Vector2)->Variant:
	return Plane(Vector3.UP,0).intersects_ray(camera.project_ray_origin(p),camera.project_ray_normal(p))
func dock_action(id:String):
	match id:
		"labor_food":to_workers([4,1,0])
		"labor_wood":to_workers([1,4,0])
		"labor_iron":to_workers([2,0,3])
		"spear","bow","horse":train(id)
		"cottage","barracks","stable":arm_building(id)
		"age":advance()
		"camp":capture_camp()
func camera_gesture(delta:Vector2,ratio:float,center:Vector2):
	var anchored=position_from_pixel(center-delta)
	zoom=clampf(zoom/ratio,8.5,21.0);camera.size=zoom
	var under=position_from_pixel(center)
	if anchored!=null and under!=null:
		pan+=Vector2(anchored.x-under.x,anchored.z-under.z)
		pan=pan.clamp(Vector2(-10,-7),Vector2(10,7))
		frame_camera()
func world_box(bounds:Rect2):
	selected=m.troops.filter(func(u):return u.team==0 and bounds.has_point(camera.unproject_position(field(u.pos)))).map(func(u):return u.id)
	selected_workers=labor.units.filter(func(u):return u.team==0 and bounds.has_point(camera.unproject_position(field(u.pos)))).map(func(u):return u.id)
func pick_combatant(pixel:Vector2,point:Vector2,team:int)->Dictionary:
	# Test the projected character body as well as the old footprint. A high
	# tilt puts the top of the model several tiles away from its ground ray.
	var picked:Dictionary={}
	var best=INF
	for unit in m.troops:
		if unit.team!=team or unit.hp<=0.0:continue
		if team!=0 and scout.state(unit.pos)!=Scout.VISIBLE:continue
		var ground=field(unit.pos)
		var feet=camera.unproject_position(ground)
		var height=1.66 if unit.kind=="horse" else 1.22
		var crown=camera.unproject_position(ground+Vector3.UP*height)
		var body=Geometry2D.get_closest_point_to_segment(pixel,feet,crown)
		var reach=clampf(feet.distance_to(crown)*0.19,5.0,12.0)
		var body_distance=pixel.distance_to(body)/reach
		var foot_distance=unit.pos.distance_to(point)/(17.0 if team==0 else 20.0)
		var score=minf(body_distance,foot_distance)
		if score<=1.0 and score<best:
			picked=unit
			best=score
	return picked

func world_tap(pixel:Vector2):
	var world=position_from_pixel(pixel)
	if world==null:return
	var point=board(world)
	if not Match.FIELD.has_point(point):
		hint="已到達地圖邊界。"
		return
	if placement:
		if scout.state(point)==Scout.UNKNOWN:hint="先派兵探索，再在此興建。"
		else:place(world)
		return
	if not selected.is_empty():
		var foe=pick_combatant(pixel,point,1)
		if not foe.is_empty() and m.focus_enemy(0,selected,foe.id):
			hint="已下令攻擊目標敵軍。";return
		if point.distance_to(Grid.FORD)<48 and scout.state(Grid.FORD)>Scout.UNKNOWN:
			update_route(point);m.order(0,point,selected)
			hint="由北面淺灘渡河，步兵涉水較慢。";return
	var own=pick_combatant(pixel,point,0)
	if not own.is_empty():
		selected=[own.id];selected_workers.clear()
		hint="點地面行軍，或點敵軍直接攻擊。"
		return
	if not selected_workers.is_empty():
		for site in Match.SITES.size():
			if m.site_state[site].owner!=0 or scout.state(Match.SITES[site])!=Scout.VISIBLE:continue
			for kind in 3:
				if labor.gathering_point(0,site,kind).distance_to(point)>19.0:continue
				var n:int=labor.assign(selected_workers,kind,site)
				if n>0:hint="已派 %d 名村民到此採集%s。" % [n,["糧食","木材","鐵礦"][kind]]
				else:hint="此處資源已耗盡。"
				return
	var workers=labor.units.filter(func(u):return u.team==0 and u.pos.distance_to(point)<15.0)
	if not workers.is_empty():
		selected_workers=[workers[0].id];selected.clear()
		hint="點空地移動村民，或點資源採集。"
		return
	if not selected_workers.is_empty() and selected.is_empty():
		var moved=labor.relocate(selected_workers,point)
		hint="已派 %d 名村民前往此處待命。" % moved if moved>0 else "村民不能前往此處。"
		return
	selected_site=-1
	for i in range(1,4):
		if Match.SITES[i].distance_to(point)<48 and scout.state(Match.SITES[i])!=Scout.UNKNOWN:selected_site=i
	if selected.is_empty():
		hint="已選取前線據點。" if selected_site>=0 else "先選取部隊，再下達命令。"
		return
	update_route(point)
	m.order(0,point,selected)
	hint="部隊正前往指定位置。" if selected_site<0 else "已選取前線據點。"
func _input(e:InputEvent):
	if not deployed or m.winner>=0:return
	if not mobile.fingers.is_empty() and (e is InputEventScreenTouch or e is InputEventScreenDrag):
		if mobile.feed_touch(e):get_viewport().set_input_as_handled()
		return
	if not pointer_start.is_finite() and overview.feed_input(e):
		get_viewport().set_input_as_handled()
func _unhandled_input(e:InputEvent):
	if not deployed or m.winner>=0 or credits_menu.visible:return
	if mobile.feed_touch(e):get_viewport().set_input_as_handled();return
	if e.device==InputEvent.DEVICE_ID_EMULATION:return
	if e is InputEventMouseMotion and pointer_start.is_finite():
		var region=Rect2(pointer_start,e.position-pointer_start).abs()
		box.position=region.position;box.size=region.size;box.visible=region.size.length()>14.0
	if not e is InputEventMouseButton:return
	if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		camera_gesture(Vector2.ZERO,1.07 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 0.935,e.position);return
	if e.button_index!=MOUSE_BUTTON_LEFT:return
	if e.pressed:pointer_start=e.position;return
	if not pointer_start.is_finite():return
	var bounds=Rect2(pointer_start,e.position-pointer_start).abs();pointer_start=Vector2.INF;box.hide()
	if bounds.size.length()>14.0:world_box(bounds)
	else:world_tap(e.position)
