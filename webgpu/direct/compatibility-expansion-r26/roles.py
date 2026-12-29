"""R26 source-native civilian tunic and trousers dressing; same original skin and PBR surface.
Render-side wardrobe variation is keyed to an actual visible actor's exact source, never game state.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f"R26 wardrobe anchor {a[:100]} count={s.count(a)}")
 return s.replace(a,b,1)

MODULE=r'''
import * as T from "three/webgpu";
const PINS=Object.freeze({"actor:worker:0":"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7","actor:worker:1":"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66"});
const cache=new WeakMap(),own=new Set();
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const smooth=(a,b,v)=>{const d=clamp((v-a)/(b-a));return d*d*(3-2*d);};
const lerp=(a,b,t)=>a+(b-a)*clamp(t);
export function workWardrobeVariant(id){return Number.isSafeInteger(id)&&id>=0?id%3:null;}
function garment(u,v){
 if(u>=.75&&u<1&&v>=.25&&v<.5)return 1;
 if(u>=.25&&u<.5&&v>=.25&&v<.5)return 2;
 if(u>=0&&u<.25&&v>=.5&&v<.75)return 3;
 return 0;
}
// These are linear tint factors over R20's existing cloth PBR atlas, not
// untextured paint. Muted sage/slate and walnut tones are period-appropriate;
// original faction-bound hems and same-team headgear remain visible.
const palette=Object.freeze([
 // neutral pale work shirt, darker oat/linen trousers and mud-spattered hem
 {shirt:[.92,.94,.97],pants:[.75,.83,.87],gaiters:[.90,.87,.83]},
 // green/brown dyed working tunic, pale chest bib, cool breeches
 {shirt:[.54,.73,.55],pants:[.82,.87,.95],gaiters:[.88,.88,.82]},
 // rust/walnut dyed tunic, pale linen bib, deep earth trousers
 {shirt:[.80,.53,.35],pants:[.91,.69,.49],gaiters:[.90,.77,.63]}
]);
const teamPalette=team=>team===0?[.32,.59,.67]:[.77,.38,.25];
export function makeWorkwardrobe(src,team,variant){
 if(![0,1].includes(team)||![0,1,2].includes(variant))throw Error("HOLD R26 wardrobe identity");
 const p=src.getAttribute("position"),uv=src.getAttribute("uv"),norm=src.getAttribute("normal"),skin=src.getAttribute("skinIndex"),weight=src.getAttribute("skinWeight"),srcC=src.getAttribute("color"),ix=src.index;
 if(p?.count!==9240||uv?.count!==9240||norm?.count!==9240||skin?.count!==9240||weight?.count!==9240||srcC?.count!==9240||srcC.itemSize!==3||ix?.count!==15450)throw Error("HOLD R26 exact R20 worker chart");
 const counts=[0,0,0,0],faces=[0,0,0,0],mask=new Uint8Array(p.count);
 for(let i=0;i<p.count;i++){const r=garment(uv.getX(i),uv.getY(i));mask[i]=r;counts[r]++;}
 for(let i=0;i<ix.count;i+=3){const a=mask[ix.getX(i)],b=mask[ix.getX(i+1)],c=mask[ix.getX(i+2)];if(a!==b||b!==c)throw Error("HOLD R26 mixed native material");faces[a]++;}
 if(counts.join(",")!=="8125,768,212,135"||faces.join(",")!=="3530,1045,358,217")throw Error("HOLD R26 exact UV partition");
 const g=src.clone(),col=g.getAttribute("color"),changed=[0,0,0,0],params=palette[variant],teamTint=teamPalette(team);
 for(let i=0;i<p.count;i++){
  const r=mask[i];if(!r)continue;
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i),w=Math.abs(x),orig=[srcC.getX(i),srcC.getY(i),srcC.getZ(i)];
  if(!orig.every(v=>Number.isFinite(v)&&v>=0&&v<=1)){g.dispose();throw Error("HOLD R26 original tint range");}
  const dirt=.95+.035*Math.sin(x*22+y*13+z*9),fold=.94+.06*Math.sin(x*21+y*16+z*9);
  let rgb=orig.slice();
  if(r===1){
   // Mid-torso working garment with subtly different dyed sleeves/panels
   // surrounding a flax bib. Broad low-frequency color visible from RTS view.
   // Native R20 faction hems/collars still override the non-faction pigment.
   const bib=(1-smooth(.105,.205,w))*smooth(.83,.99,y)*(1-smooth(1.16,1.27,y));
   const side=smooth(.13,.26,w)*smooth(.85,1.06,y);
   const cuff=smooth(.35,.46,w)*smooth(.90,1.00,y);
   const collar=(1-smooth(.12,.22,w))*smooth(1.31,1.425,y);
   const hem=(1-smooth(.66,.79,y))*(1-smooth(.29,.36,w));
   const faction=Math.max(cuff,collar,hem);
   for(let k=0;k<3;k++){
    const natural=lerp(params.shirt[k],.98,bib*.8);
    const tailored=orig[k]*natural*(1-side*.07)*fold*dirt;
    rgb[k]=lerp(tailored,lerp(orig[k],teamTint[k],.12),faction);
   }
  }else if(r===2){for(let k=0;k<3;k++)rgb[k]=orig[k]*params.pants[k]*dirt;}
  else{for(let k=0;k<3;k++)rgb[k]=orig[k]*params.gaiters[k]*dirt;}
  rgb=rgb.map(v=>clamp(v));
  if(rgb.some((v,k)=>Math.abs(v-orig[k])>1e-6))changed[r]++;
  col.setXYZ(i,...rgb);
 }
 col.needsUpdate=true;
 if(changed[0]||changed.slice(1).some((n,i)=>n!==counts[i+1])){g.dispose();throw Error("HOLD R26 incomplete native garment");}
 return {geometry:g,counts,faceCounts:faces,changed};
}
export function applyR26NaturalWardrobe(root,key,sha,id){
 if(!Object.hasOwn(PINS,key)||PINS[key]!==sha)return null;
 const team=Number(key.at(-1)),variant=workWardrobeVariant(id),matches=[];
 if(variant===null||!root.getObjectByName("ReusableRole_worker_"+team))return {status:"HOLD_R26_NATIVE_WORKER_ID",added_draws:0};
 root.traverse(o=>{if(o.isSkinnedMesh&&o.geometry.getAttribute("position")?.count===9240&&!Array.isArray(o.material)&&o.material?.name==="Mobile single PBR atlas")matches.push(o);});
 const mesh=matches[0],m=mesh?.material;
 if(matches.length!==1||!mesh.skeleton?.bones?.length||!m?.vertexColors||!m.map?.isTexture||!m.normalMap?.isTexture||!m.roughnessMap?.isTexture||!m.metalnessMap?.isTexture)return {status:"HOLD_R26_NATIVE_WORKER_BODY_PBR",added_draws:0};
 let variants=cache.get(mesh.geometry);if(!variants){variants=new Map();cache.set(mesh.geometry,variants);}
 const key2=team+":"+variant;
 let row=variants.get(key2);
 if(!row){try{row=makeWorkwardrobe(mesh.geometry,team,variant);}catch(e){return {status:"HOLD_R26_NATIVE_WORKER_GARMENT",reason:String(e.message),added_draws:0};}variants.set(key2,row);own.add(row.geometry);}
 mesh.geometry=row.geometry;
 return {status:"ACTUAL_R26_NATIVE_WORKER_DYED_WARDROBE",actor_id:id,team,variant,
  garment_style:["natural flax and slate breeches","sage work tunic with flax bib and cool wool breeches","walnut working tunic with flax bib and worn earth breeches"][variant],
  native_garment_vertices:row.counts.slice(1),native_garment_triangles:row.faceCounts.slice(1),untouched_non_garment_vertices:row.counts[0],changed_garment_vertices:row.changed.slice(1),
  native_faction_bound_collars_and_cuffs:true,shared_variant_geometry:true,original_native_skin_weight_indices_and_atlas_unchanged:true,
  source_body_pose_bone_scale_and_clips_unchanged:true,added_draws:0,simulation_mutated:false};
}
export function disposeR26NaturalWardrobe(){for(const g of own)g.dispose();own.clear();}
'''

def transform_atelier(s):
 # Long archer cloak gets a broad woven ochre spine motif and contrasting
 # dyed side panels, without changing its silhouette or rig. Spearman
 # mantle retains central deep wool contrasting with existing plates.
 s=once(s,'const col=tailor&&panel?(spear?p.deep:archerShadow):c;', '''const t=i/segments,foldStripe=Math.abs(t-.5)<.075,outerStripe=Math.abs(Math.abs(t-.5)-.23)<.052;
   const col=tailor?(spear?(panel?p.deep:c):(foldStripe?p.trim:outerStripe?archerShadow:panel?archerShadow:c)):c;''')
 s=once(s,'extent,r25Visual:{','extent,r26Tailor:{status:"ACTUAL_R26_WOVEN_MANTLE_CREST",role,team,original_mantle_envelope:true,original_source_pose_and_geometry_unchanged:true,additional_draws:0,contrast_back_panel:role!=="worker",archer_woven_spine_ochre_and_bound_side_panels:role==="bow"},r25Visual:{')
 return s
def transform_scene(s):
 s=once(s,'import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r25.mjs";','import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r26.mjs";\nimport {applyR26NaturalWardrobe,disposeR26NaturalWardrobe} from "./compatibility-native-workwardrobe-r26.mjs";')
 s=once(s,'actualR25RoleReadability:dressed.r25Visual??null,atelier:','actualR25RoleReadability:dressed.r25Visual??null,actualR26WovenMantle:dressed.r26Tailor??null,atelier:')
 s=once(s,'if(r23Wardrobe)node.userData.actualR23Wardrobe=r23Wardrobe;', 'if(r23Wardrobe)node.userData.actualR23Wardrobe=r23Wardrobe;\n  const r26Wardrobe=applyR26NaturalWardrobe(node,t.row.key,t.row.sha256,a?.id);if(r26Wardrobe)node.userData.actualR26Wardrobe=r26Wardrobe;')
 s=once(s,'...(row.node.userData.actualR23Wardrobe?{actualR23Wardrobe:row.node.userData.actualR23Wardrobe}:{}),','...(row.node.userData.actualR23Wardrobe?{actualR23Wardrobe:row.node.userData.actualR23Wardrobe}:{}),...(row.node.userData.actualR26Wardrobe?{actualR26Wardrobe:row.node.userData.actualR26Wardrobe}:{}),')
 s=once(s,'disposeR20NativeWorkwear();','disposeR26NaturalWardrobe();disposeR20NativeWorkwear();')
 return s
def overlay(p):
 d=Path(p)/"runtime"
 return {"runtime/compatibility-role-atelier-r26.mjs":transform_atelier((d/"compatibility-role-atelier-r25.mjs").read_text()).encode(),"runtime/compatibility-native-workwardrobe-r26.mjs":MODULE.encode()}
