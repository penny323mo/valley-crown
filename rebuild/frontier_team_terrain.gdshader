shader_type spatial;
render_mode cull_disabled, specular_disabled;

uniform bool water = false;
uniform bool decor = false;
uniform bool fog_enabled = false;
uniform bool staff_overview = false;
uniform bool hex_layout = false;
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
// Original packed earth and split-slab road on the existing ground mesh.
vec3 lane_material(vec2 p,vec3 soil,float grain,vec2 coverage) {
	float earth=smoothstep(0.08,0.73,coverage.y);
	float center=smoothstep(0.19,0.70,coverage.x);
	vec3 dry_earth=vec3(0.39,0.34,0.26);
	soil=mix(soil,dry_earth,0.66*earth);
	if (center<0.015) {
		return soil;
	}
	// Align every course to the real central approach: 4 cardinal or
	// 6 axial radials. All inputs are local material coordinates.
	// The largest absolute projection selects the same bin as nearest
	// angular approach. At boundaries consistently prefer the first axis.
	vec2 axis=vec2(1.0,0.0);
	float axial=p.x;
	if (!hex_layout) {
		if (abs(p.y)>abs(axial)) {
			axis=vec2(0.0,1.0);
			axial=p.y;
		}
	} else {
		vec2 rising=vec2(0.5,0.8660254038);
		vec2 falling=vec2(-0.5,0.8660254038);
		float rise=dot(p,rising);
		float fall=dot(p,falling);
		if (abs(rise)>abs(axial)) {
			axis=rising;
			axial=rise;
		}
		if (abs(fall)>abs(axial)) {
			axis=falling;
			axial=fall;
		}
	}
	vec2 forward=axial<0.0 ? -axis : axis;
	vec2 lane=vec2(dot(p,forward),dot(p,vec2(-forward.y,forward.x)));
	vec2 q=lane*vec2(2.12,1.72);
	q+=vec2(0.23*sin(lane.x*2.79+lane.y*4.1),0.19*sin(lane.x*3.24-lane.y*2.5));
	q.x+=height_hash(vec2(floor(q.y),73.0));
	vec2 block=floor(q);
	vec2 inside=fract(q);
	vec2 edge=min(inside,1.0-inside);
	float near_joint=min(edge.x,edge.y)+(max(edge.x,edge.y)-0.5)*0.14;
	float joint=smoothstep(0.02,0.18,near_joint);
	joint=mix(joint,0.79,smoothstep(0.17,0.50,grain));
	float stone_id=height_hash(block+17.5);
	vec3 stone=mix(vec3(0.34,0.355,0.32),vec3(0.47,0.46,0.41), stone_id);
	vec3 laid=mix(soil*0.92,stone,0.91*joint);
	float broken=0.76+0.24*height_hash(floor(p*0.91));
	return mix(soil,laid,center*broken);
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
	float edge=local/max(legal_sight,0.25);
	// Satin fog eats back into only the authorized terrain. Interior fully
	// revealed fragments are unchanged; border breakup never samples terrain.
	if (edge >= 0.995) {
		return 1.0;
	}
	float curl=(rolling(p*0.78)-0.5)*0.18;
	return smoothstep(0.54,0.99,edge+curl);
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
				tone=lane_material(p,tone,grain,UV2);
				tone=crown_forecourt(p,tone,grain);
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
