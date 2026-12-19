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
	return setpieces

func meeting_ground(r:Node3D,a:Vector3):
	# Foot-worn meeting yard with level tracks to existing doors and the
	# main road heading east. This replaces the old fan and separate lane;
	# one cosmetic draw, no navigation, placement or obstruction changes.
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var corners=[Vector3(-2.7,0.019,-1.2),Vector3(4.5,0.019,-1.2),Vector3(4.5,0.019,2.95),Vector3(-2.7,0.019,2.95)]
	for i in [0,1,2,0,2,3]:
		st.set_normal(Vector3.UP)
		st.add_vertex(corners[i])
	var mesh=MeshInstance3D.new();mesh.mesh=st.commit()
	mesh.name="WestCommons";mesh.position=a
	mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	r.buildings.add_child(mesh)
	var m=ShaderMaterial.new();var s=Shader.new()
	s.code="""shader_type spatial; render_mode cull_disabled, specular_disabled;
	varying vec2 plot;
	void vertex(){plot=VERTEX.xz;}
	float track(vec2 p,vec2 a,vec2 b,float radius){
		vec2 d=b-a;
		float t=clamp(dot(p-a,d)/dot(d,d),0.0,1.0);
		return length(p-a-t*d)/radius;
	}
	void fragment(){
		vec2 p=plot;
		vec2 center=vec2(0.42,1.08);
		vec2 oval=(p-center)/vec2(1.39,0.70);
		float yard=length(oval);
		float radial=max(0.0,1.0-yard);
		float door=min(track(p,center,vec2(-1.53,1.95),0.34),
			track(p,center,vec2(1.35,-0.65),0.31));
		door=min(door,track(p,center,vec2(-0.04,2.44),0.35));
		float road=track(p,center,vec2(3.92,0.50),0.51);
		float mask_dist=min(yard,min(door,road));
		float rough=sin(p.x*19.2+p.y*13.4)*0.04+sin(p.x*6.1-p.y*8.5)*0.07;
		float cover=1.0-smoothstep(0.54+rough,1.0,mask_dist);
		if(cover<0.015)discard;
		// Flattened gravel at the heavily used center, with staggered, eroded
		// laid stones underneath. No curbs, walls or misleading plot outline.
		float grain=0.50+0.13*sin(p.x*43.2+p.y*29.3)+0.11*sin(p.x*13.7-p.y*71.4);
		vec3 dust=mix(vec3(0.188,0.146,0.101),vec3(0.264,0.213,0.145),grain);
		vec2 setts=p*vec2(5.6,6.9);
		setts.x+=mod(floor(setts.y),2.0)*0.5;
		vec2 cell=fract(setts);
		float bond=min(min(cell.x,1.0-cell.x),min(cell.y,1.0-cell.y));
		float aa=max(0.04,fwidth(bond));
		float stone=smoothstep(0.10-aa,0.10+aa,bond);
		float laid=smoothstep(0.08,0.47,radial)*(0.7+grain*0.3);
		vec3 gravel=mix(vec3(0.166,0.147,0.115),vec3(0.257,0.236,0.192),stone);
		ALBEDO=mix(dust,gravel,0.82*laid);
		ROUGHNESS=0.98;
		ALPHA=0.87*cover;
	}"""
	m.shader=s;mesh.material_override=m
