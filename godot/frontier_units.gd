extends RefCounted
## RTS rig adapter and original animated cavalry.
const Wardrobe=preload("res://frontier_equipment.gd")
const AshArcher=preload("res://frontier_ash_archer.gd")
const FrontGuard=preload("res://frontier_guard.gd")
const Mount=preload("res://frontier_mount.gd")
const SilhouetteGear=preload("res://frontier_realm_silhouette_gear.gd")
const SRC="res://art/frontier_units/"
const FARMER_NATIVE_PATH="res://art/frontier_donor/vinish-farmer-work-native.scn"
# Compare actual body AABB only (exclude stowed tools): legacy 2.014179 m,
# new 1.777999 m. Preserve legacy rendered body height .51*2.014179 m.
const FARMER_MATCHED_SCALE:float=0.5777594
const TYPES={"spear":"spearman","bow":"archer","labor":"villager"}
const TEAM=[Color("#71a8bb"),Color("#ca7266")]
static var packs:Dictionary={}
static var materials:Dictionary={}

static func build(kind:String, team:int, parent:Node3D, faction:String="wardens", use_farmer:bool=false,role_art:bool=false,silhouette:bool=false,weathered:bool=false,restore_archer_lod:bool=false)->Node3D:
	if kind=="horse":
		var cavalry=Node3D.new();parent.add_child(cavalry)
		Mount.build(cavalry,TEAM[team],silhouette)
		add_markers(cavalry,team,1.3)
		return cavalry
	if not TYPES.has(kind):return null
	var native_farmer:bool=kind=="labor" and use_farmer
	var derivative:bool=(role_art or silhouette) and kind in ["spear","bow"]
	if derivative and not ResourceLoader.exists(SRC+TYPES[kind]+"-role-art.glb"):
		push_warning("R131 missing derivative held: "+kind)
		derivative=false
	var pack_key:String="licensed_farmer_native" if native_farmer else kind+("_role_art" if derivative else "")
	if not packs.has(pack_key):
		var path:String=FARMER_NATIVE_PATH if native_farmer else SRC+TYPES[kind]+("-role-art.glb" if derivative else ".glb")
		if not ResourceLoader.exists(path):
			if native_farmer:push_error("Qualified Vinish farmer resource missing")
			return null
		packs[pack_key]=load(path)
	var scene:PackedScene=packs[pack_key]
	if scene==null:return null
	var rig=scene.instantiate() as Node3D
	var result=Node3D.new()
	parent.add_child(result)
	result.add_child(rig)
	rig.scale=Vector3.ONE*(FARMER_MATCHED_SCALE if native_farmer else (0.51 if kind=="labor" else 0.68))
	var anim=rig.find_child("AnimationPlayer",true,false) as AnimationPlayer
	if anim==null:
		result.queue_free()
		return null
	# The older Quaternius Head/spine_03 outfit is fit to a different rig;
	# no incompatible hood/basket overlay on the actual Vinish skinned mesh.
	result.set_meta("wardrobe_parts",0 if native_farmer else Wardrobe.attach(rig,kind,TEAM[team],faction,role_art,silhouette,weathered))
	if native_farmer:result.set_meta("licensed_farmer",true)
	result.set_meta("visual_faction",faction)
	if derivative:result.set_meta("role_art_geometry",true)
	if kind=="bow" and (faction=="riders" or weathered):
		var hood_vertices:=AshArcher.tailor(rig,weathered,restore_archer_lod)
		if faction=="riders":result.set_meta("ash_archer_hood_vertices",hood_vertices)
		if weathered:result.set_meta("weathered_archer_hood_vertices",hood_vertices)
		if rig.get_meta("weathered_archer_lod_restored",false):result.set_meta("weathered_archer_lod_restored",true)
	if kind=="spear" and silhouette:
		var actual_shield:=SilhouetteGear.shield(team)
		if actual_shield!=null:
			var removed:=FrontGuard.apply(rig,Color("#657474") if team==0 else Color("#78563e"),actual_shield,SilhouetteGear.grip(),faction=="wardens")
			result.set_meta("silhouette_authentic_shield",removed>0)
			result.set_meta("wardens_replaced_board_triangles",removed)
		elif faction=="wardens":result.set_meta("wardens_replaced_board_triangles",FrontGuard.apply(rig,TEAM[team]))
	elif kind=="spear" and faction=="wardens":
		result.set_meta("wardens_replaced_board_triangles",FrontGuard.apply(rig,TEAM[team]))
	if silhouette and kind=="bow":
		result.set_meta("silhouette_tall_quiver",true)
		if weathered:result.set_meta("weathered_archer_case",true)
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
	if view.has_meta("licensed_farmer"):
		var name:String={"idle":"Idle","walk":"Walk","run":"Run","build":"build","repair":"repair","carry_walk":"carry_walk","gather_food":"gather_food","gather_wood":"gather_wood"}.get(clip,"")
		if name.is_empty() or not player.has_animation(name):
			push_error("Unexpected qualified farmer animation "+clip)
			return
		if str(player.current_animation)==name:return
		player.get_animation(name).loop_mode=Animation.LOOP_LINEAR
		player.play(name,0.13)
		return
	if view.has_meta("donor_polearm"):
		var name:String={"idle":"Idle","walk":"Walk","attack":"Attack","run":"Run"}.get(clip,"Idle")
		if not player.has_animation(name) or str(player.current_animation)==name:return
		player.get_animation(name).loop_mode=Animation.LOOP_NONE if name=="Attack" else Animation.LOOP_LINEAR
		player.play(name,.1);return
	if not player.has_animation(clip):clip="idle"
	if not player.has_animation(clip) or str(player.current_animation)==clip:return
	player.get_animation(clip).loop_mode=Animation.LOOP_NONE if clip=="attack" else Animation.LOOP_LINEAR
	player.play(clip,0.13)

static func update_troop(view:Node3D,u:Dictionary,world:Vector3):
	if view.has_meta("mount_body"):
		var moving:bool=motion(view,world)
		if u.get("r102_mount_frame_sample",false):
			view.set_meta("r102_native_mount_motion",{"frame":Engine.get_process_frames(),"moving":moving})
		Mount.animate(view,moving,float(u.get("wait",0.0)))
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
		# Preserve legacy builder mode exactly; only qualified farmer uses its
		# genuine separately retargeted original repair action.
		play(view,"repair" if view.has_meta("licensed_farmer") and p.get("repair_at_site",false) else "build");return
	# Always update actual render motion history, even when a scoped native
	# path confirms locomotion between discrete simulation cell updates.
	var render_motion:bool=motion(view,world)
	if render_motion or p.get("ordered_motion",false):
		play(view,"carry_walk" if p.carry>0.0 else "walk")
	elif p.get("working_at_stock",p.phase!="home" and p.load>0.0):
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
