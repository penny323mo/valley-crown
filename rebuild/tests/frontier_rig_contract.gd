extends SceneTree
const U=preload("res://frontier_units.gd")
const W=preload("res://frontier_equipment.gd")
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

func run():
	if not fit_check():quit(1);return
	var p=Node3D.new();root.add_child(p)
	if not verify_riders(p):quit(1);return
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
	print("Rig runtime and measured wardrobe silhouette checks passed")
	quit()
