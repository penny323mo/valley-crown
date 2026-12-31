shader_type spatial;
render_mode cull_back, depth_draw_opaque, diffuse_burley, specular_schlick_ggx;

// Actual previously licensed Poly Haven Modular Fort 01 wall/trim photos.
// Cap is a distinct physical exposed-stone finish sampled from the actual
// lower weathered trim patch, not a flat hue or a global lighting change.
uniform sampler2D side_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D side_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cap_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cap_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float side_scale = 0.20;
uniform float cap_scale = 0.82;
uniform float side_relief = 0.19;
uniform float cap_relief = 0.065;
varying vec3 world_pos;
varying vec3 world_n;

vec3 authored_srgb(vec3 c) {
	if (OUTPUT_IS_SRGB) return c;
	return mix(c / 12.92, pow((c + vec3(0.055)) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
}
vec3 source_srgb(vec3 c) {
	if (OUTPUT_IS_SRGB) return c;
	return mix(12.92 * c, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - vec3(0.055), step(vec3(0.0031308), c));
}
float luminance(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
void vertex() {
	// Mesh already baked in world metres; seat transform is rigid yaw.
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_n = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 n = normalize(world_n);
	// Same object remains genuine stone on walls, darker matte capstone
	// only on upward-facing physical courses and bevels.
	float top = smoothstep(0.52, 0.90, max(n.y, 0.0));
	vec3 weights = pow(abs(n), vec3(4.0));
	weights /= max(weights.x + weights.y + weights.z, 0.0001);
	vec2 uvx = world_pos.zy * side_scale;
	vec2 uvy = world_pos.xz * side_scale;
	vec2 uvz = world_pos.xy * side_scale;
	vec3 side = source_srgb(texture(side_diff, uvx).rgb) * weights.x
		+ source_srgb(texture(side_diff, uvy).rgb) * weights.y
		+ source_srgb(texture(side_diff, uvz).rgb) * weights.z;
	// Larger actual masonry courses and pale weathered mortar, retain 68%
	// of the original photo variation and material color.
	side = clamp(side * 0.68 + vec3(0.74, 0.67, 0.55) * 0.32, vec3(0.10), vec3(0.85));

	// Mirror the existing lower strip's weathered stone square
	// (src trim texture normalized region .38/.74 -> .62/.98).
	// This region omits mouldings and vertical joints, remains photo-based,
	// mirrored continuously to avoid repeat seam edges.
	vec2 tiled = fract(world_pos.xz * cap_scale);
	vec2 mirrored = 1.0 - abs(tiled * 2.0 - vec2(1.0));
	vec2 cap_uv = vec2(0.38, 0.74) + vec2(0.24) * mirrored;
	vec3 weathered = source_srgb(texture(cap_diff, cap_uv).rgb);
	float mineral = luminance(weathered);
	vec3 cap = clamp(vec3(0.37, 0.35, 0.32) + (mineral - 0.42) * 0.55
		+ (weathered - vec3(mineral)) * 0.23, vec3(0.20), vec3(0.57));
	ALBEDO = authored_srgb(mix(side, cap, top));

	// Map each actual normal photo's tangent-space XY onto its respective
	// world projection plane; project perturbations onto the real geometric
	// tangent plane instead of overwriting roof normals. Cap relief kept low
	// for exposed weathered stone; all original shadows remain normal.
	vec2 nx = texture(side_normal, uvx).rg * 2.0 - vec2(1.0);
	vec2 ny = texture(side_normal, uvy).rg * 2.0 - vec2(1.0);
	vec2 nz = texture(side_normal, uvz).rg * 2.0 - vec2(1.0);
	vec3 photo_tangent = vec3(0.0, nx.y, nx.x) * weights.x
		+ vec3(ny.x, 0.0, ny.y) * weights.y
		+ vec3(nz.x, nz.y, 0.0) * weights.z;
	vec2 cap_xy = texture(cap_normal, cap_uv).rg * 2.0 - vec2(1.0);
	// Mirror coordinates must mirror their normal perturbations as well.
	vec2 mirror_sign = vec2(1.0) - step(vec2(0.5), tiled) * 2.0;
	vec3 cap_tangent = vec3(cap_xy.x * mirror_sign.x, 0.0, cap_xy.y * mirror_sign.y);
	vec3 relief = mix(photo_tangent * side_relief, cap_tangent * cap_relief, top);
	relief -= n * dot(n, relief);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + relief), 0.0)).xyz);
	ROUGHNESS = mix(0.94, 0.99, top);
	SPECULAR = mix(0.055, 0.025, top);
	METALLIC = 0.0;
}
