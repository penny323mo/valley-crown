"""R22 native role silhouette and field craft kit.
Only exact already-admitted source, renderer-only costume geometry. All
original skins, skeleton, poses, clips, map footprint and game rules remain.
Adds no extra mesh or draw call; uses existing costume and pannier PBR."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R22 role source mismatch: '+a[:120])
 return s.replace(a,b,1)

def transform_scene(s):
 s=once(s,'import {fieldAtelier,disposeFieldAtelier} from "./compatibility-role-atelier-r14.mjs";','import {fieldAtelier,disposeFieldAtelier} from "./compatibility-role-atelier-r22.mjs";')
 s=once(s,'import {dressR21FieldKit,disposeR21FieldKit} from "./compatibility-native-field-kit-r21.mjs";','import {dressR21FieldKit,disposeR21FieldKit} from "./compatibility-native-field-kit-r21.mjs";\nimport {dressR22WorkerKit,disposeR22WorkerKit} from "./compatibility-native-worker-kit-r22.mjs";')
 s=once(s,'const r21FieldKit=dressR21FieldKit(model,role,sha);','const r21FieldKit=dressR21FieldKit(model,role,sha);\n const r22WorkerKit=dressR22WorkerKit(model,role,sha);')
 s=once(s,'actualR21FieldKit:r21FieldKit,added_draws:','actualR21FieldKit:r21FieldKit,actualR22WorkerKit:r22WorkerKit,added_draws:')
 s=once(s,'actualR14RoleSilhouette:dressed.r14Silhouette??null,atelier:','actualR14RoleSilhouette:dressed.r14Silhouette??null,actualR22FieldSilhouette:dressed.r22Silhouette??null,atelier:')
 s=once(s,'disposeR21FieldKit();renderer.dispose();','disposeR21FieldKit();disposeR22WorkerKit();renderer.dispose();')
 return s

def atelier(s):
 # Preserve previous textile/leather/metal chart bands, and add explicitly
 # woven linen/straw band; no source atlas or actor geometry edited here.
 s=once(s,'const row=Math.min(2,Math.floor(y*3/n)),u=x/n,v=fract(y*3/n);','const row=Math.min(3,Math.floor(y*4/n)),u=x/n,v=fract(y*4/n);')
 s=once(s,'const t=Math.cos(u*80+v*17),patch=', '''if(row===3){
   // Coarse rush straw / flax with broad braided courses and fine local
   // alternating warp. The existing colored hat rings use this own band.
   const warp=Math.sin(2*Math.PI*(u*13+.09*Math.sin(v*17))),weft=Math.cos(2*Math.PI*v*9);
   const weave=.5+.5*warp*weft,course=.5+.5*Math.cos(v*Math.PI*24+Math.sin(u*13));
   return {h:.08*weave+.11*course+.035*noise,shade:.83+.11*weave+.055*course+.02*noise,rough:.96,metal:0};
  }
  const t=Math.cos(u*80+v*17),patch=''')
 s=once(s,'band=Math.floor(y*3/n);','band=Math.floor(y*4/n);')
 s=once(s,'Math.ceil(band*n/3)),yp=Math.min(y+1,Math.ceil((band+1)*n/3)-1)','Math.ceil(band*n/4)),yp=Math.min(y+1,Math.ceil((band+1)*n/4)-1)')
 s=once(s,'(band+.09+.82*clamp(w))/3','(band+.09+.82*clamp(w))/4')
 s=once(s,'let pinCount=0;','let pinCount=0,frontBindingQuads=0,brooches=0;')
 # Distinct full-scale worker straw hat, wider but only within native body
 # and previous pack envelope. Existing Head bone + material draw retained.
 s=once(s,'roleFeatures=["broad period agricultural felt hat with shaped swept brim","caramel bound rolled brim","tall flax-linen rounded crown","faction leather hatband"];','roleFeatures=["worn braided-rush harvest hat","broad downturned straw brim and folded edge","flattened woven crown","dyed leather crown band"];')
 s=once(s,'const crown=team===0?0xd9c5a0:0xc9ad83;','const crown=team===0?0xe6ce9a:0xd5b781;')
 s=once(s,'const felt=team===0?0xa88d61:0x9a7950,reedEdge=team===0?0xe0cc9e:0xcdb084;','const felt=team===0?0xc2a26c:0xb18c59,reedEdge=team===0?0xf0dca8:0xe0c18b;')
 s=once(s,'''ring(.126,.143,.127,p.hide,1,.93,.002,.14),
   ring(.128,.198,.177,felt,0,1,.004,.25),
   ring(.148,.203,.181,reedEdge,0,.97,.006,.34),
   ring(.167,.151,.133,p.deep,1,.96,.004,.42),
   ring(.201,.144,.128,crown,0,.98,.006,.57),
   ring(.254,.114,.105,crown,0,1,.004,.75),
   ring(.280,.054,.050,crown,0,1,.002,.93)''','''ring(.126,.143,.127,p.hide,1,.93,.002,.14),
   ring(.102,.210,.188,felt,3,.95,.017,.23),
   ring(.108,.222,.198,reedEdge,3,.99,.017,.35),
   ring(.122,.220,.195,felt,3,.97,.015,.39),
   ring(.142,.162,.145,felt,3,1,.005,.48),
   ring(.165,.150,.133,p.deep,1,.96,.004,.50),
   ring(.182,.149,.133,p.trim,1,.92,.004,.51),
   ring(.194,.145,.129,crown,3,.98,.006,.58),
   ring(.242,.125,.115,crown,3,1,.004,.75),
   ring(.265,.083,.079,crown,3,1,.002,.91)''')
 s=once(s,'const c=v(0,.292,.006,crown,1,0,.5,.99);','const c=v(0,.272,.006,crown,1,3,.5,.99);')
 # Military tailored actual turned binding on both native mantle opening
 # edges and small forged rosettes seated on the mantle surface.
 s=once(s,'for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);\n  if(spear){','''for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
  for(const side of [0,segments]){
   const rail=[];
   // Every turned binding follows exact existing cloak vertices. Offset
   // outward only 4 mm, keeping clear of the arm opening and source skins.
   for(let k=1;k<rows.length;k++){
    const base=rows[k][side],inside=rows[k][side===0?1:segments-1],a=verts.slice(base*3,base*3+3),b=verts.slice(inside*3,inside*3+3);
    const L=Math.hypot(a[0],a[2])||1,rad=[a[0]/L,0,a[2]/L],c=spear?p.hide:p.trim;
    rail.push([.04,.52,.86].map((w,j)=>v(a[0]+(b[0]-a[0])*w+rad[0]*(j===1?.006:.002),a[1]+(b[1]-a[1])*w,a[2]+(b[2]-a[2])*w+rad[2]*(j===1?.006:.002),c,j===1?1:.82,1,.1+.38*j,.1+.75*k/rows.length)));
   }
   for(let k=1;k<rail.length;k++){join(rail[k-1],rail[k]);frontBindingQuads+=2;}
   // Embossed round cloak clasp, based on its actual front yoke edge.
   // Five profile rings form bronze collar, darker chased face, central
   // domed copper boss, no billboard / extra actor.
   const i=rows[2][side===0?1:segments-1],a=verts.slice(i*3,i*3+3),N=14;
   const normal=new T.Vector3(a[0]*.58,.64,a[2]*.94).normalize(),
         bx=new T.Vector3(0,1,0).cross(normal).normalize(),by=normal.clone().cross(bx).normalize(),
         origin=new T.Vector3(...a).addScaledVector(normal,.006);
   const rings=[];for(const [r,depth,col,f]of [[.021,0,p.hide,.72],[.024,.003,p.trim,.94],[.020,.007,p.trim,.87],[.013,.010,p.hide,.82],[.007,.014,p.trim,1]]){
    rings.push(Array.from({length:N+1},(_,k)=>{const t=k/N*Math.PI*2,P=origin.clone().addScaledVector(bx,r*Math.cos(t)).addScaledVector(by,r*Math.sin(t)).addScaledVector(normal,depth);return v(P.x,P.y,P.z,col,f,2,k/N,.50);}));
   }
   for(let k=1;k<rings.length;k++)join(rings[k-1],rings[k]);
   const top=origin.clone().addScaledVector(normal,.017),center=v(top.x,top.y,top.z,p.trim,1,2,.5,.5);
   for(let k=0;k<N;k++)tri(rings.at(-1)[k],center,rings.at(-1)[k+1]);brooches++;
  }
  if(spear){''')
 # Actual evidence on same existing bone and same one costume mesh.
 s=once(s,'name:"VC_R14_FIELD_ATELIER"','name:"VC_R22_FIELD_ATELIER"')
 s=once(s,'return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent,r14Silhouette:', '''return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent,r22Silhouette:{status:"ACTUAL_R22_NATIVE_ROLE_COSTUME_DETAIL",role,team,role_features:roleFeatures,hat_braided_straw_texture:role==="worker",native_mantle_turned_binding_quads:frontBindingQuads,geometry_copper_cloak_brooches:brooches,same_existing_one_draw:true,original_rig_and_skin_unchanged:true,simulation_mutated:false},r14Silhouette:''')
 return s

WORKER=r"""import * as T from 'three/webgpu';
const PINS=Object.freeze({'actor:worker:0':'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7','actor:worker:1':'bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66'});
const resources=new Set(),clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
// Add physical wrapped workroll and binding to the existing R17/R21 back
// pannier, same original Chest-bound mesh and existing PBR map objects.
// Source geometry and vertex normals remain byte-exact as prefix.
export function packWorkroll(src,team){
 const p=src.getAttribute('position'),c=src.getAttribute('color'),u=src.getAttribute('uv'),n=src.getAttribute('normal'),q=src.index;
 if(![0,1].includes(team)||p?.count!==1059||c?.count!==1059||c.itemSize!==3||n?.count!==1059||u?.count!==1059||q?.count!==4944)throw Error('HOLD R22 exact R21 wicker pack');
 const pos=Array.from(p.array),color=Array.from(c.array),uv=Array.from(u.array),idx=Array.from(q.array),prefix=p.count,N=20;
 const v=(x,y,z,hex,shade,U,V)=>{const i=pos.length/3,col=new T.Color(hex).multiplyScalar(shade);pos.push(x,y,z);color.push(col.r,col.g,col.b);uv.push(U,V);return i;};
 const join=(a,b)=>{for(let i=0;i<a.length-1;i++)idx.push(a[i],b[i],a[i+1],a[i+1],b[i],b[i+1]);};
 // A small rolled woven working blanket is tucked against the curved
 // upper pannier. Body width/depth envelope never grows beyond the pack.
 const fleece=team===0?0xd0c5ab:0xb6a17b,edge=team===0?0xa79d7e:0x9a825e,hide=0xa0896d,metal=0xe0c693,cy=.213,cz=.275;
 const ring=(x,ry,rz,hex,V,bump=0)=>Array.from({length:N+1},(_,i)=>{const a=i/N*Math.PI*2,w=.0015*Math.sin(a*5+.12);return v(x,cy+Math.cos(a)*(ry+bump+w),cz+Math.sin(a)*(rz+bump+w),hex,.90+.10*Math.cos(a+.4),i/N,V);});
 const rows=[[-.199,.046,.055],[-.195,.058,.069],[-.163,.061,.072],[-.070,.063,.073],[.064,.062,.073],[.160,.060,.071],[.194,.056,.066],[.199,.045,.054]].map(([x,y,z],i)=>ring(x,y,z,i===0||i===7?edge:fleece,.09+i*.065));
 for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
 // Real enclosed end spirals (wound concentric fabric folds).
 for(const sign of [-1,1]){
  let prev=rows[sign===1?rows.length-1:0];
  for(const [r,depth]of [[.79,.001],[.57,.0025],[.28,.004]]){
   const rr=ring(sign*(.199+depth),.046*r,.055*r,r===.57?edge:fleece,.31);
   join(prev,rr);prev=rr;
  }
  const mid=v(sign*.203,cy,cz,edge,.93,.5,.30);
  for(let i=0;i<N;i++)idx.push(prev[i],mid,prev[i+1]);
 }
 // Two finite raised leather tie loops and a sewn brass clasp each sit
 // directly on the roll. No new held/tool item, cargo or play state.
 for(const x of [-.108,.108]){
  const bands=[ring(x-.014,.062,.073,hide,.71,.001),ring(x-.010,.062,.073,hide,.77,.004),ring(x+.010,.062,.073,hide,.77,.004),ring(x+.014,.062,.073,hide,.71,.001)];
  for(let k=1;k<bands.length;k++)join(bands[k-1],bands[k]);
  const a=v(x-.010,cy+.064,cz+.007,metal,.88,.4,.94),b=v(x+.010,cy+.064,cz+.007,metal,.95,.6,.94),d=v(x+.010,cy+.066,cz+.019,metal,.96,.6,.96),e=v(x-.010,cy+.066,cz+.019,metal,.88,.4,.96);
  idx.push(a,b,d,a,d,e);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
 const nn=g.getAttribute('normal');for(let i=0;i<prefix;i++)nn.setXYZ(i,n.getX(i),n.getY(i),n.getZ(i));nn.needsUpdate=true;g.computeBoundingSphere();g.computeBoundingBox();
 return {geometry:g,sourceVertices:prefix,addedTriangles:(idx.length-q.count)/3,originalTriangles:q.count/3};
}
// Native worker tools have 192 vertices each for their exact source
// prop_axe/hammer/sickle nodes. Only visual pigments are revised. Native
// action clips, prop scale/transform and skinned geometry remain untouched.
export function gradeWorkTools(src){
 const p=src.getAttribute('position'),col=src.getAttribute('color'),j=src.getAttribute('skinIndex'),w=src.getAttribute('skinWeight'),idx=src.index,uv=src.getAttribute('uv');
 if(p?.count!==576||col?.count!==576||col.itemSize!==4||j?.count!==576||w?.count!==576||uv?.count!==576||idx?.count!==792)throw Error('HOLD R22 native work tool chart');
 const counts=[0,0,0],metals=[0,0,0],changed=src.clone(),c=changed.getAttribute('color'),near=(a,b)=>Math.abs(a-b)<.0005;
 for(let i=0;i<p.count;i++){
  const joint=j.getX(i)-17;if(joint<0||joint>2||!near(w.getX(i),1)||!near(w.getY(i)+w.getZ(i)+w.getW(i),0))throw Error('HOLD R22 exact tool joint');
  counts[joint]++;
  const r=col.getX(i),g=col.getY(i),b=col.getZ(i),a=col.getW(i);
  if(!near(a,1))throw Error('HOLD R22 tool alpha');
  const wood=near(r,.2)&&near(g,.12941177)&&near(b,.06666667);
  const expected=[[.24705882,.2784314,.26666668],[.2,.21960784,.21960784],[.29803923,.32941177,.31764707]][joint];
  if(!wood&&!expected.every((q,k)=>near(q,[r,g,b][k])))throw Error('HOLD R22 exact tool palette');
  metals[joint]+=wood?0:1;
  // Stronger broad material separation for overhead reading; no new
  // object/tool, no gameplay indicator, and no texture/UV rewrite.
  const y=p.getY(i),x=p.getX(i),wear=.88+.12*Math.cos(7*y+4*x),rgb=wood?[.32,.205,.10]:[.47,.49,.47];
  c.setXYZW(i,...rgb.map(v=>clamp(v*wear)),a);
 }
 if(counts.join(',')!=='192,192,192'||metals.some(v=>v<=0||v>=192))throw Error('HOLD R22 source prop partitions');
 c.needsUpdate=true;return {geometry:changed,counts,metals};
}
export function dressR22WorkerKit(model,key,sha){
 if(!/^actor:worker:[01]$/.test(key))return null;
 if(PINS[key]!==sha)return {status:'HOLD_R22_WORKER_NATIVE_PIN',added_draws:0};
 const team=Number(key.at(-1)),pack=model.getObjectByName('RoundedWovenWorkPack'),tool=[],ident=model.getObjectByName('ReusableRole_worker_'+team);
 model.traverse(o=>{if(o.isSkinnedMesh&&!Array.isArray(o.material)&&o.material?.name==='Existing Worker Tools (Quaternius _ KayKit source)'&&o.geometry.getAttribute('position')?.count===576)tool.push(o);});
 const t=tool[0];
 if(!ident||!pack?.isMesh||pack.isSkinnedMesh||pack.parent?.name!=='Chest'||!pack.parent?.isBone||pack.material?.name!=='VC_R17_WOVEN_NATIVE_PACK'||!pack.material?.map?.isTexture||!pack.material?.normalMap?.isTexture||tool.length!==1||!t.material?.isMeshStandardMaterial||!t.material?.vertexColors||!t.skeleton?.bones?.length||[17,18,19].map(i=>t.skeleton.bones[i]?.name).join(',')!=='prop_axe,prop_hammer,prop_sickle')return {status:'HOLD_R22_WORKER_KIT_IDENTITY',added_draws:0};
 let roll,art;
 try{roll=packWorkroll(pack.geometry,team);art=gradeWorkTools(t.geometry);}catch(e){roll?.geometry.dispose();return {status:'HOLD_R22_WORKER_KIT_CHART',reason:String(e.message),added_draws:0};}
 pack.geometry=roll.geometry;t.geometry=art.geometry;resources.add(roll.geometry);resources.add(art.geometry);
 return {status:'ACTUAL_R22_NATIVE_WORKER_FIELD_CRAFT',team,source_sha256:sha,bone:pack.parent.name,source_pack_vertices:roll.sourceVertices,original_pack_triangles:roll.originalTriangles,added_roll_triangles:roll.addedTriangles,added_woven_roll:1,original_tie_and_wicker_surfaces_unchanged:true,work_tool_vertices:art.counts,actual_prop_metal_vertices:art.metals,native_tool_clips_and_transform_unchanged:true,native_skin_joints_weights_and_index_unchanged:true,original_pbr_maps_preserved:true,added_draws:0,simulation_mutated:false};
}
export function disposeR22WorkerKit(){for(const o of resources)o.dispose();resources.clear();}
"""

def overlay(p):
 p=Path(p)
 s=atelier((p/"runtime/compatibility-role-atelier-r14.mjs").read_text())
 return {"runtime/compatibility-role-atelier-r22.mjs":s.encode(),"runtime/compatibility-native-worker-kit-r22.mjs":WORKER.encode()}
