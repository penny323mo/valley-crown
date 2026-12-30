shader_type spatial;
render_mode cull_back,depth_draw_opaque;
// Actual original imported roof geometry and vertex attributes untouched.
// Slope-aligned physical UV in shader, no rebuilt ArrayMesh or repacking.
uniform sampler2D slate_diff : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D slate_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D slate_arm : filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec4 slate_tint : source_color=vec4(.72,.76,.80,1.);
uniform float source_native_scale=.6976;
uniform float repeats_per_native_metre=.55;
uniform bool retain_vertex_color=true;
varying vec3 local_pos;
varying vec3 original_local_normal;
void vertex(){
 local_pos=VERTEX;
 original_local_normal=NORMAL;
}
void fragment(){
 vec3 local_dx=dFdx(local_pos);
 vec3 local_dy=dFdy(local_pos);
 vec3 face_cross=cross(local_dx,local_dy);
 vec3 face=length(face_cross)>.0000001?normalize(face_cross):normalize(original_local_normal);
 if(dot(face,original_local_normal)<0.)face=-face;
 float pitch=degrees(acos(clamp(abs(face.y),0.,1.)));
 vec3 down=vec3(0.,0.,-1.);
 vec3 across=vec3(1.,0.,0.);
 float metric=1.;
 // Same four cardinal roof slopes. One stable UV frame for each pitch
 // face; V down slope, U along eave. Keep original horizontal ridge cap.
 if(pitch>=10.){
  down=abs(face.x)>=abs(face.z)?vec3(sign(face.x),0.,0.):vec3(0.,0.,sign(face.z));
  across=normalize(cross(down,vec3(0.,1.,0.)));
  if(pitch<50.)metric=1./cos(radians(30.));
 }
 float scale=source_native_scale*repeats_per_native_metre;
 vec2 uv=vec2(dot(local_pos,across),dot(local_pos,down)*metric)*scale;
 // Explicit same-face UV gradients; neighboring triangle frame changes
 // cannot generate a false giant derivative at a roof seam.
 vec2 ux=vec2(dot(local_dx,across),dot(local_dx,down)*metric)*scale;
 vec2 uy=vec2(dot(local_dy,across),dot(local_dy,down)*metric)*scale;
 vec3 photo=textureGrad(slate_diff,uv,ux,uy).rgb;
 vec3 relief=textureGrad(slate_normal,uv,ux,uy).rgb*2.-1.;
 vec3 arm=textureGrad(slate_arm,uv,ux,uy).rgb;
 ALBEDO=photo*slate_tint.rgb*(retain_vertex_color?COLOR.rgb:vec3(1.));
 // Derivatives construct the projected tangent basis against the actual
 // untouched original source normal, not a re-encoded ArrayMesh normal.
 vec3 n=normalize(NORMAL);
 vec3 dx=dFdx(VERTEX);vec3 dy=dFdy(VERTEX);
 float det=ux.x*uy.y-uy.x*ux.y;
 if(abs(det)>.00000001){
  vec3 t=(dx*uy.y-dy*ux.y)*sign(det);
  vec3 b=(dy*ux.x-dx*uy.x)*sign(det);
  t-=n*dot(t,n);b-=n*dot(b,n);
  if(length(t)>.000001 && length(b)>.000001){
   t=normalize(t);b-=t*dot(t,b);
   if(length(b)>.000001)NORMAL=normalize(n+(t*relief.x+normalize(b)*relief.y)*.55);
  }
 }
 AO=arm.r;AO_LIGHT_AFFECT=.25;ROUGHNESS=arm.g;METALLIC=0.;SPECULAR=.28;
}
