extends RefCounted
# Stage dressed building surfaces without changing any collision or map state.
static var tinted:Dictionary={}
static var ground_shader:Shader
const PAD={
	"cottage":Vector2(1.48,1.24),"rider_cottage":Vector2(1.67,1.32),
	"barracks":Vector2(2.35,1.31),"stable":Vector2(2.01,1.45),
	"storehouse":Vector2(1.40,1.37),"keep":Vector2(3.88,2.65)
}
static func apply(n:Node3D,role:String):
	var p=PAD.get(role,Vector2(1.4,1.4))
	for mesh in n.find_children("*","MeshInstance3D",true,false):
		if not mesh.mesh:continue
		for i in mesh.mesh.get_surface_count():
			var src=mesh.get_surface_override_material(i)
			if src==null:src=mesh.mesh.surface_get_material(i)
			if not src is StandardMaterial3D:continue
			var name=src.resource_name.to_lower()
			var multiplier=Color.WHITE
			if name.contains("thatch"):multiplier=Color(0.65,0.58,0.48)
			elif name.contains("tile_red"):multiplier=Color(0.69,0.62,0.60)
			elif name.contains("stone"):multiplier=Color(0.90,0.87,0.82)
			elif name.contains("plaster"):multiplier=Color(0.91,0.88,0.84)
			elif role=="cottage":multiplier=Color(0.94,0.93,0.92)
			if multiplier==Color.WHITE:continue
			var key=str(src.get_instance_id())+role
			if not tinted.has(key):
				var m=src.duplicate() as StandardMaterial3D
				m.albedo_color*=multiplier;m.roughness=maxf(m.roughness,0.86)
				m.metallic_specular=minf(m.metallic_specular,0.13)
				m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
				tinted[key]=m
			mesh.set_surface_override_material(i,tinted[key])
	pad_at(n,p,role)
static func pad_at(n:Node3D,size:Vector2,role:String):
	if ground_shader==null:
		ground_shader=Shader.new()
		ground_shader.code="""shader_type spatial;
		render_mode unshaded, cull_disabled, depth_draw_never;
		uniform int treatment=0;
		varying vec3 world_at;
		void vertex(){world_at=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;}
		void fragment(){
			vec2 p=UV*2.0-1.0;
			vec2 world=world_at.xz;
			float texture_variation=0.55+0.20*sin(world.x*7.3+world.y*4.8)+0.15*sin(world.y*13.3-world.x*15.1);
			float rect=max(abs(p.x),abs(p.y));
			float sh=1.0-smoothstep(0.56,0.95,rect+0.05*texture_variation);
			float radial=1.0-smoothstep(0.12,0.94,length(p*vec2(0.93,1.0)));
			if(treatment==0){
				ALBEDO=vec3(0.055,0.047,0.036);
				ALPHA=sh*0.48;
			}else{
				vec3 damp=vec3(0.19,0.155,0.117);
				float spacing=sin(world.y*13.0+world.x*7.0)*0.07;
				float track=(1.0-smoothstep(0.05,0.21,abs(abs(p.x+spacing)-0.26)))*radial;
				float blend=texture_variation*0.62+track*0.38;
				ALBEDO=mix(damp*0.67,damp*1.15,blend);
				ALPHA=radial*(0.30+0.25*track);
			}
		}"""
	var plane=PlaneMesh.new();plane.size=size+Vector2(0.52,0.52)
	var surface=MeshInstance3D.new();surface.name="FoundationContact";surface.mesh=plane
	surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat=ShaderMaterial.new();mat.shader=ground_shader;mat.render_priority=4
	surface.material_override=mat
	surface.position=Vector3(0,0.022,0)
	n.add_child(surface)
	if role in ["stable","barracks","storehouse","cottage","rider_cottage"]:
		var fore=PlaneMesh.new();fore.size=Vector2(size.x*1.03,1.62)
		var trace=MeshInstance3D.new();trace.name="WornDoorApron";trace.mesh=fore
		trace.position=Vector3(0,0.025,size.y/2.0+0.53)
		trace.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mud=ShaderMaterial.new();mud.shader=ground_shader; mud.set_shader_parameter("treatment",1);mud.render_priority=3
		trace.material_override=mud;n.add_child(trace)
