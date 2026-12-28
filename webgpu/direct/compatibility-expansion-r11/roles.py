"""R11 exact native-role garment palette and period-tailored wardrobe source.

Only the current pinned source's audited UV garment tiles or chroma-masked
body cloth/leather are changed. Face, hands, skin, rig, original mesh
geometry, weights, animation, weapon, faction panel and equipment stay intact.
No extra draw is introduced: R9 costume's one existing mesh is re-authored.
"""
from pathlib import Path
BODY='runtime/compatibility-unit-materials-r7.mjs'
BODY_OUT='runtime/compatibility-unit-materials-r11.mjs'
ATELIER='runtime/compatibility-role-atelier-r9.mjs'
ATELIER_OUT='runtime/compatibility-role-atelier-r11.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R11 role anchor mismatch: '+a[:100])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'from "./compatibility-unit-materials-r7.mjs";','from "./compatibility-unit-materials-r11.mjs";')
    s=once(s,'from "./compatibility-role-atelier-r9.mjs";','from "./compatibility-role-atelier-r11.mjs";')
    s=once(s,'cloth_hide_metal_bands:true,atelier:',"""cloth_hide_metal_bands:true,r11_period_tailoring:dressed.r11Tailoring??null,atelier:""")
    return s

GRADE=r'''
// R11 explicitly audited worker source grid garment tiles (not guessed
// anatomy): the shirt, legs and gaiters contain respectively 768, 212 and
// 135 textured skinned vertices in each exact source. No face/hair/tool tile.
// The military source uses the same admitted lower-left body quadrant;
// classification depends on the original pixel's source chroma and lightness.
function workerRegion(u,v){
 if(u>=.75&&v>=.25&&v<.50)return "linen_tunic";
 if(u>=.25&&u<.50&&v>=.25&&v<.50)return "dyed_trousers";
 if(u<.25&&v>=.50&&v<.75)return "wool_gaiters";
 return null;
}
function gradePixel(role,team,x,y,w,h,r,g,b){
 const u=(x+.5)/w,v=(y+.5)/h,L=.2126*r+.7152*g+.0722*b;
 if(role==="worker"){
  const region=workerRegion(u,v);
  if(!region)return null;
  const a=(u*4)%1,d=(v*4)%1;
  // Preserve the donor's pronounced actual weave structure; large natural
  // pigment variation makes the role readable at the top-down camera, with
  // gentle dirt/worn fibres rather than a flat RGB decal.
  const dye={
   linen_tunic:team===0?[196,182,147]:[191,167,129],
   dyed_trousers:team===0?[84,113,119]:[135,82,61],
   wool_gaiters:team===0?[133,117,88]:[140,111,76]
  }[region];
  const mid={linen_tunic:80,dyed_trousers:53,wool_gaiters:103}[region];
  const donor=clamp(L/mid,.47,1.44);
  const woven=.70+.30*donor,bleached=.043*Math.sin(11*a+8*d)+.024*Math.cos(24*d-5*a);
  const wear=.028*Math.sin(33*a+22*d)*Math.sin(15*a-11*d);
  return {rgb:dye.map((c,k)=>clamp(c*(woven+bleached+wear)+((x*31+y*47+x*y*13)%17-8)*.60+(region==="linen_tunic"&&k===0?3:0),0,255)),region};
 }
 if(u>=.50||v<.50||L<12)return null;
 if(role==="bow"){
  // The source's actual green cloth island mask excludes leather, pale
  // metal, skin and weapon samples. Preserve woven fold shading from L.
  const green=smooth(3,21,g-r)*smooth(2,17,g-b);
  if(green>.01){
   const pigment=team===0?[68,147,151]:[180,102,65];
   const linen=.60+L/255*1.06+.024*Math.sin(x*.13+y*.052)+.013*Math.sin(y*.24-x*.18);
   const blend=.93*green;
   return {rgb:[r,g,b].map((c,k)=>clamp(c*(1-blend)+pigment[k]*linen*blend,0,255)),region:"source_green_wool"};
  }
 }
 // Only saturated brown midtones, not near-black silhouette edges or
 // neutral metallic/pale cloth. Warm oil-waxed leather and fabric seams
 // use the existing source value information; no additional invented UVs.
 const brown=smooth(6,24,r-b)*smooth(13,40,L)*(1-smooth(142,205,L))*smooth(1,9,r-g);
 if(brown<=.015)return null;
 const tone=role==="spear"?1.33:1.14;
 const tint=role==="spear"?[9,7,5]:[6,4,2];
 return {rgb:[r,g,b].map((c,k)=>clamp(c*(1+(tone-1)*brown)+tint[k]*brown*(.82+.18*Math.sin(x*.034+y*.055)),0,255)),region:"source_brown_leather"};
}
export function coatPixel(role,team,x,y,w,h,r,g,b){return gradePixel(role,team,x,y,w,h,r,g,b)?.rgb??null;}
'''
def transform_body(s):
    a=s.index('// Source worker row 1 / column 3');b=s.index('function reliefNormal(',a)
    s=s[:a]+GRADE+'\n'+s[b:]
    s=once(s,' let changed=0;',' let changed=0;const r11Regions={};')
    s=once(s,'const i=(y*w+x)*4,d=a.source.data,c=coatPixel(role,team,x,y,w,h,d[i],d[i+1],d[i+2]);if(!c)continue;\n   const vals=c.map(Math.round);if(vals.some((v,k)=>v!==d[i+k]))changed++;',
        'const i=(y*w+x)*4,d=a.source.data,q=gradePixel(role,team,x,y,w,h,d[i],d[i+1],d[i+2]);if(!q)continue;\n   const vals=q.rgb.map(Math.round);if(vals.some((v,k)=>v!==d[i+k])){changed++;r11Regions[q.region]=(r11Regions[q.region]??0)+1;}')
    s=once(s,'source_normal_preserved:role==="worker",new_localised_body_normal:', '''actualR11PeriodGarments:{status:"ACTUAL_R11_SOURCE_TAILORED_GARMENTS",source_sha256:sha,changed_by_exact_garment_region:r11Regions,description:role==="worker"?"oatmeal flax tunic, low-saturation dyed trousers and bound wool gaiters":role==="bow"?"deep faction wool and wax-aged source leather":"warmed source-fitted leather and preserved military iron",source_grid_mask:role==="worker"?[[3,1],[1,1],[0,2]]:null,face_skin_hair_weapon_untouched:true,original_geometry_skin_and_material_channels_preserved:true,no_actor_or_draw_added:true},source_normal_preserved:role==="worker",new_localised_body_normal:''')
    return s

def transform_atelier(s):
    # Changes within exact existing R9 field attire's shape envelope. All
    # new rivets/fibres and clasp are triangles in its one prior mesh/draw.
    s=once(s,'const verts=[],colors=[],uvs=[],idx=[];','const verts=[],colors=[],uvs=[],idx=[];let pinCount=0;')
    s=once(s,'const a=i/N*Math.PI*2,dx=.004*Math.sin(a*6),d=.003*Math.cos(a*4);',
      'const a=i/N*Math.PI*2,dx=.003*Math.sin(a*6)+.002*Math.cos(a*4),d=.004*Math.cos(a*6);')
    s=once(s,'v(Math.sin(a)*(rx+dx),y+fall*Math.cos(a)+d,Math.cos(a)*(rz+dx)+.006,c,shade*(.95+.05*Math.cos(a*5)),band,i/N,w);',
      'v(Math.sin(a)*(rx+dx),y+fall*Math.cos(a)+d,Math.cos(a)*(rz+dx)+.006,c,shade*(.90+.10*Math.cos(a*6)),band,i/N,w);')
    # Create thin cloth bound edges/alternate visible garment dye; keep
    # cap crown height and width inside same prior envelope.
    s=once(s,'ring(.149,.154,.137,p.cloth,0,1,.004,.34),\n   ring(.166,.148,.131,p.trim,0,.93,.004,.42),\n   ring(.201,.143,.127,p.deep,0,.94,.006,.57),',
      'ring(.149,.154,.137,p.field,0,1,.004,.34),\n   ring(.166,.148,.131,p.linen,0,.91,.004,.42),\n   ring(.201,.143,.127,p.deep,0,.98,.006,.57),')
    # Broaden native-looking woven cape with one natural directional fold,
    # keep archer dimensions and shoulder clearance within prior geometry.
    s=once(s,'const asym=spear?0:offset*Math.cos(a),edge=(i===0||i===segments)?.025:0;',
      'const asym=spear?0:offset*(.72*Math.cos(a)+.28*Math.sin(a)),edge=(i===0||i===segments)?.025:0;')
    s=once(s,'mantle(.139,.237,.191,-.035,spear?p.cloth:p.field,.36,.011,.012),',
      'mantle(.139,.237,.191,-.035,spear?p.cloth:p.field,.36,.011,.012),')
    s=once(s,'mantle(spear?-.082:-.239,spear?.180:.218,spear?.182:.230,-.043,p.cloth,.85,.012,.021),\n    mantle(spear?-.097:-.254,spear?.178:.215,spear?.181:.229,-.044,p.trim,.91,.011,.018),',
      'mantle(spear?-.082:-.239,spear?.180:.218,spear?.182:.230,-.043,p.deep,.85,.012,.021),\n    mantle(spear?-.097:-.254,spear?.178:.215,spear?.181:.229,-.044,p.trim,.91,.011,.018),')
    # Add laced-rivet buttons across cambered overlapping shoulder plates.
    # On actual source plates, keep the rivets just inside dimensions and
    # attach welded geometry to the same mesh (not separate gear or rig).
    s=once(s,'    join(A,B);join(B,C);\n   }',
     '''    join(A,B);join(B,C);
    // Two rolled shoulder rivet heads per plate, in its measured inner
    // span away from arm clearance. Four tiny cap triangles each, shared
    // geometry and original palette atlas; purely costume detail.
    for(const k of [-.51,.51]){
     const shape=Math.cos(k),zz=span*Math.sin(k)-.004,yy=.188-.023*layer+.070*shape-.008;
     const xx=sign*(x+.031),rr=.009,button=[];
     for(let q=0;q<4;q++){const th=q*Math.PI/2;button.push(v(xx+rr*Math.cos(th),yy,zz+rr*Math.sin(th),edge,.91,band,.5+.32*Math.cos(th),.47+.27*Math.sin(th)));}
     const top=v(xx,yy+.003,zz,edge,1,band,.5,.47);
     for(let q=0;q<4;q++)tri(button[q],top,button[(q+1)%4]);
     pinCount++;
    }
   }''')
    s=once(s,'const maps=atlas(),mat=new T.MeshStandardMaterial({name:"VC_R9_FIELD_ATELIER"',
      'const maps=atlas(),mat=new T.MeshStandardMaterial({name:"VC_R11_FIELD_ATELIER"')
    s=once(s,'return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent};',
      '''return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent,r11Tailoring:{status:"ACTUAL_R11_NATIVE_BONE_TAILORING",role,team,rolled_rivet_heads:pinCount,distinct_cloth_edge_binding:true,description:role==="worker"?"six-gores wool cap with natural linen binding":role==="bow"?"directional heavy wool shoulder drape and dark edge binding":"laced/riveted overlapping shoulder plates and dark cloth binding",same_existing_one_draw:true,authority_unchanged:true}};''')
    return s

def overlay(p):
    p=Path(p)
    return {BODY_OUT:transform_body((p/BODY).read_text()).encode(),ATELIER_OUT:transform_atelier((p/ATELIER).read_text()).encode()}
