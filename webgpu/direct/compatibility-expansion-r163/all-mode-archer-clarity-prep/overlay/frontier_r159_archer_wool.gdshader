shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Four-player native archer's three authored green cloth components only.
// Original 1024 atlas dye, shape, seam and all other material slots unchanged.
uniform sampler2D old_atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D weave_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weave_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weave_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 old_tint : source_color=vec3(1.0);
uniform float old_roughness=.92;
uniform float old_specular=.28;
void fragment(){
 vec3 base=texture(old_atlas,UV).rgb*old_tint;
 // Source all role vertices white. Preserve original green vs brown trim;
 // emphasize wool only on genuinely green pigment in selected cloth.
 float cloth=smoothstep(.012,.04,base.g-max(base.r,base.b));
 vec3 detail=texture(weave_color,UV2).rgb;
 float lum=dot(detail,vec3(.2126,.7152,.0722));
 float gain=clamp(lum/.90466117,.86,1.14);
 ALBEDO=base*mix(1.0,gain,cloth);
 METALLIC=0.0;SPECULAR=old_specular;
 ROUGHNESS=mix(old_roughness,texture(weave_rough,UV2).r,.55*cloth);
 // Current original source had no normal texture or authored tangent.
 // Reconstruct UV2 local view-space cotangent from actual interpolated
 // skinned VERTEX derivatives; never change original vertex/skin pose.
 vec3 n=normalize(NORMAL);
 vec3 dpx=dFdx(VERTEX),dpy=dFdy(VERTEX);
 vec2 dx=dFdx(UV2),dy=dFdy(UV2);
 vec3 tx=cross(dpy,n)*dx.x+cross(n,dpx)*dy.x;
 vec3 ty=cross(dpy,n)*dx.y+cross(n,dpx)*dy.y;
 float frame_length=max(dot(tx,tx),dot(ty,ty));
 if(frame_length>1e-16){
  float scale=inversesqrt(frame_length);
  vec3 wn=texture(weave_normal,UV2).rgb*2.0-1.0;
  NORMAL=normalize(n+cloth*.30*(tx*scale*wn.x+ty*scale*wn.y));
 }
}
