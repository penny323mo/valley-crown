"""R18 forged and leather infantry helm rework, exact native rig meshes.
The original named rigid equipment node remains, with original source pose,
parent, ownership, bone transforms and animation. No new actors or draws."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R18 role source mismatch: '+a[:120])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import {dressR17FieldGear,disposeR17FieldGear} from "./compatibility-field-gear-r17.mjs";',
        'import {dressR17FieldGear,disposeR17FieldGear} from "./compatibility-field-gear-r17.mjs";\nimport {dressR18Helm,disposeR18Helm} from "./compatibility-infantry-helms-r18.mjs";')
    s=once(s,'const r17FieldGear=dressR17FieldGear(model,role,sha);','const r17FieldGear=dressR17FieldGear(model,role,sha);\n const r18Helm=dressR18Helm(model,role,sha);')
    s=once(s,'actualR17FieldGear:r17FieldGear,added_draws:', 'actualR17FieldGear:r17FieldGear,actualR18InfantryHelm:r18Helm,added_draws:')
    s=once(s,'disposeR17FieldGear();renderer.dispose();','disposeR17FieldGear();disposeR18Helm();renderer.dispose();')
    return s

SOURCE=r"""// Native-source helmets rebuilt around the exact original equipment mesh.
// Original head node, transform, animation, opaque material maps and draw
// identity stay intact; steel and leather variants remain distinct.
import * as T from "three/webgpu";
const pins=Object.freeze({
 "actor:spear:0":"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293",
 "actor:spear:1":"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1"
});
const resources=new Set();
const cache=new Map(),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const shapes=[
 // y, transverse half width, longitudinal half depth, offset z
 [[.104,.103,.113,0],[.116,.111,.118,-.001],[.133,.111,.115,-.006],[.159,.105,.109,-.010],[.188,.092,.099,-.014],[.217,.072,.082,-.017],[.242,.050,.059,-.019],[.260,.025,.031,-.020],[.272,.009,.012,-.020]],
 [[.103,.111,.119,-.015],[.122,.114,.120,-.016],[.144,.111,.115,-.017],[.169,.103,.110,-.020],[.193,.089,.094,-.022],[.214,.066,.076,-.024],[.234,.042,.049,-.026],[.251,.014,.020,-.027]]
];
export function infantryHelmGeometry(team){
 if(![0,1].includes(team))throw Error("HOLD R18 helm faction");
 const N=40,pos=[],clr=[],uv=[],idx=[];
 const C=team===0?{plate:0xc4c9c5,edge:0xb5a582,rib:0xe5ded0,shadow:0x696f69,rivet:0xd4c6aa}:{plate:0xaa7750,edge:0x6c4933,rib:0xcca177,shadow:0x593d2a,rivet:0xe4c39b};
 const add=(x,y,z,c,shade=1)=>{const i=pos.length/3,col=new T.Color(c).multiplyScalar(shade);pos.push(x,y,z);clr.push(col.r,col.g,col.b);
  // R8 exact pinned equipment material maps use this original source-local
  // chart; retain the intended surface region and texture/channel ownership.
  uv.push(team===0?clamp(.5+x/.23+z*.10):clamp(.5+x/.255+z*.10),team===0?clamp((y-.043)/.223):clamp((y+.035)/.265));return i};
 const quad=(a,b,c,d)=>idx.push(a,b,c,a,c,d);
 const join=(a,b)=>{if(a.length!==b.length)throw Error("helm row mismatch");for(let i=0;i<a.length-1;i++)quad(a[i],a[i+1],b[i+1],b[i]);};
 function ring(y,rx,rz,zc,col,shade=1){
  return Array.from({length:N+1},(_,i)=>{let a=i/N*2*Math.PI;
   // Low broad hammer/beating facets, not faceted toy cone.
   const ripple=.0014*Math.sin(a*(team===0?8:6));
   return add(Math.sin(a)*(rx+ripple),y+.0011*Math.cos(a*4),zc+Math.cos(a)*(rz+ripple),col,shade*(.98+.02*Math.cos(a*6)));
  });
 }
 const shell=shapes[team].map((r,i)=>ring(...r,C.plate,.98+.015*i/shapes[team].length));
 for(let i=1;i<shell.length;i++)join(shell[i-1],shell[i]);
 const apex=add(0,team===0?.279:.257,team===0?-.020:-.027,C.rib,1);
 for(let i=0;i<N;i++)idx.push(shell.at(-1)[i],shell.at(-1)[i+1],apex);
 // Genuine thick rolled rim; outer bevel & inner dark facing.
 const rim=[
  ring(team===0?.102:.101,team===0?.098:.108,team===0?.109:.117,team===0?0:-.015,C.shadow,.90),
  ring(team===0?.106:.105,team===0?.116:.120,team===0?.123:.121,team===0?0:-.015,C.edge),
  ring(team===0?.116:.119,team===0?.119:.121,team===0?.125:.123,team===0?0:-.015,C.rib),
  ring(team===0?.129:.129,team===0?.111:.116,team===0?.116:.120,team===0?-.003:-.016,C.edge)
 ];
 for(let i=1;i<rim.length;i++)join(rim[i-1],rim[i]);
 // Long crown ribs are 3D curved rails following the exact shell profile.
 // Panels remain one mesh and share the source material.
 const ribs=team===0?8:6,ra=team===0?.009:.006,raise=team===0?.0035:.0025;
 for(let r=0;r<ribs;r++){
  const a=r/ribs*2*Math.PI;const rows=[];
  for(let j=1;j<shapes[team].length-1;j++){
   const [y,rx,rz,zc]=shapes[team][j],width=ra*(.65+.35*(1-j/shapes[team].length));
   const row=[[-width,0,C.shadow],[0,raise,C.rib],[width,0,C.shadow]].map(([d,h,col])=>add(Math.sin(a)*(rx+h)+Math.cos(a)*d,y+.0009,zc+Math.cos(a)*(rz+h)-Math.sin(a)*d,col,1));
   rows.push(row);
  }
  for(let j=1;j<rows.length;j++)join(rows[j-1],rows[j]);
 }
 // Hammered shallow metal fastening heads/stitched studs around seam roots:
 // a round shallow dome, not a separate prop or draw.
 const rivets=team===0?12:10;
 for(let j=0;j<rivets;j++){
  const a=(j+.5)/rivets*2*Math.PI,rx=team===0?.119:.121,rz=team===0?.125:.123,zc=team===0?0:-.015,y=.116;
  const base=[Math.sin(a)*rx,y,zc+Math.cos(a)*rz],radius=team===0?.0043:.0036;
  const origin=add(base[0]+Math.sin(a)*.0045,base[1],base[2]+Math.cos(a)*.0045,C.rivet);
  const edge=[];
  for(let k=0;k<8;k++){const q=k/8*Math.PI*2;edge.push(add(base[0]+Math.cos(a)*Math.sin(q)*radius,base[1]+Math.cos(q)*radius,base[2]-Math.sin(a)*Math.sin(q)*radius,C.shadow));}
  for(let k=0;k<8;k++)idx.push(edge[k],edge[(k+1)%8],origin);
 }
 if(team===0){
  // Narrow original-style nasal guard protects nose, preserves open cheeks.
  // Its depth extends only to the original source 0.154m nose envelope.
  const rows=[[.045,.010,.150],[.060,.012,.151],[.078,.013,.145],[.100,.015,.139],[.126,.019,.122]].map(([y,w,z])=>[
   add(-w,y,z-.006,C.shadow),add(-w*.72,y,z,C.edge),add(0,y,z+.003,C.rib),add(w*.72,y,z,C.edge),add(w,y,z-.006,C.shadow)
  ]);
  for(let j=1;j<rows.length;j++)join(rows[j-1],rows[j]);
 }else{
  // Original leather helmet extended behind ears; no closed face, chin
  // or animation-sensitive jaw overlay. Six panels plus raised rim.
  const M=24;
  function skirt(y,rx,rz,zc,col,fold){
   return Array.from({length:M+1},(_,i)=>{
    const a=(78+i/M*204)*Math.PI/180;
    return add(Math.sin(a)*(rx+fold*Math.cos(a*6)),y+.004*Math.sin(a*3),zc+Math.cos(a)*(rz+fold*Math.cos(a*6)),col,.94+.05*Math.cos(a*6));
   });
  }
  const skirtRows=[
   skirt(-.026,.118,.071,-.025,C.shadow,.0015),
   skirt(.005,.122,.087,-.027,C.plate,.0035),
   skirt(.046,.121,.101,-.024,C.plate,.003),
   skirt(.084,.116,.110,-.021,C.plate,.002),
   skirt(.113,.111,.118,-.015,C.edge,0)
  ];
  for(let j=1;j<skirtRows.length;j++)join(skirtRows[j-1],skirtRows[j]);
 }
 const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(pos,3));g.setAttribute("color",new T.Float32BufferAttribute(clr,3));g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));g.setIndex(idx);
 g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return g;
}
export function dressR18Helm(model,key,sha){
 if(!/^actor:spear:[01]$/.test(key))return null;
 if(pins[key]!==sha)return {status:"HOLD_R18_INFANTRY_HELM_SOURCE",added_draws:0};
 const team=Number(key.at(-1)),name=team===0?"_MeshInstance3D_7":"_MeshInstance3D_23",source=model.getObjectByName(name),
  identity=model.getObjectByName("ReusableRole_spear_"+team),head=model.getObjectByName("Head"),
  p=source?.geometry?.getAttribute("position"),c=source?.geometry?.getAttribute("color");
 if(!identity||!head?.isBone||!source?.isMesh||source.isSkinnedMesh||source.parent!==head||p?.count!==(team===0?260:226)||c?.count!==p.count||!source.material?.isMeshStandardMaterial||Array.isArray(source.material))
  return {status:"HOLD_R18_INFANTRY_HELM_IDENTITY",added_draws:0};
 let geo=cache.get(team);
 if(!geo){geo=infantryHelmGeometry(team);cache.set(team,geo);resources.add(geo);}
 const mat=source.material.clone();
 mat.vertexColors=true;mat.color.set(0xffffff);mat.side=T.DoubleSide;
 // Retain R8 source-specific PBR textures, metal/leather classification.
 mat.metalness=team===0?1:0;mat.roughness=1;mat.needsUpdate=true;
 source.geometry=geo;source.material=mat;resources.add(mat);
 return {status:"ACTUAL_R18_PINNED_INFANTRY_HELM",team,source_sha256:sha,source_name:name,source_vertices:p.count,bone:head.name,
  triangles:geo.index.count/3,bounds:[geo.boundingBox.min.toArray(),geo.boundingBox.max.toArray()],crown_ribs:team===0?8:6,physical_fasteners:team===0?12:10,
  style:team===0?"ribbed forged nasal helmet with thick curved rim":"panelled peaked leather helm and open face cheek/back protection",
  original_equipment_node_transform:true,existing_r8_pbr_channels_preserved:true,same_native_actor_rig_and_clips:true,same_primitive_draws:true,added_draws:0,simulation_mutated:false};
}
export function disposeR18Helm(){for(const r of resources)r.dispose();resources.clear();cache.clear();}
"""
def overlay(_p):
    return {"runtime/compatibility-infantry-helms-r18.mjs":SOURCE.encode()}
