extends Node3D
## Batched, short-lived combat feedback based on actual simulated strikes.
const MAX_STRIKES=24
const TTL=0.28
var active:Array[Dictionary]=[]
var geometry:ImmediateMesh
var layer:MeshInstance3D
var material:StandardMaterial3D

func _ready():
	geometry=ImmediateMesh.new()
	material=StandardMaterial3D.new()
	material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	material.vertex_color_use_as_albedo=true
	material.disable_fog=true
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	layer=MeshInstance3D.new();layer.mesh=geometry
	layer.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(layer)

func clear():
	active.clear()
	geometry.clear_surfaces()

func strike(a:Vector3,b:Vector3,kind:String,target_kind:String,team:int):
	if active.size()==MAX_STRIKES:active.pop_front()
	active.append({"a":a,"b":b,"kind":kind,"target_kind":target_kind,"team":team,"left":TTL})

func triangle(a:Vector3,b:Vector3,c:Vector3,color:Color):
	for v in [a,b,c]:
		geometry.surface_set_color(color);geometry.surface_add_vertex(v)

func advance(dt:float,can_see:Callable):
	var had:bool=not active.is_empty()
	if not had:return
	for hit in active:hit.left-=dt
	active=active.filter(func(hit):return hit.left>0.0 and can_see.call(hit.a) and can_see.call(hit.b))
	geometry.clear_surfaces()
	if active.is_empty():return
	geometry.surface_begin(Mesh.PRIMITIVE_TRIANGLES,material)
	for hit in active:
		var alpha:float=hit.left/TTL
		var elapsed:float=1.0-alpha
		var tint:Color=Color("#e7cf9a") if hit.team==0 else Color("#e7ad89")
		tint.a=alpha*0.9
		var a:Vector3=hit.a+Vector3(0,0.53,0)
		var b:Vector3=hit.b+Vector3(0,0.40 if hit.target_kind=="unit" else 0.85,0)
		if hit.kind=="bow":
			var dir:Vector3=(b-a).normalized()
			var side:Vector3=Vector3.UP.cross(dir)*0.033
			var tip:Vector3=a.lerp(b,minf(1.0,elapsed*3.1))
			var tail:Vector3=tip-dir*minf(tip.distance_to(a),0.72)
			triangle(tail+side,tail-side,tip,tint)
		var forward:Vector3=(b-a).normalized()
		var right:Vector3=Vector3.UP.cross(forward)
		for i in [-1,0,1]:
			var dest:Vector3=b+(right*i*0.18+Vector3.UP*0.28+forward*0.13)*(0.3+0.7*elapsed)
			triangle(b-right*0.025,b+right*0.025,dest,tint)
	geometry.surface_end()
