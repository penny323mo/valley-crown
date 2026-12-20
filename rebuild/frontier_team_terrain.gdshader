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
uniform vec3 water_light : source_color = vec3(0.30,0.39,0.32);
uniform vec3 water_depth : source_color = vec3(0.13,0.22,0.19);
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
			float curl=rolling(p*0.19+vec2(TIME*0.027,0.0));
			float breeze=0.5+0.5*sin(p.x*1.1+p.y*1.8+curl*3.6-TIME*0.65);
			float pool=rolling(p*0.065+vec2(11.9,0.6))*0.72 + breeze*0.09;
			float filtered=1.0-smoothstep(0.28,0.9,grain);
			tone=mix(water_depth,water_light,pool+(breeze-0.5)*filtered*0.11);
		} else {
			float mid=rolling(p*0.73)-0.5;
			float fine=(rolling(p*2.6)-0.5)*(1.0-smoothstep(0.18,0.68,grain));
			float broad=rolling(p*0.17)-0.5;
			tone *= 1.0+0.29*broad+0.17*mid+0.13*fine;
			tone=output_color(tone);
		}
		float known=step(0.75,sight);
		vec3 remembered=mix(vec3(dot(tone,vec3(0.22,0.70,0.08))),tone,0.42)*0.52;
		ALBEDO=mix(remembered,tone,known);
		ROUGHNESS=0.95;
	}
}
