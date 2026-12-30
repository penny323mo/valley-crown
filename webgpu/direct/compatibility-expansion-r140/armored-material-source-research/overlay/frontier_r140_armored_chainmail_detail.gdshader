shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Exact authored ambientCG Chainmail004 2K material on prior source
// chainmail collar only. No double ring texture, transparency or geometry.
uniform sampler2D mail_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mail_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mail_rmo : filter_linear_mipmap_anisotropic, repeat_enable;

// Broad source silver hue retained by measured halfway linear gain only;
// original source metal wear/variation intact. No original low-res ring
// pattern multiplied over the independent source chainmail pattern.
const vec3 silver_gain=vec3(1.63707476,1.65263389,1.67753605);
const vec3 old_opaque_backing=vec3(.00439144,.00477695,.00560539);
void fragment(){
 vec3 rmo=texture(mail_rmo,UV2).rgb;
 float cover=clamp(rmo.b,0.0,1.0);
 vec3 rgb=texture(mail_color,UV2).rgb;
 // Original authored collar is an opaque skinned garment over a body.
 // Source ring openings show its original dark backing, never holes in
 // the silhouette, skin/armor queries, or unseen model.
 ALBEDO=mix(old_opaque_backing,rgb*silver_gain,cover);
 METALLIC=mix(0.0,rmo.g,cover);
 ROUGHNESS=clamp(mix(.92,rmo.r,cover),.05,1.0);
 SPECULAR=.5;
 vec2 a=texture(mail_normal,UV2).rg*2.0-1.0;
 float z=sqrt(max(1.0-dot(a,a),.01));
 // UV2 rotates the original tangent plane by +90 degrees:
 // (u2,v2)=(-v,u). Return normal XY via inverse rotation to UV0 basis.
 vec3 mail_tangent=normalize(vec3(a.y,-a.x,z));
 vec3 n=normalize(mix(vec3(0.0,0.0,1.0),mail_tangent,cover));
 NORMAL_MAP=n*.5+.5;
}
