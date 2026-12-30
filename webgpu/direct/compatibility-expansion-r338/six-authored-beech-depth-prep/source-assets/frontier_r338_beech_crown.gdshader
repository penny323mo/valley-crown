shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
uniform sampler2D leaf_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leaf_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 original_leaf_tint : source_color=vec3(1.);
uniform vec3 original_leaf_fill : source_color=vec3(.88,.96,.83);
uniform float original_alpha_cutoff=.36;
void fragment(){
 // Real authored 2048 RGBA texture and all its exact existing mips.
 // Do not enlarge the silhouette or convert the alpha mask to blending.
 vec4 base=texture(leaf_color,UV);
 ALBEDO=base.rgb*original_leaf_tint;
 ALPHA=base.a;
 ALPHA_SCISSOR_THRESHOLD=original_alpha_cutoff;
 // The donor's exact grayscale COLOR_0 was previously disabled. Its
 // lower crown is genuinely darker than the upper crown. Treat it as
 // a bounded lighting/occlusion proxy, never a black albedo multiply.
 float depth=smoothstep(87./255.,237./255.,COLOR.r);
 AO=mix(.68,1.,depth);
 AO_LIGHT_AFFECT=.42;
 // Preserve some real directional crown relief instead of uniform
 // emissive fill. No subsurface/wind/light/shadow simulation claim.
 EMISSION=base.rgb*original_leaf_fill*mix(.07,.17,depth);
 NORMAL_MAP=texture(leaf_normal,UV).rgb;
 NORMAL_MAP_DEPTH=.44;
 ROUGHNESS=.82;
 METALLIC=0.;
 SPECULAR=.025;
}
