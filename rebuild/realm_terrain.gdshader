shader_type spatial;
render_mode diffuse_burley, specular_disabled;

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
	ROUGHNESS=0.98;
}
