shader_type spatial;
render_mode blend_mix,depth_draw_opaque,cull_disabled,specular_disabled;
// Thin local ground triangles only; actual per-cell current authority is
// checked on CPU and independently in the existing native sight texture.
uniform sampler2D pavers:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D pavers_normal:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D pavers_arm:repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D earth:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D earth_normal:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D sight_cells:filter_nearest,repeat_disable;
uniform vec2 origin;
uniform vec2 forward=vec2(0.,1.);
uniform vec3 shape=vec3(1.62,1.18,1.05);
uniform int yard_mode=1;
varying vec2 ground_world;
varying float edge_feather;
void vertex(){ground_world=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;edge_feather=COLOR.a;}
ivec2 local_cell(vec2 p){
 vec2 world=p/.85;float r=world.y/.8660254038;float q=world.x-r*.5;
 vec3 cube=vec3(q,r,-q-r);vec3 snapped=round(cube);vec3 d=abs(snapped-cube);
 if(d.x>d.y&&d.x>d.z)snapped.x=-snapped.y-snapped.z;
 else if(d.y>d.z)snapped.y=-snapped.x-snapped.z;
 return ivec2(snapped.xy);
}
void fragment(){
 ivec2 c=local_cell(ground_world);
 if(max(max(abs(c.x),abs(c.y)),abs(c.x+c.y))>=168 || texelFetch(sight_cells,c+ivec2(168),0).r<.75)discard;
 vec2 side=vec2(forward.y,-forward.x);vec2 rel=ground_world-origin;
 vec2 local=vec2(dot(rel,side),dot(rel,forward));
 vec2 path_uv=vec2(.9063*ground_world.x-.4226*ground_world.y,.4226*ground_world.x+.9063*ground_world.y)*.41+vec2(.29,.71);
 vec3 soil=texture(earth,path_uv).rgb;
 float grain=dot(soil,vec3(.22,.70,.08));
 float radial=length((local-vec2(0.,shape.z))/shape.xy);
 float irregular=clamp((grain-.5)*.25,-.08,.08);
 float coverage=(1.-smoothstep(.48,1.02,radial+irregular))*clamp(edge_feather,0.,1.);
 if(coverage<.005)discard;
 float stone_weight=yard_mode==2?0.:clamp((1.-smoothstep(.40,.95,radial+irregular))*.90,0.,1.);
 vec2 uv=local/2.4;vec3 stone=texture(pavers,uv).rgb;vec3 arm=texture(pavers_arm,uv).rgb;
 // Packed earth stable; worn cobbled drill/gate approach. Shared original
 // path phase avoids a foreign rectangular ground card.
 vec3 dirt=mix(soil,soil*vec3(.83,.80,.70),.46*coverage);
 ALBEDO=mix(dirt,stone*vec3(.89,.89,.84),stone_weight);
 ROUGHNESS=mix(.96,clamp(arm.g,.68,1.),stone_weight);AO=mix(1.,arm.r,stone_weight*.70);
 vec3 ns=texture(pavers_normal,uv).rgb*2.-1.;vec3 nd=texture(earth_normal,path_uv).rgb*2.-1.;
 vec2 sn=side*ns.x+forward*ns.y;vec2 dn=vec2(.9063*nd.x+.4226*nd.y,-.4226*nd.x+.9063*nd.y);
 vec3 wn=normalize(vec3(mix(dn.x*.23,sn.x*.34,stone_weight),max(mix(nd.z,ns.z,stone_weight),.18),mix(dn.y*.23,sn.y*.34,stone_weight)));
 NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);ALPHA=coverage;
}
