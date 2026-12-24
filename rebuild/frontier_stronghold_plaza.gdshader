shader_type spatial;
render_mode diffuse_burley, specular_disabled, cull_disabled;

// Existing licensed modular fort albedo, sampled only on actual occupied
// polygon geometry. No map, visibility, stock, actor, or path data.
uniform sampler2D masonry : source_color, filter_linear_mipmap_anisotropic;
uniform vec2 home_world;
uniform float cell_size = .85;
uniform bool axial_hex = false;
uniform bool ruined = false;
varying vec2 ground_world;

float patch_hash(vec2 p) {
	return fract(sin(dot(p,vec2(21.71,93.41))) * 41823.112);
}
float radial(vec2 ground) {
	vec2 w=(ground-home_world)/cell_size;
	if (!axial_hex) return max(abs(w.x),abs(w.y));
	float r=w.y/.8660254;
	float q=w.x-.5*r;
	return max(abs(q),max(abs(r),abs(q+r)));
}
void vertex() {
	ground_world=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}
void fragment() {
	vec2 p=ground_world;
	// Warm, pale worn limestone from actual source albedo. Lift baked dark
	// scan values towards a matte natural stone white; keep photographed detail.
	vec3 scan=texture(masonry,p*.65).rgb;
	vec3 limestone=mix(scan,vec3(.67,.61,.51),.70);
	// Broad staggered hand-laid masonry courses, visible at phone scale,
	// subtle random slab tone, shallow dusty mortar not a black checker grid.
	float row=floor(p.y/.46);
	vec2 uv=vec2(p.x/.62+mod(row,2.)*.5,p.y/.46);
	vec2 block=floor(uv),local=fract(uv);
	float irregular=.025*(patch_hash(block)-.5);
	vec2 edge=min(local,1.-local);
	float mortar=1.-smoothstep(.018,.070,min(edge.x,edge.y)+irregular);
	float slab_var=(patch_hash(block)-.5)*.105;
	vec3 slab=clamp(limestone+slab_var,0.,1.);
	vec3 fill=mix(slab,vec3(.43,.385,.30),mortar*.66);
	// Preserve every occupied cell with continuous pale compacted aggregate,
	// with a softly irregular smaller inner stone plaza. Never paint beyond
	// the exact existing physical R3 square/hex tiled polygon.
	float ripple=.12*sin(p.x*1.6+p.y*.41)+.09*cos(p.y*2.1-p.x*.4);
	float apron=smoothstep(2.15,3.23,radial(p)+ripple);
	vec3 gravel=mix(scan,vec3(.40,.355,.27),.76);
	vec3 color=mix(fill,gravel,apron);
	ALBEDO=ruined ? mix(color,vec3(.28,.25,.21),.45) : color;
	ROUGHNESS=.94;
}
