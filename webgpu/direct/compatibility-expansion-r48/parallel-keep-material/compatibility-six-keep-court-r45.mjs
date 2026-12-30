/** Genuine existing licensed castle compound, admitted only inside the exact
 * current native 6P keep mask. Does not add gameplay entities or terrain. */
export const SIX_KEEP_COURT_PROFILE='r45-existing-vinish-compound-native-hex/1';
export const COMPOUND_PIN=Object.freeze({file:'strongholds/stone-keep-compound.glb',bytes:1446116,sha256:'f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c',triangles:8570,primitives:23});
export const TEVY_KEEP_SHA='8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f';
export const COMPOUND_SCALE=1.6;
const ATTRIBUTION=Object.freeze({creator:'Vinish.Dev',license:'CC BY 4.0',licenseURL:'https://creativecommons.org/licenses/by/4.0/',sourceURL:'https://vinish.dev/free-3d-models/fantasy-game-worlds/castle-courtyard-keep',credits:'assets/ash/notices/art__strongholds__stone-keep-ensemble-credits.txt',changes:'Existing Valley Crown selected/combined licensed geometry; R45 fixed 1.6 uniform visual scale and Stone team banner tint; exact native mask admission.'});
const EPS=1e-5,finite=Number.isFinite,require=(ok,m)=>{if(!ok)throw Error('R45 keep court '+m);};
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>finite(x)&&Math.abs(x-b[i])<=EPS);
const SRC_BOUNDS=[[-1.85800004,0,-1.44836855],[1.85800004,3.26119995,1.74720001]];
export function inspectCompoundDocument(bytes){
 const b=new DataView(bytes);
 require(b.byteLength===COMPOUND_PIN.bytes&&b.getUint32(0,true)===0x46546c67&&b.getUint32(4,true)===2&&b.getUint32(8,true)===b.byteLength&&b.getUint32(16,true)===0x4e4f534a,'exact source GLB header');
 const n=b.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,n)));
 require(j.nodes.length===1&&j.nodes[0].name==='LicensedCastleEnsemble'&&j.meshes.length===1&&j.meshes[0].primitives.length===COMPOUND_PIN.primitives,'exact compound geometry document');
 require(j.images.length===22&&j.images.every(i=>Number.isSafeInteger(i.bufferView)&&!i.uri&&i.mimeType==='image/jpeg')&&j.buffers.length===1&&!j.buffers[0].uri,'all source images and buffer embedded');
 const rows=j.meshes[0].primitives.map(p=>{const m=j.materials[p.material],count=j.accessors[p.indices].count;require(count%3===0&&p.attributes.POSITION>=0&&p.attributes.NORMAL>=0,'triangles/normals');return {name:m.name,triangles:count/3,map:!!m.pbrMetallicRoughness.baseColorTexture,normalMap:!!m.normalTexture,roughnessMap:!!m.pbrMetallicRoughness.metallicRoughnessTexture,metalnessMap:!!m.pbrMetallicRoughness.metallicRoughnessTexture,aoMap:!!m.occlusionTexture};});
 require(rows.reduce((n,r)=>n+r.triangles,0)===COMPOUND_PIN.triangles,'exact indexed triangle count');
 return {sourceRows:rows,embeddedImages:j.images.length};
}
function meshRows(root){
 const rows=[];root.traverse(m=>{if(!m.isMesh)return;require(!m.isSkinnedMesh&&!m.isInstancedMesh&&!m.geometry?.morphAttributes?.position?.length,'rigid original mesh only');
 require(m.geometry?.attributes.position&&m.geometry.attributes.normal&&m.geometry.index&&m.geometry.index.count%3===0&&!Array.isArray(m.material),'source geometry/material');
 const t=m.material;require(t?.isMeshStandardMaterial,'exact standard source material');rows.push({mesh:m,material:t,name:t.name,triangles:m.geometry.index.count/3,map:!!t.map,normalMap:!!t.normalMap,roughnessMap:!!t.roughnessMap,metalnessMap:!!t.metalnessMap,aoMap:!!t.aoMap});});return rows;
}
const signature=(r,doc)=>JSON.stringify([r.name,r.triangles,...(doc?[r.map,r.normalMap,r.roughnessMap,r.metalnessMap,r.aoMap]:[])]);
function matches(actual,expected,doc){return actual.map(r=>signature(r,doc)).sort().join(';')===expected.map(r=>signature(r,doc)).sort().join(';');}
export function wrapExactCompoundGeometry(T,root,sourceDoc){
 const rows=meshRows(root),b=new T.Box3().setFromObject(root,true);
 require(rows.length===COMPOUND_PIN.primitives&&matches(rows,sourceDoc.sourceRows,false)&&same(b.min.toArray(),SRC_BOUNDS[0])&&same(b.max.toArray(),SRC_BOUNDS[1]),'actual decoded geometry identity');
 require(root.scale.toArray().every(v=>Math.abs(v-1)<EPS)&&root.position.toArray().every(v=>Math.abs(v)<EPS)&&root.rotation.toArray().slice(0,3).every(v=>Math.abs(v)<EPS),'unchanged decoded authored origin');
 const wrapper=new T.Group();wrapper.name='r45:licensed-stone-keep-compound';root.scale.multiplyScalar(COMPOUND_SCALE);wrapper.add(root);wrapper.updateMatrixWorld(true);
 const scaled=new T.Box3().setFromObject(wrapper,true),size=scaled.getSize(new T.Vector3()).toArray();
 return {wrapper,actual_source_sha:COMPOUND_PIN.sha256,actual_source_triangles:COMPOUND_PIN.triangles,sourceRows:rows,sourceBounds:[b.min.toArray(),b.max.toArray()],localScaledBounds:[scaled.min.toArray(),scaled.max.toArray()],physicalSize:size,uniformScale:COMPOUND_SCALE};
}
export async function loadSixKeepCourt({T,GLTFLoader,assetBase,pinned}){
 const bytes=await pinned(assetBase,COMPOUND_PIN),doc=inspectCompoundDocument(bytes);
 let root;
 try{
  const g=await new GLTFLoader().parseAsync(bytes,new URL('.',new URL(COMPOUND_PIN.file,assetBase)).href);root=g.scene;
  const t=wrapExactCompoundGeometry(T,root,doc);
  require(matches(t.sourceRows,doc.sourceRows,true),'actual decoded exact original base/normal/metallic/roughness/AO contract');
  // Original art source contains one small red pennant, whereas this exact
  // admission is Stone faction only. Tint that existing material to native color.
  const flags=t.sourceRows.filter(r=>r.name==='Banner_Red');require(flags.length===1&&flags[0].triangles===1,'exact existing single team banner');
  const before=flags[0].material.color.toArray();flags[0].material.color.setHex(0x71a8bb);
  const materialRows=t.sourceRows.map(({mesh,material,...r})=>r);
  const proof={profile:SIX_KEEP_COURT_PROFILE,sourceSha:COMPOUND_PIN.sha256,sourceBytes:COMPOUND_PIN.bytes,sourceTriangles:COMPOUND_PIN.triangles,sourcePrimitives:COMPOUND_PIN.primitives,sourceEmbeddedImages:doc.embeddedImages,sourceMaterialRows:materialRows,actualOriginalMapsRetained:true,actualOriginalNormalsRetained:true,actualSourceTrianglesUnchanged:true,actualExistingStoneBannerTint:{before,after:flags[0].material.color.toArray(),nativeTeamColor:'#71a8bb'},sourceBounds:t.sourceBounds,localScaledBounds:t.localScaledBounds,physicalSize:t.physicalSize,uniformScale:t.uniformScale,authoredKeepGatehouseCurtainAndTwoRoofedTowers:true,selectableEntitiesAdded:0,originalAssetAuthorship:ATTRIBUTION,priorTevyTriangles:15600,triangleDelta:-7030,priorSourceDrawBudget:6,candidateSourcePrimitiveDrawBudget:23,actualDrawCallsNotMeasured:true};
  return {...t,sourceRows:undefined,proof};
 }catch(e){if(root)disposeSixKeepCourt({wrapper:root});throw e;}
}
export function disposeSixKeepCourt(t){
 const seen=new Set(),images=new Set();t?.wrapper?.traverse(n=>{if(!n.isMesh)return;n.geometry?.dispose();for(const m of Array.isArray(n.material)?n.material:[n.material])if(m&&!seen.has(m)){seen.add(m);for(const k in m)if(m[k]?.isTexture&&!seen.has(m[k])){seen.add(m[k]);if(m[k].image?.close)images.add(m[k].image);m[k].dispose();}m.dispose();}});for(const image of images)image.close();
}
export function createSixKeepCourtAdmission({current,fitRigidStock}){
 const cache=new Map();let checks=0,hits=0;
 function clear(){cache.clear();}
 function qualify(a,r,id,mask,t){
  const native=a.rows?.keeps?.find(n=>'keep:'+n.id===id);
  const valid=a.active&&Number.isSafeInteger(a.session)&&a.session>0&&native===r&&r.alive===true&&r.team===0&&finite(r.yaw)&&same(r.world,native.world)&&mask===a.masks.get(id)&&mask?.length===60&&new Set(mask.map(c=>c.join(','))).size===60&&mask.every(c=>current(a.terrain,c))&&t.actual_source_sha===COMPOUND_PIN.sha256&&t.actual_source_triangles===COMPOUND_PIN.triangles&&t.uniformScale===COMPOUND_SCALE;
  if(!valid)return {ok:false,classification:'EXACT_CURRENT_STONE_KEEP_MASK_UNQUALIFIED'};
  const key=JSON.stringify([SIX_KEEP_COURT_PROFILE,a.session,id,COMPOUND_PIN.sha256,r.world,r.yaw,mask.map(c=>c.join(',')).sort()]);
  if(cache.has(key)){hits++;return cache.get(key);}
  const node=t.wrapper.clone(true);node.position.fromArray(r.world);node.rotation.y=r.yaw;node.updateMatrixWorld(true);
  const f=fitRigidStock(node,a.terrain,mask);checks++;
  const result={ok:f.ok,classification:f.classification,wholeBoundsFits:f.wholeBoundsFits,pieceCount:f.pieceCount,pieceChecks:f.pieceChecks,failedPieceCount:f.failedPieceCount,componentBoundsRejectedCount:f.componentBoundsRejectedCount,triangleFallbackChecks:f.triangleFallbackChecks,triangleFallbackFailed:f.triangleFallbackFailed,wholeBounds:f.wholeBounds,sourceSha:COMPOUND_PIN.sha256,maskCells:mask.length,nativeWorld:r.world.slice(),nativeYaw:r.yaw,uniformScale:COMPOUND_SCALE,exactNativePose:true,currentNativeMask:true,nativeMutation:false};
  if(cache.size>=24)cache.delete(cache.keys().next().value);cache.set(key,result);return result;
 }
 return {clear,qualify,read:()=>({cached:cache.size,checks,hits})};
}
