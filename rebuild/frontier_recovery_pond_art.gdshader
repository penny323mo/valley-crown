shader_type spatial;
render_mode cull_disabled, specular_disabled, depth_draw_never;
uniform bool hex_layout=false;
uniform bool realm_shallow=false;
uniform float cell_size=.85;
uniform float atlas_radius=64.;
uniform sampler2D sight_cells:filter_nearest,repeat_disable;
varying vec3 world_p;
vec2 grid(vec2 p){
 vec2 w=p/cell_size;
 if(!hex_layout)return round(w);
 float r=w.y/.8660254038;float q=w.x-r*.5;
 vec3 cube=vec3(q,r,-q-r);vec3 snapped=round(cube);vec3 delta=abs(snapped-cube);
 if(delta.x>delta.y&&delta.x>delta.z)snapped.x=-snapped.y-snapped.z;
 else if(delta.y>delta.z)snapped.y=-snapped.x-snapped.z;
 return snapped.xy;
}
float hash2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise2(vec2 p){vec2 w=floor(p);vec2 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash2(w),hash2(w+vec2(1,0)),f.x),mix(hash2(w+vec2(0,1)),hash2(w+vec2(1,1)),f.x),f.y);}
void vertex(){world_p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 p=world_p.xz;vec2 c=grid(p);
 float sight=texture(sight_cells,(c+atlas_radius+.5)/(2.*atlas_radius+1.)).r;
 if(sight<.25)discard;
 float d=COLOR.r;float rough=noise2(p*2.1);
 float rim=smoothstep(0.,.87,COLOR.g);
 float shore_wobble=(noise2(p*1.05)-.5)*.12;
 float deep=smoothstep(.22,.72,d+shore_wobble);
 vec3 shore=mix(vec3(.08,.12,.06),vec3(.22,.20,.12),rough);
 vec3 shallow=mix(vec3(.075,.17,.13),vec3(.11,.25,.21),noise2(p*.42));
 float waves=(sin(dot(p,vec2(2.1,.8))-TIME*.8)+sin(dot(p,vec2(-.6,3.1))+TIME*.4))*.5;
 vec3 basin=mix(vec3(.026,.105,.14),vec3(.068,.19,.22),noise2(p*.32));
 basin+=waves*.008;
 vec3 tone=mix(shore,mix(shallow,basin,deep),smoothstep(.09,.31,d+shore_wobble));
 float remembered=step(.75,sight);
 // Current-sight only: coherent shallow-water surface, no extra mesh or rim.
 // Procedural smooth shore reflects grass/earth through translucent water.
 float meander=(noise2(p*.72)-.5)*.11+(noise2(p*2.6)-.5)*.045;
 float shallowness=smoothstep(.035,.40,d+meander);
 float basin_depth=smoothstep(.22,.81,d+meander);
 vec3 damp=mix(vec3(.13,.16,.075),vec3(.22,.22,.12),noise2(p*2.4));
 vec3 freshwater=mix(vec3(.11,.29,.24),vec3(.16,.37,.30),noise2(p*.56));
 vec3 deepwater=mix(vec3(.027,.13,.17),vec3(.052,.19,.23),noise2(p*.32))+waves*.008;
 vec3 current_tone=mix(damp,mix(freshwater,deepwater,basin_depth),shallowness);
 float current_alpha=smoothstep(.02,.83,COLOR.g)*mix(.32,1.,smoothstep(.04,.48,d+meander));
 float use_new=remembered*float(realm_shallow);
 ALBEDO=mix(mix(tone*.55,tone,remembered),current_tone,use_new);
 ALPHA=mix(rim*mix(.62,1.,smoothstep(.07,.32,d)),current_alpha,use_new);
 ROUGHNESS=mix(mix(.94,.21,deep),mix(.90,.30,basin_depth),use_new);
 METALLIC=.02*deep;
}
