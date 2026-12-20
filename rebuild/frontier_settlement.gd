extends RefCounted
const Grounding=preload("res://frontier_grounding.gd")
## Reusable authored architecture. Fallback is for offline debug only.
const BarracksCote=preload("res://frontier_barracks_cote.gd")
const TrainingHall=preload("res://frontier_training_hall.gd")
const StableFacade=preload("res://frontier_stable_facade.gd")
const ART="res://art/settlement/"
const PIECES={
	"cottage":["cottage.glb",0.84,0.796,0.15],
	"rider_cottage":["rider-cottage.glb",0.24,0.002,-0.16],
	"barracks":["barracks.glb",0.145,0.003,0.04],
	"stable":["stable.glb",0.224,0.002,-0.17],
	"storehouse":["storehouse.glb",0.25,0.015,0.12]
}
var library={}
func ready_count()->int:
	var ok=0
	for name in PIECES:
		if packed(name)!=null:ok+=1
	return ok
func packed(kind:String)->PackedScene:
	if library.has(kind):return library[kind]
	var path=ART+PIECES[kind][0]
	if not ResourceLoader.exists(path):return null
	var asset=load(path) as PackedScene
	if asset!=null:library[kind]=asset
	return asset
func build(parent:Node3D,position:Vector3,kind:String,team:int,team_hall:bool=false)->Node3D:
	if team_hall and kind=="barracks":
		var holder:=Node3D.new();holder.position=position;parent.add_child(holder)
		TrainingHall.new().mount(holder,Color("#4b899e") if team==0 else Color("#ac6848"))
		Grounding.apply(holder,kind)
		return holder
	if team_hall and kind=="stable":
		var holder:=Node3D.new();holder.position=position;parent.add_child(holder)
		StableFacade.new().mount(holder,Color("#4b899e") if team==0 else Color("#ac6848"))
		Grounding.pad_at(holder,Vector2(2.01,1.45),"stable")
		return holder
	var key="rider_cottage" if kind=="cottage" and team==1 else kind
	if not PIECES.has(key):return null
	var scene=packed(key)
	if scene==null:return null
	var n=Node3D.new();n.position=position;parent.add_child(n)
	var module=scene.instantiate() as Node3D;n.add_child(module)
	var config:Array=PIECES[key]
	module.scale=Vector3.ONE*config[1];module.position.y=config[2]
	module.rotation.y=config[3]
	Grounding.apply(n,key)
	if kind=="barracks":
		BarracksCote.new().mount(n,Color("#4b899e") if team==0 else Color("#ac6848"))
	return n
