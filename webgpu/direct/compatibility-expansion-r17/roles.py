"""R17 role art: original worker animated pack and spearman shield meshes.
All changes are renderer-only and fail closed on alternate asset identity.
No native combat, actor positions, rig, skin, clips or gameplay changes."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R17 role source mismatch: '+a[:120])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import {dressArcherCoif,disposeArcherCoif} from "./compatibility-archer-coif-r16.mjs";',
        'import {dressArcherCoif,disposeArcherCoif} from "./compatibility-archer-coif-r16.mjs";\nimport {dressR17FieldGear,disposeR17FieldGear} from "./compatibility-field-gear-r17.mjs";')
    s=once(s,'const r16ArcherCoif=dressArcherCoif(model,role,sha);','const r16ArcherCoif=dressArcherCoif(model,role,sha);\n const r17FieldGear=dressR17FieldGear(model,role,sha);')
    s=once(s,'actualR16ArcherCoif:r16ArcherCoif,added_draws:', 'actualR16ArcherCoif:r16ArcherCoif,actualR17FieldGear:r17FieldGear,added_draws:')
    s=once(s,'disposeArcherCoif();renderer.dispose();','disposeArcherCoif();disposeR17FieldGear();renderer.dispose();')
    return s

SOURCE=r"""// Rework exactly the source rigid pack and three shield surfaces. The
// original bone, native source skin, movement and clips are untouched.
import * as T from "three/webgpu";
const S=new Set(),pins=Object.freeze({
 "actor:worker:0":"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7",
 "actor:worker:1":"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66",
 "actor:spear:0":"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293",
 "actor:spear:1":"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1"
}),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(x,b)),fract=x=>x-Math.floor(x);
let atlas=null;
function canvasAtlas(){
 if(atlas)return atlas;
 const N=128,base=new Uint8Array(N*N*4),normal=new Uint8Array(base.length),packed=new Uint8Array(base.length),hs=new Float32Array(N*N);
 const cbytes=(x,y,u,v)=>{
  const noise=fract(Math.sin(x*127.1+y*311.7)*43758.5453123)-.5;
  if(v<.65){
   const A=u*18+.14*Math.sin(v*30),B=v/.65*18,k=Math.floor(A)+Math.floor(B);
   const warp=Math.pow(Math.sin(Math.PI*fract(A)),.48),weft=Math.pow(Math.sin(Math.PI*fract(B)),.45);
   const braid=k%2?.26*warp+.74*weft:.74*warp+.26*weft;
   const age=.86+.045*Math.sin(v*31+u*9)+.035*Math.cos(v*14+u*17)+.035*noise;
   return {c:[241,214,166].map(a=>a*(.52+.48*braid)*age),h:braid*.46,rough:.92,metal:0};
  }
  if(v<.86){
   const gr=.5+.5*Math.sin(91*u+Math.sin(v*91))*Math.cos(111*v);
   const stitch=Math.abs(fract(v*73)-.5)<.17&&Math.abs(Math.sin(u*Math.PI*8))<.14;
   const q=.78+.12*gr+.08*noise;return {c:stitch?[141,113,83]:[124,84,49].map(a=>a*q),h:.18*gr+(stitch?.22:0),rough:.86,metal:0};
  }
  const q=.80+.09*Math.sin(121*u+v*43)+.07*noise;
  return {c:[188,158,103].map(a=>a*q),h:.08*noise,rough:.51,metal:.68};
 };
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const i=y*N+x,j=i*4,q=cbytes(x,y,(x+.5)/N,(y+.5)/N);hs[i]=q.h;
  for(let k=0;k<3;k++)base[j+k]=Math.round(clamp(q.c[k],0,255));
  base[j+3]=255;packed[j]=255;packed[j+1]=Math.round(q.rough*255);packed[j+2]=Math.round(q.metal*255);packed[j+3]=255;
 }
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const i=(y*N+x)*4,b=y<83?[0,82]:y<110?[83,109]:[110,127];
  const h=(xx,yy)=>hs[clamp(xx,0,N-1)+clamp(yy,b[0],b[1])*N],
   dx=(h(x+1,y)-h(x-1,y))*.85,dy=(h(x,y+1)-h(x,y-1))*.85,n=Math.hypot(dx,dy,1);
  normal[i]=Math.round((.5-.5*dx/n)*255);normal[i+1]=Math.round((.5-.5*dy/n)*255);normal[i+2]=Math.round((.5+.5/n)*255);normal[i+3]=255;
 }
 const texture=(bytes,srgb)=>{const t=new T.DataTexture(bytes,N,N,T.RGBAFormat,T.UnsignedByteType);
  if(srgb)t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;S.add(t);return t};
 atlas={map:texture(base,true),normalMap:texture(normal,false),rm:texture(packed,false)};return atlas;
}
const packProfile=[
 // y, transverse half-width, depth half-width, z center.
 [-.376,.125,.074,.255],[-.345,.193,.110,.254],[-.282,.234,.142,.252],
 [-.161,.255,.161,.254],[-.020,.260,.164,.254],[.105,.252,.156,.254],
 [.167,.229,.140,.253],[.198,.213,.129,.252]
];
const powSign=(x,p)=>Math.sign(x)*Math.pow(Math.abs(x),p);
function profileAt(y){
 for(let i=1;i<packProfile.length;i++){const a=packProfile[i-1],b=packProfile[i];if(y<=b[0]){
  const t=clamp((y-a[0])/(b[0]-a[0]));return a.map((v,k)=>v+(b[k]-v)*t);
 }}
 return packProfile.at(-1);
}
function frontZ(x,y){
 const [,rx,rz,cz]=profileAt(y);return cz+rz*Math.pow(Math.max(0,1-Math.pow(Math.min(.998,Math.abs(x)/rx),2/.78)),.78/2);
}
export function workerPannierGeometry(team){
 if(![0,1].includes(team))throw Error("HOLD R17 worker team");
 const pos=[],color=[],uv=[],idx=[],N=32;let hoops=0,buckles=0;
 const palettes=team===0?{reed:0xe4c99a,edge:0xb99d65,leather:0x96877b,metal:0xe3ca8a,lid:0xe0c494}:{reed:0xcfa677,edge:0xa58452,leather:0x998575,metal:0xdac18a,lid:0xd3b886};
 const v=(x,y,z,c,shade,U,V)=>{const i=pos.length/3,col=new T.Color(c).multiplyScalar(shade);pos.push(x,y,z);color.push(col.r,col.g,col.b);uv.push(U,V);return i};
 const quad=(a,b,c,d)=>idx.push(a,b,c,a,c,d);
 const join=(a,b)=>{for(let i=0;i<a.length-1;i++)quad(a[i],a[i+1],b[i+1],b[i]);};
 function ring(y,rx,rz,cz,c,V,s=1){
  return Array.from({length:N+1},(_,i)=>{const a=i/N*Math.PI*2,small=.0017*Math.sin(a*7);
   return v(powSign(Math.sin(a),.78)*(rx+small),y+.002*Math.cos(9*a),cz+powSign(Math.cos(a),.78)*(rz+small),c,s*(.96+.04*Math.sin(a*4)),i/N,V);
  });
 }
 const body=packProfile.map(([y,rx,rz,cz],i)=>ring(y,rx,rz,cz,palettes.reed,.05+.53*i/(packProfile.length-1)));
 for(let i=1;i<body.length;i++)join(body[i-1],body[i]);
 const bottom=v(0,-.382,.255,palettes.edge,.9,.5,.04);
 for(let i=0;i<N;i++)idx.push(body[0][i],bottom,body[0][i+1]);
 // Rolled woven bottom hoop, intermediate stave reinforcement, broad lid
 // binding. Rounded physical ridges, not flat stripes or floating geometry.
 for(const [y,d,w]of [[-.345,.009,.025],[-.235,.008,.016],[.085,.007,.018],[.171,.008,.028]]){
  const rows=[-1,-.52,.52,1].map((k,i)=>{const yy=y+k*w/2,[,rx,rz,cz]=profileAt(yy),o=(i===0||i===3)?0:d;
   return ring(yy,rx+o,rz+o,cz,palettes.edge,.18+.06*i,.95+.03*(i===1||i===2))});
  for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);hoops++;
 }
 // Rounded tightly fitted lid with shallow overhang and raised alternating
 // wicker courses; remains inside the original pack attachment envelope.
 const lid=[
  ring(.188,.216,.135,.252,palettes.edge,.43),
  ring(.199,.225,.141,.252,palettes.lid,.46),
  ring(.212,.216,.134,.252,palettes.lid,.49),
  ring(.225,.169,.103,.251,palettes.lid,.52),
  ring(.234,.092,.056,.251,palettes.lid,.56)
 ];
 for(let i=1;i<lid.length;i++)join(lid[i-1],lid[i]);
 const apex=v(0,.239,.251,palettes.lid,1,.5,.60);
 for(let i=0;i<N;i++)idx.push(lid.at(-1)[i],lid.at(-1)[i+1],apex);
 // Real exterior leather retaining straps and folded over-lid belts. Source
 // chest harness is not changed. Brass loops are not a second mesh/draw.
 function ribbon(cx){
  const rows=[];
  for(const y of [-.32,-.28,-.20,-.11,-.015,.09,.16,.19]){
   const a=[];
   for(let k=0;k<3;k++){const x=cx+(k-1)*.019,z=frontZ(x,y)+.008+(k===1?.003:0);
    a.push(v(x,y,z,palettes.leather,1,k*.25+.2,.69+(y+.32)*.22));}
   rows.push(a);
  }
  for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
  const z0=frontZ(cx,.19)+.008,top=[];
  for(const [y,z]of [[.198,z0],[.219,.35],[.239,.277],[.239,.225],[.215,.177],[.198,.126]])top.push([cx-.019,cx,cx+.019].map((x,k)=>v(x,y,z,palettes.leather,1,k*.25+.2,.71+(z-.126)*.40)));
  for(let i=1;i<top.length;i++)join(top[i-1],top[i]);
  // Forged belt buckle, offset above the underlying strap. A rectangular
  // ring exposes the darker belt through its opening.
  const y=.117,w=.027,h=.032,th=.006,z=frontZ(cx,y)+.016;
  const a=[[cx-w,y-h],[cx+w,y-h],[cx+w,y+h],[cx-w,y+h]],
        b=[[cx-w+th,y-h+th],[cx+w-th,y-h+th],[cx+w-th,y+h-th],[cx-w+th,y+h-th]];
  const outer=a.map(([x,yy],i)=>v(x,yy,z,palettes.metal,1,.25+(i%2)*.5,.93));
  const inner=b.map(([x,yy],i)=>v(x,yy,z+.002,palettes.metal,.94,.25+(i%2)*.5,.95));
  for(let i=0;i<4;i++)quad(outer[i],outer[(i+1)%4],inner[(i+1)%4],inner[i]);
  buckles++;
 }
 ribbon(-.112);ribbon(.112);
 const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(pos,3));g.setAttribute("color",new T.Float32BufferAttribute(color,3));
 g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 return {geometry:g,hoops,buckles,triangles:idx.length/3};
}
function workerPack(model,team,sha){
 const name="RoundedWovenWorkPack",p=model.getObjectByName(name);
 const counts=[];model.traverse(n=>{if(n.isSkinnedMesh)counts.push(n.geometry.attributes.position.count)});
 if(!model.getObjectByName("ReusableRole_worker_"+team)||!p?.isMesh||p.isSkinnedMesh||!p.parent?.isBone||p.parent.name!=="Chest"||p.geometry.attributes.position.count!==484||!p.material?.isMeshStandardMaterial||Array.isArray(p.material)||String(counts.sort((a,b)=>a-b))!=="576,9240")
   return {status:"HOLD_R17_PACK_IDENTITY",added_draws:0};
 const {geometry,hoops,buckles,triangles}=workerPannierGeometry(team),maps=canvasAtlas();
 const mat=p.material.clone();mat.name="VC_R17_WOVEN_NATIVE_PACK";mat.color.set(0xffffff);mat.vertexColors=true;mat.side=T.DoubleSide;
 mat.map=maps.map;mat.normalMap=maps.normalMap;mat.roughnessMap=maps.rm;mat.metalnessMap=maps.rm;mat.roughness=1;mat.metalness=1;mat.normalScale.set(.72,.72);mat.needsUpdate=true;
 p.geometry=geometry;p.material=mat;S.add(geometry);S.add(mat);
 return {status:"ACTUAL_R17_PINNED_WORKER_PANNIER",role:"worker",team,source_sha256:sha,source_mesh:name,source_vertices:484,bone:p.parent.name,
  triangles,physical_woven_hoops:hoops,actual_leather_retaining_straps:2,actual_buckles:buckles,
  bounds:[geometry.boundingBox.min.toArray(),geometry.boundingBox.max.toArray()],same_mesh_transform:true,original_chest_harness_unchanged:true,
  actual_pbr_wicker_leather_brass:true,same_native_actor_rig_and_clips:true,added_draws:0,simulation_mutated:false};
}
// Same differentiable transform on the exact three source shield meshes
// avoids gaps at rim/front/back seams. Normals transformed by inverse-transpose
// Jacobian, original UVs/index/groups stay intact. z (grip depth) unchanged.
function shieldF(y,team){
 const e=(c,w)=>Math.exp(-Math.pow((y-c)/w,2));
 return team===0?1+.30*e(-.17,.22)-.025*e(.29,.12):.84+.30*e(-.12,.21);
}
function shieldY(y,team){return team===0?(y>=0?y-.068*Math.pow(y/.415,3):y*.89):y;}
export function deformShieldGeometry(original,team){
 if(![0,1].includes(team))throw Error("HOLD R17 shield team");
 const g=original.clone(),p=g.getAttribute("position"),n=g.getAttribute("normal");
 if(!p||!n||p.count!==n.count)throw Error("HOLD R17 shield normals");
 const eps=1e-4;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i),f=shieldF(y,team),fp=(shieldF(y+eps,team)-shieldF(y-eps,team))/(2*eps),dy=(shieldY(y+eps,team)-shieldY(y-eps,team))/(2*eps);
  const nx=n.getX(i)/f,ny=(n.getY(i)-x*fp*nx)/dy,nz=n.getZ(i),L=Math.hypot(nx,ny,nz)||1;
  p.setXYZ(i,x*f,shieldY(y,team),z);n.setXYZ(i,nx/L,ny/L,nz/L);
 }
 p.needsUpdate=n.needsUpdate=true;g.deleteAttribute("tangent");g.computeBoundingBox();g.computeBoundingSphere();return g;
}
function shield(model,team,sha){
 const wanted={"Plate":1408,"Shield_C":552,"Shield_Back":1295},rows=[];
 model.traverse(o=>{
  if(o.isMesh&&!o.isSkinnedMesh&&!Array.isArray(o.material)&&Object.hasOwn(wanted,o.material?.name)&&o.geometry.attributes.position.count===wanted[o.material.name]&&o.geometry.attributes.uv?.count===wanted[o.material.name])rows.push(o);
 });
 // Mesh primitives may sit inside a GLTF group, but all must descend from
 // the same exact native shield-prop bone. Existing hand-grip mesh unedited.
 const boneOf=o=>{for(let p=o.parent;p;p=p.parent)if(p.isBone)return p;return null;};
 if(!model.getObjectByName("ReusableRole_spear_"+team)||rows.length!==3||new Set(rows.map(r=>r.material.name)).size!==3||rows.some(r=>boneOf(r)?.name!=="prop_shield"))
  return {status:"HOLD_R17_SHIELD_IDENTITY",added_draws:0};
 const changed=rows.map(o=>[o,deformShieldGeometry(o.geometry,team)]);
 for(const [o,g]of changed){o.geometry=g;S.add(g);}
 return {status:"ACTUAL_R17_PINNED_FACTION_SHIELD_SHAPE",role:"spear",team,source_sha256:sha,bone:"prop_shield",
  form:team===0?"broad-shoulder short heater with compressed crown":"slender elongated leaf shield",
  exact_source_surfaces:changed.map(([o,g])=>({material:o.material.name,vertices:g.attributes.position.count,bounds:[g.boundingBox.min.toArray(),g.boundingBox.max.toArray()]})),
  source_uv_material_and_grip_depth_unchanged:true,source_rig_clip_unchanged:true,same_primitive_draws:true,added_draws:0,simulation_mutated:false};
}
export function dressR17FieldGear(model,key,sha){
 if(!Object.hasOwn(pins,key))return null;
 if(pins[key]!==sha)return {status:"HOLD_R17_FIELD_GEAR_HASH",added_draws:0};
 const team=Number(key.at(-1));return key.includes(":worker:")?workerPack(model,team,sha):shield(model,team,sha);
}
export function disposeR17FieldGear(){for(const r of S)r.dispose();S.clear();atlas=null;}
"""
def overlay(_p):
    return {"runtime/compatibility-field-gear-r17.mjs":SOURCE.encode()}
