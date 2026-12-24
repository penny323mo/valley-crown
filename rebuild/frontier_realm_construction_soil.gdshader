shader_type spatial;
render_mode diffuse_burley,specular_disabled,cull_disabled;
uniform sampler2D earth_albedo:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform bool halted=false;
varying vec2 world_at;
float hash2(vec2 p){return fract(sin(dot(p,vec2(89.15,44.73)))*47915.9);}
float broad(vec2 p){
	vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
	return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+vec2(1,1)),f.x),f.y);
}
void vertex(){world_at=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec2 p=world_at;
	vec3 stone=texture(earth_albedo,p*.91).rgb;
	float wear=broad(p*.7)+.28*broad(p*2.8);
	vec3 earth=mix(vec3(.25,.20,.145),vec3(.49,.415,.30),clamp(wear*.76,0.,1.));
	ALBEDO=mix(earth,stone*vec3(.76,.72,.66),.48);
	if (halted) ALBEDO=mix(ALBEDO,vec3(.39,.26,.135),.15);
	ROUGHNESS=.97;
}
