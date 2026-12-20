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
var width=0
var seats:Array=[]
var neutral:Array[Vector2i]=[]
var solid=PackedByteArray()

func setup(count:int)->bool:
	if not PROFILES.has(count):return false
	player_count=count
	var spec:Array=PROFILES[count]
	hex=spec[0]
	radius=spec[1]
	base_ring=spec[2]
	inner_ring=spec[3]
	yard_radius=spec[4]
	width=2*radius+1
	seats.clear()
	neutral.clear()
	solid.resize(width*width)
	solid.fill(0)
	for y in range(-radius,radius+1):
		for x in range(-radius,radius+1):
			var p=Vector2i(x,y)
			var radial=distance(p)
			if radial>radius-1:
				solid[index(p)]=1
				continue
			var gate=mini(absi(x),absi(y))
			if hex:gate=mini(gate,absi(x+y))
			if absi(radial-inner_ring)<=2 and gate>4:solid[index(p)]=1
	for i in count:
		var turns=i*2 if count==2 else i
		var keep=rotate(Vector2i(base_ring,0),turns)
		var entry=rotate(Vector2i(base_ring-4,0),turns)
		var yards:Array[Vector2i]=[]
		var resources:Array=[]
		for offset in (HEX_PADS if hex else SQUARE_PADS):
			yards.append(keep+rotate(offset,turns))
		for row in PILES:
			var target=keep+rotate(row[0],turns)
			resources.append({"cell":target,"kind":row[1],"amount":row[2]})
			for p in area(target,2):solid[index(p)]=1
		for p in area(keep,2):solid[index(p)]=1
		seats.append({"keep":keep,"entry":entry,"yards":yards,"resources":resources})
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
	return true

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
