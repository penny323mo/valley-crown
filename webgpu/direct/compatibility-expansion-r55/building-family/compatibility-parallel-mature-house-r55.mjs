/** Reuse exact existing mature 4P authored housing on the current six-player
 * V45 native occupancy. No new gameplay/placement/paid claims or fake source.
 * A fixed presentation scale fits the native mask or the baseline is retained.
 * All textures are borrowed from exact licensed donors already present; the
 * R54 official 2K stone set is shared with the admitted hall if available. */
import {matureHouseFrontageGeometry,HOUSE_FRONTAGE} from './mature-house-frontage-geometry-dormer.mjs';
export const PROFILE='r55-reused-dormer-housing-current-six-hex/1';
export const GEOMETRY_SHA='b41543abd3a5ff153092fc7f5a41c53038911e600312bdd9f163a66ec5582ae6';
export const HOUSE_SHA='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d';
export const KEEP_SHA='8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f';
export const SCALE=.74;
const SRC_DIM=Object.freeze({stone:[512,512,512],daub:[256,128,64],oak:[256,128,64],wood:[256,128,64],shingle:[256,128,64],dark:[]});
const HD_PINS=Object.freeze(['de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041','86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f','41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de']);
const HD_BYTES=[3768092,4606374,3485850],HD_ROLES=['fort_wall_diff','fort_wall_normal','fort_wall_arm'];
const req=(v,m)=>{if(!v)throw Error('R55 current authored housing '+m);};
const finite=Number.isFinite,eq=(a,b)=>a?.length===b?.length&&a.every((v,i)=>Math.abs(v-b[i])<=1e-5),cellKey=c=>c.join(',');
const BOUNDS=[[-1.2450000047683716,0,-1.1200000047683716],[1.2450000047683716,3.423759937286377,1.215000033378601]];
const BANDS=['stone','daub','oak','wood','shingle','dark'];
function sourceMaterial(root,name){
 const found=new Set();root.traverse(n=>{if(n.isMesh)for(const m of Array.isArray(n.material)?n.material:[n.material])if(m?.name===name)found.add(m);});
 req(found.size===1,'one exact donor material '+name);const m=[...found][0];
 req(m.isMeshStandardMaterial&&!m.transparent&&m.emissive.getHex()===0,'opaque nonemissive '+name);
 if(name!=='dark_l1')req(m.map?.isTexture&&m.normalMap?.isTexture&&m.roughnessMap?.isTexture,'actual decoded PBR '+name);
 return m;
}
function geometry(T,row){
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(row.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(row.normals,3));
 const uv=row.uv.map(v=>v*SCALE);g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('uv1',new T.Float32BufferAttribute(uv,2));
 const colors=new Float32Array(row.positions.length);colors.fill(1);g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(row.indices);g.computeBoundingBox();g.computeBoundingSphere();return g;
}
export function buildExactMatureSixHouseGeometry(T){
 const raw=matureHouseFrontageGeometry();req(raw.triangles===3980&&Object.keys(raw.rows).join(',')===BANDS.join(',')&&raw.weatheredRoof.actualPhysicalCourses===14&&raw.weatheredRoof.actualOverlappingShingles===128&&raw.weatheredRoof.actualRafterEnds===14&&raw.actualDormers.actualOpposedRoofDormers===2&&raw.actualDormers.actualMainRoofCutouts===2&&raw.actualDormers.actualDormerShingles===48&&raw.weatheredRoof.actualAttachedRainHood===true&&raw.weatheredRoof.actualOpenMasonryFlue===true,'exact existing 4P detailed dormant-source geometry');
 const group=new T.Group(),geometries=[];
 for(const [band,row] of Object.entries(raw.rows)){const g=geometry(T,row);req(g.index.count/3===row.triangles,'exact indices '+band);geometries.push(g);const n=new T.Mesh(g);n.name='r55:house-'+band;n.castShadow=n.receiveShadow=true;group.add(n);}
 const whole=new T.Box3().setFromObject(group,true),c=whole.getCenter(new T.Vector3());req(eq(whole.min.toArray(),BOUNDS[0])&&eq(whole.max.toArray(),BOUNDS[1]),'exact source physical bounds');
 group.position.set(-c.x*SCALE,0,-c.z*SCALE);group.scale.setScalar(SCALE);const wrapper=new T.Group();wrapper.name='r55:authored-stone-timber-dormer-house';wrapper.add(group);wrapper.updateMatrixWorld(true);
 const b=new T.Box3().setFromObject(wrapper,true),size=b.getSize(new T.Vector3()).toArray();req(b.min.y>=-1e-7&&size[0]<1.85&&size[1]<2.54&&size[2]<1.74,'fixed uniform fit conversion');
 return {wrapper,group,geometries,raw,physicalBounds:[b.min.toArray(),b.max.toArray()],size};
}
export function createSixMatureHouse({T,houseTemplate,keepTemplate}){
 req(houseTemplate?.actual_source_sha===HOUSE_SHA&&houseTemplate.actual_source_triangles===10946&&keepTemplate?.actual_source_sha===KEEP_SHA&&keepTemplate.actual_source_triangles===15600,'exact source donor pins');
 const t=buildExactMatureSixHouseGeometry(T),materials=[],rows=[];
 try{
  for(const n of t.group.children){const band=n.name.slice('r55:house-'.length),name=band+'_l1',fromKeep=band==='stone',src=sourceMaterial(fromKeep?keepTemplate.wrapper:houseTemplate.wrapper,name),m=src.clone();
   n.material.dispose();m.name='r55:authored-house-material:'+band;m.vertexColors=true;m.side=T.FrontSide;m.needsUpdate=true;
   for(const key of ['map','normalMap','roughnessMap','metalnessMap','aoMap'])req(m[key]===src[key],'borrowed exact source '+name);
   n.material=m;materials.push(m);rows.push({band,sourceName:name,assetSha:fromKeep?KEEP_SHA:HOUSE_SHA,triangles:n.geometry.index.count/3,sourcePbr:!!m.map&&!!m.normalMap&&!!m.roughnessMap,sourceTextureObjectsBorrowed:true,sourceRawKtx2DimensionAudit:SRC_DIM[band]});
  }
  const proof={profile:PROFILE,geometrySourceModule:'runtime/mature-house-frontage-geometry-dormer.mjs',geometrySourceSHA:GEOMETRY_SHA,reusedExistingFourPlayerAuthoredGeometry:true,originalAuthoredTriangleCount:3980,materialBuckets:6,sourcePositionsNormalsIndicesUnchanged:true,physicalSize:t.size,physicalBounds:t.physicalBounds,uniformPresentationScale:SCALE,scaledUVForPhysicalTileDensity:true,roof:t.raw.weatheredRoof,dormers:t.raw.actualDormers,actualOpenings:{lowerDoor:1,lowerWindows:4,upperWindows:6},sourceLayout:HOUSE_FRONTAGE,donorRows:rows,previousTevyHouseTriangles:10946,additionalNativeEntities:0,nativeMutation:false,sourceTextureObjectsAdded:0,sourceTextureTransferAdded:0,possibleExistingKeepDonorTransferIfNeverLoaded:1209296,possibleExistingHouseDonorTransferIfNeverLoaded:751972,sourceAuthorship:'Existing Valley Crown authored mature timber/stone house with exact CC0 Tevy castle keep and timber frame house donor materials; no new texture or geometry fabrication',actualFitNotYetWitnessed:true,actualBrowserNotProven:true,public:false};
  return{wrapper:t.wrapper,actual_source_sha:GEOMETRY_SHA,actual_source_triangles:3980,uniformScale:SCALE,proof,materials,geometries:t.geometries,stoneMaterial:t.group.children.find(n=>n.name==='r55:house-stone').material,borrowedHd:null};
 }catch(e){for(const g of t.geometries)g.dispose();for(const m of materials)m.dispose();throw e;}
}
function verifyBorrowedHallStone(T,source){
 const h=source?.evidence,m=source?.maps;return source?.profile==='verified-r54-hall-stone-2048-pbr/1'&&h?.actualRuntimePinnedBytesAndDecode===true&&h.notUpscaled===true&&h.canonicalProof?.preset==='full'&&h.canonicalProof?.profile==='vc-r54-real-cc0-photo-hd/1'&&h.canonicalProof?.actualRuntimeDecoded===true&&h.canonicalProof.actualExactByteIdentity===true&&h.canonicalProof.actualSourceDimensionsVerified===true&&h.canonicalProof.higherResolutionMapSourceNotUpscaled===true&&h.pins?.length===3&&h.pins.every((p,i)=>p.sha256===HD_PINS[i]&&p.bytes===HD_BYTES[i]&&p.officialSha256===p.sha256&&p.role===HD_ROLES[i]&&p.derived===false&&p.width===2048&&p.height===2048&&p.license==='CC0 1.0')&&m?.length===3&&new Set(m).size===3&&m.every((v,i)=>v?.isTexture&&v.image?.width===2048&&v.image?.height===2048&&v.flipY===false&&v.colorSpace===(i===0?T.SRGBColorSpace:T.NoColorSpace)&&v.channel===0);
}
/** Shared object identity only, no fetch/texture clone/new ownership. All live
 * housing clones share this material. The hide/fallback path never pretends HD. */
export function bindExistingHouseStoneHD(T,t,source){
 if(t.borrowedHd===source&&source)return true;if(!verifyBorrowedHallStone(T,source))return false;
 const m=t.stoneMaterial,[d,n,a]=source.maps;m.map=d;m.normalMap=n;m.normalScale.set(.72,.72);m.roughnessMap=a;m.aoMap=a;m.aoMapIntensity=.58;m.metalnessMap=null;m.metalness=0;m.roughness=1;m.needsUpdate=true;t.borrowedHd=source;return true;
}
export function readHouseMaterialBindings(t,node){
 const source=t.borrowedHd,m=node.getObjectByName('r55:house-stone')?.material;
 if(!source||m!==t.stoneMaterial||m.map!==source.maps[0]||m.normalMap!==source.maps[1]||m.roughnessMap!==source.maps[2]||m.aoMap!==source.maps[2])return{actual2KStoneBound:false,sourceStatus:t.borrowedHd?'canonical HD shared source lacks exact live identity; no HD claim':'exact licensed borrowed raw Tevy stone',actualAdditionalTextureObjects:0,actualAdditionalTransferBytes:0};
 return{actual2KStoneBound:true,sourceStatus:'already decoded canonical R54 official CC0 2K fort wall triplet, shared live texture objects',actualOriginalNotUpscaled:true,actualPins:source.evidence.pins.map((p,i)=>({sha256:p.sha256,role:p.role,bytes:p.bytes,width:source.maps[i].image.width,height:source.maps[i].image.height,liveTextureObjectIdentity:true})),actualAdditionalTextureObjects:0,actualAdditionalTransferBytes:0,otherBandsRemainExactOriginalDonor:true};
}
export function disposeSixMatureHouse(t){for(const g of t?.geometries??[])g.dispose();for(const m of t?.materials??[])m.dispose();/* borrowed original and hall maps are not owned by housing */}
export function createSixMatureHouseAdmission({current,fitRigidStock}){
 const cache=new Map();let checks=0,hits=0;return {clear(){cache.clear()},read(){return{cached:cache.size,checks,hits}},qualify(a,r,id,mask,t){
  const row=a?.rows?.sites?.find(n=>'site:'+n.id===id);
  const pass=a?.active===true&&Number.isSafeInteger(a.session)&&a.session>0&&a.proof?.profile==='vc-r46-parallel-fronts-six/1'&&a.proof?.geometry==='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'&&a.proof?.model==='v45_civic_parallel_fronts_6p_native_model_candidate_v1'&&a.proof?.currentOnlyEntities===true&&row===r&&r.kind==='housing'&&r.done===true&&r.team===0&&Number.isSafeInteger(r.owner)&&r.owner>=0&&r.owner<6&&r.world?.length===3&&r.world.every(finite)&&finite(r.yaw)&&mask===a.masks.get(id)&&mask?.length===13&&r.footprint?.length===13&&new Set(mask.map(cellKey)).size===13&&new Set(r.footprint.map(cellKey)).size===13&&r.footprint.every(c=>mask.some(q=>cellKey(c)===cellKey(q)))&&mask.every(c=>current(a.terrain,c))&&t?.proof?.profile===PROFILE&&t.actual_source_sha===GEOMETRY_SHA&&t.actual_source_triangles===3980&&t.uniformScale===SCALE;
  if(!pass)return{ok:false,classification:'R55_EXACT_CURRENT_COMPLETED_STONE_HOUSING_MASK_UNQUALIFIED'};
  const key=JSON.stringify([PROFILE,a.session,id,GEOMETRY_SHA,r.world,r.yaw,mask.map(cellKey).sort()]);if(cache.has(key)){hits++;return cache.get(key);}
  const node=t.wrapper.clone(true);node.position.fromArray(r.world);node.rotation.y=r.yaw;node.updateMatrixWorld(true);const f=fitRigidStock(node,a.terrain,mask);checks++;
  const result={...f,sourceSha:GEOMETRY_SHA,maskCells:mask.length,nativeWorld:r.world.slice(),nativeYaw:r.yaw,uniformPresentationScale:SCALE,exactNativePose:true,currentNativeMask:true,actualCompletedSiteId:id,nativeOwner:r.owner,nativeMutation:false};if(cache.size>=48)cache.delete(cache.keys().next().value);cache.set(key,result);return result;
 }};
}
