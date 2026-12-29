"""R19 source-pinned archers' period leather quiver, replacing coarse rigid body.
Exact native source rig, chest straps, arrows, animations and draw count unchanged.
"""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R19 role source mismatch: '+a[:120])
    return s.replace(a,b,1)
def transform_scene(s):
    s=once(s,'import {dressR18Helm,disposeR18Helm} from "./compatibility-infantry-helms-r18.mjs";','import {dressR18Helm,disposeR18Helm} from "./compatibility-infantry-helms-r18.mjs";\nimport {dressR19Quiver,disposeR19Quiver} from "./compatibility-archer-quiver-r19.mjs";')
    s=once(s,'const r18Helm=dressR18Helm(model,role,sha);','const r18Helm=dressR18Helm(model,role,sha);\n const r19Quiver=dressR19Quiver(model,role,sha);')
    s=once(s,'actualR18InfantryHelm:r18Helm,added_draws:', 'actualR18InfantryHelm:r18Helm,actualR19ArcherQuiver:r19Quiver,added_draws:')
    s=once(s,'disposeR18Helm();renderer.dispose();','disposeR18Helm();disposeR19Quiver();renderer.dispose();')
    return s
SOURCE=r"""// One source-equipment mesh, exact quiver body replacement. Original
// four native arrow shafts/fletching and shoulder/chest harness unchanged.
import * as T from "three/webgpu";
const pins=Object.freeze({
 "actor:bow:0":"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075",
 "actor:bow:1":"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f"
});
const resources=new Set(),cache=new Map(),N=32;
const lower=[-.1552,-.2913,-.19896],axis=[.57614,.80612,-.13505],transverse=[.81357,-.58147,0],depth=[.07852,.10987,.99084];
// Source quiver lower to upper centreline length 1.0m. New formed body
// retains its original envelope and diagonal across the back.
const profile=[
 [0,.085,.050],[.012,.087,.050],[.055,.082,.048],[.13,.083,.052],
 [.30,.087,.055],[.53,.092,.058],[.73,.103,.062],[.88,.107,.066],
 [.96,.110,.066],[.99,.112,.068],[1,.114,.069]
];
const clamp01=x=>Math.max(0,Math.min(1,x));
function profileAt(h){for(let i=1;i<profile.length;i++){const a=profile[i-1],b=profile[i];if(h<=b[0]){const q=clamp01((h-a[0])/(b[0]-a[0]));return [a[1]+(b[1]-a[1])*q,a[2]+(b[2]-a[2])*q]}}return profile.at(-1).slice(1);}
function point(h,u,v){return lower.map((x,i)=>x+h*axis[i]+u*transverse[i]+v*depth[i]);}
export function quiverGeometry(original,team){
 if(![0,1].includes(team))throw Error("HOLD R19 quiver team");
 const p=original.getAttribute("position"),n=original.getAttribute("normal"),c=original.getAttribute("color"),uv0=original.getAttribute("uv"),ii=original.index;
 if(p?.count!==383||n?.count!==383||c?.itemSize!==4||c.count!==383||uv0?.count!==383||ii?.count!==798)throw Error("HOLD R19 native quiver chart");
 const pos=[],col=[],uv=[],idx=[],oldN=[],map=new Map();
 // Preserve source vertices and triangles of four props and harness with
 // exact original normals, RGBA and R8 UVs; only remove leather body 36–238.
 for(let i=0;i<p.count;i++)if(i<36||i>=239){
  map.set(i,pos.length/3);pos.push(p.getX(i),p.getY(i),p.getZ(i));oldN.push(n.getX(i),n.getY(i),n.getZ(i));
  col.push(c.getX(i),c.getY(i),c.getZ(i),c.getW(i));uv.push(uv0.getX(i),uv0.getY(i));
 }
 const oldVertices=pos.length/3;
 let kept=0,removed=0;
 for(let i=0;i<ii.count;i+=3){const a=[ii.getX(i),ii.getX(i+1),ii.getX(i+2)],good=a.map(x=>map.has(x));
  if(good.every(Boolean)){idx.push(...a.map(x=>map.get(x)));kept++;}
  else if(!good.some(Boolean))removed++;
  else throw Error("HOLD R19 mixed original component");
 }
 if(kept!==116||removed!==150)throw Error("HOLD R19 body partition "+kept+"/"+removed);
 const C=team===0?{body:0xb09070,edge:0x987453,welt:0x6e5036,inside:0x352a20,cord:0xc6aa79,dye:0x88b9b4}
                  :{body:0xa2805d,edge:0x886444,welt:0x65452f,inside:0x3a2c22,cord:0xc9a47c,dye:0xc89175};
 function add(h,u,v,colour,U,V,factor=1){
  const i=pos.length/3,x=point(h,u,v),color=new T.Color(colour).multiplyScalar(factor);
  pos.push(...x);col.push(color.r,color.g,color.b,1);uv.push(clamp01(U),clamp01(V));return i;
 }
 const quad=(a,b,c,d,reverse=false)=>reverse?idx.push(a,b,c,a,c,d):idx.push(a,c,b,a,d,c);
 function join(a,b,inside=false){for(let k=0;k<a.length-1;k++)quad(a[k],a[k+1],b[k+1],b[k],inside);}
 function ring(h,rx,rz,colour,V,shade=1){
  return Array.from({length:N+1},(_,i)=>{let a=i/N*2*Math.PI;
   const wave=.0014*Math.sin(a*6+.3)*Math.sin(Math.PI*h);
   return add(h,Math.cos(a)*(rx+wave),Math.sin(a)*(rz+wave),colour,i/N,V,shade*(.98+.02*Math.cos(a*5)));});
 }
 // Tapered vegetable-tanned leather shell, flexible irregular form. UV
 // spans leather stripe in original R8 texture; old native arrows retain
 // original shaft/fletching stripes. Firm rolled opening, hollow throat.
 const shell=profile.map(([h,rx,rz],i)=>ring(h,rx,rz,C.body,.035+.43*h,.96+.04*h));
 for(let i=1;i<shell.length;i++)join(shell[i-1],shell[i]);
 const bottom=add(0,0,0,C.inside,.5,.04);
 for(let k=0;k<N;k++)idx.push(shell[0][k],shell[0][k+1],bottom);
 const throat=[
  ring(1,.106,.061,C.edge,.47),ring(.992,.096,.054,C.inside,.045,.92),
  ring(.956,.090,.049,C.inside,.06,.82),ring(.88,.085,.043,C.inside,.07,.74)
 ];join(shell.at(-1),throat[0],true);for(let i=1;i<throat.length;i++)join(throat[i-1],throat[i],true);
 // Raised two-turn rolled leather bindings; upper faction cloth reinforced
 // band (not painted-only stripe) and shaped rear sling anchor loops.
 let bindings=0;
 for(const [h,w,bump,dyed] of [[.045,.045,.004,false],[.112,.031,.004,false],[.77,.04,.003,true],[.925,.042,.004,false],[.975,.026,.003,false]]){
  const rows=[-1,-.48,.48,1].map((q,i)=>{
   const hh=h+w*q/2,[rx,rz]=profileAt(hh),b=i===1||i===2?bump:.0004;
   return ring(hh,rx+b,rz+b,dyed?C.dye:(i===1||i===2?C.edge:C.welt),dyed?.33:.08+i*.017,1);
  });for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);bindings++;
 }
 // A genuine raised rear longitudinal seam with cross-lacing. Geometry
 // follows formed shell; every cord segment terminates at a dark punched welt.
 const side=-Math.PI/2;
 function onSurface(h,angle,offset,colour,U,V){const [rx,rz]=profileAt(h);return add(h,Math.cos(angle)*(rx+offset),Math.sin(angle)*(rz+offset),colour,U,V);}
 const seamRows=[];
 for(let i=0;i<=18;i++){
  const h=.085+i*.83/18;seamRows.push([-.10,0,.10].map((a,j)=>onSurface(h,side+a,j===1?.005:.0015,j===1?C.edge:C.welt,.2+.3*j,.12+.25*h)));
 }
 for(let i=1;i<seamRows.length;i++)join(seamRows[i-1],seamRows[i]);
 let lace=0;
 for(let i=0;i<17;i++){
  const h=.101+i*.047; // short alternating saddle-stitches, not floating props
  const rows=[[-.071,0],[0,.012],[.071,0]].map(([a,b],j)=>{
   const hh=h+(i%2?1:-1)*.009*(j-1);
   return [-.0028,.0028].map((x,k)=>onSurface(hh+x,side+a,.0055+b*.08,C.cord,.45+k*.1,.16));
  });for(let k=1;k<rows.length;k++)join(rows[k-1],rows[k]);lace++;
 }
 const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(pos,3));g.setAttribute("color",new T.Float32BufferAttribute(col,4));g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));g.setIndex(idx);
 g.computeVertexNormals();const gn=g.getAttribute("normal");for(let i=0;i<oldVertices;i++)gn.setXYZ(i,...oldN.slice(i*3,i*3+3));gn.needsUpdate=true;
 g.computeBoundingBox();g.computeBoundingSphere();
 return {geometry:g,bindings,lace,sourceArrowHarnessTriangles:kept,replacedBodyTriangles:removed,oldVertices,totalTriangles:g.index.count/3};
}
export function dressR19Quiver(model,key,sha){
 if(!/^actor:bow:[01]$/.test(key))return null;
 if(pins[key]!==sha)return {status:"HOLD_R19_QUIVER_SOURCE",added_draws:0};
 const team=Number(key.at(-1)),name=team===0?"_MeshInstance3D_16":"_MeshInstance3D_30",source=model.getObjectByName(name),bone=model.getObjectByName("spine_03");
 if(!model.getObjectByName("ReusableRole_bow_"+team)||!source?.isMesh||source.isSkinnedMesh||source.parent!==bone||!bone?.isBone||!source.material?.isMeshStandardMaterial||Array.isArray(source.material)||!source.material.map?.isTexture||!source.material.normalMap?.isTexture||!source.material.roughnessMap?.isTexture)
  return {status:"HOLD_R19_QUIVER_RIG_OR_PBR",added_draws:0};
 let row=cache.get(team);
 try{if(!row){row=quiverGeometry(source.geometry,team);cache.set(team,row);resources.add(row.geometry);}}
 catch(e){return {status:"HOLD_R19_QUIVER_GEOMETRY",why:String(e.message),added_draws:0};}
 const material=source.material.clone();material.side=T.DoubleSide;material.vertexColors=true;material.color.set(0xffffff);material.needsUpdate=true;
 source.geometry=row.geometry;source.material=material;resources.add(material);
 return {status:"ACTUAL_R19_PINNED_ARCHER_QUIVER",team,source_sha256:sha,source_mesh:name,bone:bone.name,triangles:row.totalTriangles,rolled_bindings:row.bindings,raised_saddle_stitches:row.lace,source_arrow_and_harness_triangles:row.sourceArrowHarnessTriangles,replaced_body_triangles:row.replacedBodyTriangles,source_harness_and_four_arrows_preserved:true,existing_pbr_textures:true,same_native_actor_rig_and_clips:true,added_draws:0,simulation_mutated:false,bounds:[row.geometry.boundingBox.min.toArray(),row.geometry.boundingBox.max.toArray()]};
}
export function disposeR19Quiver(){for(const r of resources)r.dispose();resources.clear();cache.clear();}
"""
def overlay(_p):
    return {"runtime/compatibility-archer-quiver-r19.mjs":SOURCE.encode()}
