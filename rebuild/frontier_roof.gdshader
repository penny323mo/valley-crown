shader_type spatial;
render_mode specular_disabled;
uniform vec3 base_color : source_color = vec3(0.31,0.29,0.26);
uniform float clay = 0.0;
uniform vec3 verge_color : source_color = vec3(0.28,0.22,0.15);
varying flat vec2 finish_code;

void vertex() {
	finish_code = COLOR.rg;
}

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q,q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float grit(vec2 p) {
	vec2 i=floor(p), f=fract(p);
	f=f*f*(3.0-2.0*f);
	return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+1.0),f.x),f.y);
}
// Integral of a repeating rectangular pulse. Take a box sample over the
// projected pixel footprint: a subpixel seam averages to color, not glitter.
float course_integral(float at, float width) {
	return floor(at)*width + min(fract(at),width);
}
float course_coverage(float at, float span, float width) {
	float s = max(span,0.001);
	return clamp((course_integral(at+0.5*s,width)-course_integral(at-0.5*s,width))/s,0.0,1.0);
}

void fragment() {
	vec2 uv = UV;
	vec2 meters = fwidth(uv);
	float phase = finish_code.y;
	float wear = grit(uv * vec2(1.7,2.2) + vec2(1.8*phase,0.2)) - 0.5;
	vec2 course_pitch = mix(vec2(0.25,0.156),vec2(0.205,0.155),clay);
	vec2 layer = uv / course_pitch;
	vec2 footprint = meters / course_pitch;
	float detail = 1.0-smoothstep(0.28,0.83,max(footprint.x,footprint.y));
	float row = floor(layer.y);
	float bond_x = layer.x + 0.5 * mod(row,2.0);
	float overlap = course_coverage(layer.y,footprint.y,0.11) - 0.11;
	float joint = course_coverage(bond_x,footprint.x,0.064) - 0.064;
	float tile = hash2(vec2(floor(bond_x),row)) - 0.5;
	float moss = smoothstep(0.56,0.83,grit(uv*vec2(1.45,2.0)+vec2(phase,2.6)));
	vec3 roof = base_color * (1.0 + 0.16*wear + 0.024*(phase-0.5)
		- 0.17*overlap + detail*(0.078*tile - 0.095*joint));
	roof = mix(roof, roof*vec3(0.79,0.85,0.76),moss*0.38);
	vec3 board = verge_color*(0.88+0.16*(wear+0.5));
	ALBEDO = mix(roof,board,finish_code.x);
	ROUGHNESS = 0.96;
}
