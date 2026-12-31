shader_type spatial;
render_mode cull_back,depth_draw_opaque;

// No material mask expansion: each triangle retains its immutable R132 cell
// UV2 and the existing nearest current-only model AND view authority texture.
uniform sampler2D visible_cells : filter_nearest, repeat_disable;
uniform sampler2D rock_diff : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock_arm : filter_linear_mipmap_anisotropic,repeat_enable;
// Existing root meadow photograph, from Poly Haven leafy_grass (CC0).
uniform sampler2D soil_diff : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 ridge_position;
varying vec3 ridge_geometric_normal;

vec3 authored_srgb(vec3 c) {
	if (OUTPUT_IS_SRGB) return c;
	return mix(c/12.92,pow((c+vec3(.055))/1.055,vec3(2.4)),step(vec3(.04045),c));
}
vec3 source_srgb(vec3 c) {
	if (OUTPUT_IS_SRGB) return c;
	return mix(12.92*c,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),c));
}
float luminance(vec3 c) {
	return dot(c,vec3(.22,.70,.08));
}
// Low-frequency analytic stone variation in the existing world geometry's
// own domain. No cell/visibility/spatial gameplay inputs or asset changes.
float stone_hash(vec2 p) {
	vec3 q=fract(p.xyx*.1031);
	q+=dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}
float stone_patch(vec2 p) {
	vec2 base=floor(p);
	vec2 t=fract(p);
	t=t*t*(3.-2.*t);
	return mix(mix(stone_hash(base),stone_hash(base+vec2(1.,0.)),t.x),
	           mix(stone_hash(base+vec2(0.,1.)),stone_hash(base+vec2(1.,1.)),t.x),t.y);
}
void vertex() {
	// Identity world transform is already required by the scoped helper.
	// Interpolated actual shared geometric normals, not a noise heightfield.
	ridge_position=VERTEX;
	ridge_geometric_normal=NORMAL;
}
void fragment() {
	// Guard first. No interpolated visibility, remembered geometry, alpha,
	// sampling adjacent authority pixels, new shadow, or custom displacement.
	if (texture(visible_cells,UV2).r<.5) discard;
	vec2 p=ridge_position.xz;
	float h=max(0.,ridge_position.y-.018); // actual ground-relative R132 metres
	vec3 geometric_normal=normalize(ridge_geometric_normal);
	float slope=clamp(length(geometric_normal.xz),0.,1.);

	// Actual authentic meadow variations at the exact existing Civic
	// world scales. Grade into cool turf rather than the old beige plate.
	vec3 grass_photo=source_srgb(texture(soil_diff,p*.32).rgb);
	vec2 rp=vec2(.9063*p.x-.4226*p.y,.4226*p.x+.9063*p.y);
	vec3 grass_broad=source_srgb(texture(soil_diff,rp*.123+vec2(.37,.64)).rgb);
	float grass_detail=clamp((luminance(grass_photo)-.519)*2.4,-.16,.16);
	float broad=clamp((luminance(grass_broad)-.519)*3.1,-.20,.20);
	float damp=.5+.5*sin(p.x*.22+p.y*.31+.85*sin(p.y*.12));
	vec3 pasture=mix(vec3(.290,.366,.195),vec3(.205,.326,.167),damp);
	pasture*=1.+grass_detail*.70+broad*.78;
	pasture+=vec3(-.011,.010,-.007)*clamp((grass_photo.g-grass_photo.r)*7.,-1.,1.);

	// A broken stone face, not a concentric contour terrace. Low-frequency
	// two-axis geological coordinates combine actual height and plan position;
	// only isolated outcrops expose a short slanting stratum or dark joint.
	vec2 face=vec2(.79*p.x-.61*p.y,h*1.18+.18*p.x+.12*p.y);
	float broad_blocks=stone_patch(face*.72+vec2(2.8,9.2));
	float broken_face=stone_patch(vec2(.52*p.x+.31*p.y,h*.79-.17*p.y)*.91+vec2(7.1,2.7));
	float mineral_patch=stone_patch(face*.27+vec2(13.0,4.6));
	float warp=(broad_blocks-.5)*4.6+(broken_face-.5)*2.5;
	float phase=(h+p.x*.13-p.y*.077)*5.15+warp;
	float band=sin(phase);
	// Interrupted, non-uniform ledges: masks tied to localized mineral
	// patches, never long unbroken rings around the hill.
	float exposed_ledge=smoothstep(.40,.72,broken_face)*smoothstep(.20,.59,slope);
	float ledge=smoothstep(-.18,.72,band)*exposed_ledge;
	float fissure=smoothstep(.42,.91,-band)*exposed_ledge;
	// Discontinuous cross-grain joints, 0.15–0.4m dark crevices at phone
	// scale, and broader irregular rock faces between them. No UV seams.
	float seam0=1.-smoothstep(.075,.26,abs(sin(face.x*2.25+face.y*1.67+warp*.67)));
	float seam1=1.-smoothstep(.065,.24,abs(sin(face.x*.93-face.y*2.05+warp*.55)));
	float crack=max(seam0*smoothstep(.48,.77,broad_blocks),seam1*smoothstep(.57,.81,broken_face));
	// Existing Boulder01 PBR, same real map UVs and sampled normal/ARM.
	vec2 rock_uv=p*.62;
	vec3 photo=source_srgb(texture(rock_diff,rock_uv).rgb);
	float mineral=luminance(photo);
	float detail=clamp((mineral-.38)*.93,-.20,.22);
	float stone_tone=clamp(.25+broad_blocks*.38+broken_face*.15+ledge*.13-fissure*.15-crack*.25+detail,0.,1.);
	vec3 slate=mix(vec3(.145,.176,.177),vec3(.465,.456,.409),stone_tone);
	slate=mix(slate,vec3(.32,.317,.265),mineral_patch*.10);
	// Authentic surface detail, interrupted by natural darker joints
	// rather than stacked, uniformly coloured elevation strips.

	// Vegetation stays on the authorized mesh and its real low shoulders.
	// Near-zero physical toe naturally grades into the surrounding meadow.
	// A high flank/crest stays visibly different and never looks walkable.
	float toe=1.-smoothstep(.06,.73,h);
	float moss=smoothstep(.48,.86,damp+mineral_patch*.15)*smoothstep(.31,.82,h)
		*(1.-smoothstep(.36,.68,slope))*(1.-smoothstep(1.65,3.15,h));
	float expose=clamp(max(smoothstep(.25,1.72,h)*.94,smoothstep(.17,.56,slope)*.86)
		*(1.-toe*.93)*(1.-moss*.36),0.,1.);
	// Broken earth/talus between green skirt and stone, never an
	// external skirt plane or altered cell support.
	float talus=smoothstep(.08,.42,h)*(1.-smoothstep(.68,1.28,h));
	vec3 humus=mix(vec3(.225,.280,.176),vec3(.32,.315,.224),mineral_patch);
	vec3 cover=mix(pasture,humus,talus*.60);
	cover=mix(cover,pasture*.79,moss*.33);
	ALBEDO=authored_srgb(mix(cover,slate,expose));

	// Existing physically licensed rock PBR samples; normal map strength
	// rises only with exposed material, not with authority or model state.
	vec3 nr=texture(rock_normal,rock_uv).rgb;
	NORMAL_MAP=mix(vec3(.5,.5,1.),nr,expose*.87);
	NORMAL_MAP_DEPTH=.82;
	vec3 arm=texture(rock_arm,rock_uv).rgb;
	ROUGHNESS=mix(.98,clamp(arm.g,.72,1.),expose);
	AO=mix(1.,clamp(arm.r,.45,1.),expose*.66);
	METALLIC=0.;
}
