extends SceneTree
const U=preload("res://frontier_units.gd")
const Mount=preload("res://frontier_mount.gd")
const Horse=preload("res://frontier_horse_sculpt.gd")
const W=preload("res://frontier_equipment.gd")
const Coat=preload("res://frontier_watch_coat.gd")
const A=preload("res://frontier_ash_archer.gd")
func fit_check()->bool:
	var hue=Color("#71a8bb")
	var helmet=W.pack("helm",hue)
	var torso=W.pack("mantle",hue)
	var hood=W.pack("hood",hue)
	var ha=helmet.get_aabb()
	var ta=torso.get_aabb()
	var wa=hood.get_aabb()
	# Width uses imported rest axes (head body width 0.181 before wardrobe); the
	# cap fits within 21% wider than the head rather than the prior 106% excess.
	if ha.size.x<0.197 or ha.size.x>0.219 or ha.end.y>0.268 or ha.end.z<0.146 or ta.size.x>0.465 or wa.size.x>0.27:
		printerr("Contact silhouette exceeds measured rig bounds: ",[ha,ta,wa])
		return false
	var woven=hood.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for v in woven:
		if v.y<0.11 and v.z>0.045 and absf(v.x)<0.068:
			printerr("Villager hood geometry covers front cheek opening: ",v)
			return false
	# Real opaque material families span the front and rear. They are broad
	# geometry panels, and the normal-frame audit need not see every weave mark.
	var model=Coat.build(hue)
	var data=model.surface_get_arrays(0)
	var ps:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
	var cs:PackedColorArray=data[Mesh.ARRAY_COLOR]
	var metal=0
	var linen=0
	var leather=0
	var front_metal=0
	var back_metal=0
	var low_cloth=false
	var high_plate=false
	for i in ps.size():
		var p=ps[i];var c=cs[i]
		if c.a>=0.80:
			metal+=1
			if p.z>0.075:front_metal+=1
			if p.z< -0.075:back_metal+=1
			if p.y>0.16:high_plate=true
		elif c.a>=0.45:leather+=1
		else:
			linen+=1
			if p.y< -0.225:low_cloth=true
	var material=model.surface_get_material(0) as ShaderMaterial
	if torso!=model or model.get_surface_count()!=1 or material==null or material.shader!=Coat.Finish or metal<32 or linen<60 or leather<8 or front_metal<15 or back_metal<15 or not low_cloth or not high_plate:
		printerr("Folded brigandine lost a real surface zone or budget: ",[metal,linen,leather,front_metal,back_metal])
		return false
	print("Wardens' one-surface armor zones [cloth, plate, leather]: ",[linen,metal,leather])
	var steel=helmet.surface_get_material(0) as StandardMaterial3D
	var wool=hood.surface_get_material(0) as StandardMaterial3D
	if steel==null or wool==null or steel.metallic<=wool.metallic or wool.roughness<0.9:
		printerr("Steel and woven materials should have distinct responses")
		return false
	return true
func _initialize():call_deferred("run")
func verify_riders(p:Node3D)->bool:
	for team in [0,1]:
		for kind in ["spear","bow","labor"]:
			var rider=U.build(kind,team,p,"riders")
			var watch=U.build(kind,team,p,"wardens")
			if rider==null or watch==null or rider.get_meta("visual_faction","")!="riders" or watch.get_meta("visual_faction","")!="wardens":
				printerr("Faction does not follow explicit selection: ",kind," team ",team)
				return false
			var r=rider.get_node_or_null("Rig/Skeleton3D/Wardrobe_spine_03")
			if r==null:r=rider.find_child("Wardrobe_spine_03",true,false)
			var w=watch.find_child("Wardrobe_spine_03",true,false)
			if r==null or w==null or (kind!="labor" and r.get_child(0).mesh==w.get_child(0).mesh):
				printerr("Faction kits fail to differ for same team: ",kind)
				return false
			if kind!="bow":
				var rc=rider.find_child("Wardrobe_Head",true,false).get_child(0).mesh as ArrayMesh
				var wc=watch.find_child("Wardrobe_Head",true,false).get_child(0).mesh as ArrayMesh
				if rc==wc or rc.get_aabb().size.x>0.262:
					printerr("Rider cap missing or oversized: ",kind)
					return false
				if kind=="spear" and rc.get_aabb().end.y >= wc.get_aabb().end.y-0.025:
					printerr("Rider cap must be visibly lower than the Wardens' apex")
					return false
			if rider.get_meta("rig_anim").get_animation_list()!=watch.get_meta("rig_anim").get_animation_list():
				printerr("Wardrobe must not change the available clips")
				return false
	return true

func mount_pose_check(mounted:Node3D)->bool:
	var coat=mounted.find_child("SculptedHorse",true,false) as MeshInstance3D
	if coat==null or coat.mesh!=Horse.coat() or coat.mesh.get_surface_count()!=1:
		printerr("Expected single cached sculpted cavalry coat, not primitive stack")
		return false
	var shape=coat.mesh.get_aabb()
	var mid=coat.mesh.surface_get_arrays(0)
	var tri_count=float(mid[Mesh.ARRAY_INDEX].size())/3.0
	if shape.position.z> -0.86 or shape.end.z<0.79 or shape.end.y<1.35 or shape.size.x<0.44 or tri_count>850 or tri_count<500:
		printerr("Sculpt profile or geometry budget failed: ",[shape,tri_count])
		return false
	for leg in mounted.get_meta("mount_legs",[]):
		if leg.upper.mesh!=Horse.limb("upper") or leg.lower.mesh!=Horse.limb("lower") or leg.hoof.mesh!=Horse.hoof() or not is_equal_approx(leg.hoof.mesh.get_aabb().position.y,-1.0):
			printerr("Cavalry sculpt must retain the IK-solved hoof sole")
			return false
	print("Continuous cavalry anatomy: ",tri_count," triangles in one cached opaque surface; extends nose/ear/tail")
	var grip=mounted.get_meta("mount_grip") as Node3D
	var lance=mounted.get_meta("mount_lance") as Node3D
	var shaft=lance.get_node("ContinuousShaft") as MeshInstance3D
	var tip=lance.get_node("LanceHead") as MeshInstance3D
	var hoof_data:Array=mounted.get_meta("mount_legs")
	# The real gameplay entry routes cooldown to the model, not just the pose fixture.
	U.update_troop(mounted,{"wait":0.0},mounted.global_position)
	var carried=mounted.to_local(tip.global_position)
	U.update_troop(mounted,{"wait":1.0},mounted.global_position)
	var struck=mounted.to_local(tip.global_position)
	if carried.y-struck.y<0.6 or carried.z-struck.z<0.34:
		printerr("Cooldown does not produce a readable deployed lance: ",[carried,struck])
		return false
	var height_span=0.0
	for i in range(28):
		var stride=TAU*float(i)/28.0
		var cooldown=1.0-float(i)/28.0
		Mount.pose(mounted,true,stride,cooldown)
		var center_in_shaft=shaft.to_local(grip.global_position)
		if absf(center_in_shaft.x)>0.0001 or absf(center_in_shaft.y)>0.0001 or absf(center_in_shaft.z)>0.96:
			printerr("Glove centre no longer pierces the visible shaft: ",center_in_shaft)
			return false
		var support=0
		for leg in hoof_data:
			var sole=mounted.to_local(leg.hoof.to_global(Vector3(0,-1.0,0)))
			if sole.y< -0.007 or sole.y>0.156 or not sole.is_finite():
				printerr("Invalid hoof-ground contact: ",sole)
				return false
			if sole.y<0.012:support+=1
			height_span=maxf(height_span,sole.y)
		if support<1:
			printerr("All four hooves leave the ground in the walking cycle")
			return false
	if height_span<0.12:
		printerr("No visible hoof lift")
		return false
	print("Mounted state: visible lance response, 28 grip and hoof samples, four grounded stride chains")
	return true

func full_recruit_check(p:Node3D)->bool:
	var warden=U.build("spear",0,p,"wardens")
	var ash=U.build("spear",0,p,"riders")
	var removed:int=warden.get_meta("wardens_replaced_board_triangles",0)
	if removed<24 or removed>65 or ash.has_meta("wardens_replaced_board_triangles"):
		printerr("Wardens board replacement unexpectedly unavailable or touched Riders: ",removed)
		return false
	var shield=warden.find_child("WardensHeaterShield",true,false) as BoneAttachment3D
	var left=warden.find_child("WardensSurcoatLeft",true,false) as BoneAttachment3D
	var right=warden.find_child("WardensSurcoatRight",true,false) as BoneAttachment3D
	if shield==null or left==null or right==null or shield.bone_name!="prop_shield" or left.bone_name!="thigh_l" or right.bone_name!="thigh_r":
		printerr("Unattached or incorrect recruit pieces")
		return false
	var body=shield.get_child(0).mesh
	var shape=body.get_aabb()
	if shape.size.x<0.52 or shape.size.y<0.71 or not shape.has_point(Vector3.ZERO):
		printerr("Heater shield lost its physical grip and large body silhouette: ",shape)
		return false
	var skeleton=shield.get_parent() as Skeleton3D
	var hand=skeleton.find_bone("hand_l")
	var orig=skeleton.find_bone("prop_shield")
	var anim=warden.get_meta("rig_anim") as AnimationPlayer
	var max_pair=0.0
	for clip in ["idle","walk","attack"]:
		anim.play(clip)
		for sample in 9:
			anim.seek(anim.get_animation(clip).length*float(sample)/9.0,true)
			anim.pause()
			await process_frame
			await process_frame
			skeleton.force_update_all_bone_transforms()
			var a=skeleton.get_bone_global_pose(hand).origin
			var b=skeleton.get_bone_global_pose(orig).origin
			max_pair=maxf(max_pair,a.distance_to(b))
			# BoneAttachment owns the full plate body and handle, not just the
			# painted front. This uses the same skeleton pose as the parent prop.
			if shield.position.distance_to(b)>0.0025 or a.distance_to(b)>0.045:
				printerr("Shield drifted from the source grip in "+clip+": ",[shield.position,b,a])
				return false
	print("Wardens full shield board replacement removed ",removed," stock triangles; grip max ",max_pair," model units across 27 samples")
	return true

func ash_archer_check(p:Node3D)->bool:
	var baseline=U.build("bow",0,p,"wardens")
	var trial=U.build("bow",0,p,"riders")
	var declared:int=trial.get_meta("ash_archer_hood_vertices",0)
	if declared<100:
		printerr("Licensed archer outer lining was not remodelled: ",declared)
		return false
	var bones=trial.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
	var before:MeshInstance3D
	var after:MeshInstance3D
	for v in baseline.find_children("*","MeshInstance3D",true,false):
		if v.skin!=null:before=v;break
	for v in trial.find_children("*","MeshInstance3D",true,false):
		if v.skin!=null:after=v;break
	if after==null or before==null or after.skin!=before.skin or after.mesh.get_surface_count()!=before.mesh.get_surface_count():
		printerr("Trial cannot change archer's skin or mesh surface count")
		return false
	var names=["hand_l","hand_r","prop_bow","lowerarm_l","lowerarm_r"]
	var protected_binds:Array[int]=[]
	for i in after.skin.get_bind_count():
		if after.skin.get_bind_name(i) in names:protected_binds.append(i)
	var touched=0
	var unchanged_protected=0
	for j in before.mesh.get_surface_count():
		var a=before.mesh.surface_get_arrays(j)
		var b=after.mesh.surface_get_arrays(j)
		for property in [Mesh.ARRAY_BONES,Mesh.ARRAY_WEIGHTS,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
			if a[property]!=b[property]:
				printerr("Hood form must not change skin weights, UV or draw topology")
				return false
		var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var new_vertices:PackedVector3Array=b[Mesh.ARRAY_VERTEX]
		var ids:PackedInt32Array=a[Mesh.ARRAY_BONES]
		var weights:PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS]
		for i in vertices.size():
			var protected=false
			for q in 4:
				var index=i*4+q
				if weights[index]>0.005 and ids[index] in protected_binds:protected=true
			if protected and vertices[i]!=new_vertices[i]:
				printerr("Protected bow, hand or forearm geometry changed")
				return false
			if protected:unchanged_protected+=1
			if vertices[i]!=new_vertices[i]:touched+=1
	if touched<declared or unchanged_protected<100:
		printerr("Hood geometry did not change or insufficient bind coverage")
		return false
	var pack=trial.find_child("Wardrobe_spine_03",true,false).get_child(0) as MeshInstance3D
	var gear=pack.mesh.get_aabb()
	if pack.mesh.get_surface_count()!=1 or gear.end.y<0.46 or gear.position.y> -0.25 or gear.position.z> -0.30:
		printerr("Archer quiver/fletching failed the recognizable volume envelope: ",gear)
		return false
	var anim=trial.get_meta("rig_anim") as AnimationPlayer
	var minimum_distance=INF
	var allowed=0.07
	for clip in ["idle","walk","attack"]:
		anim.play(clip)
		for i in 8:
			anim.seek(anim.get_animation(clip).length*float(i)/8.0,true)
			anim.pause()
			for frame in 2:await process_frame
			bones.force_update_all_bone_transforms()
			for h in ["hand_l","hand_r","prop_bow"]:
				var point=bones.to_global(bones.get_bone_global_pose(bones.find_bone(h)).origin)
				var local=pack.to_local(point)
				var nearest=Geometry3D.get_closest_point_to_segment(local,A.QUIVER_BASE,A.QUIVER_MOUTH)
				minimum_distance=minf(local.distance_to(nearest),minimum_distance)
	if minimum_distance<allowed:
		printerr("Archer hand, wrist or bow socket pushes through quiver axis: ",minimum_distance)
		return false
	print("Ash light archer: ",touched," tailored hood vertices, ",unchanged_protected," untouched bow/hand/forearm vertices and min quiver/rig socket distance ",minimum_distance," over 24 poses")
	return true

func run():
	if not fit_check():quit(1);return
	var p=Node3D.new();root.add_child(p)
	if not verify_riders(p) or not await full_recruit_check(p) or not await ash_archer_check(p):quit(1);return
	for kind in ["spear","bow","labor"]:
		var unit=U.build(kind,0,p)
		assert(unit!=null)
		assert(int(unit.get_meta("wardrobe_parts",0))==(1 if kind=="bow" else 2))
		var a=unit.get_meta("rig_anim")
		assert(a.has_animation("idle") and a.has_animation("walk"))
		if kind=="labor":
			assert(a.has_animation("carry_walk") and a.has_animation("gather_food") and a.has_animation("gather_wood"))
			U.update_labor(unit,{"carry":6.0,"phase":"home","load":0.0,"kind":0},Vector3.ZERO)
			U.update_labor(unit,{"carry":6.0,"phase":"home","load":0.0,"kind":0},Vector3.ONE)
			assert(a.current_animation=="carry_walk")
		else:
			assert(a.has_animation("attack"))
			U.update_troop(unit,{"wait":0.94},Vector3.ZERO);assert(a.current_animation=="attack")
	var mounted=U.build("horse",1,p)
	assert(mounted!=null and mounted.has_node("Selection"))
	if not mount_pose_check(mounted):quit(1);return
	print("Rig runtime and measured wardrobe silhouette checks passed")
	quit()
