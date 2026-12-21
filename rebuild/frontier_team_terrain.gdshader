shader_type spatial;
render_mode cull_disabled, specular_disabled;

uniform bool water = false;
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
float inside_fog_fade(vec2 p,float legal_sight) {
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
	return smoothstep(0.47,0.82,local/max(legal_sight,0.25));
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
void vertex() {
	terrain_position=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}
void fragment() {
	vec2 p=terrain_position.xz;
	float sight=sight_at(p);
	// Evaluate fragment derivatives before the sight branch so a boundary quad stays valid.
	float grain=length(fwidth(p));
	if (sight<0.25) {
		if (decor) {
			discard;
		}
		ALBEDO=vec3(0.0);
		EMISSION=output_color(vec3(0.065,0.088,0.084));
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
				tone=crown_forecourt(p,tone,grain);
				tone=travel_village_road(p,tone,grain,mid);
				tone=settled_ground(p,tone,grain,mid);
			}
			tone=output_color(tone);
		}
		float known=step(0.75,sight);
		vec3 remembered=mix(vec3(dot(tone,vec3(0.22,0.70,0.08))),tone,0.42)*0.52;
		float fade=inside_fog_fade(p,sight);
		ALBEDO=mix(remembered,tone,known)*fade;
		EMISSION=output_color(vec3(0.065,0.088,0.084))*(1.0-fade);
		ROUGHNESS=0.95;
	}
}
