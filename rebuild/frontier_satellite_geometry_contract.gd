extends RefCounted
## Geometry-only isolated design contract. Existing map identities and
## runtime never accept this proposal; no economy, save, fog, AI or view hooks.
## The audit fixture can consume this static data with a disposable map only.
const IDENTITIES:={2:"frontier_satellite_2p_v1_geometry_only",4:"frontier_satellite_4p_v1_geometry_only",6:"frontier_satellite_6p_v1_geometry_only"}
const ORIGINAL:={2:"valley_estates_v1",4:"valley_estates_square_v1",6:"valley_estates_hex_v1"}
const SEEDS:={2:[Vector2i(0,28),Vector2i(0,32),Vector2i(0,36)],4:[Vector2i(35,35),Vector2i(39,39),Vector2i(43,43)],6:[Vector2i(40,40),Vector2i(42,42),Vector2i(44,44)]}
const KINDS:=[0,1,2]
const RADIUS:=[1,2,1]
const STOCK:=[180,210,65]
const CONTACT_STEPS:={2:[57,59,66],4:[43,41,43],6:[38,39,42]}
const MASK_COUNTS:={2:86,4:172,6:198}

static func fields(layout)->Array[Dictionary]:
	var count:int=layout.player_count
	var result:Array[Dictionary]=[]
	if not ORIGINAL.has(count) or layout.mirror_layout_id!=ORIGINAL[count] or layout.profile_id!="stronghold" or layout.resource_profile!="belt" or layout.landscape_profile!="plain" or layout.resource_pattern!=0:return result
	for kind:int in KINDS:
		for i:int in count:
			var center:Vector2i=layout.rotate(SEEDS[count][kind],layout.seat_turns(i))
			var neighbours:Array[int]=[]
			neighbours.assign([0,1] if count==2 else [i,(i+1)%count])
			result.append({"center":center,"kind":kind,"radius":RADIUS[kind],"amount":STOCK[kind],"proposed_outer_flag":i+1,"neighbour_seats":neighbours})
	return result
