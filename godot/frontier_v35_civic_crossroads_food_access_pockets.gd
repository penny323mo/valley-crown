extends RefCounted
## Budget-balanced alternate scenario: each outer flag controls two physical
## lateral food/timber pockets plus a central iron seam. The odd iron budget
## stays single rather than giving one side 32 and the other 33. No stock
## creation or map mutation in this planner.
const OPEN=preload("res://frontier_v35_civic_crossroads_food_access_geometry.gd")
static func records_for(map, pattern:Array)->Array[Dictionary]:
	var n:int=map.player_count
	var base:Vector2i=map.neutral[1]
	var result:Array[Dictionary]=[]
	# Each local pocket has food and wood. The central iron vein keeps
	# precisely the old amount, and all five masks are radius one.
	var local:Array=[[0,pattern[0],pattern[1],90],[0,pattern[0],-pattern[1],90],[1,pattern[2],pattern[3],105],[1,pattern[2],-pattern[3],105],[2,pattern[4],0,65]]
	for row:Array in local:
		for i:int in n:
			var d:int=row[1];var tangent:int=row[2]
			var c:Vector2i=base+(Vector2i(tangent,d) if n==2 else Vector2i(d+tangent,d-tangent))
			c=map.rotate(c,map.seat_turns(i))
			result.append({"center":c,"radius":1,"kind":row[0],"amount":row[3],"proposed_outer_flag":i+1,"neighbour_seats":[0,1] if n==2 else [i,(i+1)%n]})
	return result
static func legal(map,home:Array,records:Array[Dictionary])->bool:
	var seen:Dictionary={}
	for row:Dictionary in records:
		for cell:Vector2i in map.area(row.center,row.radius):
			if not map.can_walk(cell) or map.artery_cells.has(cell) or seen.has(cell):return false
			for district:Dictionary in home:
				if district.has(cell):return false
			for flag:Vector2i in map.neutral:
				if map.distance(cell-flag)<=map.yard_radius+3:return false
			seen[cell]=true
	return seen.size()==map.player_count*(35 if map.hex else 45)
static func choose(map,home:Array)->Array[Dictionary]:
	if map.get_script()!=OPEN or map.mirror_layout_id!=OPEN.OPENLANDS_IDS.get(map.player_count,""):return []
	# Compact, bounded templates in canonical flag-local space. Try
	# coherent triangles before moving all fields further away. The
	# entire chosen layout must qualify, never individual seat fallbacks.
	var patterns:Array=[[9,5,12,7,16],[9,7,13,7,17],[10,6,14,8,17],[10,8,14,8,18],[11,6,15,8,19]]
	if map.hex:patterns=[[6,4,8,6,11],[7,4,9,6,11],[7,5,9,7,12],[8,5,10,7,12],[8,7,11,7,13]]
	for p:Array in patterns:
		var trial:=records_for(map,p)
		if legal(map,home,trial):return trial
	return []
