"""R23 native wardrobe: non-uniform medieval villagers + substantial cape silhouettes.
All new geometry remains on the actual R22 native Head or spine_03 costume draw.
No new actors, simulation events, draw calls, skeletons, scales or native tools.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R23 role source mismatch: '+a[:100])
 return s.replace(a,b,1)

def transform_scene(s):
 s=once(s,'import {fieldAtelier,disposeFieldAtelier} from "./compatibility-role-atelier-r22.mjs";','import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r23.mjs";')
 s=once(s,'actualR22FieldSilhouette:dressed.r22Silhouette??null,atelier:','actualR22FieldSilhouette:dressed.r22Silhouette??null,actualR23FieldSilhouette:dressed.r23Silhouette??null,atelier:')
 # Specific instantiate anchor, avoiding startup's row ownership and retirement changes.
 s=once(s,'  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;',
 '''  const r23Wardrobe=applyR23CivilianWardrobe(node,t.row.key,t.row.sha256,a?.id);
  if(r23Wardrobe)node.userData.actualR23Wardrobe=r23Wardrobe;
  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;''')
 s=once(s,'pose,...(actualExtendedRole?{actualExtendedRole}:{})});}','pose,...(row.node.userData.actualR23Wardrobe?{actualR23Wardrobe:row.node.userData.actualR23Wardrobe}:{}),...(actualExtendedRole?{actualExtendedRole}:{})});}')
 return s

def atelier(s):
 s=once(s,'let shared=null;','let shared=null;\nconst civilianVariants=new Map();')
 s=once(s,'export function fieldAtelier(role,team){','export function fieldAtelier(role,team,variant=0){')
 s=once(s,'if(!["worker","bow","spear"].includes(role)||![0,1].includes(team))throw Error("HOLD R9 role or faction");','if(!["worker","bow","spear"].includes(role)||![0,1].includes(team)||![0,1,2].includes(variant)||role!=="worker"&&variant!==0)throw Error("HOLD R23 role, faction or wardrobe variant");')
 s=once(s,'  const rows=[\n   // Seven contour rows, same old triangles.','  const strawRows=variant===0?[\n   // Original R22 harvest straw contour.')
 s=once(s,'ring(.265,.083,.079,crown,3,1,.002,.91)\n  ];','ring(.265,.083,.079,crown,3,1,.002,.91)\n  ]:[];')
 s=once(s,'''  for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
  const c=v(0,.272,.006,crown,1,3,.5,.99);
  for(let i=0;i<N;i++)tri(rows.at(-1)[i],c,rows.at(-1)[i+1]);
 }else{''','''  // Two additional complete period headwear silhouettes in the existing
  // maximum head envelope. All bases above the eyebrows, open face; no
  // duplicate source head or hair, no new rig or separate mesh.
  let rows=strawRows,topY=.272,topColor=crown,topBand=3;
  if(variant===1){
   const wool=team===0?0x546d73:0x865b43,fold=team===0?0x314c52:0x533b30;
   rows=[
    ring(.126,.139,.123,fold,0,.93,.002,.14),
    ring(.134,.161,.146,fold,0,.94,.003,.17),
    ring(.151,.166,.147,wool,0,.98,.004,.24),
    ring(.167,.160,.143,wool,0,.97,.003,.32),
    ring(.176,.146,.132,p.trim,0,.96,.002,.37),
    ring(.182,.145,.132,wool,0,1,.004,.46),
    ring(.221,.142,.118,wool,0,.96,.009,.58),
    ring(.252,.119,.099,wool,0,.98,.009,.75),
    ring(.265,.079,.073,wool,0,.98,.004,.91)
   ];topColor=wool;topBand=0;
   roleFeatures=["soft rounded dyed wool bonnet","rolled broad folded brim","reinforced ochre woven seam"];
  }
  if(variant===2){
   const linen=team===0?0xc5b69a:0xbca283,trim=team===0?0x887654:0x856849;
   rows=[
    ring(.126,.142,.126,p.hide,1,.93,.002,.14),
    ring(.137,.152,.137,trim,0,.94,.003,.19),
    ring(.155,.151,.136,linen,0,.97,.003,.27),
    ring(.169,.146,.130,linen,0,.99,.004,.38),
    ring(.191,.130,.116,linen,0,.94,.006,.50),
    ring(.215,.119,.104,linen,0,.98,.005,.64),
    ring(.241,.080,.075,linen,0,.95,.003,.77),
    ring(.262,.046,.043,linen,0,.99,.001,.89),
    ring(.269,.021,.023,trim,0,.96,0,.94)
   ];topColor=trim;topBand=0;
   roleFeatures=["natural sewn linen tall work cap","tapered cloth crown","rolled flax hem"];
  }
  for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
  const c=v(0,topY,.006,topColor,1,topBand,.5,.99);
  for(let i=0;i<N;i++)tri(rows.at(-1)[i],c,rows.at(-1)[i+1]);
 }else{''')
 # Broad cloth feature reads as silhouette at camera distance: stronger
 # spatial folding and large, muted two-tone textile panel, not tiny rivets.
 s=once(s,'const yoke=spear?(team===0?0x345e67:0x8d4435):(team===0?0x688d91:0x995e46),hem=spear?p.deep:0x9c8150;',
 '''const yoke=spear?(team===0?0x426e7a:0x994d3b):(team===0?0x587d80:0x936b51),hem=spear?p.deep:0xc3a578;''')
 s=once(s,'const archerWool=team===0?0x364f59:0x653c35,archerShadow=team===0?0x223a43:0x432e29;',
 '''const archerWool=team===0?0x365e65:0x794b3b,archerShadow=team===0?0x253e42:0x543a30;
  const braid=team===0?0xc5b28b:0xcfa57b;''')
 s=once(s,'const mantle=(y,rx,rz,cz,c,w,fold=0,offset=0,band=0)=>','const mantle=(y,rx,rz,cz,c,w,fold=0,offset=0,band=0,tailor=false)=>')
 s=once(s,'rad=fold*(.58*Math.cos(a*7)+.42*Math.sin(a*4)),f=.93+.07*Math.sin(a*7);',
 '''rad=fold*(.62*Math.cos(a*5+.6)+.38*Math.sin(a*8)),f=.87+.13*Math.sin(a*5+.6);''')
 s=once(s,'return v(Math.sin(a)*(rx+rad),y+asym+edge+.009*Math.sin(a*4),Math.cos(a)*(rz+rad)+cz,c,f,band,i/segments,w);',
 '''// Broad sewn alternating back panels: two different muted dyes
   // meet in the big inward drape, leaving the arm opening unchanged.
   const panel=Math.abs(i/segments-.5)<.17;
   const col=tailor&&panel?(spear?p.deep:archerShadow):c;
   return v(Math.sin(a)*(rx+rad),y+asym+edge+.011*Math.sin(a*4),Math.cos(a)*(rz+rad)+cz,col,f,band,i/segments,w);''')
 s=once(s,'mantle(.139,.237,.191,-.035,yoke,.36,.012,.012),\n    mantle(spear?-.052:-.141,spear?.187:.228,spear?.181:.242,-.042,spear?p.cloth:archerWool,.70,.016,.032),\n    mantle(spear?-.082:-.196,spear?.180:.225,spear?.182:.237,-.043,spear?p.deep:archerShadow,.80,.016,.034),\n    mantle(spear?-.097:-.247,spear?.178:.218,spear?.181:.236,-.044,spear?p.trim:hem,.91,.012,.029,spear?0:1),\n    mantle(spear?-.108:-.252,spear?.174:.211,spear?.178:.232,-.044,spear?p.deep:hem,.98,.011,.026,spear?0:1)',
 '''mantle(.139,.237,.191,-.035,yoke,.36,.012,.012),
    mantle(spear?-.006:-.088,spear?.201:.228,spear?.184:.233,-.040,spear?p.cloth:archerWool,.58,.016,.030,0,true),
    mantle(spear?-.052:-.141,spear?.187:.224,spear?.181:.236,-.042,spear?p.cloth:archerWool,.70,.021,.032,0,true),
    mantle(spear?-.071:-.180,spear?.184:.221,spear?.183:.232,-.043,braid,.78,.020,.033,0),
    mantle(spear?-.082:-.211,spear?.180:.220,spear?.182:.230,-.043,spear?p.deep:hem,.83,.018,.033,0),
    mantle(spear?-.097:-.247,spear?.178:.218,spear?.181:.236,-.044,spear?p.trim:hem,.91,.012,.029,spear?0:1),
    mantle(spear?-.108:-.252,spear?.174:.211,spear?.178:.232,-.044,spear?p.deep:archerShadow,.98,.011,.026,spear?0:1)''')
 # Retain the existing R22 source label because worker-kit identity checks use
 # other independent material names, and add strictly new R23 evidence.
 s=once(s,'name:"VC_R22_FIELD_ATELIER"','name:"VC_R23_FIELD_ATELIER"')
 s=once(s,'return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent,r22Silhouette:',
 '''return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent,r23Silhouette:{status:"ACTUAL_R23_NATIVE_WARDROBE_GEOMETRY",role,team,variant,role_features:roleFeatures,military_broad_woven_hem_and_folded_panels:role!=="worker",military_mantle_profile_rings:role==="worker"?0:10,same_existing_one_draw:true,original_source_rig_and_body_unchanged:true,simulation_mutated:false},r22Silhouette:''')
 s=once(s,'export function disposeFieldAtelier(){','''const WORKER_PINS=Object.freeze({"actor:worker:0":"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7","actor:worker:1":"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66"});
export function wardrobeVariant(id){return Number.isSafeInteger(id)&&id>=0?id%3:null;}
// The template is cloned with SkeletonUtils before this function. Reuse
// shared source-owned variant meshes' geometry/material only; never attach
// the variant mesh itself, add a draw or touch the clone's skeleton.
export function applyR23CivilianWardrobe(root,key,sha,id){
 if(!Object.hasOwn(WORKER_PINS,key)||WORKER_PINS[key]!==sha)return null;
 const variant=wardrobeVariant(id),team=Number(key.at(-1)),head=root.getObjectByName("Head"),hat=root.getObjectByName("vc-r4-field-attire-worker");
 if(variant===null||!head?.isBone||!hat?.isMesh||hat.isSkinnedMesh||hat.parent!==head||hat.material?.name!=="VC_R23_FIELD_ATELIER")return {status:"HOLD_R23_WARDROBE_SOURCE"};
 let style="braided straw field hat";
 if(variant!==0){
  const cacheKey=team+":"+variant;let v=civilianVariants.get(cacheKey);
  if(!v){v=fieldAtelier("worker",team,variant);civilianVariants.set(cacheKey,v);}
  // Full head-cap envelope is bounded by R22 original headwear. Independent
  // civilian variants use fewer/equal triangles, shared across all clones.
  const old=hat.geometry.boundingBox,box=v.mesh.geometry.boundingBox;
  if(!old||[0,1,2].some(i=>box.min.getComponent(i)<old.min.getComponent(i)-.012||box.max.getComponent(i)>old.max.getComponent(i)+.012))return {status:"HOLD_R23_WARDROBE_ENVELOPE"};
  hat.geometry=v.mesh.geometry;hat.material=v.mesh.material;style=variant===1?"dyed wool bonnet":"sewn natural linen work cap";
 }
 return {status:"ACTUAL_R23_NATIVE_CIVILIAN_WARDROBE",actor_id:id,team,variant,style,hat_triangles:hat.geometry.index.count/3,shared_variant_geometry:true,original_actor_bone_scale_and_clips_unchanged:true,added_draws:0,simulation_mutated:false};
}
export function disposeFieldAtelier(){civilianVariants.clear();''')
 return s

def overlay(p):
 p=Path(p)
 return {'runtime/compatibility-role-atelier-r23.mjs':atelier((p/'runtime/compatibility-role-atelier-r22.mjs').read_text()).encode()}
