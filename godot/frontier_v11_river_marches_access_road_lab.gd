extends "res://frontier_v11_river_marches_access_shape_lab.gd"
## Separate exact V2 road-authority prototype. No gameplay factory/save route.
const ROAD_IDS={2:"v11_river_marches_2p_lab_v3",4:"v11_river_marches_4p_lab_v3",6:"v11_river_marches_6p_lab_v3"}
var tail_receipt:Array=[]
func valley_square_team_layout()->bool:return player_count==4 and mirror_layout_id in [IDS[4],ROAD_IDS[4]]
func valley_hex_team_layout()->bool:return player_count==6 and mirror_layout_id in [IDS[6],ROAD_IDS[6]]
func _wide_path(points:Array)->bool:
	return not points.is_empty() and points.all(func(p):return area(p,1).all(func(q):return can_walk(q)))
func _home_prefix(points:Array,home:Dictionary)->Array[Vector2i]:
	var end:=-1
	for i in points.size():
		var p:Vector2i=points[i]
		if area(p,1).any(func(q):return home.has(q)):end=i
	var result:Array[Vector2i]=[]
	if end<0 or end>=points.size()-1:return result
	# Preserve the last old road cell touching any original home survey,
	# plus one complete width-three dry exit. Nothing can alter city roads.
	for i in range(end+2):result.append(points[i])
	return result
func _blocked_union(path:Array,entry:Vector2i)->Dictionary:
	var r:Dictionary={}
	for p:Vector2i in path:
		if distance(p-entry)<=3:continue
		for q:Vector2i in area(p,2):
			if distance(q-entry)>3:r[q]=true
	return r
func _tail(prefix:Array,old:Array,seat:int,home:Dictionary,other:Array,cache:Dictionary,crown:bool)->Array[Vector2i]:
	var fail:Array[Vector2i]=[]
	if not _wide_path(prefix):return fail
	var entry:Vector2i=prefix[0];var anchor:Vector2i=prefix[-1];var endpoint:Vector2i=old[-1]
	var forbidden:=_blocked_union(other,entry)
	for p:Vector2i in home:
		for q:Vector2i in area(p,1):forbidden[q]=true
	for p:Vector2i in prefix:
		if p!=anchor:forbidden[p]=true
	# Anchor existing old, first beyond home zone, may already be in
	# neighbourhood of the old reserve only due integer edge grazing.
	forbidden.erase(anchor)
	if forbidden.has(endpoint):return fail
	# Exact world path kernel. This does not add/open a land cell.
	var tail:=spacious_path(anchor,endpoint,seat_turns(seat),forbidden,cache,crown)
	if tail.is_empty():return fail
	var combined:Array[Vector2i]=[]
	combined.assign(prefix)
	for i in range(1,tail.size()):combined.append(tail[i])
	if not _wide_path(combined):return fail
	if combined.size()-1>ceili(float(old.size()-1)*1.15):return fail
	return combined
func from_exact_regional_model(model)->bool:
	if not super.from_exact_regional_model(model):return false
	var home:Dictionary={}
	for district:Dictionary in district_cells:
		for p:Vector2i in district:home[p]=true
	var old_roads:Dictionary=artery_cells.duplicate(true)
	var next_paths:Array=[]
	var next_reserve:Dictionary={}
	for p:Vector2i in bridge_cells:next_reserve[p]=true
	for seat in player_count:
		var originals:Array=original_routes[seat]
		var prefixes:Array=[]
		for lane:Array in originals:
			var prefix:=_home_prefix(lane,home)
			if prefix.is_empty() or not _wide_path(prefix):failure="old home route prefix not preserved seat "+str(seat);return false
			prefixes.append(prefix)
		var cache:Dictionary={};var found:Array=[]
		# Stable preference for primary road, then deterministic alternate
		# ordering if both non-home tails need new independent routes.
		for order:Array in [[0,1],[1,0]]:
			var chosen:Array=[[],[]]
			var first:int=order[0];var second:int=order[1]
			var initial:Array=originals[first] if _wide_path(originals[first]) else _tail(prefixes[first],originals[first],seat,home,prefixes[second],cache,first==0)
			if initial.is_empty():continue
			chosen[first]=initial
			var reserve:=_blocked_union(initial,originals[second][0])
			var second_old:Array=originals[second]
			var unaffected:bool=_wide_path(second_old) and not second_old.any(func(q):return reserve.has(q))
			var second_lane:Array=second_old if unaffected else _tail(prefixes[second],second_old,seat,home,initial,cache,second==0)
			if second_lane.is_empty():continue
			chosen[second]=second_lane
			if chosen[second].any(func(q):return reserve.has(q)):continue
			found=chosen;break
		if found.is_empty():failure="no independent width3 non-home route-tail reroute seat "+str(seat);return false
		for lane:Array in found:
			for p:Vector2i in lane:
				for q:Vector2i in area(p,1):next_reserve[q]=true
		next_paths.append(found)
		tail_receipt.append({"old_steps":[originals[0].size()-1,originals[1].size()-1],"new_steps":[found[0].size()-1,found[1].size()-1],"retained_prefix":[prefixes[0].size(),prefixes[1].size()]})
	# No change to any real buildable/home road reservation, no hidden roads.
	for p:Vector2i in home:
		if old_roads.has(p)!=next_reserve.has(p):failure="new road alters home reserve "+str(p);return false
	artery_paths=next_paths;artery_cells=next_reserve;mirror_layout_id=ROAD_IDS[player_count]
	return true
