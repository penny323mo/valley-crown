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
// Exact actual R134 camera affine and native visible blocked cell texture.
// No new texture, mask, terrain, actor or sight source.
uniform vec2 r167_camera_ground_ratio=vec2(0.);
uniform float r167_cell_size=.85;
uniform int r167_map_radius=128;
varying vec3 local_position;
varying vec3 geometric_normal;
varying float r167_bank_weight;
float r167_current_blocked(vec2 p){
	ivec2 c=ivec2(floor(p/r167_cell_size+vec2(.5)));
	if(max(abs(c.x),abs(c.y))>r167_map_radius)return 0.;
	return step(.5,texelFetch(visible_cells,c+ivec2(r167_map_radius),0).r);
}
vec3 to_srgb(vec3 color){
	if(OUTPUT_IS_SRGB)return color;
	return mix(12.92*color,1.055*pow(max(color,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),color));
}
vec3 to_scene(vec3 color){
	if(OUTPUT_IS_SRGB)return color;
	return mix(color/12.92,pow((color+vec3(.055))/1.055,vec3(2.4)),step(vec3(.04045),color));
}
void vertex(){
	// Same exact shared source vertex has same world XZ for all its
	// adjacent source-cell triangles. Four bounded current-mask samples
	// taper only the visual ridge height near its current known edge.
	// No extrapolation from explored memory, and original CPU geometry,
	// source normals, static blocked mask and native query stay intact.
	vec2 p=VERTEX.xz;
	float o=r167_cell_size*.78;
	float support=(r167_current_blocked(p+vec2(-o,-o))+r167_current_blocked(p+vec2(o,-o))+r167_current_blocked(p+vec2(o,o))+r167_current_blocked(p+vec2(-o,o)))*.25;
	float bank=smoothstep(.25,1.,support);
	// Never raise above the previous audited source geometry. Leave the
	// actual native ground to draw under shallow tips (fragment below).
	VERTEX.y*=bank;
	NORMAL=normalize(mix(vec3(0.,1.,0.),NORMAL,bank));
	local_position=VERTEX;
	geometric_normal=NORMAL;
	r167_bank_weight=bank;
}
void fragment(){
	vec2 p=local_position.xz;
	vec2 dx=dFdx(p);vec2 dy=dFdy(p);
	// R134 original physical source-cell gate AND R167 exact projected
	// current blocked-cell gate. Reducing height changes projected point;
	// recompute from actual deformed interpolated position, not old UV2.
	// Both source and projected authority must be current. No fragment
	// occupies an unseen, walkable or protected neighboring cell.
	vec2 projected=p-r167_camera_ground_ratio*local_position.y;
	if(texture(visible_cells,UV2).r<.5||r167_current_blocked(projected)<.5)discard;
	float h=max(0.,local_position.y);
	// Native ground remains underneath. Let it own zero-depth contact
	// rather than draw a coplanar, visibly jagged dark border.
	if(h<.025)discard;
	vec3 gn=normalize(geometric_normal);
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
	// Grass follows the true broad shoulder rather than a hard dirt slab.
	// Same existing authored soil/grass photos; no generated edge texture.
	float shoulder=smoothstep(.18,.85,h)*smoothstep(.20,.85,r167_bank_weight);
	float exposed=clamp(max(high*.77,steep*.9)*shoulder,0.,1.);
	float dirt_luma=dot(earth,vec3(.22,.70,.08));
	vec3 natural_earth=mix(earth,dirt_luma*vec3(1.1,1.,.77),.36);
	vec3 soil=mix(vec3(.31,.277,.213),natural_earth*vec3(.76,.75,.70),.71);
	soil*=1.-high*.12;
	ALBEDO=to_scene(mix(grass,soil,exposed));
	vec3 n=textureGrad(grass_normal,p*.32,dx*.32*1.65,dy*.32*1.65).rgb;
	if(exposed>.5)n=textureGrad(earth_normal,rp*.27+vec2(.29,.71),rdx*.27*1.65,rdy*.27*1.65).rgb;
	NORMAL_MAP=n;
	NORMAL_MAP_DEPTH=mix(.30,.46,exposed)*smoothstep(.02,.18,abs(exposed-.5))*smoothstep(.025,.30,h);
	ROUGHNESS=.94;
	AO=mix(1.,.91,exposed*steep);
	METALLIC=0.;
}
