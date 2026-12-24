extends "res://frontier_compact_satellite_match.gd"
## Distinct private outer model. Reuses recovered V9 actual old terrain,
## satellite/storehouse/fortified mechanics and ordinary initial allocation.
## No older codec accepts this exact script/type.
const Roster=preload("res://frontier_v9_roster_plan.gd")
const ROSTER_PROFILE:="v9_dispersed_roster_lab_v1"
const ROSTER_IDS:={2:"v9_dispersed_roster_lab_2p_v1",4:"v9_dispersed_roster_lab_4p_v1",6:"v9_dispersed_roster_lab_6p_v1"}
var roster_identity:=""
var roster_plan:Dictionary={}
var roster_failure:=""
var roster_ready:=false
var _roster_boot:=false
var _roster_used:Array[int]=[]

func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if not ROSTER_IDS.has(count) or requested_layout_identity!=ROSTER_IDS[count] or requested_development!=ROSTER_PROFILE or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
	roster_ready=false;roster_identity="";roster_plan.clear();roster_failure="";_roster_used.clear()
	for seat:int in count:_roster_used.append(0)
	_roster_boot=true
	# Historic inner IDs remain exact because actual physical terrain and
	# V9 capabilities are unchanged. New outer setup/persistence identity.
	var ok:=super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,SATELLITE_PROFILE,SatelliteGeometry.IDENTITIES[count])
	_roster_boot=false
	if not ok or not roster_failure.is_empty() or roster_plan.is_empty() or not _roster_used.all(func(v):return v==9):return false
	# Parent gather is ordinary actual route allocation during setup.
	for p:Dictionary in players:
		for i:int in p.worker_ids.size():
			var a:Dictionary=people[p.worker_ids[i]]
			if a.mode!="gather" or a.job!=p.stocks[Roster.JOBS[i]]:roster_failure="ordinary initial gather not accepted";return false
	roster_identity=requested_layout_identity;roster_ready=true
	return roster_enabled()

func roster_enabled()->bool:
	return roster_ready and ROSTER_IDS.get(players.size(),"")==roster_identity and satellite_enabled() and storehouse_enabled() and doctrine_enabled()

func _spawn(seat:int,kind:String,at:Vector2i)->int:
	if not _roster_boot:return super._spawn(seat,kind,at)
	if roster_plan.is_empty() and roster_failure.is_empty():
		roster_plan=Roster.plan(map)
		if roster_plan.is_empty():roster_failure="no exact common 9-role opening geometry"
	if not roster_failure.is_empty():return super._spawn(seat,kind,at)
	var role:int=_roster_used[seat]
	if role<0 or role>=9 or kind!=("worker" if role<7 else ("spear" if role==7 else "bow")):
		roster_failure="unexpected actual opening spawn role";return super._spawn(seat,kind,at)
	_roster_used[seat]+=1
	# Ordinary authoritative spawn from selected legal cell before first
	# actual tick. No teleport after game start; all later births unchanged.
	return super._spawn(seat,kind,roster_plan.seats[seat][role])
