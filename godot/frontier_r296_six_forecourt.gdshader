shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_disabled;
// Actual existing OccupiedPaving surface, never another ground mesh.
// Fade its physical stone/dirt court before the inherited serrated hex edge;
// already-rendered real terrain is visible underneath. No new fog state.
uniform sampler2D pavers : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D pavers_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D pavers_arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D earth : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D earth_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 home_world;
uniform vec2 entry_dir=vec2(0.,1.);
uniform bool ruined=false;
varying vec2 ground_world;
void vertex(){ground_world=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec2 rel=ground_world-home_world;
	vec2 side=vec2(entry_dir.y,-entry_dir.x);
	vec2 local=vec2(dot(rel,side),dot(rel,entry_dir));
	// Genuine original Cobblestone Floor 001 paired 2K map roles, the
	// existing 2.4m paving scale; actual photographed soil matched to six
	// current grass-path diffuse and normal UV (.41 cycles/m, same phase).
	vec2 uv=local/2.4;
	vec2 path_uv=vec2(.9063*ground_world.x-.4226*ground_world.y,.4226*ground_world.x+.9063*ground_world.y)*.41+vec2(.29,.71);
	vec3 stone=texture(pavers,uv).rgb;
	vec3 arm=texture(pavers_arm,uv).rgb;
	vec3 soil=texture(earth,path_uv).rgb;
	float grain=dot(soil,vec3(.22,.70,.08));
	// Authentic source photo grain breaks up the broad contact edge.
	// Bounded at .105m; even the missing front keep cell is outside
	// the conservative 2.67+.105m fade cutoff.
	float irregular=clamp((grain-.50)*.38,-.105,.105);
	float radial=length(local*vec2(1.0,.96));
	// Courtyard/tapered gate path, no outline traced along cell polygon.
	float inner=1.-smoothstep(1.35,2.20,radial+irregular);
	float lane=smoothstep(.15,.65,local.y)*(1.-smoothstep(.52,1.03,abs(local.x)+irregular));
	float stone_weight=clamp(max(inner,lane)*(1.-smoothstep(2.05,2.55,radial)),0.,1.);
	// Retain darker packed soil near the stone contact. Match the actual
	// underlying path texture phase near the edge, rather than drawing
	// a uniform bright plaster-coloured apron all the way to the hex.
	float contact=1.-smoothstep(1.72,2.52,radial+irregular);
	vec3 dirt=mix(soil,soil*vec3(.82,.79,.68),.43*contact);
	vec3 color=mix(dirt,stone*vec3(.89,.89,.84),stone_weight);
	ALBEDO=ruined?mix(color,vec3(.27,.24,.20),.48):color;
	ROUGHNESS=mix(.96,clamp(arm.g,.68,1.),stone_weight);
	AO=mix(1.,arm.r,stone_weight*.70);
	vec3 ns=texture(pavers_normal,uv).rgb*2.-1.;
	vec3 nd=texture(earth_normal,path_uv).rgb*2.-1.;
	vec2 sn=side*ns.x+entry_dir*ns.y;
	vec2 dn=vec2(.9063*nd.x+.4226*nd.y,-.4226*nd.x+.9063*nd.y);
	vec3 world_n=normalize(vec3(mix(dn.x*.23,sn.x*.34,stone_weight),max(mix(nd.z,ns.z,stone_weight),.18),mix(dn.y*.23,sn.y*.34,stone_weight)));
	NORMAL=normalize((VIEW_MATRIX*vec4(world_n,0.)).xyz);
	// Fade fully to actual continuous terrain before the former hard polygon
	// edge. The original occupied mesh and its authoritative callbacks remain.
	ALPHA=1.-smoothstep(1.86,2.67,radial+irregular);
	if(ALPHA<.005)discard;
}
