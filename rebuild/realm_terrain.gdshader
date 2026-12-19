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
	float broad=n(p*0.37)*0.60+n(p*0.87)*0.27+n(p*3.8)*0.13;
	float grit=n(p*13.0)*0.22+n(p*4.9)*0.78;
	vec3 green=mix(vec3(0.092,0.122,0.071),vec3(0.193,0.206,0.096),broad);
	vec3 soil=mix(vec3(0.16,0.122,0.076),vec3(0.29,0.223,0.133),grit);
	float damp=smoothstep(0.0,4.0,abs(p.x-0.6*sin(p.y*0.4)));
	float wear=smoothstep(0.46,0.75,broad+0.07*grit-0.15*(1.0-damp));
	ALBEDO=mix(green,soil,wear)*(0.82+0.34*grit);
	if(has_forest_floor){
		vec3 photograph=texture(forest_floor,p/3.4).rgb;
		float leaf_density=smoothstep(0.38,0.72,n(p*0.51)+0.18*n(p*1.27));
		float brightness=clamp(0.75+dot(photograph,vec3(0.2126,0.7152,0.0722))*1.7,0.78,1.28);
		vec3 litter=ALBEDO*brightness*vec3(1.13,1.0,0.93);
		ALBEDO=mix(ALBEDO,litter,0.34+0.62*leaf_density);
	}
	ROUGHNESS=0.98;
}
