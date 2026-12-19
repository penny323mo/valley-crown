shader_type spatial;
render_mode diffuse_burley, specular_disabled;

uniform sampler2D forest_floor: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_forest_floor=false;
varying vec3 world_at;
void vertex() {
	world_at=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}

float q(vec2 p) {
	vec2 v=fract(p * vec2(0.1031,0.11369));
	v+=dot(v,v.yx+19.19);
	return fract((v.x+v.y)*v.x);
}
float n(vec2 p) {
	vec2 i=floor(p);
	vec2 t=fract(p);
	vec2 s=t*t*(3.0-2.0*t);
	return mix(mix(q(i),q(i+vec2(1.,0.)),s.x),mix(q(i+vec2(0.,1.)),q(i+vec2(1.,1.)),s.x),s.y);
}
void fragment(){
	vec2 p=world_at.xz;
	// Broad land-use families first. High-frequency grain should never decide
	// whether an open plot looks like a road or puddle at normal play zoom.
	float meadow=n(p*vec2(0.34,0.49));
	float grain=n(p*5.4+vec2(2.2,9.1));
	float woodland=max(smoothstep(5.1,7.4,abs(p.y)),
		smoothstep(11.8,15.0,abs(p.x)));
	// A diffuse lowland influence rather than a duplicate of the precise
	// river geometry. The existing water and road ribbons define their edges.
	float valley=1.0-smoothstep(1.0,3.9,abs(p.x-0.12*p.y));
	woodland*=1.0-0.54*valley;
	vec3 leaf=mix(vec3(0.101,0.133,0.084),vec3(0.191,0.220,0.128),meadow);
	vec3 mulch=mix(vec3(0.093,0.091,0.060),vec3(0.159,0.153,0.092),meadow);
	vec3 riparian=mix(vec3(0.100,0.144,0.100),vec3(0.143,0.187,0.128),meadow);
	vec3 ground=mix(mix(leaf,mulch,woodland),riparian,0.62*valley);
	// Real texture detail remains on the ground, but does not paint random
	// brown patches across the meadow. Let it speak most near the tree line.
	float detail=grain-0.5;
	if(has_forest_floor){
		vec3 photograph=texture(forest_floor,p*vec2(0.36,0.36)).rgb;
		float litter=dot(photograph,vec3(0.2126,0.7152,0.0722));
		detail=mix(detail,(litter-0.17)*2.0,0.37+0.49*woodland);
	}
	ALBEDO=ground*(1.0+clamp(detail,-0.48,0.5)*(0.21+0.16*woodland));
	ROUGHNESS=0.98;
}
