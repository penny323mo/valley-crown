shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// True matched 2K leather source as physical detail on the exact original
// 512 atlas leather role. Original source dyed/stitch design retained.
uniform sampler2D original_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_mr : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D leather_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leather_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leather_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 source_tint : source_color = vec3(1.0);
uniform float source_roughness=1.0;
uniform float source_metallic=1.0;
uniform float source_normal_scale=1.0;
uniform float source_specular=.5;
void fragment(){
 vec3 original=texture(original_color,UV).rgb;
 vec3 detail=texture(leather_color,UV2).rgb;
 float lum=dot(detail,vec3(.2126,.7152,.0722));
 // Real measured median source linear luminance .03611304.
 // Preserve original dye/pattern; neutral photographic grain only.
 float modulation=clamp(lum/.03611304,.72,1.28);
 ALBEDO=original*source_tint*modulation;
 vec2 n0=(texture(original_normal,UV).rg*2.0-1.0)*source_normal_scale;
 vec2 n1=texture(leather_normal,UV2).rg*2.0-1.0;
 float z0=sqrt(max(1.0-dot(n0,n0),.01));
 // UV2 uses positive uniform scalar only; same original authored tangent.
 NORMAL_MAP=normalize(vec3(n0+n1*.48,z0))*.5+.5;
 vec3 old_mr=texture(original_mr,UV).rgb;
 ROUGHNESS=clamp(mix(old_mr.g*source_roughness,texture(leather_rough,UV2).r,.6),.07,1.0);
 METALLIC=old_mr.b*source_metallic;
 SPECULAR=source_specular;
}
