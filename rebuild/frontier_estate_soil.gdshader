shader_type spatial;
render_mode diffuse_burley,specular_disabled,cull_disabled;

// Actual occupied headland geometry only, no visibility/world model reads.
// Previously owned project earth albedo reused when available.
uniform sampler2D earth_albedo : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform bool use_earth=false;
uniform vec2 field_center;
uniform bool axial_hex=false;
uniform bool photographed=false;
varying vec2 world_at;
float h(vec2 p){return fract(sin(dot(p,vec2(67.71,19.37)))*45173.347);}
float rolling(vec2 p){
	vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
	return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);
}
float radius_at(vec2 p){
	vec2 w=(p-field_center)/.85;
	if (!axial_hex) return max(abs(w.x),abs(w.y));
	float r=w.y/.8660254,q=w.x-r*.5;
	return max(abs(q),max(abs(r),abs(q+r)));
}
void vertex(){world_at=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec2 p=world_at;
	float worn=rolling(p*.61+vec2(4.37,2.71));
	float fleck=rolling(p*2.1);
	vec3 compacted=mix(vec3(.31,.24,.155),vec3(.48,.39,.26),worn*.68+fleck*.20);
	if (use_earth){
		vec3 scan=texture(earth_albedo,p*.72).rgb;
		compacted=mix(compacted,scan*vec3(.78,.72,.62),.32);
	}
	// Irregular color weathering inside the real geometric outline;
	// no transparency or grass-like masking of actually occupied cells.
	float rag=.13*sin(p.x*1.69+p.y*.58)+.11*cos(p.y*2.07-p.x*.46);
	float edge=smoothstep(1.55,3.0,radius_at(p)+rag);
	compacted=mix(compacted,vec3(.34,.285,.205),edge*.38);
	if (photographed){
		// Actual occupied margin remains opaque: muted cultivated earth with organically weathered inner edge.
		vec3 dry=mix(vec3(.29,.245,.178),vec3(.42,.36,.269),worn*.65+fleck*.20);
		if (use_earth) dry=mix(dry,texture(earth_albedo,p*.72).rgb*vec3(.81,.76,.66),.55);
		compacted=mix(dry,vec3(.37,.34,.245),smoothstep(1.75,2.95,radius_at(p)+rag)*.42);
	}
	ALBEDO=compacted;ROUGHNESS=.95;
}
