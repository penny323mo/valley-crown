shader_type spatial;
render_mode cull_disabled;
uniform bool hex_layout=false;
uniform float cell_size=.85;
uniform float atlas_radius=94.;
uniform int surface_kind=0; // bed/banks, water, actual deck and stone fascia
uniform sampler2D sight_cells:filter_nearest,repeat_disable;
uniform sampler2D river_authority:filter_nearest,repeat_disable;
uniform sampler2D bank_earth:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D stone:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D bridge_timber:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D stone_arm:filter_linear_mipmap,repeat_enable;
uniform sampler2D stone_normal:hint_normal,filter_linear_mipmap,repeat_enable;
varying vec3 world_p;
vec2 grid(vec2 p){
 vec2 w=p/cell_size;
 if(!hex_layout)return round(w);
 float r=w.y/.8660254038;float q=w.x-r*.5;
 vec3 cube=vec3(q,r,-q-r);vec3 snapped=round(cube);vec3 d=abs(snapped-cube);
 if(d.x>d.y&&d.x>d.z)snapped.x=-snapped.y-snapped.z;
 else if(d.y>d.z)snapped.y=-snapped.x-snapped.z;
 return snapped.xy;
}
float hash2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise2(vec2 p){vec2 a=floor(p);vec2 t=fract(p);t=t*t*(3.-2.*t);return mix(mix(hash2(a),hash2(a+vec2(1,0)),t.x),mix(hash2(a+vec2(0,1)),hash2(a+vec2(1,1)),t.x),t.y);}
void vertex(){world_p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 p=world_p.xz;
 vec2 c=grid(p);if(max(abs(c.x),abs(c.y))>atlas_radius)discard;
 vec2 at=(c+atlas_radius+.5)/(2.*atlas_radius+1.);
 // Exact current visibility, no discovered-but-receded decoration/shadow
 // and no staff/observer override. Immutable surface mask independent.
 if(texture(sight_cells,at).r<.75)discard;
 vec3 mask=texture(river_authority,at).rgb;
 if(surface_kind==2){if(max(mask.g,mask.b)<.5)discard;}else if(mask.r<.5)discard;
 if(surface_kind==0){
  vec3 dirt=texture(bank_earth,p*.52).rgb;
  vec3 rock=texture(stone,p/2.4).rgb;
  float damp=clamp(COLOR.r,0.,1.);
  vec3 soil=mix(vec3(.22,.19,.13),dirt*vec3(.72,.65,.51),.55);
  ALBEDO=mix(soil,mix(vec3(.15,.18,.13),rock*vec3(.52,.59,.47),.52),damp);
  ROUGHNESS=mix(.93,.61,damp);AO=.9;
 }else if(surface_kind==1){
  float grain=length(fwidth(p));float m=(1.-smoothstep(.16,.65,grain));
  float curl=noise2(p*.38+vec2(TIME*.035,0.));
  float wave=(sin(dot(p,vec2(1.34,.51))+curl*4.2-TIME*.9)+.45*sin(dot(p,vec2(-.48,2.8))+TIME*.57))*.5;
  vec3 base=mix(vec3(.065,.23,.25),vec3(.15,.38,.40),noise2(p*.17));
  float glint=pow(max(wave,0.),2.)*.045*m;
  ALBEDO=base+vec3(.75,.94,1.)*glint;
  EMISSION=base*.16;ROUGHNESS=.34;SPECULAR=.42;
 }else{
  // Authentic original 2.4m cobble tile, no thumbnail-scale noisy UV.
  vec2 uv=p/2.4+vec2(0.13,0.19);vec3 s=texture(stone,uv).rgb;
  vec3 arm=texture(stone_arm,uv).rgb;
  if(COLOR.a>.9){
   vec3 timber=texture(bridge_timber,p/2.1).rgb;
   ALBEDO=mix(vec3(.37,.275,.18),timber*vec3(.95,.79,.62),.74);
  }else{ALBEDO=mix(vec3(.32,.34,.32),s*vec3(.66,.69,.65),.75)*COLOR.rgb;}
  ROUGHNESS=clamp(arm.g,.58,1.);AO=mix(1.,arm.r,.45);
  vec3 n=texture(stone_normal,uv).rgb*2.-1.;
  if(COLOR.a<.9){vec3 wn=normalize(vec3(n.x*.26,max(n.z,.1),n.y*.26));NORMAL=normalize(mix(NORMAL,normalize((VIEW_MATRIX*vec4(wn,0.)).xyz),.65));}
 }
}
