extends RefCounted
const Grounding=preload("res://frontier_grounding.gd")
const Workshop=preload("res://frontier_workshop.gd")

# Cosmetic staging only. Navigation, node ownership and placement exclusion
# anchors stay at the exact legacy world positions.
func watch_compound(r:Node3D,keep:Node3D)->bool:
	var gates=["wall_thin_gate_01","tower_round","wall_thin_straight_01"]
	for part in gates:
		if not r.fort_pieces.has(part):return false
	# A low gatehouse and a single watch tower. Retain the gameplay site center.
	keep.name="WestWatchCompound"
	r.fort_piece(keep,"tower_round",Vector3(-0.79,0,-0.42),0.23,Vector3(0.068,0.137,0.068))
	r.fort_piece(keep,"wall_thin_gate_01",Vector3(-0.52,0,0.48),PI/2,Vector3(0.18,0.089,0.21))
	# The long straight module pivots at its end; point it across the rear,
	# not forward into the market route and villager approach.
	r.fort_piece(keep,"wall_thin_straight_01",Vector3(-0.94,0,-0.79),PI/2,Vector3(0.15,0.061,0.134))
	keep.get_child(-1).name="RearBoundaryWall"
	Grounding.pad_at(keep,Vector2(2.5,2.28),"keep")
	# Retain prompt visual identity without a second bulky tower.
	var pole=r.PALETTE[0].to_html(false)
	r.pillar(keep,Vector3(-0.79,2.06,-0.42),0.021,0.67,"#554837")
	r.block(keep,Vector3(-0.61,2.33,-0.42),Vector3(0.36,0.24,0.026),pole)
	return true

func stage_village(r:Node3D,anchor:Vector3)->Array[Node3D]:
	var setpieces:Array[Node3D]=[]
	var left=anchor+Vector3(-1.8,0,1.35)
	var rear=anchor+Vector3(1.7,0,-1.25)
	var store=anchor+Vector3(-0.50,0,1.77)
	r.obstacles.append(left)
	r.obstacles.append(rear)
	var civic=r.settlement.build(r.buildings,left,"cottage",0)
	if civic!=null:
		civic.rotation.y=0.42
		setpieces.append(civic)
	else:r.cottage(left,r.buildings,false,false)
	var hearth=r.settlement.build(r.buildings,rear,"cottage",1)
	if hearth!=null:
		hearth.rotation.y=-0.54
		setpieces.append(hearth)
	else:r.cottage(rear,r.buildings,true,false)
	var granary=Workshop.new().build(r.buildings,store)
	if granary!=null:
		granary.rotation.y=0.61
		granary.scale*=0.94
		setpieces.append(granary)
		r.obstacles.append(granary.position)
	meeting_ground(r,anchor)
	var path=[anchor+Vector3(0.34,0,0.83),anchor+Vector3(1.28,0,1.55),anchor+Vector3(2.30,0,1.53),anchor+Vector3(3.18,0,1.05)]
	var lane=r.art_work.ribbon(r.buildings,path,0.61,0.019,0)
	lane.name="WestCommerceLane"
	(lane.material_override as ShaderMaterial).render_priority=1
	return setpieces

func meeting_ground(r:Node3D,a:Vector3):
	var plaza=Node3D.new();plaza.name="WestYard";plaza.position=a;r.buildings.add_child(plaza)
	var c=Vector3(-0.37,0.014,1.56)
	var rim=PackedVector2Array([Vector2(-2.76,1.43),Vector2(-2.01,0.83),Vector2(-0.99,0.70),Vector2(-0.24,0.91),Vector2(0.54,0.54),Vector2(1.81,0.82),Vector2(2.76,1.38),Vector2(1.64,2.06),Vector2(0.82,2.49),Vector2(-0.33,2.62),Vector2(-1.30,2.51),Vector2(-2.32,2.17)])
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rim.size():
		var a0=rim[i];var b0=rim[(i+1)%rim.size()]
		for point in [Vector3(a0.x,0.016,a0.y),c,Vector3(b0.x,0.016,b0.y)]:
			st.set_normal(Vector3.UP)
			var edge=point!=c
			st.set_uv(Vector2(1.0 if edge else 0.0,point.z))
			st.add_vertex(point)
	var m=MeshInstance3D.new();m.mesh=st.commit();plaza.add_child(m)
	m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material=ShaderMaterial.new();var shader=Shader.new()
	shader.code="""shader_type spatial; render_mode cull_disabled, specular_disabled;
	varying vec3 local_p;
	void vertex(){local_p=VERTEX;}
	void fragment(){
		vec2 p=local_p.xz;
		float q=sin(p.x*25.0+p.y*13.0)+sin(p.x*11.0-p.y*19.0);
		float edge=smoothstep(0.60+q*0.065,1.0,UV.x);
		float wear=0.50+sin(p.x*6.14+p.y*8.90)*0.26+q*0.06;
		ALBEDO=mix(vec3(0.15,0.119,0.089),vec3(0.22,0.182,0.136),wear);
		ROUGHNESS=0.98; ALPHA=(1.0-edge)*0.72;
	}"""
	material.shader=shader;m.material_override=material
