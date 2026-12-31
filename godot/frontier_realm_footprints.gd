extends RefCounted
## Construction-only lower mesh envelopes in Realm world units.
## Not visual hit targets, resource avoidance distances or navigation colliders.
const GAP:=0.045
static func at(position:Vector3,kind:String,faction:String)->Array:
	var local:Array=[]
	match kind:
		"cottage":
			# Player housing is the same imported cottage for either faction.
			local=[Rect2(-0.80,-0.71,1.60,1.41)]
		"barracks":
			if faction=="wardens":
				# Full flat masonry base plus narrow entrance canopy footing.
				local=[Rect2(-1.23,-0.88,2.46,1.56),Rect2(-1.07,0.68,1.27,0.52)]
			else:
				# Scaled Tithe Barn ground section; exclude the eaves and cote.
				local=[Rect2(-1.33,-0.71,2.66,1.42)]
		"stable":
			local=[Rect2(-1.30,-0.71,2.54,1.56)]
	var center:=Vector2(position.x,position.z)
	return local.map(func(r:Rect2):return Rect2(r.position+center,r.size))

static func conflicts(occupied:Array,position:Vector3,kind:String,faction:String)->bool:
	for candidate in at(position,kind,faction):
		for reserved in occupied:
			if candidate.grow(GAP).intersects(reserved):return true
	return false
