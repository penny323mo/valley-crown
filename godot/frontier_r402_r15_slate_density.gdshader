shader_type spatial;
render_mode cull_back,depth_draw_opaque;
// Exact V16 roof is one merged material surface with disjoint hall and
// twin tower roof triangles. Same original UVs, source tangents and 2K maps.
// Vertex-only positive scalar selection preserves tangent orientation; no
// extra fragment samples, geometry split or derivative reconstruction.
uniform sampler2D slate_diff : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D slate_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D slate_arm : filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec4 slate_tint : source_color=vec4(.70,.78,.90,1.);
varying vec2 roof_uv;
void vertex(){
 roof_uv=UV*(VERTEX.z<.13?.30:.15);
}
void fragment(){
 vec3 arm=texture(slate_arm,roof_uv).rgb;
 ALBEDO=texture(slate_diff,roof_uv).rgb*slate_tint.rgb;
 NORMAL_MAP=texture(slate_normal,roof_uv).rgb;
 NORMAL_MAP_DEPTH=.55;
 AO=arm.r;AO_LIGHT_AFFECT=.25;ROUGHNESS=arm.g;METALLIC=0.;SPECULAR=.28;
}
