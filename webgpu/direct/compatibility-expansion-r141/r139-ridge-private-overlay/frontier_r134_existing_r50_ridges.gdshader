shader_type spatial;
render_mode cull_back,depth_draw_opaque,specular_disabled;
// Native original per-cell sight, no hidden ridge geometry/shadow.
// Exact existing tileable Poly Haven grass and grass-path photos.
// No model photogrammetry atlas misused as seamless rock material.
uniform sampler2D visible_cells : filter_nearest,repeat_disable;
uniform sampler2D grass_diff : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D earth_diff : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grass_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D earth_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 local_position;
varying vec3 geometric_normal;
vec3 to_srgb(vec3 color){
	if(OUTPUT_IS_SRGB)return color;
	return mix(12.92*color,1.055*pow(max(color,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),color));
}
vec3 to_scene(vec3 color){
	if(OUTPUT_IS_SRGB)return color;
	return mix(color/12.92,pow((color+vec3(.055))/1.055,vec3(2.4)),step(vec3(.04045),color));
}
void vertex(){
	local_position=VERTEX;
	geometric_normal=NORMAL;
}
void fragment(){
	vec2 p=local_position.xz;
	vec2 dx=dFdx(p);vec2 dy=dFdy(p);
	// Current actual source authority per triangle. No remembered ridge or
	// neighboring fog inference. Explicit texture derivatives below.
	if(texture(visible_cells,UV2).r<.5)discard;
	vec3 gn=normalize(geometric_normal);
	float h=max(0.,local_position.y);
	float slope=clamp(length(gn.xz),0.,1.);
	vec2 rp=vec2(.9063*p.x-.4226*p.y,.4226*p.x+.9063*p.y);
	vec2 rdx=vec2(.9063*dx.x-.4226*dx.y,.4226*dx.x+.9063*dx.y);
	vec2 rdy=vec2(.9063*dy.x-.4226*dy.y,.4226*dy.x+.9063*dy.y);
	vec3 turf=to_srgb(textureGrad(grass_diff,p*.32,dx*.32*1.65,dy*.32*1.65).rgb);
	vec3 broad=to_srgb(textureGrad(grass_diff,rp*.123+vec2(.37,.64),rdx*.123*6.,rdy*.123*6.).rgb);
	vec3 earth=to_srgb(textureGrad(earth_diff,rp*.27+vec2(.29,.71),rdx*.27*1.65,rdy*.27*1.65).rgb);
	float turf_luma=dot(turf,vec3(.22,.70,.08));
	float broad_luma=dot(broad,vec3(.22,.70,.08));
	float macro=clamp(broad_luma/.510,.8,1.2);
	float micro=clamp(turf_luma/.510,.88,1.12);
	vec3 grass=mix(vec3(.326,.366,.244),vec3(.236,.312,.190),(1.-smoothstep(.38,.64,broad_luma))*.62);
	vec3 chroma=clamp((broad/vec3(.591,.515,.350))/max(macro,.45),vec3(.91),vec3(1.09));
	grass*=mix(1.,macro,.58)*mix(1.,micro,.52);
	grass*=mix(vec3(1.),chroma,.48);
	// Actual shape and slope determine exposed weathered loam. No
	// synthetic striped cliff or fake navigable hillside material.
	float high=smoothstep(.40,2.15,h);
	float steep=smoothstep(.17,.57,slope);
	float exposed=clamp(max(high*.77,steep*.9)*smoothstep(.02,.65,h),0.,1.);
	float dirt_luma=dot(earth,vec3(.22,.70,.08));
	vec3 natural_earth=mix(earth,dirt_luma*vec3(1.1,1.,.77),.36);
	vec3 soil=mix(vec3(.31,.277,.213),natural_earth*vec3(.76,.75,.70),.71);
	soil*=1.-high*.12;
	ALBEDO=to_scene(mix(grass,soil,exposed));
	vec3 n=textureGrad(grass_normal,p*.32,dx*.32*1.65,dy*.32*1.65).rgb;
	if(exposed>.5)n=textureGrad(earth_normal,rp*.27+vec2(.29,.71),rdx*.27*1.65,rdy*.27*1.65).rgb;
	NORMAL_MAP=n;
	NORMAL_MAP_DEPTH=mix(.30,.46,exposed)*smoothstep(.02,.18,abs(exposed-.5));
	ROUGHNESS=.94;
	AO=mix(1.,.91,exposed*steep);
	METALLIC=0.;
}
