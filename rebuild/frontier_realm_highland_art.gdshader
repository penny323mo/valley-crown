shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
uniform bool hex_layout=false;
uniform float cell_size=.85;
uniform float atlas_radius=64.;
uniform sampler2D sight_cells:filter_nearest,repeat_disable;
uniform sampler2D sight_soft:filter_linear,repeat_disable;
uniform sampler2D rock_photo:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D earth_photo:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock_arm:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 world_p;
varying vec3 world_n;
vec2 grid(vec2 p){
 vec2 w=p/cell_size;
 if(!hex_layout)return round(w);
 float r=w.y/.8660254038;float q=w.x-r*.5;
 vec3 cube=vec3(q,r,-q-r);vec3 snapped=round(cube);vec3 delta=abs(snapped-cube);
 if(delta.x>delta.y&&delta.x>delta.z)snapped.x=-snapped.y-snapped.z;
 else if(delta.y>delta.z)snapped.y=-snapped.x-snapped.z;
 return snapped.xy;
}
void vertex(){
 world_p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 world_n=normalize(mat3(MODEL_MATRIX)*NORMAL);
}
void fragment(){
 vec2 p=world_p.xz;vec2 c=grid(p);
 float sight=texelFetch(sight_cells,ivec2(c+atlas_radius),0).r;
 // Exact currently seen / remembered static cell only, before depth.
 if(sight<.25)discard;
 // Real three-plane photographic sampling avoids vertical cliff stretch.
 // Broad rock grains are irregular photo values, not procedural bands.
 vec3 n=normalize(world_n);
 vec3 w=pow(max(abs(n),vec3(.0001)),vec3(3.4));w/=w.x+w.y+w.z;
 vec3 p3=world_p*.60;
 vec2 tx=p3.zy+vec2(.19,.37),ty=p3.xz+vec2(.71,.14),tz=p3.xy+vec2(.43,.83);
 vec3 rx=texture(rock_photo,tx).rgb,ry=texture(rock_photo,ty).rgb,rz=texture(rock_photo,tz).rgb;
 vec3 rock=rx*w.x+ry*w.y+rz*w.z;
 vec3 ax=texture(rock_arm,tx).rgb,ay=texture(rock_arm,ty).rgb,az=texture(rock_arm,tz).rgb;
 vec3 arm=ax*w.x+ay*w.y+az*w.z;
 vec3 nx=texture(rock_normal,tx).rgb*2.-1.;
 vec3 ny=texture(rock_normal,ty).rgb*2.-1.;
 vec3 nz=texture(rock_normal,tz).rgb*2.-1.;
 vec3 detail=vec3(0.,nx.y,nx.x)*w.x+vec3(ny.x,0.,ny.y)*w.y+vec3(nz.x,nz.y,0.)*w.z;
 detail-=n*dot(detail,n);
 // Blend actual photo normal microstructure into the physical 3D ridge.
 vec3 mapped=normalize(n+detail*.58);
 NORMAL=normalize(mat3(VIEW_MATRIX)*mapped);
 NORMAL_MAP=vec3(.5,.5,1.);NORMAL_MAP_DEPTH=0.;
 // A second, much broader photo projection yields non-periodic muted
 // tonal variation from actual material (not contour stripes).
 vec3 wide=texture(rock_photo,p*.18+vec2(.27,.81)).rgb;
 float wide_value=dot(wide,vec3(.25,.6,.15));
 float value=dot(rock,vec3(.25,.6,.15));
 vec3 cool=vec3(value)*vec3(.97,1.01,1.04);
 // A single broad lower bedrock / weathered upper exposure, warped by
 // real low-frequency photograph values, never a repeated stripe.
 vec3 granite=mix(rock,cool,.61)*mix(.83,1.14,wide_value);
 float face=smoothstep(.18,.50,1.-abs(n.y));
 float boundary=.72+.55*wide_value;
 float crest=smoothstep(boundary-.14,boundary+.25,world_p.y);
 vec3 bedrock=granite*vec3(.68,.72,.76);
 vec3 exposed=granite*vec3(1.01,1.03,1.02);
 // Stronger cool shaded mineral face versus weathered upper crown.
 vec3 section=mix(bedrock,exposed,crest);
 granite=mix(granite,section,face*.76);
 vec3 earth=texture(earth_photo,p*.57).rgb;
 vec3 moss=mix(earth*.68,vec3(.24,.29,.17),.32);
 float stone=smoothstep(.0,.90,COLOR.r);
 // Naturally dark crevices and cool rough cliff faces; physical height,
 // normals and authored mask stay exactly V5.
 stone=max(stone,smoothstep(.18,.65,1.-abs(n.y))*.72);
 vec3 tone=mix(moss,granite,stone);
 if(COLOR.b>.5){
  // Actual full donor UV and tangent-space source normal are preserved.
  rock=texture(rock_photo,UV).rgb;arm=texture(rock_arm,UV).rgb;
  tone=mix(rock,vec3(dot(rock,vec3(.22,.70,.08)))*vec3(.97,1.01,1.04),.38);
  NORMAL=normalize(mat3(VIEW_MATRIX)*n);
  NORMAL_MAP=texture(rock_normal,UV).rgb;NORMAL_MAP_DEPTH=.64;
 }
 tone*=mix(.83,1.,arm.r);
 ALBEDO=mix(mix(vec3(dot(tone,vec3(.22,.70,.08))),tone,.42)*.52,tone,step(.75,sight));
 AO=arm.r;ROUGHNESS=clamp(arm.g,.69,.98);METALLIC=0.;
 // Directional shore-compatible edge: fade only within an actually seen
 // grounded ridge footprint; never make an unknown adjacent cell visible.
 vec2 axial=p/cell_size;if(hex_layout){float r=axial.y/.8660254038;axial=vec2(axial.x-r*.5,r);}
 float local_sight=texture(sight_soft,(axial+atlas_radius+.5)/(2.*atlas_radius+1.)).r;
 ALPHA=clamp(smoothstep(.26,.76,local_sight/max(.25,sight)),0.,1.);
 ALPHA_SCISSOR_THRESHOLD=.35;
}
