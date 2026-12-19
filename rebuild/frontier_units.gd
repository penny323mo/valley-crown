extends RefCounted
## RTS rig adapter and original animated cavalry.
const Wardrobe=preload("res://frontier_equipment.gd")
const AshArcher=preload("res://frontier_ash_archer.gd")
const FrontGuard=preload("res://frontier_guard.gd")
const Mount=preload("res://frontier_mount.gd")
const SRC="res://art/frontier_units/"
const TYPES={"spear":"spearman","bow":"archer","labor":"villager"}
const TEAM=[Color("#71a8bb"),Color("#ca7266")]
static var packs:Dictionary={}
static var materials:Dictionary={}

static func build(kind:String, team:int, parent:Node3D, faction:String="wardens")->Node3D:
	if kind=="horse":
		var cavalry=Node3D.new();parent.add_child(cavalry)
		Mount.build(cavalry,TEAM[team])
		add_markers(cavalry,team,1.3)
		return cavalry
	if not TYPES.has(kind):return null
	if not packs.has(kind):
		var path=SRC+TYPES[kind]+".glb"
		if not ResourceLoader.exists(path):return null
		packs[kind]=load(path)
	var scene:PackedScene=packs[kind]
	if scene==null:return null
	var rig=scene.instantiate() as Node3D
	var result=Node3D.new()
	parent.add_child(result)
	result.add_child(rig)
	rig.scale=Vector3.ONE*(0.51 if kind=="labor" else 0.68)
	var anim=rig.find_child("AnimationPlayer",true,false) as AnimationPlayer
	if anim==null:
		result.queue_free()
		return null
	result.set_meta("wardrobe_parts",Wardrobe.attach(rig,kind,TEAM[team],faction))
	result.set_meta("visual_faction",faction)
	if kind=="bow" and faction=="riders":
		result.set_meta("ash_archer_hood_vertices",AshArcher.tailor(rig))
	if kind=="spear" and faction=="wardens":
		result.set_meta("wardens_replaced_board_triangles",FrontGuard.apply(rig,TEAM[team]))
	result.set_meta("rig_anim",anim)
	result.set_meta("rig_mesh",rig)
	add_markers(result,team,1.10 if kind=="labor" else 1.22)
	play(result,"idle")
	return result

static func add_markers(result:Node3D,team:int,scale_factor:float):
	var ring=TorusMesh.new()
	ring.inner_radius=0.182*scale_factor;ring.outer_radius=0.241*scale_factor;ring.rings=16;ring.ring_segments=5
	var allegiance=MeshInstance3D.new();allegiance.mesh=ring;allegiance.position.y=0.018
	allegiance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	allegiance.material_override=mat(TEAM[team]);result.add_child(allegiance)
	var halo=TorusMesh.new()
	halo.inner_radius=0.263*scale_factor;halo.outer_radius=0.322*scale_factor;halo.rings=18;halo.ring_segments=5
	var mark=MeshInstance3D.new();mark.mesh=halo;mark.position.y=0.023;mark.visible=false;mark.name="Selection"
	mark.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mark.material_override=mat(Color("#e8d994"));result.add_child(mark)

static func mat(tint:Color)->StandardMaterial3D:
	if not materials.has(tint):
		var m=StandardMaterial3D.new()
		m.albedo_color=tint;m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		materials[tint]=m
	return materials[tint]

static func play(view:Node3D, clip:String):
	var player=view.get_meta("rig_anim") as AnimationPlayer
	if not player.has_animation(clip):clip="idle"
	if not player.has_animation(clip) or str(player.current_animation)==clip:return
	player.get_animation(clip).loop_mode=Animation.LOOP_NONE if clip=="attack" else Animation.LOOP_LINEAR
	player.play(clip,0.13)

static func update_troop(view:Node3D,u:Dictionary,world:Vector3):
	if view.has_meta("mount_body"):
		Mount.animate(view,motion(view,world),float(u.get("wait",0.0)))
		return
	if not view.has_meta("rig_anim"):return
	var speed_hint=motion(view,world)
	var cooldown:float=u.get("wait",0.0)
	var assert_attack=not speed_hint and cooldown>0.72
	if assert_attack:
		play(view,"attack")
	else:
		play(view,"walk" if speed_hint else "idle")

static func update_labor(view:Node3D,p:Dictionary,world:Vector3):
	if not view.has_meta("rig_anim"):return
	if p.get("building_at_site",false):
		play(view,"build");return
	if motion(view,world):
		play(view,"carry_walk" if p.carry>0.0 else "walk")
	elif p.phase!="home" and p.load>0.0:
		play(view,"gather_food" if p.kind==0 else "gather_wood")
	else:
		play(view,"idle")

static func motion(view:Node3D,world:Vector3)->bool:
	var prev:Vector3=view.get_meta("rig_previous",world)
	view.set_meta("rig_previous",world)
	# Simulation ticks at 20 Hz but the view can refresh at 60 Hz.
	# Keep locomotion continuous across repeated render frames.
	var now=Time.get_ticks_msec()
	if prev.distance_squared_to(world)>0.00000025:
		view.set_meta("rig_motion_until",now+100)
	return int(view.get_meta("rig_motion_until",-1))>=now
