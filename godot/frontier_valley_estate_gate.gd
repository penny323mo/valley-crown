extends RefCounted
# This gate runs ONLY on explicit Valley Estates prototype. Exact original
# Layout and all normal Match gameplay are unchanged. No state or fog injection.
const Footprint=preload("res://frontier_team_role_occupancy.gd")
const ROLES=["farm","barracks","stable","housing","market","watchtower"]

static func legal_centers(layout,seat:int,kind:String)->Dictionary:
	var home:Dictionary=layout.district_cells[seat]
	var player:Dictionary=layout.seats[seat]
	var mask:=Footprint.cells(layout,kind,true,kind=="farm","classic")
	var result:Dictionary={}
	var along:Vector2i=layout.rotate(Vector2i.RIGHT,layout.seat_turns(seat))
	var across:Vector2i=layout.rotate(Vector2i.DOWN,layout.seat_turns(seat))
	var drive:Dictionary={}
	for x in range(-layout.yard_radius-2,2):
		for y in range(-1,2):drive[player.entry+x*along+y*across]=true
	for c:Vector2i in home:
		if not layout.can_walk(c) or layout.neutral.any(func(p):return layout.distance(c-p)<=layout.yard_radius+2):continue
		if mask.all(func(d):return home.has(c+d) and layout.can_walk(c+d) and not layout.artery_cells.has(c+d) and not drive.has(c+d)):
			result[c]=true
	return result

static func largest_component(layout,cells:Dictionary)->int:
	var left:=cells.duplicate()
	var largest:=0
	while not left.is_empty():
		var head:Vector2i=left.keys()[0]
		var connected:Dictionary=layout.spacious_reach(head,left)
		if connected.is_empty():return -1
		largest=maxi(largest,connected.size())
		for p in connected:left.erase(p)
	return largest

static func measure(layout,seat:int)->Dictionary:
	var plans:Dictionary={}
	for role in ROLES:plans[role]=largest_component(layout,legal_centers(layout,seat,role))
	var steps:PackedInt32Array=layout.distances_from(layout.seats[seat].entry)
	var stock_lengths:Array[int]=[]
	for row:Dictionary in layout.seats[seat].resources:
		var best:=1000000
		for c:Vector2i in layout.area(row.cell,3):
			if not layout.can_walk(c) or layout.distance(c-row.cell)!=3:continue
			var n:int=steps[layout.index(c)]
			if n>=0:best=mini(best,n)
		stock_lengths.append(best)
	return {"centers":plans,"stock_lengths":stock_lengths,"lanes":[layout.artery_paths[seat][0].size()-1,layout.artery_paths[seat][1].size()-1]}

static func accepts(layout)->bool:
	# Instantiate from exact same script with LEGACY to retain a real
	# baseline, rather than trusting the independent source-only screen.
	var baseline=layout.get_script().new()
	if not baseline.setup(2,"stronghold","belt","plain",0,"legacy"):return false
	var mirrored:Dictionary={}
	for seat in 2:
		var old:=measure(baseline,seat)
		var new:=measure(layout,seat)
		if seat==0:mirrored=new.duplicate(true)
		elif new!=mirrored:return false
		for role in ROLES:
			var ratio:=1.25 if role in ["farm","barracks","stable"] else .95
			if new.centers[role]<ceilf(old.centers[role]*ratio):return false
		for i in 2:
			if new.lanes[i]<old.lanes[i]*.85 or new.lanes[i]>old.lanes[i]*1.15:return false
		for i in [0,1,4,5]:
			if new.stock_lengths[i]>old.stock_lengths[i]+2:return false
		var old_total:=0
		var new_total:=0
		for i in [0,0,1,4,2,5,3]:
			old_total+=old.stock_lengths[i]
			new_total+=new.stock_lengths[i]
		if new_total>old_total*1.10:return false
	return true

# Exact, distinct gate. Retain the already actual-qualified 2P accepts()
# method unchanged. Compare against real old mirrored-square base.
static func accepts_square(layout)->bool:
	if not layout.valley_square_team_layout():return false
	var baseline=layout.get_script().new()
	if not baseline.setup(4,"stronghold","belt","plain",0,"mirror_square_v1"):return false
	var mirrored:Dictionary={}
	for seat in 4:
		var old:=measure(baseline,seat)
		var new:=measure(layout,seat)
		if seat==0:mirrored=new.duplicate(true)
		elif new!=mirrored:return false
		for role in ROLES:
			var ratio:=1.25 if role in ["farm","barracks","stable"] else .95
			if new.centers[role]<ceilf(old.centers[role]*ratio):return false
		for i in 2:
			if new.lanes[i]<old.lanes[i]*.85 or new.lanes[i]>old.lanes[i]*1.15:return false
		for i in [0,1,4,5]:
			if new.stock_lengths[i]>old.stock_lengths[i]+2:return false
		var old_total:=0
		var new_total:=0
		for i in [0,0,1,4,2,5,3]:
			old_total+=old.stock_lengths[i]
			new_total+=new.stock_lengths[i]
		if new_total>old_total*1.10:return false
	return true

# Distinct private axial gate, same strict previous thresholds; compare real old hex baseline.
static func accepts_hex(layout)->bool:
	if not layout.valley_hex_team_layout():return false
	var baseline=layout.get_script().new()
	if not baseline.setup(6,"stronghold","belt","plain",0,"mirror_hex_v1"):return false
	var mirrored:Dictionary={}
	for seat in 6:
		var old:=measure(baseline,seat)
		var new:=measure(layout,seat)
		if seat==0:mirrored=new.duplicate(true)
		elif new!=mirrored:return false
		for role in ROLES:
			var ratio:=1.25 if role in ["farm","barracks","stable"] else .95
			if new.centers[role]<ceilf(old.centers[role]*ratio):return false
		for i in 2:
			if new.lanes[i]<old.lanes[i]*.85 or new.lanes[i]>old.lanes[i]*1.15:return false
		for i in [0,1,4,5]:
			if new.stock_lengths[i]>old.stock_lengths[i]+2:return false
		var old_total:=0
		var new_total:=0
		for i in [0,0,1,4,2,5,3]:
			old_total+=old.stock_lengths[i]
			new_total+=new.stock_lengths[i]
		if new_total>old_total*1.10:return false
	return true
