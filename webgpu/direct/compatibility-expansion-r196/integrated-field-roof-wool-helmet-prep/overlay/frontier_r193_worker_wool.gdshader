shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D wool_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wool_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wool_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 faction_dye : source_color=vec3(1.);
uniform float source_specular=.5;
uniform float physical_scale=.49;
void fragment(){
 vec2 cloth_uv=UV*physical_scale;
 vec3 color=texture(wool_color,cloth_uv).rgb;
 // Use the matched genuine neutral wool rather than doubling original
 // linen pattern. Preserve prior neutral linen median lightness and exact
 // R102 native faction dye (observed .7156935 vs wool .90466117 linear).
 ALBEDO=faction_dye*color*(.7156935/.90466117);
 METALLIC=0.;SPECULAR=source_specular;
 ROUGHNESS=clamp(texture(wool_rough,cloth_uv).r,.75,1.);
 // The original cap/tunic has its authored tangent array. The original tunic
 // also contains 228 UV-degenerate faces; derivative gate prevents new
 // tangent normal influence there. Never create a false geometric chart.
 vec2 dx=dFdx(cloth_uv),dy=dFdy(cloth_uv);
 float jac=abs(dx.x*dy.y-dx.y*dy.x);
 NORMAL_MAP=texture(wool_normal,cloth_uv).rgb;
 NORMAL_MAP_DEPTH=jac>1.e-12?.38:0.;
}
