"""R20: native skinned worker material tailoring.  No mesh displacement,
new actor, new draw, new atlas or simulation. Exact GLB source and garment
UV islands; existing PBR atlas, armature, and all garment animation retained.
"""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R20 role source mismatch: '+a[:120])
    return s.replace(a,b,1)
def transform_scene(s):
    s=once(s,'import {dressR19Quiver,disposeR19Quiver} from "./compatibility-archer-quiver-r19.mjs";','import {dressR19Quiver,disposeR19Quiver} from "./compatibility-archer-quiver-r19.mjs";\nimport {dressR20NativeWorkwear,disposeR20NativeWorkwear} from "./compatibility-native-worker-workwear-r20.mjs";')
    s=once(s,'const r19Quiver=dressR19Quiver(model,role,sha);','const r19Quiver=dressR19Quiver(model,role,sha);\n const r20Workwear=dressR20NativeWorkwear(model,role,sha);')
    s=once(s,'actualR19ArcherQuiver:r19Quiver,added_draws:','actualR19ArcherQuiver:r19Quiver,actualR20Workwear:r20Workwear,added_draws:')
    s=once(s,'disposeR19Quiver();renderer.dispose();','disposeR19Quiver();disposeR20NativeWorkwear();renderer.dispose();')
    return s
SOURCE=r"""// Authored tailoring over the exact existing skinned body.  Not a new
// silhouette overlaid on a rig. Only source-admitted garment triangles change
// vertex pigment; no skin, hair, tool, shoe, pose or geometry change.
import * as T from 'three/webgpu';
const PINS=Object.freeze({
 'actor:worker:0':'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7',
 'actor:worker:1':'bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66'
});
const owned=new Set(),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x);};
const mix=(a,b,t)=>a+(b-a)*clamp(t);
const blend=(c,d,t)=>c.map((v,i)=>mix(v,d[i],t));
function region(u,v){
 if(u>=.75&&u<1&&v>=.25&&v<.5)return 1; // exactly native flax shirt
 if(u>=.25&&u<.5&&v>=.25&&v<.5)return 2; // trousers
 if(u>=0&&u<.25&&v>=.5&&v<.75)return 3; // gaiters
 return 0;
}
// Broad cloth dyes and local stain/abrasion are bound to model coordinates,
// evaluated once in its rest chart, then animated by the original skeleton.
// PBR albedo/normal/packed maps are not replaced. Colors are multiplicative
// linear vertex pigments over the existing flax/wool mapped fibers.
export function nativeWorkwearPigment(team,r,x,y,z){
 const a=Math.abs(x),noise=.014*Math.sin(x*27+y*33+z*19)*Math.sin(y*23+z*11);
 const faction=team===0?[.22,.43,.52]:[.65,.27,.16];
 if(r===1){
  // Broad woven contrast: indigo/russet reinforced tunic collar, sleeve
  // turnbacks and bottom hem. Torso itself keeps a naturally pale flax.
  const cuff=smooth(.35,.46,a)*smooth(.90,1.00,y);
  const collar=(1-smooth(.12,.22,a))*smooth(1.31,1.425,y);
  const hem=(1-smooth(.66,.79,y))*(1-smooth(.29,.36,a));
  const bands=Math.max(cuff,collar,hem);
  // Shade under the arm, along flank, and where villagers brush soil.
  const fold=.94+.042*Math.cos(x*19+z*11+y*7)+noise;
  const low=(1-smooth(.72,1.00,y))*.13;
  const side=smooth(.12,.24,a)*(1-smooth(.25,.36,a))*.075;
  const body=[1,.98,.93].map(v=>clamp(v*(fold-low-side),.64,1));
  const bound=blend(body,faction,bands*.92);
  // Slight pale turnback edge, never bright white or ribbon on a skin vertex.
  const edge=Math.max(
    smooth(.36,.385,a)*(1-smooth(.39,.42,a))*smooth(.96,1.03,y),
    smooth(1.31,1.35,y)*(1-smooth(1.36,1.40,y))*(1-smooth(.14,.22,a)),
    smooth(.72,.75,y)*(1-smooth(.76,.79,y))*(1-smooth(.29,.34,a))
  );
  return blend(bound,team===0?[.75,.80,.74]:[.82,.70,.57],edge*.33);
 }
 if(r===2){
  const lower=1-smooth(.49,.72,y),rub=.065*(1-Math.abs(Math.sin(y*20+x*9)));
  const wear=clamp(.87+.085*Math.sin(y*21+x*15+z*11)+noise-lower*.12+rub,.60,.99);
  return [wear,wear*(1-lower*.025),wear*(1-lower*.055)];
 }
 if(r===3){
  // Period wool wrapping bands accent the existing gaiter fibers (this
  // does not claim new physical wraps or affect the original foot geometry).
  const line=.5+.5*Math.cos(y*42+Math.atan2(z,x)*.9);
  const boot=1-smooth(.09,.25,y);
  const w=clamp(.78+.17*line+.045*Math.sin(x*27+y*15)+noise-boot*.09,.60,1);
  return [w,w*(.98-.025*boot),w*(.93-.04*boot)];
 }
 return [1,1,1];
}
export function workwearGeometry(source,team){
 if(![0,1].includes(team))throw Error('HOLD R20 team');
 const p=source.getAttribute('position'),uv=source.getAttribute('uv'),n=source.getAttribute('normal'),j=source.getAttribute('skinIndex'),w=source.getAttribute('skinWeight'),idx=source.index;
 if(p?.count!==9240||uv?.count!==9240||n?.count!==9240||j?.count!==9240||w?.count!==9240||idx?.count!==15450||source.getAttribute('color'))throw Error('HOLD R20 exact source skin chart');
 const g=source.clone(),c=new Float32Array(p.count*3),mask=new Uint8Array(p.count),counts=[0,0,0,0],faces=[0,0,0,0],changed=[0,0,0,0];
 for(let i=0;i<p.count;i++){
  const r=region(uv.getX(i),uv.getY(i));mask[i]=r;counts[r]++;
  const rgb=nativeWorkwearPigment(team,r,p.getX(i),p.getY(i),p.getZ(i));
  if(rgb.some(v=>!Number.isFinite(v)||v<0||v>1))throw Error('HOLD R20 nonfinite garment pigment');
  if(rgb.some(v=>Math.abs(v-1)>1e-6))changed[r]++;
  c.set(rgb,i*3);
 }
 for(let i=0;i<idx.count;i+=3){const a=mask[idx.getX(i)],b=mask[idx.getX(i+1)],z=mask[idx.getX(i+2)];if(a!==b||a!==z)throw Error('HOLD R20 mixed garment triangle');faces[a]++;}
 if(counts.join(',')!=='8125,768,212,135'||faces.join(',')!=='3530,1045,358,217'||changed[0]!==0)throw Error('HOLD R20 actual UV region count mismatch');
 g.setAttribute('color',new T.BufferAttribute(c,3));
 // Preserve every original position, UV, normal, tangent, joint/weight,
 // bone identity and triangle. No color extension into other primitives.
 return {geometry:g,counts,faces,changed};
}
export function dressR20NativeWorkwear(model,key,sha){
 if(!/^actor:worker:[01]$/.test(key))return null;
 if(PINS[key]!==sha)return {status:'HOLD_R20_NATIVE_WORKER_SOURCE',added_draws:0};
 const team=Number(key.at(-1)),matches=[];
 model.traverse(o=>{if(o.isSkinnedMesh&&o.geometry.getAttribute('position')?.count===9240&&!Array.isArray(o.material)&&o.material?.name==='Mobile single PBR atlas')matches.push(o);});
 const source=matches[0],m=source?.material;
 if(!model.getObjectByName('ReusableRole_worker_'+team)||matches.length!==1||!source.skeleton?.bones?.length||!m.isMeshStandardMaterial||!m.map?.isTexture||!m.normalMap?.isTexture||!m.roughnessMap?.isTexture||!m.metalnessMap?.isTexture||m.vertexColors)return {status:'HOLD_R20_NATIVE_WORKER_RIG_OR_PBR',added_draws:0};
 let row;try{row=workwearGeometry(source.geometry,team);}catch(e){return {status:'HOLD_R20_NATIVE_WORKER_GEOMETRY',reason:String(e.message),added_draws:0};}
 const mat=m.clone();mat.vertexColors=true;mat.needsUpdate=true;
 source.geometry=row.geometry;source.material=mat;owned.add(row.geometry);owned.add(mat);
 return {status:'ACTUAL_R20_NATIVE_WORKER_WORKWEAR',team,source_sha256:sha,source_name:source.name,source_vertices:9240,
  exact_garment_vertices:{flax:row.counts[1],trousers:row.counts[2],gaiters:row.counts[3]},exact_garment_triangles:{flax:row.faces[1],trousers:row.faces[2],gaiters:row.faces[3]},changed_garment_vertices:row.changed.slice(1),untouched_non_garment_vertices:row.counts[0],
  faction_bound_collar_cuffs_and_hem:true,gradated_dirt_flax_dark_wool:true,original_source_positions_skin_weights_uv_indices_unchanged:true,
  source_pbr_texture_objects_unchanged:mat.map===m.map&&mat.normalMap===m.normalMap&&mat.roughnessMap===m.roughnessMap&&mat.metalnessMap===m.metalnessMap,
  source_native_skeleton_clips_unchanged:true,added_draws:0,simulation_mutated:false};
}
export function disposeR20NativeWorkwear(){for(const r of owned)r.dispose();owned.clear();}
"""
def overlay(_p):
    return {"runtime/compatibility-native-worker-workwear-r20.mjs":SOURCE.encode()}
