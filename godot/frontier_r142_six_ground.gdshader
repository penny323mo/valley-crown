shader_type spatial;
render_mode cull_disabled, specular_disabled;

uniform bool water = false;
uniform bool civic_landscape = false;
uniform bool civic_soft_fog = false;
uniform bool realm_atmosphere = false;
// Private appearance-only alternate, never controls sight.
uniform bool realm_cloud_shroud = false;
// Exact six current surface only; authenticated original cloud and
// unchanged nearest-cell mask must be bound before enabling.
uniform bool r372_inward_hex_fog_edge = false;
uniform sampler2D cloud_bank_shape : filter_linear, repeat_disable;
uniform bool realm_meadow_photo = false;
uniform bool realm_landcover = false;
// R82 exact 4P native optional material; default false for all other routes.
uniform bool r82_native_detail = false;
// Native 4P material composition opt-in. Same geometry, UV and authority.
uniform bool r98_natural_landscape = false;
// Exact R218 private six material parity; no change to legacy R102.
// Only current-visible legal terrain may sample finer physical route art.
uniform bool r289_six_photo_parity=false;
uniform bool r331_authored_tracks=false;
// R366: calibrated original scan reflectance at close gameplay camera,
// not high-frequency noise, upscaled terrain or a new terrain authority.
uniform bool r366_six_scan_relief=false;
// Separate R402 current-visible visual district coefficients. Existing
// macro B/A and every road/legal/sight sampler remain original.
uniform bool r402_macro_districts=false;
uniform sampler2D r402_district_mask : filter_nearest, repeat_disable;
uniform sampler2D r289_road_coverage : filter_linear, repeat_disable;
uniform sampler2D r82_leaf_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D r82_track_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
// Private immutable road-art-only atlas, never used by sight or models.
uniform bool realm_mature_roads = false;
// Exact typed ordinary V5/private V6, current visible mature road only.
uniform bool realm_worn_route_profile = false;
// Optional single-channel perpendicular wheel coverage. Same exact road
// curves and masks; old mature atlas stays byte-identical for other paths.
uniform sampler2D projected_wheel_atlas : filter_linear, repeat_disable;
uniform sampler2D mature_road_atlas : filter_linear, repeat_disable;
// Optional authentic court painted on existing terrain, no extra plane.
uniform bool realm_town_court = false;
uniform vec2 town_entry_axes[6];
uniform float town_keep_radius=3.0;
uniform sampler2D town_pavers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D town_pavers_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D town_pavers_arm : filter_linear_mipmap_anisotropic, repeat_enable;
// Real fully currently visible occupied completed site workcourt only.
uniform bool realm_paid_workcourt=false;
uniform sampler2D paid_court_authority : filter_nearest,repeat_disable;
uniform sampler2D paid_court_atlas : filter_linear,repeat_disable;
uniform bool realm_highlands = false;
// Existing exact R102/R218 blocked ridges, not the legacy highlands
// scenario or a new terrain authority. Only current visible pixels.
uniform bool r373_authored_ridge_surface = false;
uniform sampler2D highland_mask:filter_nearest,repeat_disable;
uniform sampler2D highland_soft:filter_linear,repeat_disable;
uniform sampler2D highland_rock:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D highland_soil:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D meadow_photo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D track_photo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D civic_atlas : filter_linear, repeat_disable;
uniform sampler2D civic_legal : filter_nearest, repeat_disable;
uniform sampler2D civic_grass : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D civic_earth : source_color, filter_linear_mipmap, repeat_enable;
uniform bool decor = false;
uniform bool fog_enabled = false;
uniform bool staff_overview = false;
uniform bool hex_layout = false;
uniform int home_count = 0;
uniform vec2 home_centers[6];
uniform float cell_size = 0.85;
uniform float atlas_radius = 64.0;
uniform sampler2D sight_cells : filter_nearest, repeat_disable;
uniform sampler2D sight_soft : filter_linear, repeat_disable;
uniform vec3 water_light : source_color = vec3(0.22,0.34,0.37);
uniform vec3 water_depth : source_color = vec3(0.105,0.17,0.21);
varying vec3 terrain_position;

float height_hash(vec2 p) {
	vec3 q=fract(vec3(p.xyx)*0.1031);
	q += dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}
float rolling(vec2 p) {
	vec2 cell=floor(p);
	vec2 f=fract(p);
	f=f*f*(3.0-2.0*f);
	return mix(mix(height_hash(cell),height_hash(cell+vec2(1,0)),f.x),
	           mix(height_hash(cell+vec2(0,1)),height_hash(cell+vec2(1)),f.x),f.y);
}
// A worn original stone forecourt around the central flag, attached to
// terrain shading rather than another mesh. It has no nav or fog inputs.
vec3 crown_forecourt(vec2 p,vec3 soil,float grain) {
	vec2 center = vec2(p.x*0.92,p.y*1.06);
	float d = length(center);
	if (d > 4.4) {
		return soil;
	}
	// Uneven alternating courses with eroded edges. At phone scale tone and
	// outline remain legible after removing sub-pixel seams.
	float wear = rolling(p*1.35);
	vec2 q = p*vec2(1.60,2.35);
	q.x += 0.5*mod(floor(q.y),2.0);
	vec2 block = floor(q);
	vec2 uv = fract(q);
	vec2 rim = min(uv,1.0-uv);
	float joint = smoothstep(0.04,0.115,min(rim.x,rim.y));
	joint = mix(joint,0.82,smoothstep(0.23,0.72,grain));
	vec3 stone = mix(vec3(0.32,0.30,0.23),vec3(0.59,0.53,0.41),0.28+0.57*height_hash(block));
	stone *= 0.90+0.16*wear;
	vec3 laid = mix(soil*0.84,stone,joint);
	float border = 1.0-smoothstep(0.06,0.28,abs(d-2.89));
	laid = mix(laid,mix(vec3(0.33,0.28,0.21),vec3(0.51,0.45,0.33),wear),border*0.42);
	float edge = 1.0-smoothstep(2.15,4.20,d+(wear-0.5)*0.76);
	return mix(soil,laid,edge);
}
vec3 output_color(vec3 srgb) {
	if (OUTPUT_IS_SRGB) {
		return srgb;
	}
	return mix(srgb/12.92,pow((srgb+vec3(0.055))/1.055,vec3(2.4)),step(vec3(0.04045),srgb));
}
vec2 local_grid(vec2 p) {
	vec2 world=p/cell_size;
	if (!hex_layout) {
		return round(world);
	}
	float r=world.y/0.8660254038;
	float q=world.x-r*0.5;
	vec3 cube=vec3(q,r,-q-r);
	vec3 snapped=round(cube);
	vec3 dd=abs(snapped-cube);
	if (dd.x>dd.y && dd.x>dd.z) {
		snapped.x=-snapped.y-snapped.z;
	} else if (dd.y>dd.z) {
		snapped.y=-snapped.x-snapped.z;
	}
	return snapped.xy;
}
float sight_at(vec2 p) {
	if (!fog_enabled || staff_overview) {
		return 1.0;
	}
	vec2 cell=local_grid(p);
	if (max(abs(cell.x),abs(cell.y))>atlas_radius) {
		return 0.0;
	}
	vec2 texel=(cell+atlas_radius+0.5)/(2.0*atlas_radius+1.0);
	return texture(sight_cells,texel).r;
}
// Pure screen-space neutral atmosphere. No world coordinates, time, hidden
// terrain, entities, camera motion, random seeds or texture samples.
// Screen-anchored opaque cloud volume appearance. The texture is only
// deterministic cloud density, light slope and wisps; no world data,
// camera coordinates, seeds or TIME. Match the prior horizon fade.
vec3 cloud_shape(vec2 screen_uv,float aspect) {
	vec2 uv=vec2((screen_uv.x-.5)*clamp(aspect/2.4,.48,1.0)+.5,screen_uv.y);
	return texture(cloud_bank_shape,uv).rgb;
}
vec3 unknown_field(vec2 uv,float strength,vec3 cloud) {
	if (strength<=0.0) return output_color(vec3(0.065,0.088,0.084));
	vec2 q=uv-vec2(0.48,0.43);
	float wash=1.0-smoothstep(0.10,0.72,length(q*vec2(0.94,1.12)));
	// Previous appearance retained byte-for-byte when preview is closed.
	vec3 slate=mix(vec3(0.105,0.131,0.136),vec3(0.173,0.195,0.197),wash);
	if (realm_cloud_shroud) {
		// Broad layered masses and lit curved shoulders, not terrain,
		// weather animation, high-frequency noise or a flat gradient.
		float body=smoothstep(.12,.86,cloud.r);
		float shoulders=smoothstep(.22,.78,cloud.r)*(1.0-smoothstep(.76,.99,cloud.r));
		float lit=clamp(.37+.43*cloud.g+.20*cloud.b,0.,1.);
		vec3 depth=mix(vec3(.061,.079,.086),vec3(.115,.139,.143),wash*.58);
		vec3 billow=mix(vec3(.12,.15,.16),vec3(.24,.265,.27),lit);
		slate=mix(depth,billow,body*.88);
		slate+=vec3(.025,.026,.022)*shoulders*max(0.,cloud.g-.34);
	}
	return output_color(mix(vec3(0.065,0.088,0.084),slate,strength));
}
// Match the square route's current/remembered-to-unknown inward fade
// using the six actual nearest-cell Voronoi side halfplanes. Neighbour
// values are only the existing seat-authorized fog texture; no terrain,
// stock, actor, height or outside-map material is sampled. This factor
// only attenuates known colour and is exactly zero at unknown faces.
float r372_hex_edge_fade(vec2 p) {
 vec2 c=local_grid(p);
 vec2 local=p/cell_size-vec2(c.x+.5*c.y,.8660254038*c.y);
 float d=.5;
 for(int i=0;i<6;i++){
  vec2 off=vec2(1.,0.);
  if(i==1)off=vec2(0.,1.);
  else if(i==2)off=vec2(-1.,1.);
  else if(i==3)off=vec2(-1.,0.);
  else if(i==4)off=vec2(0.,-1.);
  else if(i==5)off=vec2(1.,-1.);
  vec2 axis=vec2(off.x+.5*off.y,.8660254038*off.y);
  float edge=max(0.,.5-dot(local,axis));
  // Skip the centre and noncontending sides without a texture fetch.
  if(edge>=.46 || edge>=d)continue;
  vec2 neighbour=c+off;
  float authorised=0.;
  if(max(abs(neighbour.x),abs(neighbour.y))<=atlas_radius)
   authorised=texelFetch(sight_cells,ivec2(neighbour+atlas_radius),0).r;
  if(authorised<.25)d=edge;
 }
 return smoothstep(0.,.46,d);
}
float inside_fog_fade(vec2 p,float legal_sight,float atmosphere_strength,vec3 cloud) {
	if (!fog_enabled || staff_overview || decor) {
		return 1.0;
	}
	vec2 f=p/cell_size;
	if (hex_layout) {
		float axial_y=f.y/0.8660254038;
		f=vec2(f.x-axial_y*0.5,axial_y);
	}
	vec2 uv=(f+atlas_radius+0.5)/(2.0*atlas_radius+1.0);
	float local=texture(sight_soft,uv).r;
	// The nearest-cell mask has already accepted this pixel. Linear sight
	// can darken it, but never decides which pixels can show terrain.
	float divisor=max(legal_sight,0.25);
	float original=smoothstep(0.47,0.82,local/divisor);
	if ((!civic_soft_fog && atmosphere_strength<=0.0) || water) return original;
	// The exact nearest-cell authorized sight remains the sole disclosure
	// gate. This wider, isotropic inward-only support uses the already
	// uploaded public current/explored texture, never hidden-world data.
	float denom=2.0*atlas_radius+1.0;
	vec2 dx=vec2(1.10,0.0)/denom;
	vec2 dz=(hex_layout?vec2(-0.6350853,1.2701706):vec2(0.0,1.10))/denom;
	float support=0.40*clamp(local/divisor,0.0,1.0);
	support+=0.15*clamp(texture(sight_soft,uv+dx).r/divisor,0.0,1.0);
	support+=0.15*clamp(texture(sight_soft,uv-dx).r/divisor,0.0,1.0);
	support+=0.15*clamp(texture(sight_soft,uv+dz).r/divisor,0.0,1.0);
	support+=0.15*clamp(texture(sight_soft,uv-dz).r/divisor,0.0,1.0);
	// Never brighten any pixel versus the old soft edge, and leave
	// fully supported known interior exactly as it was.
	// Keep legal cell centers usable even at narrow one-cell scout tips.
	float legacy=mix(original,max(original*0.65,min(original,smoothstep(0.48,0.91,support))),civic_soft_fog?1.0:atmosphere_strength);
	// Only already-disclosed pixels can be darkened, never brighten or
	// expand nearest-cell authority. Keep full interior/scout center.
	if(r82_native_detail) legacy*=mix(.86,1.,smoothstep(.20,.93,legacy));
	// Work only in the already darkened boundary band; fully supported
	// known interiors avoid all additional neighbour fetches.
	if(r372_inward_hex_fog_edge && realm_cloud_shroud && hex_layout && !water && atmosphere_strength>0. && legacy<.995)
		legacy*=r372_hex_edge_fade(p);
	if (!realm_cloud_shroud || atmosphere_strength<=0.0 || legacy>=.995) return legacy;
	// Only the already-authorized inward feather changes. Current and
	// remembered interiors retain exact old values; never reveal unknown
	// geometry or widen the nearest-cell disclosure gate.
	float edge=(1.0-smoothstep(.35,.93,legacy))*atmosphere_strength;
	float cover=.10+.18*smoothstep(.22,.81,cloud.r);
	return legacy*(1.0-edge*cover);
}
// Worn wheel paths follow the existing radial roads, not a new geometry
// or sight signal. Two broad channels, a grassy centre and broken shoulders.
vec3 travel_village_road(vec2 p,vec3 tone,float grain,float mid) {
	float near_axis=hex_layout
		? min(abs(p.y),min(abs(.8660254*p.x-.5*p.y),abs(.8660254*p.x+.5*p.y)))
		: min(abs(p.x),abs(p.y));
	if (near_axis>1.85) {return tone;}
	float radial=max(abs(p.x),abs(p.y));
	float inner=hex_layout ? 14.0 : 12.0;
	float edge=hex_layout ? 49.0 : 38.3;
	float usable=smoothstep(inner,inner+4.0,radial)*(1.0-smoothstep(edge-3.0,edge,radial));
	float skew=near_axis+mid*.34;
	float wheel=1.0-smoothstep(.22,.47,abs(skew-.60));
	float verge=smoothstep(1.02,1.47,skew)*(1.0-smoothstep(1.52,1.83,skew));
	float centre=1.0-smoothstep(.10,.48,skew);
	float broken=clamp(.75+mid*.56,0.42,1.0);
	float resolvable=1.0-smoothstep(.19,.54,grain);
	tone=mix(tone,tone*vec3(.80,.77,.68),wheel*usable*resolvable*broken*.61);
	tone=mix(tone,tone*vec3(.81,.92,.76),centre*usable*resolvable*.42);
	tone=mix(tone,tone*vec3(.75,.83,.70),verge*usable*broken*.41);
	return tone;
}
// Ground use around each keep is painted onto the existing terrain. The
// apron, worn shoulders and meadow have no collider or sight side effects.
vec3 settled_ground(vec2 p, vec3 tone, float grain, float mid) {
	vec2 origin=vec2(0.0);
	float closest=170.0;
	for (int i=0;i<home_count;i++) {
		vec2 d=p-home_centers[i];
		float dd=dot(d,d);
		if (dd<closest) { closest=dd; origin=home_centers[i]; }
	}
	if (closest>=170.0) { return tone; }
	vec2 inward=-normalize(origin);
	vec2 across=vec2(-inward.y,inward.x);
	vec2 world=p-origin;
	vec2 u=vec2(dot(world,inward),dot(world,across));
	float edge=rolling(u*0.45)-0.5;
	// One stone-to-dirt entry court, widening on the settlement side.
	float apron=1.0-smoothstep(0.76,1.08,length((u-vec2(1.58,-0.22))/vec2(3.75,2.8))+0.34*edge+0.11*sin(u.y*.74));
	float wide=2.55-0.12*clamp(u.x-3.0,0.0,9.0);
	float track=(1.0-smoothstep(wide-0.38,wide+0.67,abs(u.y)+0.44*edge))
		*smoothstep(0.0,2.5,u.x)*(1.0-smoothstep(7.0,10.3,u.x));
	float resolved=1.0-smoothstep(0.29,0.68,grain);
	vec2 slabs=u*vec2(1.24,1.65);
	slabs.x+=0.49*mod(floor(slabs.y),2.0);
	vec2 rim=min(fract(slabs),1.0-fract(slabs));
	float joint=mix(0.77,smoothstep(0.04,0.17,min(rim.x,rim.y)),resolved);
	float broken=rolling(u*1.05);
	vec3 paving=mix(vec3(.393,.362,.325),vec3(.535,.491,.430),joint*(.60+.31*height_hash(floor(slabs))));
	paving*=.89+.20*broken;
	float paved=apron*(.60+.24*broken);
	vec3 dirt=mix(vec3(.43,.36,.29), vec3(.53,.45,.37), .50+mid*.48);
	tone=mix(tone,dirt,track*.75);
	tone=mix(tone,paving,paved);
	// Low-contrast, asymmetrical pasture outlines, readable before scouting
	// without implying a second resource or changing buildability.
	float side=max(abs(u.y)-2.15,0.0);
	float pasture=1.0-smoothstep(.74,1.12,length((vec2(u.x,side)-vec2(4.65,3.3))/vec2(5.2,2.44))+edge*.25);
	pasture*=smoothstep(2.8,4.0,abs(u.y))*(1.0-apron);
	float rhythm=.5+.5*sin(u.x*1.04+u.y*.29+edge*.75);
	tone=mix(tone,tone*vec3(.77+rhythm*.08,.84+rhythm*.09,.72+rhythm*.10),pasture*.69);
	return tone;
}
// New coherent whole-landscape composition; never called in unknown
// terrain or on decor/water. The nearest public static legality mask keeps
// actual reserved road and narrow decorative feeder trails distinct.
vec3 civic_ground(vec2 p,vec3 original,float grain) {
	vec2 world_uv=(p/cell_size+atlas_radius+.5)/(2.*atlas_radius+1.);
	vec2 cell=local_grid(p);
	if (max(abs(cell.x),abs(cell.y))>atlas_radius) return original;
	float legal=texture(civic_legal,(cell+atlas_radius+.5)/(2.*atlas_radius+1.)).r;
	// Nearest-cell legality controls roads only, never the underlying
	// pasture. Solid stock/keep cells share the same continuous surface:
	// no rectangular islands of the old darker material beneath props.
	float walkable=step(.25,legal);
	vec4 design=texture(civic_atlas,world_uv);
	float undulation=rolling(p*.18+vec2(7.31,2.14));
	float moist=clamp(design.b*.84+smoothstep(.28,.76,undulation)*.20,0.,1.);
	float dry=design.a*(1.-moist*.65);
	vec3 pasture=mix(vec3(.29,.35,.245),vec3(.215,.305,.215),moist*.90);
	pasture=mix(pasture,vec3(.42,.405,.275),dry*.82);
	// Previously owned project albedo, broad low-frequency contribution:
	// no granular extra normal noise or repeating high contrast clumps.
	vec3 grass=texture(civic_grass,p*.28).rgb*vec3(.67,.79,.73);
	vec3 earth=texture(civic_earth,p*.30).rgb*vec3(.85,.91,.94);
	pasture=mix(pasture,grass,.24);
	// Retain original artist-authored terrain variation rather than
	// replacing nearly three quarters of the scene by flat green.
	vec3 ground=mix(original,pasture,.56);
	float reserved=step(.75,legal);
	float main=design.r*reserved;
	float minor=design.g*walkable*(1.-main*.86);
	vec3 dust=mix(vec3(.40,.345,.26),earth,.42);
	float lane=smoothstep(.16,.88,main);
	float wheel=1.-smoothstep(.12,.34,abs(main-.62));
	float median=smoothstep(.79,.99,main)*.22;
	// Every actual reserved road cell has matte shoulder tint. The
	// continuous atlas controls cart tracks over the real centreline,
	// while remaining grass shoulders never advertise a new reservation.
	// Feather shoulders by the continuous authored centerline, not an
	// entire nearest-cell reservation rectangle. Still no route on blocked land.
	ground=mix(ground,dust,reserved*.14*smoothstep(.025,.31,design.r));
	ground=mix(ground,dust,lane*(.76-median));
	ground=mix(ground,dust*.83,wheel*lane*.20);
	ground=mix(ground,dust,minor*.61*(1.-lane));
	// Near the actual public home keep, reuse existing original court
	// paving with true world anchor; no fake extra building/obstacle.
	for(int i=0;i<home_count;i++){
		vec2 q=p-home_centers[i];
	}
	return ground;
}
// Realm-only real diffuse field and wheel path artwork. The legal mask
// and exact static atlas reserve/routes are unchanged. Photographs supply
// organic mottling, not topology. No new noise-driven clouds or decals.
vec3 palette_photo(vec3 color) {
	if (OUTPUT_IS_SRGB) return color;
	return mix(12.92*color,1.055*pow(max(color,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),color));
}
// Exact neighbour eligibility for an INTERIOR decorative fade only.
// Never changes or samples hidden paid/local map authority: current sight
// is checked before actual source masks. Four-player square scope only.
float r101_decor_cell(vec2 c){
 if(max(abs(c.x),abs(c.y))>atlas_radius || sight_at(c*cell_size)<.75)return 0.;
 ivec2 ix=ivec2(c+atlas_radius);
 float legal=texelFetch(civic_legal,ix,0).r;
 if(legal<.25 || legal>=.75)return 0.;
 if(realm_paid_workcourt && texelFetch(paid_court_authority,ix,0).r>.5)return 0.;
 return 1.;
}
float r101_decor_interior(vec2 p,vec2 c){
 // A hard exact current-cell gate remains outside this helper.
 // Feather ONLY toward the nearest cardinal/diagonal neighbour faces.
 // Two eligible cells share full support; an excluded cell never gets
 // decoration and the eligible side fades smoothly before the boundary.
 vec2 off=p/cell_size-c;
 vec2 step_dir=vec2(off.x<0.?-1.:1.,off.y<0.?-1.:1.);
 vec2 edge=smoothstep(vec2(.20),vec2(.50),abs(off));
 if(max(edge.x,edge.y)<=.001)return 1.;
 float sx=edge.x>.001?r101_decor_cell(c+vec2(step_dir.x,0.)):1.;
 float sy=edge.y>.001?r101_decor_cell(c+vec2(0.,step_dir.y)):1.;
 float sd=min(edge.x,edge.y)>.001?r101_decor_cell(c+step_dir):1.;
 return (1.-edge.x*(1.-sx))*(1.-edge.y*(1.-sy))*(1.-min(edge.x,edge.y)*(1.-sd));
}
// Axial center lattice is equilateral. Barycentric triangle sampling
// preserves the real R102 reflected basis and avoids square-raster seams.
// These weights are public, visual-only; no hidden stock or terrain input.
vec2 r402_district_weight(vec2 p) {
 vec2 w=p/cell_size;
 float r=w.y/.8660254037844386;
 vec2 uv=vec2(w.x-.5*r,r)+atlas_radius;
 ivec2 lo=ivec2(floor(uv));
 if(any(lessThan(lo,ivec2(0))) || any(greaterThanEqual(lo,ivec2(int(atlas_radius*2.)))))return vec2(0.);
 vec2 f=fract(uv);
 vec2 b=texelFetch(r402_district_mask,lo+ivec2(1,0),0).rg;
 vec2 c=texelFetch(r402_district_mask,lo+ivec2(0,1),0).rg;
 if(f.x+f.y<=1.){
  vec2 a=texelFetch(r402_district_mask,lo,0).rg;
  return a*(1.-f.x-f.y)+b*f.x+c*f.y;
 }
 vec2 d=texelFetch(r402_district_mask,lo+ivec2(1,1),0).rg;
 return d*(f.x+f.y-1.)+b*(1.-f.y)+c*(1.-f.x);
}
// R402 only: feather INWARD from actual current legal turf edges.
// The outer hard gate stays untouched. A non-current neighbour is
// always treated as excluded BEFORE its legal mask can be sampled.
// Six equilateral Voronoi faces, not square or axial-grid box faces.
float r402_district_turf_neighbor(vec2 c) {
 if(any(greaterThan(abs(c),vec2(atlas_radius))) || abs(c.x+c.y)>=atlas_radius)return 0.;
 ivec2 ix=ivec2(c+atlas_radius);
 if(texelFetch(sight_cells,ix,0).r<.75)return 0.;
 float legal=texelFetch(civic_legal,ix,0).r;
 if(legal<.25 || legal>=.75)return 0.;
 if(realm_paid_workcourt && texelFetch(paid_court_authority,ix,0).r>.5)return 0.;
 return 1.;
}
float r402_district_inward_hex(vec2 p,vec2 c) {
 vec2 center=vec2(c.x+.5*c.y,c.y*.8660254037844386)*cell_size;
 vec2 off=(p-center)/cell_size;
 float fade=1.;
 for(int i=0;i<6;i++){
  vec2 d=vec2(1.,0.);
  if(i==1)d=vec2(0.,1.);
  if(i==2)d=vec2(-1.,1.);
  if(i==3)d=vec2(-1.,0.);
  if(i==4)d=vec2(0.,-1.);
  if(i==5)d=vec2(1.,-1.);
  vec2 axis=vec2(d.x+.5*d.y,d.y*.8660254037844386);
  float inward=.5-dot(off,axis);
  // Skip interior faces. Zero weight at an excluded boundary exactly,
  // full at .48 cell inward; never extend into a blocked/road/fog cell.
  if(inward>=.48)continue;
  if(r402_district_turf_neighbor(c+d)<.5)
   fade=min(fade,smoothstep(0.,.48,inward));
 }
 return fade;
}
vec3 photographed_meadow(vec2 p,vec3 original,float grain,vec2 surface_dx,vec2 surface_dy) {
	vec2 world_uv=(p/cell_size+atlas_radius+.5)/(2.*atlas_radius+1.);
	vec2 cell=local_grid(p);
	if (max(abs(cell.x),abs(cell.y))>atlas_radius) return original;
	float legal=texture(civic_legal,(cell+atlas_radius+.5)/(2.*atlas_radius+1.)).r;
	vec4 design=texture(civic_atlas,world_uv);
	vec4 r331_route=vec4(0.);
	if(r289_six_photo_parity && sight_at(p)>=.75 && !staff_overview){
		r331_route=texture(r289_road_coverage,world_uv);
		design.rg=r331_route.rg;
	}
	float meadow=clamp(design.b,0.,1.);
	float fallow=clamp(design.a*(1.-meadow*.7),0.,1.);
	// Long 6-12m authored pasture shapes from original atlas, not noise.
	vec3 lush=vec3(.257,.348,.205);
	vec3 open_grass=vec3(.318,.375,.232);
	vec3 dry_grass=vec3(.376,.372,.25);
	vec3 field=mix(open_grass,lush,smoothstep(.02,.84,meadow));
	field=mix(field,dry_grass,smoothstep(.04,.85,fallow)*.62);
	// Source leafy grass is subtly browned. Preserve its real variation
	// rather than turning the entire pastoral region orange: normalized
	// luminance modulates the artist palette, with a small chroma component.
	// R130: same genuine texture and world wavelengths. Match the
	// photometric detail and normal footprint; macro tint samples a
	// wider real source footprint rather than amplify per-pixel RGB noise.
	bool r130_photo_filter=r98_natural_landscape && r82_native_detail && !staff_overview && sight_at(p)>=.75 && hex_layout;
	vec2 rp=vec2(.9063*p.x-.4226*p.y,.4226*p.x+.9063*p.y);
	vec2 r130_dx=vec2(.9063*surface_dx.x-.4226*surface_dx.y,.4226*surface_dx.x+.9063*surface_dx.y);
	vec2 r130_dy=vec2(.9063*surface_dy.x-.4226*surface_dy.y,.4226*surface_dy.x+.9063*surface_dy.y);
	vec3 photo;
	vec3 broad;
	if(r130_photo_filter){
		float footprint=r289_six_photo_parity?1.18:1.65;
		// Use the original derivative footprint near camera. Do not
		// sharpen a coarse mip, introduce detail maps or alter distant LOD.
		if(r366_six_scan_relief && r331_authored_tracks)
			footprint=mix(footprint,1.,1.-smoothstep(.04,.18,grain));
		photo=palette_photo(textureGrad(meadow_photo,p*.32,surface_dx*.32*footprint,surface_dy*.32*footprint).rgb);
		broad=palette_photo(textureGrad(meadow_photo,rp*.123+vec2(.37,.64),r130_dx*.123*6.,r130_dy*.123*6.).rgb);
	}else{
		// Same unbiased original derivatives in the non-current
		// branch, explicit to avoid implicit derivatives at fog edges.
		photo=palette_photo(textureGrad(meadow_photo,p*.32,surface_dx*.32,surface_dy*.32).rgb);
		broad=palette_photo(textureGrad(meadow_photo,rp*.123+vec2(.37,.64),r130_dx*.123,r130_dy*.123).rgb);
	}
	float lum=dot(photo,vec3(.22,.70,.08));
	float broad_lum=dot(broad,vec3(.22,.70,.08));
	float band=clamp((lum-.519)*2.4,-.16,.16);
	float patch=clamp((broad_lum-.519)*3.1,-.20,.20);
	// Actual photo has 2m source width; two world scales soften local tiling
	// and preserve read at 31m phone camera without aliasing individual blades.
	field*=1.+band*.55+patch*.75;
	field+=vec3(-.012,.012,-.008)*clamp((photo.g-photo.r)*7.,-1.,1.);
	// Public coordinate land-cover only. No nearest hidden stock, actor,
	// layout resource state or procedural height. Actual existing road
	// and keep court materials are composited afterward unchanged.
	if (realm_landcover && sight_at(p)>=.75) {
		vec2 warp=vec2(rolling(p*.075+vec2(6.1,2.7)),rolling(p*.081+vec2(1.9,9.3)))-.5;
		vec2 q=p+warp*5.6;
		float broad_cover=rolling(q*.115+vec2(3.7,11.3));
		float damp=smoothstep(.29,.68,broad_cover);
		float dryness=smoothstep(.42,.73,rolling(q*.082+vec2(13.1,1.7)))*(1.-damp*.72);
		float moss=smoothstep(.55,.82,rolling(q*.15+vec2(7.3,2.8)))*damp;
		vec3 green=mix(vec3(.257,.345,.172),vec3(.203,.328,.167),damp);
		green=mix(green,vec3(.177,.259,.133),moss*.80);
		vec3 gold=vec3(.46,.426,.246);
		vec3 cover=mix(green,gold,dryness*.94);
		// Real photo values cover the broad patch with organic nonuniform
		// grain; preserve worn roads and buildable turf, no painted blockers.
		cover*=1.+band*.82+patch*.93;
		if(r82_native_detail && !staff_overview){
			// Stronger actual 2K photo response, still muted broad pasture.
			// Real source luminance only, no invented height or resource marks.
			float real_grain=clamp((lum-.519)*2.25,-.19,.19);
			float real_broad=clamp((broad_lum-.519)*1.8,-.19,.19);
			cover*=1.+real_grain*.65+real_broad*.48;
			cover=mix(cover,cover*vec3(.94,1.035,.97),damp*.55);
		}
		cover+=vec3(-.012,.012,-.008)*clamp((photo.g-photo.r)*7.,-1.,1.);
		field=mix(field,cover,.85);
	}
	// Final actual source-centred broad contrast after optional district
 // treatment, no newly generated height or invented field marker.
 if(r82_native_detail && !staff_overview && sight_at(p)>=.75){
  float leaf_detail=clamp((lum-.519)*1.05,-.16,.16);
  float weathering=clamp((broad_lum-.519)*1.20,-.19,.19);
  field*=1.+leaf_detail*.66+weathering*.73;
  vec3 source_chroma=clamp((photo-vec3(lum))-vec3(.075,-.002,-.169),vec3(-.12),vec3(.12));
  field+=source_chroma*.13;
 }
	vec3 grit;
	if(r130_photo_filter){
		float footprint=r289_six_photo_parity?1.18:1.65;
		if(r366_six_scan_relief && r331_authored_tracks)
			footprint=mix(footprint,1.,1.-smoothstep(.04,.18,grain));
		grit=palette_photo(textureGrad(track_photo,rp*.41+vec2(.29,.71),r130_dx*.41*footprint,r130_dy*.41*footprint).rgb);
	}
	else grit=palette_photo(textureGrad(track_photo,rp*.41+vec2(.29,.71),r130_dx*.41,r130_dy*.41).rgb);
	float grit_lum=dot(grit,vec3(.22,.70,.08));
 // R98 replaces competing layers of high-frequency contrast with a
 // coherent low-frequency wet/dry meadow. Existing source photo detail
 // stays as the material, rather than full-field pepper noise.
 // R101: broad ground reflectance is continuous across occupied,
 // walkable and reserved current-visible terrain. It is not decoration
 // or an authority mask. Original exact legal gates still govern roads
 // and all localized leaf/litter accents.
 bool r101_broad_allowed=r130_photo_filter;
 bool r98_field_allowed=r101_broad_allowed && legal>=.25;
 if(r98_field_allowed && realm_paid_workcourt && texelFetch(paid_court_authority,ivec2(cell+atlas_radius),0).r>.5)r98_field_allowed=false;
 if(r101_broad_allowed){
  // Elongated, smoothly warped 10-24m soil-moisture regions, informed
  // by the genuine authored meadow/fallow atlas. No terrain displacement,
  // slope rule, path visibility or artificial topographic obstruction.
  float phase_a=dot(p,vec2(.27,.18))+.77*sin(dot(p,vec2(-.11,.23)));
  float phase_b=dot(p,vec2(-.19,.32))+.66*sin(dot(p,vec2(.18,.09)));
  // Broad biome reflectance is rooted in the real smooth authored
  // meadow/fallow atlas and lower-frequency photograph response. Only a
  // weak non-authoritative coordinate variation prevents a repeated tile
  // from defining entire biomes. No legal mask gates the broad turf tone.
  float photo_cover=smoothstep(.38,.64,broad_lum);
  float slow_weather=rolling(p*.063+vec2(8.1,3.7));
  float damp=smoothstep(.18,.80,meadow*.46+(1.-photo_cover)*.22+(1.-fallow)*.16+slow_weather*.16);
  float dry=smoothstep(.20,.82,fallow*.48+photo_cover*.25+(1.-meadow)*.12+(1.-slow_weather)*.15)*(1.-damp*.65);
  vec3 sheltered=vec3(.236,.312,.190);
  vec3 short_turf=vec3(.326,.366,.244);
  vec3 weathered=vec3(.414,.389,.269);
  vec3 composed=mix(short_turf,sheltered,damp*.82);
  composed=mix(composed,weathered,dry*.77);
  // Genuine source scales, not a blanket low-resolution palette:
  // low-frequency source contributes chromatic biome variation, while
  // matching fine leaf normals use mostly luminance reflectance. This
  // intentionally removes the R125 per-channel pixel-scale grit.
  vec3 source_mean=vec3(.591,.515,.350);
  float macro_luma=clamp(broad_lum/.510,.80,1.20);
  float micro_luma=clamp(lum/.510,.88,1.12);
  vec3 macro_chroma=clamp((broad/source_mean)/max(macro_luma,.45),vec3(.91),vec3(1.09));
  composed*=mix(1.,macro_luma,.58)*mix(1.,micro_luma,.52);
  composed*=mix(vec3(1.),macro_chroma,.48);
  if(r366_six_scan_relief && r331_authored_tracks && r101_broad_allowed){
   // The untouched CC0 leafy grass JPEG has median luma .510,
   // 5/95 percentiles .389/.683; transfer that genuine source
   // contrast to grass greens rather than amplify synthetic noise or
   // let grass become muddy brown. Suppress fine contrast on far views.
   float near_scan=1.-smoothstep(.045,.21,grain);
   float source_leaf=clamp((lum-.510)/.17,-.72,.92);
   float leaf_shadow=smoothstep(.18,.72,-source_leaf);
   float leaf_tip=smoothstep(.10,.85,source_leaf);
   vec3 fresh=composed*vec3(1.04,1.065,.94);
   vec3 thatch=composed*vec3(1.16,1.05,.87);
   // Actual source texture determines local leaf shadow/tip; existing
   // meadow/fallow controls broad damp/dry variation, no invented relief.
   vec3 scan_tone=mix(fresh,thatch,dry*.55);
   scan_tone*=1.-leaf_shadow*.17+leaf_tip*.19;
   scan_tone=mix(scan_tone,scan_tone*vec3(.90,1.03,.88),damp*.34);
   composed=mix(composed,scan_tone,near_scan*.74);
  }
  // Small coherent embedded leaf/litter and mineral patches from the
  // actual licensed ground photographs, never extra resource objects.
  // Unreserved, current legal turf only: no patch placed onto roads,
  // buildings, paid sites, stock masks, or hidden land.
  if(r98_field_allowed && legal<.75 && design.r<.10 && design.g<.15){
   vec2 patch_space=p+vec2(sin(phase_a),sin(phase_b))*.62;
   float leaf_patch=smoothstep(.57,.79,rolling(patch_space*.46+vec2(3.7,13.1)))*damp;
   float grit_patch=smoothstep(.63,.84,rolling(patch_space*.53+vec2(11.4,5.9)))*dry;
   // Exact decorative gate already passed; only fade current
   // interior edge towards excluded neighbours; no action/model effect.
   float interior=0.;
   if(max(leaf_patch,grit_patch)>.001)interior=r101_decor_interior(p,cell);
   leaf_patch*=interior;
   grit_patch*=interior;
   vec3 leaf_scan=photo*vec3(.65,.75,.69);
   vec3 stone_scan=grit*vec3(.75,.75,.69);
   composed=mix(composed,mix(composed,leaf_scan,.48),leaf_patch*.48);
   composed=mix(composed,mix(vec3(.40,.37,.285),stone_scan,.60),grit_patch*.42);
  }

  // Contiguous public seat-local meadow ecology. Use existing genuine
  // 2K scan reflectance and normal, retain exact ground mesh and masks.
  // Closed/remembered/staff terrain never samples this extra texture.
  if(r402_macro_districts && r366_six_scan_relief && r331_authored_tracks &&
      fog_enabled && !staff_overview && sight_at(p)>=.75 && legal>=.25 && legal<.75 &&
      (!realm_paid_workcourt || texelFetch(paid_court_authority,ivec2(cell+atlas_radius),0).r<.5)){
   vec2 district=r402_district_weight(p);
   // Feather only the material at existing road/verge. No path
   // coverage, cart wear, legal cell or source normal is changed.
   float road=max(max(r331_route.r,r331_route.g),max(r331_route.b,r331_route.a));
   float turf=1.-smoothstep(.01,.25,road);
   float lush_weight=smoothstep(.20,.85,district.r)*turf;
   float dry_weight=smoothstep(.20,.85,district.g)*(1.-lush_weight*.70)*turf;
   // At actual geometric hex faces, existing excluded terrain keeps
   // original reflectance. Fade only current legal side; no hidden
   // neighbour can influence it except by being treated as excluded.
   if(max(lush_weight,dry_weight)>.001){
    float interior=r402_district_inward_hex(p,cell);
    lush_weight*=interior;
    dry_weight*=interior;
   }
   float actual_macro=clamp(broad_lum/.510,.78,1.22);
   float actual_leaf=clamp(lum/.510,.76,1.25);
   float lightness=mix(1.,actual_macro,.65)*mix(1.,actual_leaf,.57);
   vec3 actual_chroma=clamp((photo/source_mean)/max(actual_leaf,.45),vec3(.90),vec3(1.10));
   // Lush shaded grass, weathered dry grass, not artificial forest,
   // farm rows, bare dirt or resources. Same fine scan normal.
   vec3 lush_scan=vec3(.244,.337,.192)*lightness*mix(vec3(1.),actual_chroma,.50);
   vec3 dry_scan=vec3(.414,.395,.251)*lightness*mix(vec3(1.),actual_chroma,.60);
   composed=mix(composed,lush_scan,lush_weight*.75);
   composed=mix(composed,dry_scan,dry_weight*.75);
  }
  field=mix(field,composed,.86);
 }
 vec3 ground=mix(original,field,.82);
 if(r101_broad_allowed)ground=mix(original,field,.92);
	float reserved=step(.75,legal);
	float walkable=step(.25,legal);
	float main=design.r*reserved;
	float minor=design.g*walkable*(1.-main*.86);
	// Normalized actual ground texture for cool-earth surface; no repeated
	// high contrast gravel blanket. A broad wheel-wear band stays inside
	// the exact real reserved mask, and narrow trails remain walkable.
	vec3 dust=mix(vec3(.42,.36,.285),grit*vec3(.82,.76,.73),.48);
	float lane=smoothstep(.10,.63,main);
	float edge=smoothstep(.08,.35,main)*(1.-smoothstep(.42,.66,main));
	float wheel=(1.-smoothstep(.115,.24,abs(main-.58)))*lane;
	float median=smoothstep(.79,.98,main)*.41;
	float irregular=clamp((grit_lum-.506)*1.8+.82,.62,1.);
	// Fine photographic verge modulation only on already admitted physical
	// road coverage, never expands beyond canonical nearest axial legal cells.
	if(r289_six_photo_parity && r130_photo_filter){
		float photo_edge=clamp((grit_lum-.506)*.24,-.060,.060);
		main=clamp(main+photo_edge*main*(1.-main)*3.,0.,1.);
		minor=clamp(minor+photo_edge*minor*(1.-minor)*3.,0.,1.);
		lane=smoothstep(.10,.63,main);
		edge=smoothstep(.08,.35,main)*(1.-smoothstep(.42,.66,main));
		wheel=(1.-smoothstep(.115,.24,abs(main-.58)))*lane;
		median=smoothstep(.79,.98,main)*.41;
	}
	if (realm_mature_roads) {
		// One additional texture read on already-authorized ground only.
		// Gate sampled channels again by the exact nearest legal cell:
		// bilinear filtering may soften the inward edge, never spread
		// primary road beyond a real reserved cell or trail onto blockers.
		vec4 route=texture(mature_road_atlas,world_uv);
		float bed=route.r*reserved;
		float ruts=route.g*reserved;
		float verge=route.b*reserved;
		float feeder=route.a*walkable;
		vec3 verge_tone=mix(field*vec3(.83,.90,.70),dust,.22);
		vec3 worn=mix(dust,vec3(.43,.34,.25),.15);
		// Preserve the original road composition byte-for-byte outside the
		// optional exact currently visible reserved road support.
		if (realm_worn_route_profile && !staff_overview && fog_enabled && sight_at(p)>=.75 && reserved>.5 && max(max(bed,ruts),verge)>.001) {
			// Remove the remaining coarse vertex-painted brown ribbon only
			// INSIDE the actual smooth bed. Recover existing photographic
			// meadow between paired cart tracks; never draw a new path.
			float inward=smoothstep(.02,.56,bed);
			ground=mix(ground,field,inward*.98);
			// Same licensed real grass path photo, broader source sampling
			// so the actual gravel grain remains visible at gameplay scale.
			vec2 route_dx=vec2(.9063*surface_dx.x-.4226*surface_dx.y,.4226*surface_dx.x+.9063*surface_dx.y)*.27;
			vec2 route_dy=vec2(.9063*surface_dy.x-.4226*surface_dy.y,.4226*surface_dy.x+.9063*surface_dy.y)*.27;
			float road_footprint=r130_photo_filter?1.65:1.;
			vec3 worn_photo=palette_photo(textureGrad(track_photo,rp*.27+vec2(.29,.71),route_dx*road_footprint,route_dy*road_footprint).rgb);
			vec3 compacted=mix(vec3(.36,.323,.265),worn_photo*vec3(.72,.76,.77),.72);
			if(r82_native_detail){
				// True source earth/gravel tone with warm natural variation;
				// existing wear/median/road shoulder masks never change.
				compacted=mix(vec3(.38,.315,.24),worn_photo*vec3(.79,.76,.73),.86);
			}
			float projected=texture(projected_wheel_atlas,world_uv).r*reserved;
			float wear=smoothstep(.12,.72,projected);
			vec3 shoulder=mix(field,compacted,.26);
			if(r98_field_allowed){
				// The actual road only. Softer microcontrast in the
				// real gravel photograph and naturally grassy verge;
				// road, shoulder and wheel masks remain exactly authored.
				// Same real track photo and exact reserved support. Use the
				// photographed fine earth/gravel luminance with restrained
				// chroma and the same mip footprint as its actual normal.
				float road_luma=dot(worn_photo,vec3(.22,.70,.08));
				vec3 road_scan=mix(worn_photo,road_luma*vec3(1.10,1.,.77),.36);
				compacted=mix(vec3(.394,.335,.257),road_scan*vec3(.85,.82,.77),.67);
				vec3 verge_scan=mix(field*vec3(.95,.96,.88),grit*vec3(.73,.77,.65),.24);
				shoulder=mix(verge_scan,compacted,.21);
			}
			// Keep the real eroded verge/bed, leave the grassy median
			// and make the already-authored twin worn tracks do the work.
			ground=mix(ground,shoulder,verge*.55*irregular);
			ground=mix(ground,compacted,bed*.13*irregular);
			ground=mix(ground,compacted,wear*.96);
		} else {
			// Original closed, remembered, nonreserved and staff material.
			// Broad earthy sides, exposed grassy median and compacted twin
			// wheel traces remain distinguishable at the 31m gameplay zoom.
			ground=mix(ground,verge_tone,verge*.56*irregular);
			ground=mix(ground,worn,bed*.78*irregular);
			ground=mix(ground,worn*vec3(.68,.67,.58),ruts*.70);
		}
		ground=mix(ground,dust,feeder*.61*(1.-max(bed,ruts))*irregular);
	} else if(r331_authored_tracks && r289_six_photo_parity && r130_photo_filter){
		// Exact original 2K meadow/path photos, not a new bitmap or
		// simulated terrain relief. Regain grassy median INSIDE the
		// existing legal road bed and expose authored twin cart ruts.
		float cart=smoothstep(.10,.62,r331_route.b*reserved);
		float foot=smoothstep(.08,.64,r331_route.a*walkable)*(1.-lane);
		float bed=smoothstep(.04,.72,main);
		vec3 verge=mix(field*vec3(.92,.96,.85),dust,.25);
		vec3 compact=mix(dust,grit*vec3(.67,.64,.58),.55);
		ground=mix(ground,field,bed*.91);
		ground=mix(ground,verge,edge*.43*irregular);
		if(r366_six_scan_relief){
			// Distinguish the grassy median, compacted earth and worn
			// wheels. Existing authored R331 channels alone admit wear;
			// at intersections max-composited coverage still cannot
			// exceed the nearest-cell road/walkable legal gate.
			float near_scan=1.-smoothstep(.045,.21,grain);
			float real_relief=clamp((grit_lum-.502)/.21,-.80,.92);
			vec3 worn_earth=mix(vec3(.33,.285,.225),grit*vec3(.79,.75,.67),.64);
			worn_earth*=1.+real_relief*.12*near_scan;
			vec3 packed=mix(compact,worn_earth,.75);
			// Broad bed remains legible but no blanket ochre stripe.
			ground=mix(ground,dust,main*.17*irregular);
			ground=mix(ground,packed,cart*.98);
			ground=mix(ground,dust,minor*.23*(1.-lane)*irregular);
			ground=mix(ground,mix(worn_earth,dust,.31),foot*.77);
		}else{
			ground=mix(ground,dust,main*.27*irregular);
			ground=mix(ground,compact,cart*.91);
			ground=mix(ground,dust,minor*.30*(1.-lane)*irregular);
			ground=mix(ground,compact,foot*.70);
		}
	} else {
		ground=mix(ground,dust,edge*.22*irregular);
		ground=mix(ground,dust,lane*(.88-median)*irregular);
		ground=mix(ground,dust*vec3(.76,.75,.71),wheel*.30);
		ground=mix(ground,dust,minor*.55*(1.-lane)*irregular);
	}
	for (int i=0;i<home_count;i++){
		vec2 q=p-home_centers[i];
	}
	return ground;
}
// Existing immutable static home footprint, already on map. Do not shade a
// home court before actual home-center sight is known; never sample dynamic
// hidden building/team/ruined status. The existing fragment sight gate still
// decides visibility and remembered color for each actual terrain pixel.
float town_cell_distance(vec2 q) {
	return hex_layout ? max(max(abs(q.x),abs(q.y)),abs(q.x+q.y)) : max(abs(q.x),abs(q.y));
}
int which_town_court(vec2 p) {
	vec2 cell=local_grid(p);
	for(int i=0;i<home_count;i++) {
		vec2 d=p-home_centers[i];
		if(dot(d,d)>14.0)continue;
		if(town_cell_distance(cell-local_grid(home_centers[i]))>town_keep_radius)continue;
		if(sight_at(home_centers[i])<.25)continue;
		return i;
	}
	return -1;
}
vec4 town_court_profile(vec2 p,int i) {
	vec2 d=p-home_centers[i];
	vec2 axis=town_entry_axes[i];
	vec2 lateral=vec2(axis.y,-axis.x);
	vec2 local=vec2(dot(d,lateral),dot(d,axis));
	vec2 grid=d/cell_size;
	if(hex_layout){float y=grid.y/.8660254038;grid=vec2(grid.x-.5*y,y);}
	// Fade inwards before the true occupied-cell boundary; no bright square
	// edge or new reservable path. Legal-cell lookup is still the outer guard.
	float trim=1.-smoothstep(town_keep_radius-.60,town_keep_radius+.02,town_cell_distance(grid));
	float erosion=rolling(local*1.46)-.5;
	// Broad mixed soil beneath compound walls. More intimate rounded paving
	// between the front gate and actual core door, with narrowing entry lane.
	float worn=1.-smoothstep(.74,1.05,length((local-vec2(0.,-.22))/vec2(2.05,2.30))+erosion*.17);
	float court=1.-smoothstep(.73,1.05,length((local-vec2(0.,.50))/vec2(1.54,1.36))+erosion*.17);
	float ahead=smoothstep(.45,.95,local.y)*(1.-smoothstep(2.35,2.90,local.y));
	float lane=(1.-smoothstep(.43,.82,abs(local.x)+erosion*.12))*ahead;
	float stone=clamp(max(court*.93,lane*.82)*trim,0.,1.);
	return vec4(local,worn*trim,stone);
}
// Actual Highland solid terrain painted directly on its existing physical
// surface, not extra raised overlays. Exact nearest-cell mask means no road or
// buildable earth is ever misclassified; linear support only shades INWARD.
vec3 highland_ground(vec2 p,vec3 original,vec2 dx,vec2 dy) {
	vec2 c=local_grid(p);
	if (max(abs(c.x),abs(c.y))>atlas_radius || texelFetch(highland_mask,ivec2(c+atlas_radius),0).r<.5) return original;
	vec2 axial=p/cell_size;
	if(hex_layout){float r=axial.y/.8660254038;axial=vec2(axial.x-r*.5,r);}
	float inside=texture(highland_soft,(axial+atlas_radius+.5)/(2.*atlas_radius+1.)).r;
	vec3 rock=palette_photo(textureGrad(highland_rock,p*.69,dx*.69,dy*.69).rgb);
	vec3 soil=palette_photo(textureGrad(highland_soil,p*.56,dx*.56,dy*.56).rgb);
	float mineral=dot(rock,vec3(.22,.70,.08));
	float humus=dot(soil,vec3(.22,.70,.08));
	vec3 slate=mix(vec3(.23,.25,.23),vec3(.55,.53,.46),smoothstep(.16,.77,mineral));
	slate=mix(slate,rock*.82,.28);
	vec3 scree=mix(vec3(.28,.30,.24),vec3(.43,.43,.34),humus);
	vec3 surface_tone=mix(scree,slate,smoothstep(.20,.87,inside));
	// Every actual solid pixel is visibly distinct, even at edge; no
	// transparent grass holes or material beyond the actual no-build mask.
	return mix(original,surface_tone,.88+.12*smoothstep(.10,.85,inside));
}
// Native R102/R218 plain-profile has authentic blocked ridge polygons;
// every sampled point must belong to one of those exact cells. Real 2K
// weathered stone + already-bound 2K soil; no terrain displacement,
// dynamic stock, road tint, fake shadow or height modification.
vec3 r373_ridge_surface(vec2 p,vec3 original,vec2 dx,vec2 dy) {
 vec2 c=local_grid(p);
 if(max(abs(c.x),abs(c.y))>atlas_radius || texelFetch(highland_mask,ivec2(c+atlas_radius),0).r<.5)return original;
 vec2 axial=p/cell_size;
 float r=axial.y/.8660254038;
 axial=vec2(axial.x-.5*r,r);
 float inside=texture(highland_soft,(axial+atlas_radius+.5)/(2.*atlas_radius+1.)).r;
 vec3 rock=palette_photo(textureGrad(highland_rock,p*.29,dx*.29,dy*.29).rgb);
 vec3 soil=palette_photo(textureGrad(highland_soil,p*.41+vec2(.29,.71),dx*.41,dy*.41).rgb);
 // Neutral stone material, not the game iron stock's blue tint.
 float rock_lum=dot(rock,vec3(.22,.70,.08));
 float earth_lum=dot(soil,vec3(.22,.70,.08));
 vec3 scree=mix(vec3(.30,.285,.23),soil*vec3(.78,.75,.66),.50);
 vec3 slate=mix(vec3(.30,.29,.255),rock*vec3(.89,.86,.80),.62);
 slate*=1.+clamp(rock_lum-.50,-.20,.20)*.18;
 scree*=1.+clamp(earth_lum-.50,-.20,.20)*.14;
 vec3 surface=mix(scree,slate,smoothstep(.50,.91,inside));
 // Exact nearest mask already passed; no blending outside it. Feather
 // inward and leave the physical ridge boundary and all walkable earth.
 return mix(original,surface,smoothstep(.48,.88,inside)*.88);
}
// Paint the real gate/stall forecourt. Continuous 3× geometric atlas
// provides rounded local-material lobe, exact nearest authority still
// rejects every unpaid or partially visible pixel. No extra plane.
vec4 paid_workcourt(vec2 p,vec3 original,vec2 dx,vec2 dy,float sight) {
	if(sight<.75)return vec4(original,0.);
	vec2 c=local_grid(p);
	if(max(abs(c.x),abs(c.y))>atlas_radius || texelFetch(paid_court_authority,ivec2(c+atlas_radius),0).r<.5)return vec4(original,0.);
	vec2 axial=p/cell_size;
	if(hex_layout){float r=axial.y/.8660254038;axial=vec2(axial.x-.5*r,r);}
	vec2 coverage=texture(paid_court_atlas,(axial+atlas_radius+.5)/(2.*atlas_radius+1.)).rg;
	float erosion=rolling(p*.93+vec2(3.2,7.1));
	coverage=smoothstep(vec2(.08),vec2(.88),clamp(coverage+(erosion-.5)*min(coverage,vec2(.16)),0.,1.));
	// Same real licensed stone and worn-track textures as town court.
	// Lower contrast than a road: still obvious working district, not
	// an inviting new lane that falsely appears traversable.
	vec3 tone=original;
	if(coverage.r>.001) {
		vec3 scan=palette_photo(textureGrad(town_pavers,p/2.4,dx/2.4,dy/2.4).rgb);
		vec3 stone=mix(vec3(.42,.385,.31),scan*vec3(.86,.83,.77),.67);
		tone=mix(tone,stone,coverage.r*.76);
	}
	if(coverage.g>.001) {
		vec3 scan=palette_photo(textureGrad(track_photo,p*.43,dx*.43,dy*.43).rgb);
		vec3 earth=mix(vec3(.38,.315,.245),scan*vec3(.76,.73,.65),.58);
		tone=mix(tone,earth,coverage.g*.68);
	}
	return vec4(tone,max(coverage.r,coverage.g));
}
void vertex() {
	terrain_position=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}
void fragment() {
	vec2 p=terrain_position.xz;
	float sight=sight_at(p);
	// At extreme zoom the legacy finite water plane can end inside view.
	// Fade out before that point using only the public fixed map/basin sizes
	// and projection scale. Conservative extent assumes every legal pan.
	float half_w=1.0/max(abs(PROJECTION_MATRIX[0][0]),0.00001);
	float half_h=1.0/max(abs(PROJECTION_MATRIX[1][1]),0.00001);
	float bound=atlas_radius*cell_size*1.75;
	float atmo=realm_atmosphere?1.0-smoothstep(bound*0.78,bound*0.96,half_w+half_h*1.35):0.0;
	// Evaluate fragment derivatives before the sight branch so a boundary quad stays valid.
	float grain=length(fwidth(p));
	vec2 surface_dx=dFdx(p);vec2 surface_dy=dFdy(p);
	vec3 veil=vec3(0.0);
	// Single new texture fetch in the opt-in scene; never on hidden decor.
	if (realm_cloud_shroud && atmo>0.0 && !decor) veil=cloud_shape(SCREEN_UV,half_w/max(half_h,0.00001));
	if (sight<0.25) {
		if (decor) {
			discard;
		}
		ALBEDO=vec3(0.0);
		EMISSION=unknown_field(SCREEN_UV,atmo,veil);
		ROUGHNESS=1.0;
	} else {
		vec3 tone=COLOR.rgb;
		if (water) {
			float curl=rolling(p*0.15+vec2(TIME*0.018,0.0));
			float basin=rolling(p*0.047+vec2(11.9,0.6));
			// Cross two quiet swell directions, then attenuate wavelengths
			// near screen scale. No uniform high-contrast diagonal bands.
			float ripple=sin(dot(p,vec2(0.72,0.41))+curl*4.4-TIME*0.43);
			ripple+=0.44*sin(dot(p,vec2(-0.29,0.61))+curl*3.5+TIME*0.24);
			float ripple_mask=(1.0-smoothstep(0.35,0.81,grain))*(0.21+0.27*curl);
			tone=mix(water_depth,water_light,clamp(0.28+basin*0.42+ripple*0.08*ripple_mask,0.0,1.0));
		} else {
			float mid=rolling(p*0.73)-0.5;
			float fine=(rolling(p*2.6)-0.5)*(1.0-smoothstep(0.18,0.68,grain));
			float broad=rolling(p*0.17)-0.5;
			tone *= 1.0+0.16*broad+0.086*mid+0.064*fine;
			if (!decor) {
				if (civic_landscape) {
					tone=realm_meadow_photo?photographed_meadow(p,tone,grain,surface_dx,surface_dy):civic_ground(p,tone,grain);
					tone=crown_forecourt(p,tone,grain);
				} else {
					tone=crown_forecourt(p,tone,grain);
					tone=travel_village_road(p,tone,grain,mid);
					tone=settled_ground(p,tone,grain,mid);
				}
			}
			// Current-visible exact material detail only. One normal sample
			// per pixel (grass or real reserved road), no height displacement.
			// Previous paid court, water, fog and legal masks remain authoritative.
			if(r82_native_detail && realm_meadow_photo && civic_landscape && !decor && !staff_overview && sight>=.75){
				vec2 c=local_grid(p);
				if(max(abs(c.x),abs(c.y))<=atlas_radius){
					vec2 uv=(p/cell_size+atlas_radius+.5)/(2.*atlas_radius+1.);
					float legal=texelFetch(civic_legal,ivec2(c+atlas_radius),0).r;
					float smooth_normal=1.-smoothstep(.17,.58,grain);
					float intact_turf=step(.25,legal);
					if(realm_paid_workcourt && texelFetch(paid_court_authority,ivec2(c+atlas_radius),0).r>.5) intact_turf=0.;
					vec3 source_n=vec3(0.,0.,1.);
					// Use existing exact authored twin-track wear, not the
					// entire road bed (grassy median remains grass). One
					// trilinear normal sample per eligible visible pixel.
					float road_relief=0.;
					if(legal>.75 && realm_mature_roads){
						vec4 route=texture(mature_road_atlas,uv);
						float worn=realm_worn_route_profile?smoothstep(.12,.72,texture(projected_wheel_atlas,uv).r):route.g;
						road_relief=clamp(route.r*.20+worn*.85,0.,1.);
					}else if(hex_layout && legal>=.25){
						// Exact authored static axial road/trail support, not invented
						// mature twin-track data. Same real track normal and fog gate.
						vec4 route=texture(civic_atlas,uv);
						vec4 r331_route=vec4(0.);
						if(r289_six_photo_parity){
							r331_route=texture(r289_road_coverage,uv);
							route.rg=r331_route.rg;
						}
						float main=route.r*step(.75,legal);
						float minor=route.g*step(.25,legal)*(1.-main*.86);
						road_relief=clamp(max(main*.82,minor*.76),0.,1.);
						if(r331_authored_tracks && r289_six_photo_parity){
							float cart=smoothstep(.10,.62,r331_route.b*step(.75,legal));
							float foot=smoothstep(.08,.64,r331_route.a*step(.25,legal))*(1.-smoothstep(.10,.63,main));
							// Actual matching path normal only on worn tracks;
							// the central median retains the original grass normal.
							road_relief=clamp(max(main*.24+cart*.86,minor*.23+foot*.70),0.,1.);
						}
					}
					bool road_sample=road_relief>.32;
					if(road_sample){
						vec2 rp=vec2(.9063*p.x-.4226*p.y,.4226*p.x+.9063*p.y);
						// Pair actual path normal with its real grass_path_2 photo
						// scale and phase on this non-mature axial route (.41).
						float route_scale=r289_six_photo_parity?.41:.27;
						vec2 ndx=vec2(.9063*surface_dx.x-.4226*surface_dx.y,.4226*surface_dx.x+.9063*surface_dx.y)*route_scale;
						vec2 ndy=vec2(.9063*surface_dy.x-.4226*surface_dy.y,.4226*surface_dy.x+.9063*surface_dy.y)*route_scale;
						float road_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;
						if(r366_six_scan_relief && r331_authored_tracks)
							road_footprint=mix(road_footprint,1.,1.-smoothstep(.04,.18,grain));
						source_n=textureGrad(r82_track_normal,rp*route_scale+vec2(.29,.71),ndx*road_footprint,ndy*road_footprint).rgb*2.-1.;
						source_n.xy=vec2(.9063*source_n.x+.4226*source_n.y,-.4226*source_n.x+.9063*source_n.y);
					}else{
						float leaf_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;
						if(r366_six_scan_relief && r331_authored_tracks)
							leaf_footprint=mix(leaf_footprint,1.,1.-smoothstep(.04,.18,grain));
						source_n=textureGrad(r82_leaf_normal,p*.32,surface_dx*.32*leaf_footprint,surface_dy*.32*leaf_footprint).rgb*2.-1.;
					}
					// Original source normal slope, visibly legible at native
					// gameplay zoom without harsh sharpening or shadows.
					// Fade near the material transition, and retain every
					// original protected paid-court/terrain/fog gate.
					float transition=smoothstep(.035,.15,abs(road_relief-.32));
					float strength=road_sample?.60:.46;
					// R96 actual screenshot showed excessive fine contrast
					// at the normal camera. Retain original scan while
					// lowering only material slope in R98 profile.
					if(r98_natural_landscape)strength=road_sample?.46:.30;
					// Matched official normals, modest near-camera slope
					// response only; identical normal falloff/authority.
					if(r366_six_scan_relief && r331_authored_tracks)
						strength=mix(strength,road_sample?.56:.40,1.-smoothstep(.045,.21,grain));
					vec3 world_n=normalize(vec3(source_n.x*strength,max(source_n.z,.22),source_n.y*strength));
					NORMAL=normalize(mix(NORMAL,normalize((VIEW_MATRIX*vec4(world_n,0.)).xyz),smooth_normal*.86*transition*intact_turf));
				}
			}
			if(realm_highlands && !decor)tone=highland_ground(p,tone,surface_dx,surface_dy);
			if(r373_authored_ridge_surface && !decor && hex_layout && !staff_overview && sight>=.75)tone=r373_ridge_surface(p,tone,surface_dx,surface_dy);
			if(realm_paid_workcourt && !decor && realm_town_court && realm_meadow_photo){
				vec4 court=paid_workcourt(p,tone,surface_dx,surface_dy,sight);
				tone=court.rgb;
				AO=mix(1.,.88,court.a);
			}
			if(realm_town_court && !decor && realm_meadow_photo) {
				int home=which_town_court(p);
				if(home>=0) {
					vec4 court=town_court_profile(p,home);
					// Actual source photograph, in same sRGB convention as meadow.
					// Worn dirt is the same real imported track-photo texture.
					if(court.z>.001 || court.w>.001) {
						vec3 dirt=palette_photo(texture(track_photo,p*.41+vec2(.29,.71)).rgb);
						vec3 earth=mix(vec3(.44,.365,.285),dirt*vec3(.79,.74,.67),.43);
						tone=mix(tone,earth,court.z*.72);
					}
					if(court.w>.001) {
						vec2 uv=court.xy/2.4; // actual source cobble tile 2.4 m
						vec3 scan=palette_photo(texture(town_pavers,uv).rgb);
						vec3 stone=mix(vec3(.48,.445,.38),scan*vec3(.89,.88,.83),.69);
						tone=mix(tone,stone,court.w);
						vec3 arm=texture(town_pavers_arm,uv).rgb;
						AO=mix(1.,arm.r,court.w*.55);
						vec3 n=texture(town_pavers_normal,uv).rgb*2.-1.;
						vec2 dir=town_entry_axes[home];vec2 side=vec2(dir.y,-dir.x);
						vec2 planar=side*n.x+dir*n.y;
						vec3 world_n=normalize(vec3(planar.x*.22,max(n.z,.1),planar.y*.22));
						NORMAL=normalize(mix(NORMAL,normalize((VIEW_MATRIX*vec4(world_n,0.)).xyz),court.w));
					}
				}
			}
			tone=output_color(tone);
		}
		float known=step(0.75,sight);
		vec3 remembered=mix(vec3(dot(tone,vec3(0.22,0.70,0.08))),tone,0.42)*0.52;
		float fade=inside_fog_fade(p,sight,atmo,veil);
		ALBEDO=mix(remembered,tone,known)*fade;
		EMISSION=unknown_field(SCREEN_UV,atmo,veil)*(1.0-fade);
		ROUGHNESS=0.95;
	}
}
