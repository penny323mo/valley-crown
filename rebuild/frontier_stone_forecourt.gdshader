shader_type spatial;
render_mode diffuse_burley, specular_disabled, cull_disabled;
// Original occupied tile mesh only. No new visual geometry, displacement,
// map reads, actor data, nav or fog inputs. Entry is the public authored seat entry.
uniform sampler2D pavers : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D pavers_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D pavers_arm : repeat_enable, filter_linear_mipmap;
uniform sampler2D earth : source_color, repeat_enable, filter_linear_mipmap;
uniform vec2 home_world;
uniform vec2 entry_dir=vec2(0.,1.);
uniform float cell_size=.85;
uniform bool axial_hex=false;
uniform bool ash_team=false;
uniform bool ruined=false;
varying vec2 ground_world;
float radial(vec2 ground) {
	vec2 w=(ground-home_world)/cell_size;
	if (!axial_hex) return max(abs(w.x),abs(w.y));
	float r=w.y/.8660254;
	float q=w.x-.5*r;
	return max(abs(q),max(abs(r),abs(q+r)));
}
void vertex() { ground_world=(MODEL_MATRIX*vec4(VERTEX,1.)).xz; }
void fragment() {
	vec2 rel=ground_world-home_world;
	vec2 lateral_dir=vec2(entry_dir.y,-entry_dir.x);
	vec2 local=vec2(dot(rel,lateral_dir),dot(rel,entry_dir));
	vec2 uv=local/2.4; // source cobblestone scan is 2.4m across
	vec3 stone=texture(pavers,uv).rgb;
	vec3 dirt_scan=texture(earth,ground_world*.65).rgb;
	vec3 dirt=mix(dirt_scan,vec3(.42,.36,.25),.52);
	// Broad court; its stone route narrows toward the existing gate/entry.
	// The geometry itself remains clipped to exactly the original occupied cells.
	float irregular=.07*sin(local.x*4.2+local.y*.90)+.055*cos(local.y*3.4-local.x*.8);
	float inner=1.-smoothstep(1.35,2.35,radial(ground_world)+irregular);
	float ahead=smoothstep(.15,.8,local.y/cell_size);
	float lane=1.-smoothstep(.75,1.35,abs(local.x/cell_size)+irregular);
	float margin=1.-smoothstep(2.95,3.50,radial(ground_world));
	float stone_weight=clamp(max(inner,ahead*lane)*margin,0.,1.);
	vec3 trim=ash_team?vec3(1.04,.91,.74):vec3(.96,1.00,.92);
	vec3 color=mix(dirt,stone*trim,stone_weight);
	ALBEDO=ruined?mix(color,vec3(.27,.24,.20),.48):color;
	vec3 arm=texture(pavers_arm,uv).rgb;
	ROUGHNESS=mix(.96,clamp(arm.g,.68,1.),stone_weight);
	AO=mix(1.,arm.r,stone_weight*.75);
	// Source GL normal mapped with the same entry-oriented planar basis.
	// No reliance on generated tangents: existing plaza tiles have no tangents.
	vec3 n=texture(pavers_normal,uv).rgb*2.-1.;
	vec2 xz=lateral_dir*n.x+entry_dir*n.y;
	vec3 world_n=normalize(vec3(xz.x*.34*stone_weight,max(n.z,.1),xz.y*.34*stone_weight));
	NORMAL=normalize((VIEW_MATRIX*vec4(world_n,0.)).xyz);
}
