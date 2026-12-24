extends "res://frontier_v9_pocket_camera_view.gd"
const MatureGate=preload("res://frontier_v9_pocket_architecture.gd")
var architecture_count:int=0
var architecture_failure:String=""
func rebuild_map_view(profile:String,dev_map:String,restored:Dictionary={})->bool:
	var ok:=super.rebuild_map_view(profile,dev_map,restored)
	architecture_count=0;architecture_failure=""
	if not ok or not _lab_scope() or not lab_wide or sim.get_script()!=FlagModel or staff_overview:return ok
	for p:Dictionary in sim.players:
		if p.team!=0:continue
		if not MatureGate.mount(keep_views[p.seat],sim.map,p,CELL):
			architecture_failure="seat "+str(p.seat)+" civic="+str(terrain_art.civic_landscape_enabled)+" meadow="+str(terrain_art.realm_meadow_photo_enabled)+" court="+str(terrain_art.town_court_ground_enabled)+" "+MatureGate.failure
			push_warning("Authentic gate architecture held: "+architecture_failure)
			return false
		architecture_count+=1
	return true
