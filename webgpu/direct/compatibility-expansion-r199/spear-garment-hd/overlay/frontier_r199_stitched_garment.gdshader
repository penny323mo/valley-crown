shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D original_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_mr : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D weave_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weave_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weave_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 source_tint : source_color=vec3(1.);
uniform float source_roughness=1.;
uniform float source_metallic=1.;
uniform float source_normal_scale=1.;
uniform float source_specular=.5;
void fragment(){
 vec3 base=texture(original_color,UV).rgb;
 float original_lum=dot(base,vec3(.2126,.7152,.0722));
 // Protect original dark sewn stitches; only broad original tan padded
 // cloth receives genuine woven-fiber microdetail. No pattern redraw.
 float cloth=smoothstep(.025,.115,original_lum);
 vec3 detail=texture(weave_color,UV2).rgb;
 float lum=dot(detail,vec3(.2126,.7152,.0722));
 ALBEDO=base*source_tint*mix(1.,clamp(lum/.90466117,.84,1.16),cloth);
 vec2 n0=(texture(original_normal,UV).rg*2.-1.)*source_normal_scale;
 vec2 n1=texture(weave_normal,UV2).rg*2.-1.;
 float z0=sqrt(max(1.-dot(n0,n0),.01));
 NORMAL_MAP=normalize(vec3(n0+n1*.30*cloth,z0))*.5+.5;
 vec3 old_mr=texture(original_mr,UV).rgb;
 ROUGHNESS=clamp(mix(old_mr.g*source_roughness,texture(weave_rough,UV2).r,.40*cloth),.07,1.);
 METALLIC=old_mr.b*source_metallic;
 SPECULAR=source_specular;
}
