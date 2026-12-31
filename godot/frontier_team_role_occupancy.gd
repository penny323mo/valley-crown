extends RefCounted
## 4/6-seat placement geometry around the measured low-body envelopes.
## Symmetric union preserves whole seat rotations and supports fixed-yaw assets.
const CELL:=0.85
const HALF={"barracks":Vector2(1.54,0.92),"stable":Vector2(1.84,1.21),"housing":Vector2(1.10,0.90),"farm":Vector2(1.35,1.00),"woodlot":Vector2(1.36,1.25),"siege_workshop":Vector2(1.84,1.21),"market":Vector2(1.35,1.00),"watchtower":Vector2(0.85,0.85)}

const HALL_DIMS={"barracks":Vector2(4.70,2.50),"stable":Vector2(4.65,3.10)}

static func profile_dims(kind:String,estate:bool=false,settlement:String="classic")->Vector2:
	if settlement in ["production_halls","production_halls_combat"] and HALL_DIMS.has(kind):return HALL_DIMS[kind]
	return Vector2(4.0,3.0) if estate and kind=="farm" else 2.0*HALF[kind]

static func vertices(layout:RefCounted)->Array[Vector2]:
	var h:=CELL*0.5
	if not layout.hex:return [Vector2(-h,-h),Vector2(h,-h),Vector2(h,h),Vector2(-h,h)]
	var z:=CELL/sqrt(3.0)
	return [Vector2(0,-z),Vector2(h,-z*0.5),Vector2(h,z*0.5),Vector2(0,z),Vector2(-h,z*0.5),Vector2(-h,-z*0.5)]

static func convex_overlap(a:Array[Vector2],b:Array[Vector2])->bool:
	for polygon in [a,b]:
		for i in polygon.size():
			var delta:Vector2=polygon[(i+1)%polygon.size()]-polygon[i]
			var axis:=Vector2(-delta.y,delta.x).normalized()
			var amin:=INF;var amax:=-INF
			var bmin:=INF;var bmax:=-INF
			for p in a:
				var x:=p.dot(axis)
				amin=minf(amin,x);amax=maxf(amax,x)
			for p in b:
				var x:=p.dot(axis)
				bmin=minf(bmin,x);bmax=maxf(bmax,x)
			if amax<bmin-0.00001 or bmax<amin-0.00001:return false
	return true

static func cells(layout:RefCounted,kind:String,symmetric:bool,estate:bool=false,settlement:String="classic")->Array[Vector2i]:
	var half:Vector2=profile_dims(kind,estate,settlement)*.5
	var corners:Array[Vector2]=[-half,Vector2(half.x,-half.y),half,Vector2(-half.x,half.y)]
	var polygons:Array=[]
	var turns:int=(6 if layout.hex else 4) if symmetric else 1
	for i in turns:
		var model:Array[Vector2]=[]
		for p in corners:model.append(p.rotated(TAU*float(i)/float(turns)))
		polygons.append(model)
	var tile:=vertices(layout)
	var answer:Array[Vector2i]=[]
	for id in layout.area(Vector2i.ZERO,4):
		var world:Vector2=layout.world_position(id,CELL)
		var placed:Array[Vector2]=[]
		for p in tile:placed.append(p+world)
		for rotated in polygons:
			if not convex_overlap(placed,rotated):continue
			answer.append(id);break
	return answer

static func perimeter(layout:RefCounted,occupancy:Array[Vector2i],center:Vector2i)->Array[Vector2i]:
	var dirs:Array=layout.HEX_DIRS if layout.hex else layout.SQUARE_DIRS
	var seen:Dictionary={}
	for p in occupancy:
		for d in dirs:
			var neighbor:Vector2i=p+d
			if neighbor not in occupancy:seen[center+neighbor]=true
	var ret:Array[Vector2i]=[]
	for q in seen:ret.append(q)
	return ret
