extends RefCounted
## Original game candidate derived from licensed Vinish rig; no model orders changed.
const PATH="res://art/frontier_donor/man-at-arms.glb"
const WARDEN="res://art/frontier_donor/warden-atlas.png"
static var pack:PackedScene
static var team_material:StandardMaterial3D
static var second_material:StandardMaterial3D
static func build(parent:Node3D,team:int)->Node3D:
	if pack==null:pack=load(PATH)
	if pack==null:return null
	var actor:=Node3D.new();actor.name="TexturedPolearmWard";parent.add_child(actor)
	var rig:=pack.instantiate() as Node3D;actor.add_child(rig);rig.scale=Vector3.ONE*.78
	var mesh:=rig.find_child("Man_At_Arms",true,false) as MeshInstance3D
	if mesh==null:
		for candidate in rig.find_children("*","MeshInstance3D",true,false):
			if candidate.mesh!=null:mesh=candidate;break
	if mesh==null:actor.queue_free();return null
	if team==0:
		if team_material==null:
			team_material=mesh.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
			team_material.albedo_texture=load(WARDEN)
			team_material.metallic=.48
		mesh.set_surface_override_material(0,team_material)
	else:
		if second_material==null:
			second_material=mesh.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
			second_material.metallic=.48
		mesh.set_surface_override_material(0,second_material)
	var anim:=rig.find_child("AnimationPlayer",true,false) as AnimationPlayer
	if anim==null:actor.queue_free();return null
	actor.set_meta("rig_anim",anim);actor.set_meta("rig_mesh",rig)
	actor.set_meta("donor_mesh",mesh);actor.set_meta("donor_polearm",true)
	# Preserve original Team allegiances/selection ring.
	preload("res://frontier_units.gd").add_markers(actor,team,1.22)
	play(actor,"idle");return actor
static func play(view:Node3D,clip:String):
	var ap:=view.get_meta("rig_anim") as AnimationPlayer
	var key:String={"idle":"Idle","walk":"Walk","attack":"Attack","run":"Run"}.get(clip,"Idle")
	if not ap.has_animation(key) or str(ap.current_animation)==key:return
	ap.get_animation(key).loop_mode=Animation.LOOP_NONE if key=="Attack" else Animation.LOOP_LINEAR
	ap.play(key,.1)
