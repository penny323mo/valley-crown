shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D original_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_mr : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D steel_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D steel_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D steel_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D steel_metal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 source_tint : source_color = vec3(1.);
uniform float source_roughness=1.;
uniform float source_metallic=1.;
uniform float source_specular=.5;
void fragment(){
 vec3 source=texture(original_color,UV).rgb*source_tint;
 vec3 detail=texture(steel_color,UV2).rgb;
 float lum=dot(detail,vec3(.2126,.7152,.0722));
 // Original helmet silver pigment preserved. Measured matched iron map
 // median linear .55981022, retain genuine localized wear, no invented patina.
 ALBEDO=source*clamp(lum/.55981022,.55,1.20);
 vec3 old_mr=texture(original_mr,UV).rgb;
 ROUGHNESS=clamp(old_mr.g*source_roughness+(texture(steel_rough,UV2).r-.09803922)*.70,.09,.85);
 METALLIC=old_mr.b*source_metallic*texture(steel_metal,UV2).r;
 SPECULAR=source_specular;
 // New UV2 tangent is derived from the same original rest vertices and
 // actual original normals, orthonormalized and welded across the chart.
 NORMAL_MAP=texture(steel_normal,UV2).rgb;
 NORMAL_MAP_DEPTH=.55;
}
