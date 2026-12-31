shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Existing forged-iron gate, not a polished armour mirror. Original 2K CC0
// maps supply the genuine surface variation; linear calibrations retain the
// old authored dark iron character rather than brighten the whole portcullis.
uniform sampler2D iron_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D iron_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D iron_roughness : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D iron_metalness : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 source_tint : source_color = vec4(1.0);
uniform bool source_vertex_color = true;
uniform float source_specular = 0.5;
void fragment() {
	vec2 tile_uv = UV * .28;
	vec3 pigment = texture(iron_color, tile_uv).rgb;
	vec3 authored_vertex = source_vertex_color ? COLOR.rgb : vec3(1.0);
	ALBEDO = pigment * vec3(.035,.026,.019) * source_tint.rgb * authored_vertex;
	ROUGHNESS = clamp(.62 + (texture(iron_roughness,tile_uv).r - .10)*.80,.43,.82);
	METALLIC = texture(iron_metalness,tile_uv).r * .57;
	SPECULAR = source_specular;
	NORMAL_MAP = texture(iron_normal,tile_uv).rgb;
	NORMAL_MAP_DEPTH = .35;
}
