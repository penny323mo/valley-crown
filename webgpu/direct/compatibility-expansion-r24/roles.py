"""R24 actual native weapon silhouette and finish. Render-only exact source."""
MODULE=r'''
import * as T from "three/webgpu";
const pins=Object.freeze({
 "actor:spear:0":"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293",
 "actor:spear:1":"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1",
 "actor:bow:0":"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075",
 "actor:bow:1":"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f"
});
const owned=new Set();
const close=(x,y)=>Math.abs(x-y)<1e-5;
const exactColor=(c,i,a)=>a.every((x,j)=>close(c.array[i*c.itemSize+j],x));
const wood=[51/255,33/255,17/255,1],steel=[81/255,89/255,86/255,1],string=[140/255,122/255,81/255,1];
function record(g){const p=g.getAttribute("position");return [p.count,g.index?.count??0];}
export function refineWeaponGeometry(source,kind,joint){
 const spear=kind==="spear",p=source.getAttribute("position"),c=source.getAttribute("color"),n=source.getAttribute("normal"),uv=source.getAttribute("uv"),si=source.getAttribute("skinIndex"),sw=source.getAttribute("skinWeight");
 if(!["spear","bow"].includes(kind)||p?.count!==(spear?4102:6170)||c?.itemSize!==4||c.count!==p.count||n?.count!==p.count||uv?.count!==p.count||si?.count!==p.count||sw?.count!==p.count||!source.index)throw Error("HOLD R24 actual body chart");
 const buckets=[[],[]],members=new Set();
 for(let i=0;i<p.count;i++){
   let weight=0;for(let j=0;j<4;j++)if(si.array[4*i+j]===joint)weight+=sw.array[4*i+j];
   if(weight<.99999)continue;
   if(!close(uv.getX(i),.125)||!close(uv.getY(i),.125))throw Error("HOLD R24 actual weapon UV");
   const type=exactColor(c,i,wood)?0:exactColor(c,i,spear?steel:string)?1:-1;
   if(type<0)throw Error("HOLD R24 actual weapon colour chart");
   buckets[type].push(i);members.add(i);
 }
 if(buckets[0].length!==(spear?96:960)||buckets[1].length!==(spear?96:64))throw Error("HOLD R24 actual source vertex partition");
 let triangles=0;
 for(let i=0;i<source.index.count;i+=3){
   const a=members.has(source.index.getX(i)),b=members.has(source.index.getX(i+1)),d=members.has(source.index.getX(i+2));
   if(a!==b||a!==d)throw Error("HOLD R24 mixed body and equipment triangles");
   if(a)triangles++;
 }
 const g=source.clone(),pg=g.getAttribute("position"),ng=g.getAttribute("normal"),cg=g.getAttribute("color"),tg=g.getAttribute("tangent");
 // Original collapsed UV references a neutral white pixel. Broad source vertex
 // tones read as bleached ash and dark waxed limb, not one unlit muddy hue.
 // Source positions, skin weights and hand contact remain; only spear shaft
 // x-width increases within the existing blade silhouette and same Y/Z.
 const xAxis=-.6832,scale=1.14;
 for(const i of buckets[0]){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i),side=n.getX(i),grain=.94+.06*Math.sin(14*y+20*z);
   if(spear){
     // Existing native pole forms its own isolated prop_spear component;
     // retain exact y length, centerline, and profile in z.
     pg.setX(i,xAxis+(x-xAxis)*scale);
     const nn=new T.Vector3(n.getX(i)/scale,n.getY(i),n.getZ(i)).normalize();ng.setXYZ(i,nn.x,nn.y,nn.z);
     if(tg){const t=new T.Vector3(tg.getX(i)*scale,tg.getY(i),tg.getZ(i)).normalize();tg.setXYZW(i,t.x,t.y,t.z,tg.getW(i));}
     const f=(.9+.10*Math.abs(side))*grain;cg.setXYZW(i,.52*f,.335*f,.156*f,1);
   }else{
     // Existing bow arc geometry and arrow/string remain exactly aligned to
     // its native hand. Limb's same wood faces gain a broad outer/back grain.
     const limb=(.86+.14*Math.abs(n.getZ(i)))*grain;
     const end=Math.min(1,Math.abs(y-1.455)/.42);
     cg.setXYZW(i,(.405+.12*end)*limb,(.239+.09*end)*limb,(.096+.055*end)*limb,1);
   }
 }
 for(const i of buckets[1]){
   if(spear){
     // Forged blade, distinct dull central facet and bright bevel according
     // to the exact source normals, no emissive/outline or fake projectiles.
     const bevel=.76+.24*Math.abs(n.getX(i)),tone=.80+.2*Math.abs(n.getZ(i));
     cg.setXYZW(i,.65*bevel*tone,.69*bevel*tone,.66*bevel*tone,1);
   }else{
     const f=.92+.08*Math.abs(n.getZ(i));cg.setXYZW(i,.66*f,.57*f,.37*f,1);
   }
 }
 for(const a of [pg,ng,cg,tg])if(a)a.needsUpdate=true;
 g.computeBoundingBox();g.computeBoundingSphere();
 if(record(source).join()!==record(g).join())throw Error("HOLD R24 topology changed");
 return {geometry:g,wood:buckets[0].length,contrast:buckets[1].length,triangles,sourceJoint:joint,shaftWidthScale:spear?scale:1};
}
export function dressR24Weapon(model,key,sha){
 if(!/^actor:(spear|bow):[01]$/.test(key))return null;
 if(pins[key]!==sha)return {status:"HOLD_R24_WEAPON_SHA",added_draws:0};
 const kind=key.split(":")[1],team=Number(key.at(-1)),spear=kind==="spear",name=spear?"prop_spear":"prop_bow",meshCount=spear?4102:6170;
 const matches=[];model.traverse(n=>{if(n.isSkinnedMesh&&!Array.isArray(n.material)&&n.material?.name==="field_textured"&&n.geometry?.getAttribute("position")?.count===meshCount)matches.push(n);});
 if(!model.getObjectByName("ReusableRole_"+kind+"_"+team)||matches.length!==1)return {status:"HOLD_R24_WEAPON_SOURCE",added_draws:0};
 const mesh=matches[0],bone=mesh.skeleton.bones.findIndex(x=>x.name===name);
 if(bone!==(spear?16:11)||!mesh.material.vertexColors||!mesh.material.map?.isTexture)return {status:"HOLD_R24_WEAPON_BONE_OR_ATLAS",added_draws:0};
 try{
   const r=refineWeaponGeometry(mesh.geometry,kind,bone);mesh.geometry=r.geometry;owned.add(r.geometry);
   return {status:"ACTUAL_R24_SOURCE_WEAPON_READABILITY",source_sha256:sha,kind,team,bone:name,source_rigid_wood_vertices:r.wood,source_contrast_component_vertices:r.contrast,source_weapon_triangles:r.triangles,actualSpearProfileWidthScale:r.shaftWidthScale,actualShaftYAndZUnchanged:true,actualSpearBladeAndBowArcOriginalPositions:true,actualBowStringOriginalPositions:true,actualSourceBodyAndSkinWeightsUnchanged:true,actualSameNativeActorSkeletonAndClips:true,actualSourceAtlasAndMaterialPreserved:true,actualNoWeaponReachChange:true,actualMutedAshWoodAndForgedBevel:spear,actualWaxedWoodAndFlaxString:!spear,added_draws:0,simulation_mutated:false};
 }catch(e){return {status:"HOLD_R24_WEAPON_COMPONENT",reason:String(e.message),added_draws:0};}
}
export function disposeR24Weapon(){for(const g of owned)g.dispose();owned.clear();}
'''
def once(s,a,b):
 if s.count(a)!=1:raise ValueError("R24 role exact anchor "+a[:80])
 return s.replace(a,b,1)
def transform_scene(s):
 s=once(s,'import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r23.mjs";','import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r23.mjs";\nimport {dressR24Weapon,disposeR24Weapon} from "./compatibility-r24-native-weapons.mjs";')
 s=once(s,' const r22WorkerKit=dressR22WorkerKit(model,role,sha);',' const r22WorkerKit=dressR22WorkerKit(model,role,sha);\n const r24NativeWeapon=dressR24Weapon(model,role,sha);')
 s=once(s,'actualR22WorkerKit:r22WorkerKit,added_draws:','actualR22WorkerKit:r22WorkerKit,actualR24NativeWeapon:r24NativeWeapon,added_draws:')
 s=once(s,'disposeR22WorkerKit();','disposeR22WorkerKit();disposeR24Weapon();')
 return s
def overlay(p):return {'runtime/compatibility-r24-native-weapons.mjs':MODULE.encode()}
