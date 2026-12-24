extends RefCounted
## Presentation-only colors. Unknown interior must be uniform regardless
## of hidden terrain, even if a caller accidentally has a hidden class.
const UNKNOWN:=0
const GRASS:=1
const ROAD:=2
const TRAIL:=3
const WATER:=4
const HIGHLANDS:=5
const OUTSIDE:=[16,23,26]
const UNEXPLORED:=[26,38,39]
const MEMORY:=[[26,38,39],[49,62,47],[94,79,51],[76,69,49],[43,75,91],[67,67,61]]
const LIVE:=[[26,38,39],[88,110,66],[173,140,85],[136,115,72],[70,137,158],[137,132,119]]
static func color_bytes(inside:bool,tone:int,feature:int)->Array:
	if not inside:return OUTSIDE
	if tone<=0:return UNEXPLORED
	if feature not in [GRASS,ROAD,TRAIL,WATER,HIGHLANDS]:return UNEXPLORED
	return LIVE[feature] if tone==2 else MEMORY[feature]
