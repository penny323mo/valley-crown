shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Optional source-only material for the exact semantic UV2 split.
// Never use on preserved bread/basket/sack or UV-degenerate rail.
// Mode 0: real matching 2K Medieval Wood diffuse + its matched1K maps.
// Mode 1: original actual 1K fabric colour design and native vertex dyes
// + genuine 2048x2052 neutral photographic linen colour/1K normal detail.
// Retain original source fabric AO/roughness/metal, NOT claimed full 2K.
uniform int material_mode=0;
uniform sampler2D original_colour : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D original_arm : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D actual_detail_colour : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D actual_detail_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D actual_wood_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float linen_median_linear=.7156935;
uniform float linen_normal_strength=.45;

void fragment(){
 vec3 detail=texture(actual_detail_colour,UV2).rgb;
 vec3 detail_normal=texture(actual_detail_normal,UV2).rgb;
 vec3 arm=vec3(1.0,.9,0.0);
 if(material_mode==0){
  ALBEDO=detail*COLOR.rgb;
  NORMAL_MAP=detail_normal;
  arm=texture(actual_wood_arm,UV2).rgb;
 }else{
  // Preserve old stripe/dye layout exactly; new actual linen is sampled
  // as a neutral luminance detail, not a fabricated HD stripe repaint.
  vec3 original=texture(original_colour,UV).rgb;
  float lum=dot(detail,vec3(.2126,.7152,.0722));
  float modulation=clamp(lum/max(linen_median_linear,.01),.75,1.25);
  ALBEDO=original*COLOR.rgb*modulation;
  vec2 n0=texture(original_normal,UV).rg*2.0-1.0;
  vec2 n1=detail_normal.rg*2.0-1.0;
  // Old imported normal may be RG-only compressed; reconstruct Z from
  // XY rather than assuming the stored blue channel is preserved.
  float z0=sqrt(max(1.0-dot(n0,n0),.01));
  // Positive isotropic UV2 retains the original tangent orientation.
  vec3 combined=normalize(vec3(n0+n1*linen_normal_strength,z0));
  NORMAL_MAP=combined*.5+.5;
  arm=texture(original_arm,UV).rgb;
 }
 AO=arm.r;
 ROUGHNESS=clamp(arm.g,.05,1.0);
 METALLIC=arm.b;
 SPECULAR=.4;
}
