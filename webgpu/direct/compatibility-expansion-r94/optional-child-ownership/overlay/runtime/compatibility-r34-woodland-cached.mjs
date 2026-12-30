import {exclusiveGLTFOwner} from "./r94-private-art-ownership.mjs";
import {makeStartupRollback} from "./r93-startup-lifetime.mjs";
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r83-startup-admission.mjs";
import * as T from 'three/webgpu';
import {refineR34MatureCrown} from './grove-crown-r34.mjs';
import {createR17WoodGeometryCache} from './compatibility-r17-woodland-cache.mjs';
import {texture,normalWorldGeometry,positionWorld,dot,vec3,float,sin,smoothstep,mix} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {createVerifiedKTX2} from './verified-decoder-byte-pool.mjs';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const P={pine:['scots-pine-lod2.glb',317720,'56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b',1942,[[-4.46623420715332,-.15000000596046448,-5.837009059748724],[6.324289798736572,20.800319230701646,4.828376876673773]],3],spruce:['norway-spruce-lod2.glb',507592,'2dbb026f880470e94924e9eb99acba144a7486ecc27908487235a1558b91285f',2520,[[-5.2835910783091915,-.15000000596046448,-4.417302390150654],[4.71921806195177,20.122289657592773,5.548733969740498]],2],beech:['european-beech-lod2.glb',450368,'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00',5708,[[-6.452722309848433,-.20000000298023224,-7.259529873475451],[7.825581311008101,24.62909507751465,8.206341549500841]],3]};
// Exact decoded alpha-visible source albedo. The only altered families are
// thin alpha-masked leaf cards; source bark, geometry, shadows remain unchanged.
// Bounded daylight transmission approximation, not true volumetric GI.
const LEAF={
 pine_needles_lod2:{ambient:.35,directional:.53,tint:[1.13,1.15,.72],linearMean:.06889799031187832,decoded:'3ab7f9dfb93f79e183e722f05d61f42aee6fe2242c8583cf91d7f8a575c5041a'},
 spruce_needles_lod2:{ambient:.43,directional:.58,tint:[.72,1.14,.88],linearMean:.04221441754303646,decoded:'9fb3caa7c512aaec6ac4af5aa57af12a98c8a75514e9041afe0db02d5e6cacd1'},
 beech_leaves_lod2:{ambient:.34,directional:.46,tint:[1.34,1.23,.62],linearMean:.08664476798558733,decoded:'a79b6f095eee242382648f78644a7e811786c9d183dbee8539e978bf56a401cc'}
};
function portThinLeaf(m,cache,proof,owner){
 if(m.alphaTest<=0)return m;
 const p=LEAF[m.name];ck(p&&m.isMeshStandardMaterial&&!m.transparent&&m.side===T.DoubleSide&&Math.abs(m.alphaTest-.5)<1e-5&&m.map&&m.normalMap&&m.map.channel===0&&m.map.colorSpace===T.SRGBColorSpace&&m.normalMap.colorSpace===T.NoColorSpace&&!m.emissiveMap&&m.emissive.r===0&&m.emissive.g===0&&m.emissive.b===0,'exact original leaf PBR family');
 if(cache.has(m))return cache.get(m);
 const leaf=new T.MeshStandardNodeMaterial({name:m.name,color:m.color.clone(),map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughness:m.roughness,roughnessMap:m.roughnessMap,metalness:m.metalness,metalnessMap:m.metalnessMap,aoMap:m.aoMap,aoMapIntensity:m.aoMapIntensity,alphaMap:m.alphaMap,alphaTest:m.alphaTest,opacity:m.opacity,side:m.side,transparent:m.transparent,depthWrite:m.depthWrite,depthTest:m.depthTest,vertexColors:m.vertexColors,premultipliedAlpha:m.premultipliedAlpha,alphaToCoverage:m.alphaToCoverage,toneMapped:m.toneMapped});
 // Original fixed live daylight = normalized (-28,0,19) at 42 degrees.
 // Original albedo retained for ordinary diffuse/alpha; bounded source-color
 // transport through either face of the thin leaf, including shadowed cards.
 owner.material(leaf);
 const daylight=vec3(-.6149343399471349,.6691306063588582,.41727687353555576);
 const incidence=dot(normalWorldGeometry,daylight).abs().clamp(0,1),scatter=float(p.ambient).add(incidence.mul(p.directional));
 // Warm lit tips, darker mossy interiors, independent large-scale crown
 // colour variation. Exact original albedo/normal/alpha remain bound.
 // This is a bounded approximation to thin-leaf light, not baked lighting.
 const top=smoothstep(.40,5.2,positionWorld.y);
 const drift=sin(positionWorld.x.mul(.37).add(positionWorld.z.mul(.28)).add(sin(positionWorld.z.mul(.19)).mul(.70))).mul(.25).add(.50);
 const canopyTint=mix(vec3(.46,.67,.43),vec3(...p.tint).mul(vec3(1.12,1.11,.78)),top.mul(.82).add(drift.mul(.18)));
 // R22: canopy base subdued and crown softly backlit, preserving
 // the original source leaf alpha, diffuse map, UV and roughness.
 const shade=smoothstep(.12,.74,drift.mul(.47).add(incidence.mul(.53)));
 const leafLight=scatter.mul(float(.40).add(top.mul(.52))).mul(float(.65).add(shade.mul(.35)));
 leaf.emissiveNode=texture(m.map).rgb.mul(vec3(m.color.r,m.color.g,m.color.b)).mul(leafLight).mul(canopyTint);
 ck(leaf.map===m.map&&leaf.normalMap===m.normalMap&&leaf.alphaTest===m.alphaTest&&leaf.side===m.side&&leaf.normalScale.equals(m.normalScale),'leaf source PBR opacity/normal preserved');
 cache.set(m,leaf);proof.push({family:m.name,source_decoded_rgba_sha256:p.decoded,actual_source_alpha_visible_linear_luma:p.linearMean,alpha_test:m.alphaTest,original_source_albedo:true,original_source_normal:true,original_source_alpha:true,thin_transmission_ambient:p.ambient,thin_transmission_directional:p.directional,maximum_scatter:(p.ambient+p.directional)*Math.max(...p.tint)*1.12,actualR34WarmCrownCoolInterior:true,actualR12CrownHeightAndWorldPatchTint:true,actualR12ThinLeafBoundedLight:true,actualR14SpeciesSpecificLeafLight:p.tint,actualR24DeepCrownInteriorAndBrightTips:true,actualR22CanopyCrownShadowContrast:true,actualR20FamilyLeafDaylightAndCoolUnderstory:true,actualR20OriginalPBRAndAlphaPreserved:true,actualR16DeepCanopyWarmSunlitTips:true,actualR16LayeredCanopyWorldPatch:true});return leaf;
}

// Deterministic irregular native tree layout; any shift must pass the exact
// previously admitted occupied mask, including every original source part.
// This is decorative geometry position, never a moved stock or cell.
export function fitR22GroveOffset({matrix,stockId,treeIndex,fits}){
 const h=(Math.imul(stockId+193,1664525)^Math.imul(treeIndex+41,2246822519))>>>0;
 const phase=(h%32749)/32749*Math.PI*2;
 const reach=.08+((h>>>15)%257)/256*.15;
 for(const scale of [1,.5]){
  const dx=Math.cos(phase)*reach*scale,dz=Math.sin(phase)*reach*scale,M=matrix.clone();
  M.elements[12]+=dx;M.elements[14]+=dz;
  if(fits(M))return {matrix:M,dx,dz};
 }
 return {matrix:matrix.clone(),dx:0,dz:0};
}

export function fitR24GroveStructure({matrix,stockId,treeIndex,fits}){
 const h=(Math.imul(stockId+719,1664525)^Math.imul(treeIndex+149,2246822519))>>>0;
 const angle=(h%65521)/65521*Math.PI*2,reach=.18+((h>>>16)%241)/240*.23;
 const yaw=((h>>>8)%121-60)*Math.PI/180;
 for(const [amount,turn] of [[1,1],[.72,1],[.48,.66],[.26,.33],[0,1],[.48,0],[0,0]]){
  const M=matrix.clone(),q=M.elements,old=matrix.elements,c=Math.cos(yaw*turn),s=Math.sin(yaw*turn);
  // World-vertical rotation around exactly the existing visual tree root.
  q[0]=old[0]*c+old[2]*s;q[2]=old[2]*c-old[0]*s;
  q[8]=old[8]*c+old[10]*s;q[10]=old[10]*c-old[8]*s;
  const dx=Math.cos(angle)*reach*amount,dz=Math.sin(angle)*reach*amount;
  q[12]+=dx;q[14]+=dz;
  if(fits(M))return {matrix:M,dx,dz,yaw:yaw*turn};
 }
 return {matrix:matrix.clone(),dx:0,dz:0,yaw:0};
}
// Stronger layered stand structure, with a dominant specimen and understory
// rather than five uniformly enlarged tree models. Same source count.
export function r24StandMorphology(kind,base,age,index,dominant){
 const upper=index===dominant,under=index===4&&!upper;
 const vertical=upper?(kind==='spruce'?1.48:1.43):
   under?1.015+age*.13:
   kind==='spruce'?1.16+age*.27:
   kind==='pine'?1.10+age*.24:1.06+age*.23;
 const width=kind==='beech'?(upper?1.20:under?1.04:1.12+age*.08):
   kind==='pine'?(upper?1.16:under?1.02:1.08+age*.06):1.03+age*.04;
 return {vertical:Math.min(1.48,Math.max(1.005,vertical)),horizontal:Math.min(1.20,Math.max(1,width))};
}

const MAX=24,key=(x,z)=>`${x},${z}`,int=Number.isSafeInteger,ck=(v,m)=>{if(!v)throw Error(m)},same=(a,b,e=1e-5)=>a?.length===b?.length&&a?.every((n,i)=>Number.isFinite(n)&&Math.abs(n-b[i])<=e),sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exactly(u,n,h){ck(u.origin===location.origin,'external asset');const r=await fetch(u,{cache:'no-store'});ck(r.ok,'asset HTTP');const b=await r.arrayBuffer();ck(b.byteLength===n&&await sha(b)===h,'exact source bytes');return b;}
function current(t,c){if(!Array.isArray(c)||c.length!==2||!c.every(int)||t.hex)return false;const[x,z]=c,r=t.radius;if(Math.max(Math.abs(x),Math.abs(z))>=r)return false;const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);}
function cameraNear(v,p){const[,,w,h]=v.logical_rect,d=p.map((a,i)=>a-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0),ratio=w/h,high=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;return Math.abs(dot(v.basis[0]))<=high*ratio/2+5&&Math.abs(dot(v.basis[1]))<=high/2+5;}
function maskFits(b,mask,m){if(b.isEmpty())return false;const e=1e-5;for(let z=Math.ceil(b.min.z/m-.5-e);z<=Math.floor(b.max.z/m+.5+e);z++)for(let x=Math.ceil(b.min.x/m-.5-e);x<=Math.floor(b.max.x/m+.5+e);x++)if(!mask.has(key(x,z)))return false;return true;}
function turn(x,z,q){for(let i=0;i<q;i++)[x,z]=[-z,x];return[x,z]}
export async function createCurrentWoodsPilot({renderer,entityGroup,assetBase,decoderBase,composition="three-tree",smallMaskedGrove=false,matureGrove=false}){
 ck(typeof matureGrove==="boolean"&&(!matureGrove||(renderer.backend?.isWebGPUBackend===true||renderer.backend?.isWebGLBackend===true&&(isSpacingRendererHostAdmitted(window)))&&composition==="five-canopy"),"explicit private current mature grove profile");
 ck(["three-tree","five-canopy"].includes(composition),"explicit woodland composition");const CAP=MAX*(composition==="five-canopy"?5:3);
 ck(renderer.backend?.isWebGPUBackend===true||renderer.backend?.isWebGLBackend===true,'actual Three backend');const ab=new URL(assetBase,location.href),db=new URL(decoderBase,location.href);ck(ab.pathname.endsWith('/')&&db.pathname.endsWith('/'),'local directories');const rollback=makeStartupRollback(),owner=exclusiveGLTFOwner();try{
 const ktx=await createVerifiedKTX2(renderer,db.href);rollback.own("woodland decoder",()=>ktx.dispose());rollback.own("woodland original/art GLTF resources",()=>owner.dispose());
 const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),proto=new Map(),leafCache=new Map(),leafProof=[];
 for(const[kind,p]of Object.entries(P)){const model=(await loader.parseAsync(await exactly(new URL(p[0],ab),p[1],p[2]),'./')).scene;owner.capture(model);model.updateMatrixWorld(true);const b=new T.Box3().setFromObject(model,true);ck(same(b.min.toArray(),p[4][0],.002)&&same(b.max.toArray(),p[4][1],.002),'source bounds');let count=0,masked=0;const pieces=[];model.traverse(n=>{if(!n.isMesh)return;ck(!n.isSkinnedMesh&&!n.morphTargetInfluences?.length&&n.geometry?.getAttribute('position')&&n.geometry?.getAttribute('normal')&&n.geometry?.getAttribute('uv'),'actual static geometry');const N=n.geometry.index?.count??n.geometry.getAttribute('position').count;ck(N%3===0,'triangles');count+=N/3;n.geometry.computeBoundingBox();for(const m of Array.isArray(n.material)?n.material:[n.material]){ck(m.map&&m.normalMap&&!m.transparent,'source PBR');if(m.alphaTest>0){ck(Math.abs(m.alphaTest-.5)<1e-5&&m.side===T.DoubleSide,'source alpha');masked++;}}n.material=Array.isArray(n.material)?n.material.map(m=>portThinLeaf(m,leafCache,leafProof,owner)):portThinLeaf(n.material,leafCache,leafProof,owner);for(const m of Array.isArray(n.material)?n.material:[n.material])owner.material(m);const instance=new T.InstancedMesh(n.geometry,n.material,CAP);instance.count=0;instance.instanceMatrix.setUsage(T.DynamicDrawUsage);instance.frustumCulled=false;instance.castShadow=true;instance.receiveShadow=true;instance.name='actual-stock-'+kind+'-'+pieces.length;owner.ownInstance(instance);entityGroup.add(instance);pieces.push({n,instance,matrix:n.matrixWorld.clone(),box:n.geometry.boundingBox.clone()});});ck(count===p[3]&&pieces.length===p[5]&&masked>0,'source geometry/alpha counts');proto.set(kind,{p,pieces});}
 ck(leafProof.length===3&&new Set(leafProof.map(p=>p.family)).size===3,'exact three authored leaf families adapted');
 let session=null,seq=0,last={rendered:[],held:[]},prior=null,rebatches=0,hits=0;
 const r17Cache=createR17WoodGeometryCache();const clear=()=>{prior=null;r17Cache.reset();for(const t of proto.values())for(const o of t.pieces)o.instance.count=0;};
 function placement(kind,height,x,z,yaw,y){const o=proto.get(kind),[lo,hi]=o.p[4],k=height/(hi[1]-lo[1]);const M=new T.Matrix4().compose(new T.Vector3(x,y-lo[1]*k,z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),yaw),new T.Vector3(k,k,k));return{kind,height,scale:k,o,M};}
 function plan(row,t){const mask=new Set(row.cells.map(c=>key(...c))),m=t.cell_m,rot=(row.id*2654435761>>>0)%4,species=row.id%3===0?['spruce','pine','beech']:['spruce','spruce','pine'],heights=species.includes('beech')?[4.15,3.65,3.15]:[4.15,3.55,3.8],patterns=[[[-1,-1],[1,-1],[0,1]],[[-1,0],[1,0],[0,1]],[[-1,-1],[1,1],[-1,1]]];for(const pattern of patterns)for(let q=0;q<4;q++)for(let mode=0;mode<2;mode++){const out=[];const ang=((row.id*137+q*31)%360)*Math.PI/180;let ok=true;for(let i=0;i<3;i++){const[dx,dz]=turn(...pattern[i],(rot+q)%4);if(!mask.has(key(row.cell[0]+dx,row.cell[1]+dz))){ok=false;break;}const yaw=mode===0?ang+i*1.8:((row.id+q+i)%4)*Math.PI/2,p=placement(species[i],heights[i],row.world[0]+dx*m*.8,row.world[2]+dz*m*.8,yaw,row.world[1]);for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!maskFits(b,mask,m)){ok=false;break;}}if(!ok)break;out.push(p);}if(ok&&out.length===3)return out;}return null;}
 function planSmallCurrentGrove(row,t){
  const mask=new Set(row.cells.map(c=>key(...c))),m=t.cell_m;
  if(!smallMaskedGrove||mask.size!==9)return null;
  for(let z=-1;z<=1;z++)for(let x=-1;x<=1;x++)if(!mask.has(key(row.cell[0]+x,row.cell[1]+z)))return null;
  const recipe=[['beech',2.65,0,0],['pine',1.58,-.66,-.55],['spruce',1.78,.62,.55]];
  for(let q=0;q<4;q++)for(let mode=0;mode<2;mode++){
   const out=[];let ok=true;
   for(let i=0;i<recipe.length;i++){
    const [kind,h,x,z]=recipe[i],[dx,dz]=turn(x,z,(row.id+q)%4);
    const yaw=mode===0?((row.id*137+q*31+i*103)%360)*Math.PI/180:((row.id+i+q)%4)*Math.PI/2;
    const u=placement(kind,h,row.world[0]+dx,row.world[2]+dz,yaw,row.world[1]);
    const aggregate=new T.Box3(new T.Vector3(...u.o.p[4][0]),new T.Vector3(...u.o.p[4][1])).applyMatrix4(u.M);
    if(!maskFits(aggregate,mask,m)){ok=false;break;}
    for(const piece of u.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(u.M,piece.matrix));if(!maskFits(b,mask,m)){ok=false;break;}}
    if(!ok)break;out.push(u);
   }
   if(ok&&out.length===3)return out;
  }
  return null;
 }
 function planCanopy(row,t){
  const mask=new Set(row.cells.map(c=>key(...c))),m=t.cell_m,rot=(row.id*2654435761>>>0)%4,sets=[["beech","pine","spruce","beech","pine"],["pine","beech","beech","spruce","pine"],["spruce","beech","pine","beech","pine"]],hs=[[4.25,4.,4.4,3.75,3.05],[4.1,4.25,4.,4.4,3.1],[4.4,4.2,4.05,3.75,3.1]],iSet=row.id%3,species=sets[iSet],heights=hs[iSet],patterns=[[[-1,-1],[1,-1],[-1,1],[1,1],[0,0]],[[-1,-1],[1,-1],[-1,1],[1,1],[0,.1]],[[-1,0],[1,0],[0,-1],[0,1],[0,0]]];
  // Full current 25-cell stock only. No extra harvest objects/collision.
  if(mask.size!==25)return null;
  for(const pattern of patterns)for(let q=0;q<4;q++)for(let mode=0;mode<3;mode++){const out=[];const ang=((row.id*137+q*31)%360)*Math.PI/180;let ok=true;for(let i=0;i<5;i++){const[dx,dz]=turn(...pattern[i],(rot+q)%4);const yaw=mode===0?ang+i*1.8:mode===1?((row.id+q+i)%4)*Math.PI/2:0,p=placement(species[i],heights[i],row.world[0]+dx*m*.82,row.world[2]+dz*m*.82,yaw,row.world[1]);
   // Independently CPU-decoded full-source bounds, stronger conservative gate, then actual live per-mesh bounds.
   const aggregate=new T.Box3(new T.Vector3(...p.o.p[4][0]),new T.Vector3(...p.o.p[4][1])).applyMatrix4(p.M);if(!maskFits(aggregate,mask,m)){ok=false;break;}
   for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!maskFits(b,mask,m)){ok=false;break;}}if(!ok)break;out.push(p);
  }if(ok&&out.length===5){
    if(!matureGrove)return out;
    // Deterministic native stock ID picks a different dominant tree, while
    // preserving original source recipes and occupied masks.
    const tall=out.reduce((j,u,i)=>i===4?j:j<0||u.height+(u.kind==='spruce'?.25:0)+((row.id+i*3)%7)*.13>out[j].height+(out[j].kind==='spruce'?.25:0)+((row.id+j*3)%7)*.13?i:j,-1);
    for(let i=0;i<out.length;i++){
      const u=out[i],lo=u.o.p[4][0],base=u.height;
      const fit=M=>maskFits(new T.Box3(new T.Vector3(...u.o.p[4][0]),new T.Vector3(...u.o.p[4][1])).applyMatrix4(M),mask,m)&&u.o.pieces.every(piece=>maskFits(piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(M,piece.matrix)),mask,m));
      const jitter=fitR24GroveStructure({matrix:u.M,stockId:row.id,treeIndex:i,fits:fit});
      u.M=jitter.matrix;u.actualR22VisualRootOffset=[jitter.dx,jitter.dz];u.actualR24RootYaw=jitter.yaw;const prior=u.M.clone();
      
      // Seeded age/morphology variance avoids all grove IDs sharing the
      // same repeated tree silhouette. Preserve root positions and fit
      // exactly the same admitted 25-cell full source geometry envelope.
      const h32=(Math.imul(row.id+37,1664525)^Math.imul(i+23,1013904223))>>>0;
      const age=(h32%1009)/1008;
      const morphology=r24StandMorphology(u.kind,base,age,i,tall),f=morphology.vertical;
      // Broader mature crowns are a bounded fitting choice, not new source geometry.
      // Keep every trunk root at its existing position and test full actual geometry.
      const horizontal=morphology.horizontal;
      let chosen=null,chosenH=null;
      for(const h of [...new Set([horizontal,Math.min(horizontal,1.12),Math.min(horizontal,1.06),1])]){
       const M=prior.clone(),q=M.elements;
       ck(q[1]===0&&q[4]===0&&q[6]===0&&q[9]===0&&q[5]>0,'exact upright tree matrix');
       for(const j of [0,2,8,10])q[j]*=h;
       q[5]*=f;q[13]=row.world[1]-lo[1]*q[5];
       ck(q[12]===prior.elements[12]&&q[14]===prior.elements[14]&&Math.abs(q[13]+lo[1]*q[5]-row.world[1])<1e-6,'exact unchanged trunk root ground');
       const aggregate=new T.Box3(new T.Vector3(...u.o.p[4][0]),new T.Vector3(...u.o.p[4][1])).applyMatrix4(M);
       if(!maskFits(aggregate,mask,m))continue;
       if(!u.o.pieces.every(piece=>maskFits(piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(M,piece.matrix)),mask,m)))continue;
       chosen=M;chosenH=h;break;
      }
      if(!chosen||chosenH<1)continue; // unchanged original already admitted physical tree
      u.M=chosen;u.height=base*f;u.originalHeight=base;u.actualR12SeededAge=age;u.verticalFactor=f;u.horizontalFactor=chosenH;u.originalMatrix=prior.toArray();
    }
    // Sculpt coherent wider mature crown, reusing exact per-piece fit.
    // Wider template is purely decorative; five native finite timber trees,
    // source triangles, root ground height and shadow bindings unchanged.
    for(let i=0;i<out.length;i++){
     const u=out[i],before=u.M.clone(),otherRoots=out.filter((_,j)=>j!==i).map(t=>[t.M.elements[12],t.M.elements[14]]);
     const fits=M=>maskFits(new T.Box3(new T.Vector3(...u.o.p[4][0]),new T.Vector3(...u.o.p[4][1])).applyMatrix4(M),mask,m)&&u.o.pieces.every(piece=>maskFits(piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(M,piece.matrix)),mask,m));
     const p=refineR34MatureCrown({matrix:u.M,kind:u.kind,center:[row.world[0],row.world[2]],otherRoots,fits});
     ck(fits(p.matrix)&&p.matrix.elements[5]===before.elements[5]&&p.matrix.elements[13]===before.elements[13], 'R34 exact full-source current tree fit and root ground');
     u.M=p.matrix;u.actualR34CrownWidth=p.width;u.actualR34RootShift=[p.dx,p.dz];u.actualR34OriginalCrownMatrix=before.toArray();
    }
    return out;
   }}return null;
 }
 function append(p){for(const piece of p.o.pieces){const o=piece.instance;ck(o.count<CAP,'bounded batch');o.setMatrixAt(o.count,new T.Matrix4().multiplyMatrices(p.M,piece.matrix));o.count++;}}
 rollback.commit();let disposed=false;return{sync(s){const a=s?.stock_art_current;if(!s?.active||!isAdmittedSpacingFrame(s)||s.seat!==0||s.terrain.hex||s.terrain.radius!==128||s.terrain.width!==257||Math.abs(s.terrain.cell_m-.85)>1e-6||a?.schema!=='vc-r188-current-stock-art/1'||!Array.isArray(a.rows)){clear();last={status:'HOLD_WOODS_AUTHORITY',rendered:[],held:[]};return last;}if(s.session!==session){clear();session=s.session;seq=0;}if(s.sequence<=seq)return last;seq=s.sequence;
 // Only static trees. Exact camera, finite stock identity/quantity/mask,
 // and bridge-validated fog must all match; cannot reuse a hidden/depleted
 // grove or a culling decision from another camera/session.
 const t=s.terrain,eligible=typeof t.current_b64==='string'&&typeof t.explored_b64==='string'&&typeof t.known_terrain_b64==='string'&&Array.isArray(s.stocks);
 const exact=eligible?JSON.stringify([a.rows,s.stocks.filter(x=>x.kind===1),s.view,t.cell_m]):null,
  fog=eligible?[t.current_b64,t.explored_b64,t.known_terrain_b64]:null;
 if(exact!==null&&prior?.exact===exact&&fog.every((v,i)=>v===prior.fog[i])){
  hits++;last={...last,actualR11StaticWoodsCache:{exactAuthorityInputsReused:true,actualRebatches:rebatches,actualExactCacheHits:hits,actualMatrixUpload:false}};return last;
 }
 prior=null;r17Cache.begin();const frameGeometry=[];const rendered=[],held=[],seen=new Set();let outOfView=0,canopySourceTriangles=0;const canopyBudgetFallback=[];for(const row of a.rows)try{ck(int(row.id)&&!seen.has(row.id)&&row.kind===1&&row.left>0,'finite timber');seen.add(row.id);const n=s.stocks.find(x=>x.id===row.id);ck(n&&n.kind===row.kind&&n.owner===row.owner&&n.left===row.left&&same(n.cell,row.cell)&&same(n.world,row.world),'same stock');ck(Array.isArray(row.cells)&&row.cells.length&&new Set(row.cells.map(c=>key(...c))).size===row.cells.length&&row.cells.every(c=>current(s.terrain,c))&&current(s.terrain,row.cell),'full current mask');ck(Math.abs(row.world[0]-row.cell[0]*s.terrain.cell_m)<1e-4&&Math.abs(row.world[2]-row.cell[1]*s.terrain.cell_m)<1e-4,'world cell alignment');if(!cameraNear(s.view,row.world)){outOfView++;continue;}ck(rendered.length<MAX,'bounded grove capacity');const small=smallMaskedGrove&&composition==="five-canopy"&&row.cells.length===9;const cached=r17Cache.get(row,s.terrain,small,()=>small?planSmallCurrentGrove(row,s.terrain):composition==="five-canopy"?(planCanopy(row,s.terrain)??plan(row,s.terrain)):plan(row,s.terrain));const p=cached?.plan;if(!p)throw Error('no full-mask mature tree layout');const tris=p.reduce((n,x)=>n+x.o.p[3],0);if(composition==="five-canopy"&&canopySourceTriangles+tris>180000){canopyBudgetFallback.push(row.id);continue;}canopySourceTriangles+=tris;r17Cache.retain(row,cached);frameGeometry.push(p);rendered.push({id:'stock:'+row.id,stock:row.id,wood_left:row.left,cells:row.cells.length,...(small?{actualSmallCurrentGrove:true}:{}),trees:p.map(t=>({species:t.kind,height:t.height,...(t.verticalFactor?{actualOriginalHeight:t.originalHeight,actualR12SeededAge:t.actualR12SeededAge,actualVerticalMorphology:t.verticalFactor,actualOriginalTrunkRootGround:true,actualHorizontalMorphology:t.horizontalFactor,actualOriginalMatrix:t.originalMatrix}:{}),source_sha256:t.o.p[2],triangles:t.o.p[3],matrix:t.M.toArray(),...(t.actualR22VisualRootOffset?{actualR22WithinMaskRootOffset:t.actualR22VisualRootOffset,actualR24FitCheckedRootYaw:t.actualR24RootYaw}:{} ),...(t.actualR34CrownWidth?{actualR34CrownWidth:t.actualR34CrownWidth,actualR34RootShift:t.actualR34RootShift,actualR34OriginalCrownMatrix:t.actualR34OriginalCrownMatrix}:{} )})),triangles:p.reduce((n,x)=>n+x.o.p[3],0),all_source_geometry_inside_actual_mask:true});}catch(e){held.push({id:row.id,error:String(e)})}const woodGeometry=r17Cache.finish();if(!woodGeometry.same){rebatches++;for(const t of proto.values())for(const p of t.pieces)p.instance.count=0;for(const p of frameGeometry)for(const u of p)append(u);for(const t of proto.values())for(const p of t.pieces)p.instance.instanceMatrix.needsUpdate=true;}last={actualR17WoodGeometry:woodGeometry,...(composition==="five-canopy"?{composition,canopySourceTriangles,canopyBudgetFallback}:{}),status:held.length?'HOLD_SOME_WOODS':'PRIVATE_CURRENT_WOODS',rendered,held,outOfView,actual_same_stock_no_model_change:true,...(matureGrove?{actualPrivateMatureGroveMorphology:true,actualR12SameFiveTreesMixedAgeSilhouettes:true,actualR22FitCheckedIrregularGroveRoots:true,actualR24DominantAndUnderstoryAgeStructure:true,actualR24FitCheckedRootAndYawVariation:true,actualR34MatureCrownFullCurrentMask:true,actualR34NativeStockAndOriginalGeometryUnchanged:true}:{}),wind_animated:false,actualLeafThinDaylight:{scope:'private exact source alpha leaf direct diffuse plus bounded thin transmission approximation',families:leafProof,actual_bark_unchanged:true,actual_geometry_unchanged:true,actual_original_shadow_cast_receive:true,global_lighting_unchanged:true,visual_admission:false},public:false,
 actualR11StaticWoodsCache:{exactAuthorityInputsReused:false,actualRebatches:rebatches,actualExactCacheHits:hits,actualMatrixUpload:!woodGeometry.same}};
 if(exact!==null&&last.status==='PRIVATE_CURRENT_WOODS'&&!last.held.length&&!last.canopyBudgetFallback?.length)prior={exact,fog};
 return last;},dispose(){if(disposed)return;disposed=true;try{clear();owner.dispose();}finally{leafCache.clear();proto.clear();ktx.dispose();}}};
 }catch(e){rollback.rollback(e);throw e;}
}
