shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Only exact existing saddle cloth and leather geometry after source
// nondegenerate UV chart. Original faction dye/harness broad hue retained.
uniform sampler2D donor_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D donor_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D donor_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 source_tint : source_color = vec3(0.3);
uniform float donor_linear_median = .90466136;
uniform float source_rough = .9;
uniform float normal_depth = .38;
void fragment(){
 vec3 photo=texture(donor_color,UV).rgb;
 float luma=dot(photo,vec3(.2126,.7152,.0722));
 float grain=clamp(luma/max(donor_linear_median,.001),.60,1.40);
 ALBEDO=source_tint*grain;
 METALLIC=0.;
 SPECULAR=.5;
 ROUGHNESS=clamp(mix(source_rough,texture(donor_rough,UV).r,.65),.27,1.);
 NORMAL_MAP=texture(donor_normal,UV).rgb;
 NORMAL_MAP_DEPTH=normal_depth;
}
