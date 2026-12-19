extends Node3D
const Match=preload("res://skirmish.gd")
const Grid=preload("res://frontier_grid.gd")
const Labor=preload("res://frontier_labor.gd")
const FORT_FILE="res://art/fort/fort.gltf"
const TERRAIN=preload("res://realm_terrain.gdshader")
const PALETTE=[Color("#507c84"),Color("#963f33")]
const IVORY=Color("#ded3b6")
const MUTED=Color("#a49f8a")
const GOLD=Color("#c8a66d")
var m=Match.new()
var route_grid=Grid.new()
var labor:RefCounted
var labor_views:Array[Node3D]=[]
var fort_pieces:Dictionary={}
var route_line:MeshInstance3D
var rng=RandomNumberGenerator.new()
var camera:Camera3D
var canvas:CanvasLayer
var title:Label
var treasury:Label
var objective:Label
var focus:Label
var feedback:Label
var start_menu:PanelContainer
var world_units:Node3D
var buildings:Node3D
var domain:Array[MeshInstance3D]=[]
var tags:Array[Label]=[]
var unit_views:Dictionary={}
var selected:Array=[]
var cottages=[]
var obstacles:Array[Vector3]=[]
var waterways:Array=[]
var building_jobs:Array=[]
var deployed=false
var placement=false
var building_tags=[]
var selected_site=-1
var acc=0.0
var mat={}
var overview:Control
var zoom=15.4
var pan=Vector2.ZERO
var pointer_start=Vector2.INF
var box:ReferenceRect
var hint="Choose a house banner to begin."
var extra_workers=0

func _ready():
	rng.seed=883
	load_fort_parts()
	light_world()
	landscape()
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
	n.transform=Transform3D(Basis(Vector3.UP,angle)*Basis.from_scale(scale_vec)*fort_pieces[key].basis,p)
	parent.add_child(n)

func light_world():
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR;env.background_color=Color("#87999a")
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
	var n=Node3D.new();n.position=p;n.rotation.y=rng.randf_range(-0.28,0.28);parent.add_child(n)
	block(n,Vector3(0,0.14,0),Vector3(1.29,0.28,1.0),"#746857")
	block(n,Vector3(0,0.63,0),Vector3(1.17,0.72,0.90),"#b29a75")
	for x in [-0.53,0.0,0.53]: block(n,Vector3(x,0.62,0.461),Vector3(0.09,0.76,0.06),"#554535")
	block(n,Vector3(0,0.29,0.485),Vector3(0.25,0.56,0.08),"#332c22")
	block(n,Vector3(-0.32,0.69,0.48),Vector3(0.19,0.19,0.07),"#4a4031")
	roof(n,Vector3(0,0.99,0),1.42,1.12,0.54,"#754a39" if tiled else "#473f35")
	block(n,Vector3(0.27,1.38,-0.16),Vector3(0.18,0.59,0.19),"#776a5b")

func keep(at:Vector3,team:int):
	var n=Node3D.new();n.position=at;buildings.add_child(n)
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
	var n=Node3D.new();n.position=p;add_child(n)
	var scale_value=rng.randf_range(0.68,1.36);n.scale=Vector3.ONE*scale_value
	pillar(n,Vector3(0,0.45,0),0.096,0.90,"#564737",0.73)
	var colors=["#263e33","#354b3a","#485941","#344d3d"]
	for i in range(3):
		var s=SphereMesh.new();s.radius=0.46-i*0.072;s.height=0.63+i*0.07;s.radial_segments=10;s.rings=6
		mesh(n,s,Vector3((i-1)*0.15,0.91+i*0.23,-0.07*i),colors[rng.randi_range(0,3)])

func landscape():
	buildings=Node3D.new();add_child(buildings)
	world_units=Node3D.new();add_child(world_units)
	route_line=MeshInstance3D.new();route_line.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;add_child(route_line)
	var soil=ShaderMaterial.new();soil.shader=TERRAIN
	var ground=block(self,Vector3(0,-0.25,0),Vector3(33,0.50,22),"#676a4c")
	ground.material_override=soil
	var bends=[Vector3(-1.0,0,-11),Vector3(0.1,0,-7),Vector3(-1.0,0,-3),Vector3(0.25,0,1),Vector3(1.0,0,3.8),Vector3(0.5,0,7),Vector3(2.9,0,11)]
	for i in range(bends.size()-1):
		waterways.append([bends[i],bends[i+1]])
		span(bends[i],bends[i+1],2.25,0.015,"#5d5645")
		span(bends[i],bends[i+1],1.56,0.029,"#305256")
		span(bends[i]+Vector3(0.34,0,0),bends[i+1]+Vector3(0.34,0,0),0.045,0.037,"#47615e")
	var road=[field(Match.SITES[0]),Vector3(-7,0,1),Vector3(-4,0,2.4),Vector3(-1.5,0,3.44),Vector3(2.2,0,3.45),Vector3(6,0,1.6),field(Match.SITES[4])]
	for i in range(road.size()-1):
		span(road[i],road[i+1],0.83,0.039,"#685741")
		span(road[i]+Vector3(0,0,0.18),road[i+1]+Vector3(0,0,0.18),0.12,0.043,"#78654d")
	for i in 16:
		block(self,Vector3(-1.38+i*0.196,0.10,3.45),Vector3(0.183,0.14,0.88),"#554c3a" if i%4 else "#655744")
	for signum in [-1,1]:block(self,Vector3(0.11,0.29,3.45+signum*0.42),Vector3(3.11,0.12,0.09),"#483c2b")
	for i in 126:
		var x=rng.randf_range(-15.7,15.7);var z=rng.randf_range(-10,10)
		if (absf(x)>12.1 or absf(z)>5.1 or (absf(x)>4.1 and z<-2.2)) and Match.SITES.all(func(v):return field(v).distance_to(Vector3(x,0,z))>1.7):
			tree(Vector3(x,0,z))
	for i in 39:
		var x=rng.randf_range(-15,15);var z=rng.randf_range(-9,9)
		if absf(x)>13 or absf(z)>6:
			var rock=pillar(self,Vector3(x,0.11,z),rng.randf_range(0.28,0.68),rng.randf_range(0.37,0.85),"#77796d",0.52,6)
			rock.rotation.y=rng.randf_range(0,TAU)
	for i in Match.SITES.size():
		var p=field(Match.SITES[i]);var d=pillar(buildings,p+Vector3(0,0.057,0),1.25,0.066,"#8b7958",1.0,20)
		domain.append(d)
		if i in [0,4]:
			keep(p,i/4)
			cottage(p+Vector3(-1.8,0,1.35),buildings,i==4)
			cottage(p+Vector3(1.7,0,-1.25),buildings,i==4)
		else:
			for j in 5:
				var at=p+Vector3(-0.78+0.36*j,0.19,0.23+(j%2)*0.22)
				pillar(buildings,at,0.17,0.31,"#837d67",0.71,6)
			pillar(buildings,p+Vector3(-0.43,0.51,-0.39),0.039,1.05,"#594935")
			block(buildings,p+Vector3(-0.19,0.86,-0.39),Vector3(0.48,0.20,0.035),"#a28860")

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
	var n=Label.new();n.text=value;n.position=p;n.add_theme_font_size_override("font_size",px);n.modulate=color;n.mouse_filter=Control.MOUSE_FILTER_IGNORE;parent.add_child(n)
	return n

func button(parent:Node,value:String,p:Vector2,sz:Vector2,action:Callable)->Button:
	var b=Button.new();b.position=p;b.custom_minimum_size=sz;b.text=value;b.add_theme_font_size_override("font_size",14)
	for k in ["normal","hover","pressed","focus"]:
		var fill=Color("#33352b") if k=="normal" else Color("#524637")
		b.add_theme_stylebox_override(k,panel_style(fill))
	b.add_theme_color_override("font_color",IVORY);b.pressed.connect(action);parent.add_child(b);return b

func make_hud():
	canvas=CanvasLayer.new();add_child(canvas)
	var top=plate(canvas,Vector2(18,14),Vector2(924,55))
	title=label(top,"VALLEY CROWN   /   THE FORD",Vector2(14,7),15,GOLD)
	treasury=label(top,"",Vector2(320,17),16)
	objective=label(canvas,"",Vector2(30,80),14)
	objective.add_theme_color_override("font_outline_color",Color("#1c251f"))
	objective.add_theme_constant_override("outline_size",7)
	var lower=plate(canvas,Vector2(17,432),Vector2(926,95))
	focus=label(lower,"",Vector2(15,8),16,GOLD)
	feedback=label(lower,"",Vector2(15,32),14)
	var cmds=plate(lower,Vector2(390,42),Vector2(519,44))
	button(cmds,"Spear",Vector2(4,2),Vector2(72,37),func():train("spear"))
	button(cmds,"Bow",Vector2(80,2),Vector2(70,37),func():train("bow"))
	button(cmds,"Horse",Vector2(154,2),Vector2(73,37),func():train("horse"))
	button(cmds,"Cottage",Vector2(231,2),Vector2(89,37),arm_cottage)
	button(cmds,"Camp",Vector2(324,2),Vector2(70,37),capture_camp)
	button(cmds,"Age II",Vector2(398,2),Vector2(78,37),advance)
	button(lower,"Food",Vector2(15,58),Vector2(63,31),func():to_workers([4,1,0]))
	button(lower,"Wood",Vector2(82,58),Vector2(66,31),func():to_workers([1,4,0]))
	button(lower,"Iron",Vector2(152,58),Vector2(60,31),func():to_workers([2,0,3]))
	var reset=button(top,"Briefing",Vector2(790,7),Vector2(111,40),show_briefing)
	reset.tooltip_text="Return to faction briefing"
	for i in Match.SITES.size():
		var node=label(canvas,["STONE GATE","NORTH WOOD","OLD FORD","RED RIDGE","EAST KEEP"][i],Vector2.ZERO,12)
		node.add_theme_color_override("font_outline_color",Color("#20261d"));node.add_theme_constant_override("outline_size",6)
		tags.append(node)
	box=ReferenceRect.new();box.mouse_filter=Control.MOUSE_FILTER_IGNORE;box.editor_only=false;box.border_color=GOLD;canvas.add_child(box);box.hide()
	start_menu=PanelContainer.new();start_menu.position=Vector2(207,138);start_menu.size=Vector2(546,275)
	start_menu.add_theme_stylebox_override("panel",panel_style(Color("#17201ff7"),GOLD));canvas.add_child(start_menu)
	var body=Control.new();body.custom_minimum_size=Vector2(520,251);start_menu.add_child(body)
	label(body,"THE FORD OF TWO BANNERS",Vector2(8,2),27,GOLD)
	label(body,"A contested crossing. A grove, a ridge and a rival keep.",Vector2(8,44),16)
	label(body,"Seize two camps for 120 seconds, or take the rival keep.",Vector2(8,70),15,MUTED)
	label(body,"STONEWARD",Vector2(10,113),17,GOLD)
	label(body,"ASH RIDERS",Vector2(275,113),17,GOLD)
	label(body,"Cheaper camps. Stronger holds.",Vector2(10,145),14)
	label(body,"Early cavalry. Costlier footholds.",Vector2(275,145),14)
	button(body,"March with Stoneward",Vector2(10,191),Vector2(229,43),func():begin("wardens"))
	button(body,"Ride with Ash Riders",Vector2(275,191),Vector2(229,43),func():begin("riders"))

func show_briefing():
	deployed=false;start_menu.show()
func begin(key:String):
	m=Match.new(key);m.route_grid=route_grid;m.external_labor=true;labor=Labor.new(m,route_grid)
	for worker in labor_views:worker.queue_free()
	labor_views.clear()
	route_line.mesh=null
	m.spawn(0,"spear");m.spawn(0,"bow")
	for n in building_tags:n.queue_free()
	building_tags.clear();building_jobs.clear();cottages.clear();selected.clear();extra_workers=0;selected_site=-1;placement=false
	for n in unit_views.values():n.queue_free()
	unit_views.clear()
	start_menu.hide();deployed=true
	hint="Select your troops, explore a camp or lay a cottage.";refresh_hud()
func train(kind:String):
	if not deployed:return
	hint=("Training %s." % kind) if m.enqueue(0,kind) else "Unavailable: see treasury, age and queue."
func advance():
	if deployed:hint="Age II reached." if m.age_up(0) else "Age II needs 65 food, 40 wood and 20 iron."
func capture_camp():
	if deployed:hint="Camp secured." if m.expand(0,selected_site) else "Tap a neutral camp; it needs a nearby uncontested unit."
func to_workers(base:Array):
	if not deployed:return
	var jobs=base.duplicate()
	jobs[jobs.find(jobs.max())]+=extra_workers
	m.sides[0].workers=jobs
	hint="Labor reassigned."
func arm_cottage():
	if deployed:placement=true;hint="Choose a clear plot. A cottage costs 45 timber and takes 14 seconds."
func clear_plot(v:Vector3)->bool:
	if not Match.FIELD.grow(-19).has_point(board(v)):return false
	if Match.SITES.any(func(p):return v.distance_to(field(p))<1.60):return false
	if obstacles.any(func(p):return v.distance_to(p)<1.14):return false
	if cottages.any(func(p):return v.distance_to(p)<1.65):return false
	return not waterways.any(func(seg):return Geometry3D.get_closest_point_to_segment(v,seg[0],seg[1]).distance_to(v)<1.23)
func place(v:Vector3):
	if not clear_plot(v):hint="Plot blocked by terrain, trees or existing structures.";return
	if not m.pay(0,[0,45,0]):hint="Not enough timber.";return
	var holder=Node3D.new();buildings.add_child(holder);building_tags.append(holder)
	block(holder,v+Vector3(0,0.15,0),Vector3(1.35,0.28,1.03),"#746857")
	cottages.append(v)
	building_jobs.append({"holder":holder,"position":v,"remaining":14.0})
	placement=false
	hint="Cottage foundation laid. Construction: 14 seconds."
func economy_tick(dt:float):
	for job in building_jobs:
		job.remaining-=dt
		if job.remaining<=0.0:
			cottage(job.position,job.holder,false,false);extra_workers+=1
			m.sides[0].workers[1]+=1
			hint="Cottage complete. New laborer assigned to timber."
	building_jobs=building_jobs.filter(func(b):return b.remaining>0.0)
func refresh_hud():
	var s=m.sides[0]
	treasury.text="FOOD %d     TIMBER %d     IRON %d      /     AGE %d" % [s.bank[0],s.bank[1],s.bank[2],s.age]
	var faction=m.faction(0).name
	var total=0.0 if labor==null else labor.delivered[0]
	focus.text="%s  /  %d selected  /  %d laborers  /  %d delivered" % [faction,selected.size(),5+extra_workers,total]
	objective.text="HOLD THE FORD   %d / 120s          RIVAL KEEP   %d HP" % [m.territory_hold[0],maxf(m.sides[1].hp,0)]
	var q=s.queue
	feedback.text=(hint if q.is_empty() else "%s  •  %s in %.0fs" % [hint,q[0].kind,q[0].left]).left(103)
	if m.winner>=0:feedback.text="VICTORY" if m.winner==0 else "DEFEAT"
	for i in tags.size():
		var position=camera.unproject_position(field(Match.SITES[i])+Vector3(0,0.52,0.9))
		tags[i].position=position-Vector2(tags[i].size.x/2.0,-4)
		var owner=m.site_state[i].owner
		tags[i].modulate=Color("#fbebcb") if owner<0 else PALETTE[owner].lightened(0.43)

func unit_model(u:Dictionary)->Node3D:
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
func draw_units():
	var live=[]
	for u in m.troops:
		var id=u.id;live.append(id)
		if not unit_views.has(id):unit_views[id]=unit_model(u)
		var n:Node3D=unit_views[id];n.position=field(u.pos)
		n.get_node("Selection").visible=id in selected
		var v:Vector2=u.goal-u.pos
		if v.length()>2.0:n.rotation.y=atan2(-v.x,-v.y)
	for id in unit_views.keys():
		if id not in live:unit_views[id].queue_free();unit_views.erase(id)

func labor_model()->Node3D:
	var n=Node3D.new();world_units.add_child(n)
	pillar(n,Vector3(0,0.43,0),0.112,0.42,"#9a8161",0.68)
	pillar(n,Vector3(0,0.67,0),0.072,0.14,"#ba9165",0.87)
	for x in [-0.055,0.055]:block(n,Vector3(x,0.17,0),Vector3(0.068,0.27,0.07),"#584839")
	var sack=pillar(n,Vector3(0,0.47,0.125),0.12,0.24,"#d4ab62",0.76)
	sack.name="Cargo";return n
func draw_labor():
	if labor==null:return
	while labor_views.size()<labor.units.size():labor_views.append(labor_model())
	for i in labor_views.size():
		var n=labor_views[i];n.visible=i<labor.units.size()
		if not n.visible:continue
		var p:Dictionary=labor.units[i]
		n.position=field(p.pos);n.get_node("Cargo").visible=p.carry>0.0
		if not p.route.is_empty():
			var v:Vector2=p.route[0]-p.pos
			if v.length()>1.5:n.rotation.y=atan2(-v.x,-v.y)
func update_route(point:Vector2):
	var starts=m.troops.filter(func(u):return u.team==0 and (selected.is_empty() or u.id in selected))
	if starts.is_empty():return
	var here:Vector3=field(starts[0].pos)+Vector3.UP*0.12
	var mesh_line=ImmediateMesh.new()
	var tint=StandardMaterial3D.new();tint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;tint.albedo_color=GOLD
	mesh_line.surface_begin(Mesh.PRIMITIVE_LINE_STRIP,tint);mesh_line.surface_add_vertex(here)
	for xy in route_grid.route(starts[0].pos,point):mesh_line.surface_add_vertex(field(xy)+Vector3.UP*0.12)
	mesh_line.surface_end();route_line.mesh=mesh_line
func _process(dt:float):
	if deployed:
		acc=minf(acc+dt,0.25)
		while acc>=0.05:
			m.step(0.05);labor.tick(0.05);economy_tick(0.05);acc-=0.05
		draw_units();draw_labor()
	refresh_hud()
func position_from_pixel(p:Vector2)->Variant:
	return Plane(Vector3.UP,0).intersects_ray(camera.project_ray_origin(p),camera.project_ray_normal(p))
func _unhandled_input(e:InputEvent):
	if not deployed:return
	if e is InputEventMouseMotion and pointer_start.is_finite():
		var region=Rect2(pointer_start,e.position-pointer_start).abs()
		box.position=region.position;box.size=region.size;box.visible=region.size.length()>14.0
	if not e is InputEventMouseButton:return
	if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		zoom=clampf(zoom+(-0.8 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 0.8),8.7,20.0);camera.size=zoom;return
	if e.button_index!=MOUSE_BUTTON_LEFT:return
	if e.pressed:pointer_start=e.position;return
	if not pointer_start.is_finite():return
	var bounds=Rect2(pointer_start,e.position-pointer_start).abs();pointer_start=Vector2.INF;box.hide()
	if bounds.size.length()>14.0:
		selected=m.troops.filter(func(u):return u.team==0 and bounds.has_point(camera.unproject_position(field(u.pos)))).map(func(u):return u.id)
		return
	var world=position_from_pixel(e.position)
	if world==null:return
	if placement:place(world);return
	var point=board(world)
	var own=m.troops.filter(func(u):return u.team==0 and u.pos.distance_to(point)<17)
	if not own.is_empty():selected=[own[0].id];return
	selected_site=-1
	for i in range(1,4):
		if Match.SITES[i].distance_to(point)<48:selected_site=i
	update_route(point)
	m.order(0,point,selected)
	hint="Moving to the selected ground." if selected_site<0 else "Frontier marker selected."
