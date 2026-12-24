extends RefCounted
## Optional Stronghold actual body scale. Never scales nonblocking decals
## or changes model masks, resource costs, stocks, or legal sight.
const WARDEN_FACTOR:=1.60
const ASH_FACTOR:=1.35
static func fit_house(holder:Node3D,team:int)->bool:
	if holder==null or holder.get_child_count()<1:return false
	var body:=holder.get_child(0) as Node3D
	if body==null:return false
	var factor:=WARDEN_FACTOR if team==0 else ASH_FACTOR
	body.scale*=factor
	# The imported Warden origin is above its ground plane; proportional
	# local Y offset maintains the previously authored ground contact.
	body.position.y*=factor
	body.name="StrongholdHouseBody"
	return true

static func meshes(holder:Node3D)->Array:
	if holder==null:return []
	if holder.has_meta("town_body_meshes"):return holder.get_meta("town_body_meshes")
	var result:Array=[]
	for node in holder.find_children("*","MeshInstance3D",true,false):
		if node.name in ["FoundationContact","WornDoorApron"] or node.mesh==null:continue
		result.append(node)
	holder.set_meta("town_body_meshes",result)
	return result

static func hit(holder:Node3D,ground:Vector3,ray:Vector3)->bool:
	if holder==null or not holder.visible:return false
	for m:MeshInstance3D in meshes(holder):
		if m.visible and m.mesh.get_aabb().intersects_segment(m.to_local(ground-ray*6.),m.to_local(ground))!=null:return true
	return false

static func occludes(holder:Node3D,head:Vector3,ray:Vector3)->bool:
	if holder==null or not holder.visible:return false
	for m:MeshInstance3D in meshes(holder):
		if m.visible and m.mesh.get_aabb().intersects_segment(m.to_local(head),m.to_local(head-ray*8.))!=null:return true
	return false
