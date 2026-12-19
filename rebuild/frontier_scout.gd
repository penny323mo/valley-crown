extends RefCounted
## Player-side visibility only. Board coordinates match the simulation.
const SIZE=Vector2i(128,72)
const FIELD=Vector2(960,540)
const UNKNOWN=0
const EXPLORED=1
const VISIBLE=2
const TICK=0.14
const FOG=preload("res://frontier_scout.gdshader")
var cells=PackedByteArray()
var seen=PackedByteArray()
var matte=PackedByteArray()
var pixels:Image
var picture:ImageTexture
var elapsed=0.0

func _init():
	cells.resize(SIZE.x*SIZE.y)
	seen.resize(SIZE.x*SIZE.y)
	# Neutral smoke pattern: independent of road, terrain and unit positions.
	# Green is static art; only red stores actual game knowledge.
	matte.resize(SIZE.x*SIZE.y*2)
	var haze=FastNoiseLite.new()
	haze.seed=15017;haze.frequency=0.061
	haze.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	haze.fractal_octaves=3;haze.fractal_gain=0.43
	for y in SIZE.y:
		for x in SIZE.x:
			var broad=haze.get_noise_2d(float(x)*0.56,float(y)*1.24)
			var detail=haze.get_noise_2d(float(x)*1.48+91.0,float(y)*2.42+73.0)
			var band=clampf(0.50+broad*0.72+detail*0.12,0.0,1.0)
			matte[(y*SIZE.x+x)*2+1]=roundi(band*255.0)
	pixels=Image.create_from_data(SIZE.x,SIZE.y,false,Image.FORMAT_RG8,matte)
	picture=ImageTexture.create_from_image(pixels)

func reset():
	cells.fill(0)
	seen.fill(0)
	elapsed=0.0
	for i in cells.size():matte[i*2]=0
	_upload()

func overlay(parent:Node3D)->MeshInstance3D:
	var layer=MeshInstance3D.new()
	# Extend the same matte over the projected front edge of the half-metre terrain box.
	# Board UVs and simulation bounds do not grow with this render-only margin.
	var plane=PlaneMesh.new();plane.size=Vector2(33,24)
	layer.mesh=plane
	layer.position=Vector3(0,0.145,(270.0-255.0)/33.0)
	layer.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var shader=ShaderMaterial.new()
	shader.shader=FOG;shader.render_priority=64;shader.set_shader_parameter("vision",picture)
	layer.material_override=shader
	parent.add_child(layer)
	return layer

func step(dt:float,revealers:Array,force:bool=false)->bool:
	elapsed+=maxf(0.0,dt)
	if not force and elapsed<TICK:return false
	elapsed=fmod(elapsed,TICK)
	cells.fill(0)
	for source in revealers:
		_reveal(source.pos,float(source.radius))
	for i in cells.size():
		if cells[i]>0:
			cells[i]=255;seen[i]=1
		elif seen[i]>0:cells[i]=110
		matte[i*2]=cells[i]
	_upload()
	return true

func _upload():
	pixels.set_data(SIZE.x,SIZE.y,false,Image.FORMAT_RG8,matte)
	picture.update(pixels)

func _reveal(p:Vector2,r:float):
	if r<=0.0 or not p.is_finite():return
	var scaled=Vector2(SIZE)/FIELD
	var lo=Vector2i(((p-Vector2.ONE*r)*scaled).floor()).clamp(Vector2i.ZERO,SIZE-Vector2i.ONE)
	var hi=Vector2i(((p+Vector2.ONE*r)*scaled).ceil()).clamp(Vector2i.ZERO,SIZE-Vector2i.ONE)
	for y in range(lo.y,hi.y+1):
		for x in range(lo.x,hi.x+1):
			var center=(Vector2(x,y)+Vector2(0.5,0.5))/scaled
			if p.distance_squared_to(center)<=r*r:cells[y*SIZE.x+x]=1

func state(p:Vector2)->int:
	if not p.is_finite() or p.x<0 or p.y<0 or p.x>=FIELD.x or p.y>=FIELD.y:return UNKNOWN
	var xy=Vector2i(p*Vector2(SIZE)/FIELD)
	var value=cells[xy.y*SIZE.x+xy.x]
	return VISIBLE if value==255 else (EXPLORED if value>0 else UNKNOWN)

func can_show_mobile(team:int,p:Vector2)->bool:
	return team==0 or state(p)==VISIBLE
