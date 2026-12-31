shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Exact standalone authored worker leather role, no UV chart replacement.
// Original grayscale finish and authored dye, matched genuine 2K
// photographic grain and physical .4m repeat. Preserve source seams.
uniform sampler2D original_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D original_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leather_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leather_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leather_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 source_tint : source_color=vec3(1.);
uniform float source_roughness=.55;
uniform float source_normal_scale=1.;
uniform float source_specular=.5;
uniform float physical_scale=.29443177;
void fragment(){
 vec2 detail_uv=UV*physical_scale;
 vec3 authored=texture(original_color,UV).rgb;
 vec3 photo=texture(leather_color,detail_uv).rgb;
 // Actual measured median neutral source luminance. Do not replace
 // original source dye with already brown photo as the old R115 did.
 float lum=dot(photo,vec3(.2126,.7152,.0722));
 float grain=clamp(lum/.03611304,.72,1.28);
 ALBEDO=authored*source_tint*grain;
 METALLIC=0.;
 SPECULAR=source_specular;
 ROUGHNESS=clamp(mix(source_roughness,texture(leather_rough,detail_uv).r,.62),.25,.90);
 // Existing source tangent; UV-degenerate original faces must not
 // receive false tangent detail. Positive uniform scaling preserves
 // chart orientation, no new skin, UV or geometry.
 vec2 n0=(texture(original_normal,UV).rg*2.-1.)*source_normal_scale*.65;
 vec2 n1=texture(leather_normal,detail_uv).rg*2.-1.;
 float z0=sqrt(max(1.-dot(n0,n0),.01));
 NORMAL_MAP=normalize(vec3(n0+n1*.48,z0))*.5+.5;
 vec2 dx=dFdx(detail_uv),dy=dFdy(detail_uv);
 float jac=abs(dx.x*dy.y-dx.y*dy.x);
 NORMAL_MAP_DEPTH=jac>1.e-12?.75:0.;
}
