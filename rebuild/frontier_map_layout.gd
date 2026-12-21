extends RefCounted
## Deterministic, standalone topology for a future map selection. Not linked to
## the two-player Realm, current save format, rendering, networking or lobby.
## Square 4-neighbour geometry for 2/4 seats; axial hex 6-neighbour for 6.
const PROFILES = {
	2: [false,50,30,12,3],
	4: [false,64,44,15,3],
	6: [true,86,56,18,4],
}
const SQUARE_DIRS = [Vector2i(1,0),Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1)]
const HEX_DIRS = [Vector2i(1,0),Vector2i(0,1),Vector2i(-1,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(1,-1)]
const SQUARE_PADS = [Vector2i(-8,-7),Vector2i(0,-9),Vector2i(8,-7),Vector2i(-8,7),Vector2i(0,9),Vector2i(8,7)]
const HEX_PADS = [Vector2i(-9,-8),Vector2i(0,-11),Vector2i(9,-8),Vector2i(-9,8),Vector2i(0,11),Vector2i(9,8)]
# Stock arrays preserve the live game's food/wood/iron order. Values are map
# design data, not a claim of match pacing or balance for an unbuilt mode.
const PILES = [
	[Vector2i(-16,-10),0,110], [Vector2i(-16,0),1,140], [Vector2i(-16,10),2,60],
	[Vector2i(16,-10),2,60], [Vector2i(16,0),1,140], [Vector2i(16,10),0,110],
]
var player_count=0
var hex=false
var radius=0
var base_ring=0
var inner_ring=0
var yard_radius=0
var central_gate_half_width=4
var width=0
var seats:Array=[]
var neutral:Array[Vector2i]=[]
var solid=PackedByteArray()
# Only resource contributions are removable. Borders, banks and keeps stay
# solid even if a resource mask ever overlaps them.
var stock_mask:Dictionary={}
var stock_cover:Dictionary={}
var static_solid=PackedByteArray()
var reclaimed:Dictionary={}

func setup(count:int)->bool:
	if not PROFILES.has(count):return false
	player_count=count
	var spec:Array=PROFILES[count]
	hex=spec[0]
	radius=spec[1]
	base_ring=spec[2]
	inner_ring=spec[3]
	yard_radius=spec[4]
	# Leave two wider shoulders where independent foundations can narrow the main road.
	central_gate_half_width=6 if count in [4,6] else 4
	width=2*radius+1
	seats.clear()
	neutral.clear()
	solid.resize(width*width)
	solid.fill(0)
	stock_mask.clear()
	stock_cover.clear()
	reclaimed.clear()
	for y in range(-radius,radius+1):
		for x in range(-radius,radius+1):
			var p=Vector2i(x,y)
			var radial=distance(p)
			if radial>radius-1:
				solid[index(p)]=1
				continue
			var gate=mini(absi(x),absi(y))
			if hex:gate=mini(gate,absi(x+y))
			if absi(radial-inner_ring)<=2 and gate>central_gate_half_width:solid[index(p)]=1
	for i in count:
		var turns=i*2 if count==2 else i
		var keep=rotate(Vector2i(base_ring,0),turns)
		var entry=rotate(Vector2i(base_ring-4,0),turns)
		var yards:Array[Vector2i]=[]
		var resources:Array=[]
		for offset in (HEX_PADS if hex else SQUARE_PADS):
			yards.append(keep+rotate(offset,turns))
		for row in PILES:
			var offset:Vector2i=row[0]
			# Keep both stocks and all yards; open one axial tile at the 4-seat inside choke.
			if count==4 and offset==Vector2i(-16,0):offset.x-=1
			var target=keep+rotate(offset,turns)
			resources.append({"cell":target,"kind":row[1],"amount":row[2]})
			# Keep the pine grove buffer unchanged. Food and iron clusters use
			# the central one-cell ring, matching their smaller ground footprint.
			# Keep the 6-seat inner iron outcrop's existing route screen:
			# trimming it cuts a cell from both adjacent seat-to-seat approaches.
			var tight:bool=count in [4,6] and row[1]!=1
			if count==6 and offset==Vector2i(-16,10):tight=false
			var stock_radius:=1 if tight else 2
			stock_mask[target]=area(target,stock_radius)
		for p in area(keep,2):solid[index(p)]=1
		seats.append({"keep":keep,"entry":entry,"yards":yards,"resources":resources})
	static_solid=solid.duplicate()
	for center in stock_mask:
		for tile in stock_mask[center]:
			var i:=index(tile)
			stock_cover[i]=int(stock_cover.get(i,0))+1
			solid[i]=1
	neutral.append(Vector2i.ZERO)
	if count==2:
		neutral.append(Vector2i(0,inner_ring+7))
		neutral.append(Vector2i(0,-inner_ring-7))
	else:
		for i in count:
			var sum:Vector2i=seats[i].keep+seats[(i+1)%count].keep
			@warning_ignore("integer_division")
			var midpoint=Vector2i(sum.x/2,sum.y/2)
			neutral.append(midpoint)
	var default_teams=contiguous_assignment()
	for i in player_count:
		seats[i]["team"]=default_teams[i]
		seats[i]["role"]=role_for_seat(default_teams,i)
	return true

## Remove one exhausted starting site. Remaining stock masks and base terrain
## stay solid; repeated release of the same center has no effect.
func release_exhausted_stock(center:Vector2i)->bool:
	if not stock_mask.has(center):return false
	var opened:=false
	for tile in stock_mask[center]:
		var i:=index(tile)
		var cover:=int(stock_cover[i])-1
		if cover==0:
			stock_cover.erase(i)
			if static_solid[i]==0:
				solid[i]=0
				reclaimed[tile]=true
				opened=true
		else:stock_cover[i]=cover
	stock_mask.erase(center)
	return opened


func rotate(p:Vector2i,turns:int)->Vector2i:
	for i in turns:
		p=Vector2i(-p.y,p.x+p.y) if hex else Vector2i(-p.y,p.x)
	return p

func distance(p:Vector2i)->int:
	var d=maxi(absi(p.x),absi(p.y))
	return maxi(d,absi(p.x+p.y)) if hex else d

func area(center:Vector2i,r:int)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	for y in range(-r,r+1):
		for x in range(-r,r+1):
			var p=Vector2i(x,y)
			if distance(p)<=r:result.append(center+p)
	return result

func index(p:Vector2i)->int:
	return (p.y+radius)*width+p.x+radius

func decode(id:int)->Vector2i:
	@warning_ignore("integer_division")
	var row=id/width
	return Vector2i(id%width-radius,row-radius)

func can_walk(p:Vector2i,flank_only:bool=false)->bool:
	if distance(p)>radius-1 or (flank_only and distance(p)<=inner_ring+2):return false
	return solid[index(p)]==0

func distances_from(origin:Vector2i,flank_only:bool=false)->PackedInt32Array:
	var steps=PackedInt32Array()
	steps.resize(width*width)
	steps.fill(-1)
	if not can_walk(origin,flank_only):return steps
	var queue=PackedInt32Array([index(origin)])
	steps[queue[0]]=0
	var cursor=0
	var neighbors=HEX_DIRS if hex else SQUARE_DIRS
	while cursor<queue.size():
		var id=queue[cursor]
		cursor+=1
		var p=decode(id)
		for offset in neighbors:
			var q=p+offset
			if not can_walk(q,flank_only):continue
			var next=index(q)
			if steps[next]>=0:continue
			steps[next]=steps[id]+1
			queue.append(next)
	return steps

func world_position(p:Vector2i,cell_size:float)->Vector2:
	# Equal physical neighbour spacings around six seats.
	if hex:return Vector2(float(p.x)+0.5*float(p.y),sqrt(3.0)*0.5*float(p.y))*cell_size
	return Vector2(p)*cell_size


## A versus team occupies a contiguous half of the ring. For 4/6 seats, an
## alternating layout has the same unlabelled distance histogram but exposes
## every seat to a nearer rival than ally. Reject that layout explicitly.
func contiguous_assignment()->Array[int]:
	var assignment:Array[int]=[]
	for i in player_count:
		assignment.append(0 if 2*i<player_count else 1)
	return assignment

func validate_team_assignment(assignment:Array)->bool:
	if player_count not in [2,4,6] or assignment.size()!=player_count:return false
	if assignment.any(func(team): return typeof(team)!=TYPE_INT or team not in [0,1]):return false
	@warning_ignore("integer_division")
	var half=player_count/2
	if assignment.count(0)!=half:return false
	var transitions=0
	for i in player_count:
		if assignment[i]!=assignment[(i+1)%player_count]:transitions+=1
		if assignment[i]==assignment[(i+half)%player_count]:return false
	return transitions==2

func role_for_seat(assignment:Array,seat:int)->String:
	var team:int=assignment[seat]
	var ccw=assignment[(seat+player_count-1)%player_count]!=team
	var cw=assignment[(seat+1)%player_count]!=team
	if ccw and cw:return "solo"
	if ccw:return "flank_ccw"
	if cw:return "flank_cw"
	return "support"

func describe_teams(assignment:Array=[])->Dictionary:
	if assignment.is_empty():assignment=contiguous_assignment()
	if not validate_team_assignment(assignment):
		return {"valid":false,"reason":"two_contiguous_equal_halves_required"}
	@warning_ignore("integer_division")
	var half=player_count/2
	# The opposed seat and opposed landmark rotate 180 degrees in either grid.
	var half_turn=3 if hex else 2
	var normal:Array[PackedInt32Array]=[]
	var outside:Array[PackedInt32Array]=[]
	for seat in seats:
		normal.append(distances_from(seat.entry))
		outside.append(distances_from(seat.entry,true))
	var report_seats:Array=[]
	for i in player_count:
		var allies:Array=[]
		var enemies:Array=[]
		var allies_outer:Array=[]
		var enemies_outer:Array=[]
		for j in player_count:
			if j==i:continue
			var target=index(seats[j].entry)
			if assignment[i]==assignment[j]:
				allies.append(normal[i][target])
				allies_outer.append(outside[i][target])
			else:
				enemies.append(normal[i][target])
				enemies_outer.append(outside[i][target])
		allies.sort()
		enemies.sort()
		allies_outer.sort()
		enemies_outer.sort()
		report_seats.append({"seat":i,"team":assignment[i],"role":role_for_seat(assignment,i),
			"opposed_seat":(i+half)%player_count,"ally_steps":allies,"rival_steps":enemies,
			"ally_outer_steps":allies_outer,"rival_outer_steps":enemies_outer})
	var landmarks:Array=[]
	var pool=[0,0]
	var shared=0
	for i in neutral.size():
		var landmark=neutral[i]
		var physical=index(landmark)
		var steps_by_seat:Array=[]
		var by_team=[[],[]]
		for j in player_count:
			var cost=normal[j][physical]
			steps_by_seat.append(cost)
			by_team[assignment[j]].append(cost)
		by_team[0].sort()
		by_team[1].sort()
		var earliest=[by_team[0][0],by_team[1][0]]
		var advantage:int=earliest[1]-earliest[0]
		var category="center" if i==0 else "shared"
		if advantage==0:
			shared+=1
		else:
			var advantaged=0 if advantage>0 else 1
			pool[advantaged]+=1
			category="near_team_%d"%advantaged
		landmarks.append({"landmark":i,"cell":landmark,"class":category,
			"opposed_landmark":neutral.find(rotate(landmark,half_turn)),
			"steps_by_seat":steps_by_seat,"ranked_access_by_team":by_team,
			"earliest_by_team":earliest,"advantage_steps":advantage})
	return {"valid":true,"assignment":assignment.duplicate(),"seats":report_seats,"landmarks":landmarks,
		"near_landmark_counts":pool,"shared_landmarks":shared}
