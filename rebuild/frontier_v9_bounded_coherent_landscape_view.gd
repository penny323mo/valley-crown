extends "res://frontier_v9_console_district_d_lens_view.gd"
## Bounded production route integration draft. Inherit current role selection,
## direct touch, feedback, district lens, save/Continue lifecycle verbatim.
## No global TeamView, 2P, guarded, Outer or old mode changes.
const Housing=preload("res://frontier_v9_r040_paid_house.gd")
const Finish=preload("res://frontier_v9_r041_district_finish.gd")
const Workshop=preload("res://frontier_v9_r042b_workshop_query.gd")
const DistrictForest=preload("res://frontier_v9_r043_woodland_shell.gd")
const DistrictLandscape=preload("res://frontier_v9_r043e_district_contact.gd")
const VisibleCombat=preload("res://frontier_v9_bounded_visible_combat.gd")
var product_landscape
var product_landscape_attempted:=false
func _bounded_landscape_route()->bool:
	return sim!=null and OS.get_cmdline_user_args()==PackedStringArray(["--pocket-bounded-haul-save-v1"]) and _lens_scope() and sim.players.size() in [4,6] and sim.map.landscape_profile=="plain"
func _r040_scope()->bool:
	# Qualified helper compatibility alias: art is allowed only while the
	# actual scoped landscape mounted successfully. No partial hidden
	# art if texture/resource/scene initialization fails.
	return product_landscape!=null and _bounded_landscape_route()
func _release_landscape_art()->void:
	if product_landscape==null:return
	# Return every alternate render/query to exact existing original.
	for id in facilities:
		var holder:Node3D=facilities[id].model
		if not is_instance_valid(holder):continue
		var donor:=holder.get_node_or_null(Housing.NODE) as Node3D
		if is_instance_valid(donor):
			if donor.has_meta("r041_finishes"):Finish.set_enabled(donor,false,"housing")
			Housing.set_enabled(holder,donor,false)
		elif holder.get_child_count()==1:
			var body:=holder.get_child(0) as Node3D
			if is_instance_valid(body) and body.scene_file_path==Workshop.ASSET and body.has_meta("r041_finishes"):Finish.set_enabled(body,false,"siege_workshop")
	for id in resource_views:
		for piece:Node in resource_views[id]:
			if not is_instance_valid(piece) or not piece is MeshInstance3D or not piece.has_meta("r043_prior_photo"):continue
			var prior:Mesh=piece.get_meta("r043_prior_photo")
			if piece.mesh==piece.get_meta("r043_crown"):piece.mesh=prior
			piece.set_meta("belt_photo_mesh",prior)
	product_landscape.restore()
	product_landscape=null
	if terrain_art!=null:terrain_art.set_staff_overview(staff_overview)
	if sim!=null and not title_active and is_instance_valid(camera):refresh_stronghold_markers()
func _show_lab_menu():
	# Title teardown disables processing and removes the old world before
	# another refresh. Release scoped materials while that world is live.
	_release_landscape_art()
	product_landscape_attempted=false
	super._show_lab_menu()
func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	_release_landscape_art()
	product_landscape_attempted=false
	if not super.rebuild_map_view(profile,dev_map,restored):return false
	_update_product_landscape()
	return true
func _update_product_landscape()->void:
	if not _bounded_landscape_route() or terrain_art==null or not is_instance_valid(world):
		if product_landscape!=null:
			_release_landscape_art()
			product_landscape_attempted=false
		return
	if product_landscape==null and not product_landscape_attempted:
		product_landscape_attempted=true
		var candidate:=DistrictLandscape.new()
		if candidate.mount(self):product_landscape=candidate
		else:push_warning("Bounded coherent landscape held: "+candidate.failure)
	if not _r040_scope():return
	Housing.present(self)
	Finish.present(self)
	Workshop.markers(self)
	DistrictForest.present(self)
	if not product_landscape.refresh(self):
		_release_landscape_art()
		product_landscape_attempted=true
func present_troop(view:Node3D,a:Dictionary,delta:float)->void:
	if _bounded_landscape_route() and VisibleCombat.present(self,view,a,delta):return
	VisibleCombat.clear(view)
	super.present_troop(view,a,delta)

func refresh(delta:float):
	super.refresh(delta)
	_update_product_landscape()
func facility_at(ground:Vector3,ray:Vector3)->int:
	# Check the footprint and the roof projection. Security still comes
	# from the same seat-owned, finished-site gate used by sim.train.
	if not _r040_scope():return super.facility_at(ground,ray)
	var picked:=-1
	var best:=INF
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if site.owner!=seat or (not site.done and site.kind!="woodlot") or not visible_now(site.pos) or site.get("hp",1.0)<=0.0:continue
		var at:Vector3=where(site.pos)
		# New exact body authority only while this own workshop really has
		# the new fully-current visible art. Partial/current fallback keeps
		# the previous picker for the actual unchanged old body.
		if site.kind=="siege_workshop" and sim.players[site.owner].team==0 and Workshop.eligible(self,i)!=null:
			if Workshop.hit(self,i,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		if realm_forestry_ui() and site.kind=="woodlot" and sim._visible(seat,site.pos) and cell_at(ground) in sim.site_footprint(site.kind,site.pos):
			var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
			if ds<best:picked=i;best=ds
			continue
		if site.kind=="storehouse" and compact_unified_mechanics_active():
			if not enemy_tower_full_sight(i):continue
			var body5:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or StorehouseArt.hit(body5,ground,ray):
				var ds5:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds5<best:picked=i;best=ds5
			continue
		if site.kind=="watchtower":
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or Lookout.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if (sim.production_halls_enabled() or sim.valley_compact_hall_combat_enabled()) and site.kind in ["barracks","stable"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			var footprint=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)) if sim.valley_compact_hall_combat_enabled() else sim.site_footprint(site.kind,site.pos)
			if cell_at(ground) in footprint or HallArt.hit(body,ground,ray):
				var ds:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if ds<best:picked=i;best=ds
			continue
		if stronghold_dev and site.kind in ["housing","farm","market"]:
			var body:Node3D=facilities[i].model if facilities.has(i) else null
			if cell_at(ground) in sim.site_footprint(site.kind,site.pos) or TownArt.hit(body,ground,ray):
				var actual_score:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
				if actual_score<best:picked=i;best=actual_score
			continue
		var footprint_size:Vector2=sim.foundation_size(site.kind,site.get("legacy_pad",false))
		var roof:Vector3=ground+ray*((.25 if site.kind=="farm" else (1.0 if site.kind=="woodlot" else 1.65))/ray.y)
		var base_rect:=Rect2(Vector2(at.x,at.z)-footprint_size*0.5,footprint_size)
		var base2:=Vector2(ground.x,ground.z)
		var roof2:=Vector2(roof.x,roof.z)
		if not base_rect.has_point(base2) and not base_rect.has_point(roof2):continue
		var score:=minf(base2.distance_squared_to(base_rect.get_center()),roof2.distance_squared_to(base_rect.get_center()))
		if score<best:
			picked=i
			best=score
	return picked

