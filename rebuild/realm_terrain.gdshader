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
	// Use broad directional colour composition and a single independent
	// micro grain. Contrast comes from land cover, not random dirt blobs.
	float meadow=n(p*vec2(0.44,0.58));
	float grain=n(p*5.4+vec2(2.2,9.1));
	float open=smoothstep(0.24,0.76,meadow);
	float valley=1.0-smoothstep(1.0,3.9,abs(p.x-0.12*p.y));
	float border=smoothstep(10.3,15.0,abs(p.x));
	float pine_slope=smoothstep(2.0,5.4,-p.y)*smoothstep(3.7,7.0,abs(p.x));
	float outer_bank=smoothstep(4.3,7.1,abs(p.y));
	float woodland=max(border,max(pine_slope,outer_bank))*(1.0-0.58*valley);
	vec3 grass=mix(vec3(0.112,0.149,0.087),vec3(0.238,0.277,0.142),open);
	vec3 mulch=mix(vec3(0.057,0.067,0.048),vec3(0.122,0.121,0.081),meadow);
	vec3 sedge=mix(vec3(0.089,0.143,0.107),vec3(0.164,0.230,0.150),open);
	vec3 ground=mix(mix(grass,mulch,woodland),sedge,0.60*valley);
	// Compact dirt beneath the existing village apron, not a new road.
	// Away from these yards, open ground remains consistent and buildable.
	vec2 west=(p-vec2(-10.98,1.16))/vec2(2.26,1.46);
	vec2 east=(p-vec2(9.8,1.16))/vec2(2.20,1.52);
	float footfall=1.0-smoothstep(0.24,1.04,min(dot(west,west),dot(east,east))+0.13*grain);
	vec3 dirt=mix(vec3(0.132,0.104,0.074),vec3(0.214,0.172,0.120),meadow);
	ground=mix(ground,dirt,0.66*footfall);
	// Build-capable meadow carries fine turf with quiet highlights; the same
	// single photo sample has stronger mottling only on the dark tree floor.
	float detail=grain-0.50;
	if(has_forest_floor){
		vec3 photo=texture(forest_floor,p*0.53).rgb;
		float litter=dot(photo,vec3(0.2126,0.7152,0.0722));
		detail=mix(detail,(litter-0.18)*2.35,0.49+0.43*woodland);
	}
	float edge=smoothstep(14.3,16.6,abs(p.x));
	ALBEDO=ground*(1.0+clamp(detail,-0.49,0.55)*(0.34+0.31*woodland))*(1.0-0.42*edge);
	ROUGHNESS=0.98;
}
