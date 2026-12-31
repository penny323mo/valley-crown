extends RefCounted
## Isolated Warden paid housing art trial. This helper never reads/publishes
## match state. The caller must already authorize the completed visible model.
const Grounding=preload("res://frontier_grounding.gd")
const ASSET:="res://art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn" # validated exact private native pack
const HOLDER_SCALE:=0.78
const WORLD_MODEL_SCALE:=0.168
# Full indexed world bounds from pinned vendor model + unmodified node hierarchy.
# Raw center x=0.700016..., z=0.25; bottom=-0.020293... .
const RAW_CENTER:=Vector3(0.7000160188,-0.0202931450,0.25)
# One mm ground clearance follows actual model bottom, not mesh origin.
const WORLD_GROUND_CLEARANCE:=0.001
var cached_scene:PackedScene

func mount(parent:Node3D,position:Vector3)->Node3D:
	if cached_scene==null:
		if not ResourceLoader.exists(ASSET):return null
		cached_scene=load(ASSET) as PackedScene
	if cached_scene==null:return null
	var body:=cached_scene.instantiate() as Node3D
	if body==null:return null
	var holder:=Node3D.new()
	holder.name="RealmPaidWardenTevyHouse"
	holder.position=position
	holder.scale=Vector3.ONE*HOLDER_SCALE
	parent.add_child(holder)
	holder.add_child(body)
	body.name="StrongholdHouseBody"
	var local_scale:=WORLD_MODEL_SCALE/HOLDER_SCALE
	body.scale=Vector3.ONE*local_scale
	body.position=-RAW_CENTER*local_scale+Vector3.UP*(WORLD_GROUND_CLEARANCE/HOLDER_SCALE)
	# Preserve original Warden paid-house contact decal and apron, unchanged.
	Grounding.pad_at(holder,Grounding.PAD["cottage"],"cottage")
	return holder
