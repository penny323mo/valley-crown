shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D sight_cells : filter_nearest, repeat_disable;
uniform bool staff_overview = false;

vec3 to_linear(vec3 srgb) {
	vec3 low = srgb / 12.92;
	vec3 high = pow((srgb + vec3(0.055)) / 1.055, vec3(2.4));
	return mix(low, high, step(vec3(0.04045), srgb));
}

void fragment() {
	float sight = staff_overview ? 1.0 : texture(sight_cells, UV).r;
	vec3 land = COLOR.rgb;
	vec3 old_land = mix(vec3(dot(land,vec3(0.22,0.70,0.08))),land,0.35)*0.55;
	vec3 shown = sight > 0.75 ? land : (sight > 0.25 ? old_land : vec3(0.052,0.062,0.068));
	ALBEDO = OUTPUT_IS_SRGB ? shown : to_linear(shown);
	ROUGHNESS = 1.0;
}
