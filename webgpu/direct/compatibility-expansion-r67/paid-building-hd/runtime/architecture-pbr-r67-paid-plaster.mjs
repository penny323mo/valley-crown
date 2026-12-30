/** Real photogrammetry-source PBR for exact authored hall timber and slate.
 * The existing donor bands are retained until their own complete pinned maps
 * are decoded; no synthetic materials, new geometry, native writes or fallback
 * used as proof. Both presets retain actual original 2048 diffuse. */
import {ARCHITECTURE_PINS as R66_PINS} from './architecture-pins-r66.mjs';
import {PLASTER_PINS} from './architecture-plaster-pins-r67.mjs';
const ARCHITECTURE_PINS=Object.freeze({...R66_PINS,...PLASTER_PINS});
const PROFILE='vc-r67-original-architecture-pbr/1';
const NAME='r53:existing-warden-';
const MATERIAL='r53:warden-material:';
const BANDS=['timber','roof','daub'];
const ROLES=['diff','normal','arm'];
const need=(v,message)=>{if(!v)throw Error('R66 architecture: '+message)};
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const owned=new WeakSet();
function checkRows(band,preset){
 need(BANDS.includes(band)&&['balanced','full'].includes(preset),'known band/preset');
 const rows=ARCHITECTURE_PINS[band+':'+preset];
 need(rows?.length===3&&rows.every((p,i)=>p.band===band&&p.role===ROLES[i]&&p.width===p.height&&p.width===(preset==='balanced'&&i!==0?1024:2048)&&p.sourceDimensions.join(',')==='2048,2048'&&p.derived===(preset==='balanced'&&i!==0)&&p.license==='CC0 1.0'&&/^[0-9a-f]{64}$/.test(p.sha256)&&/^[0-9a-f]{64}$/.test(p.officialSha256)&&(!p.derived?p.sha256===p.officialSha256:true)&&p.file.startsWith(band==='daub'?'architecture-r67/':'architecture-r66/')&&p.bytes>0&&p.bytes<=9000000),'pinned source geometry-independent map rows');
 return rows;
}
function disposeMaps(maps){for(const m of maps){m?.dispose?.();m?.image?.close?.();}}
export async function loadArchitectureBand({T,assetBase,pinned,band,preset='balanced'}){
 const rows=checkRows(band,preset);
 const result=await Promise.allSettled(rows.map(async (row,i)=>{
  const url=new URL(row.file,assetBase);need(url.origin===location.origin&&!url.search&&!url.hash,'same-origin pinned path');
  const raw=await pinned(assetBase,row);need(raw instanceof ArrayBuffer&&raw.byteLength===row.bytes&&await digest(raw)===row.sha256,'exact material bytes '+row.role);
  let image=null;
  try{image=await createImageBitmap(new Blob([raw],{type:'image/jpeg'}));need(image.width===row.width&&image.height===row.height,'exact decode '+row.role);
   const t=new T.Texture(image);t.colorSpace=i===0?T.SRGBColorSpace:T.NoColorSpace;t.flipY=false;t.channel=0;
   t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t;
  }catch(e){image?.close();throw e;}
 }));
 const maps=result.filter(v=>v.status==='fulfilled').map(v=>v.value);
 if(maps.length!==3){disposeMaps(maps);throw Error('R66 '+band+' retained donor: '+result.filter(v=>v.status==='rejected').map(v=>String(v.reason)).join('; '));}
 const value=Object.freeze({profile:PROFILE,band,preset,rows:Object.freeze(rows.map(r=>Object.freeze({...r}))),maps:Object.freeze(maps),transferBytes:rows.reduce((s,r)=>s+r.bytes,0),estimatedRGBA8MipBytes:rows.reduce((s,r)=>s+Math.round(r.width*r.height*4*4/3),0)});
 owned.add(value);return value;
}
export function disposeArchitectureBand(value){if(owned.has(value)){owned.delete(value);disposeMaps(value.maps);}}
function exactMesh(node,band){
 const found=[];node.traverse(x=>{if(x.isMesh&&x.name===NAME+band)found.push(x);});
 need(found.length===1,'exact unique authored '+band+' mesh');
 const x=found[0];need(x.material?.isMeshStandardMaterial&&x.material.name===MATERIAL+band&&x.geometry.index?.count>0&&x.geometry.attributes?.uv?.count>0&&x.material.vertexColors===true,'exact original mesh/material/UV');
 return x;
}
const applied=new WeakMap();
export function bindArchitectureBand(template,value){
 need(owned.has(value)&&template?.hallProof?.authoredSourceTriangles===4158&&template.actual_source_sha==='5ea0054dafa7f3de80757499161b4851578ccc9eab8ce7e165a59b9fe05bb40c','current authored hall only');
 const x=exactMesh(template.wrapper,value.band),m=x.material,prior=applied.get(m);
 if(prior===value)return true;
 need(!prior,'immutable band within scene');
 const orig=[m.map?.image?.width??null,m.normalMap?.image?.width??null,m.roughnessMap?.image?.width??null];
 // The original authored UVs, positions and vertex pigmentation remain.
 // Existing low-res donor maps are borrowed; don't dispose or mutate them.
 m.map=value.maps[0];m.normalMap=value.maps[1];m.roughnessMap=value.maps[2];m.aoMap=value.maps[2];m.metalnessMap=null;m.metalness=0;m.roughness=1;
 const strength=value.band==='roof' ? .66 : value.band==='daub' ? .39 : .48;m.normalScale.set(strength,strength);m.aoMapIntensity=.55;m.color.setRGB(.91,.91,.91);m.needsUpdate=true;
 applied.set(m,value);m.userData={...m.userData,r67PriorMapWidths:orig};
 template.r67Architecture??=new Map();template.r67Architecture.set(value.band,value);
 return true;
}
export function readArchitectureBands(template,actualNode){
 const rows=[];
 for(const [band,value] of template.r67Architecture??[]){
  const x=exactMesh(actualNode,band),m=x.material;
  const exact=owned.has(value)&&applied.get(m)===value&&m.map===value.maps[0]&&m.normalMap===value.maps[1]&&m.roughnessMap===value.maps[2]&&m.aoMap===value.maps[2];
  rows.push({band,preset:value.preset,actualLiveTextureIdentity:exact,actualWidths:value.maps.map(t=>t.image.width),originalDonorWidths:m.userData.r67PriorMapWidths,actualSourceRows:value.rows,actualTriangles:x.geometry.index.count/3,transferBytes:value.transferBytes,estimatedRGBA8MipBytes:value.estimatedRGBA8MipBytes});
 }
 return {profile:PROFILE,actualBoundBands:rows.filter(x=>x.actualLiveTextureIdentity).map(x=>x.band),rows,currentNativeGeometryUnchanged:true,actualVisualImprovementNotVerified:true};
}

/** Completed current native R55 mature housing only. Existing house geometry
 * has separate standalone oak and wood PBR bands with authored world-metre
 * repeat UVs. No slate substitution on the existing shingle band, no donor
 * atlas tinting, no new texture ownership; same exact R66 scene's pool value.
 * Payment is not in native readback schema; verify paid transaction separately
 * with native bank + construction ACK in a later gameplay witness. */
const HOUSE_PROFILE='vc-r67-current-completed-housing-wood-plaster-pbr/1';
const HOUSE_SOURCE='b41543abd3a5ff153092fc7f5a41c53038911e600312bdd9f163a66ec5582ae6';
const HOUSE_DONOR='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d';
const HOUSE_BANDS=['oak','wood','daub'];
const bandsFor=value=>value.band==='timber'?['oak','wood']:value.band==='daub'?['daub']:[];
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
const cellsKey=rows=>rows.map(c=>c.join(',')).sort().join(';');
function exactCurrentHouse({a,r,id,mask,fit,template}){
 const t=a?.terrain,W=t?.width,R=t?.radius;
 return a?.active===true&&a.proof?.profile==='vc-r46-parallel-fronts-six/1'&&a.proof?.currentOnlyEntities===true&&a.proof?.nativeMutation===false&&a.rows?.sites?.find(x=>'site:'+x.id===id)===r&&r.kind==='housing'&&r.done===true&&r.team===0&&Number.isSafeInteger(r.owner)&&mask===a.masks.get(id)&&mask.length===13&&r.footprint?.length===13&&cellsKey(mask)===cellsKey(r.footprint)&&new Set(mask.map(c=>c.join(','))).size===13&&mask.every(([q,z])=>t.current[(z+R)*W+q+R])&&fit?.ok===true&&fit.sourceSha===HOUSE_SOURCE&&fit.maskCells===13&&fit.actualCompletedSiteId===id&&fit.currentNativeMask===true&&fit.exactNativePose===true&&fit.nativeOwner===r.owner&&fit.nativeMutation===false&&same(fit.nativeWorld,r.world)&&fit.nativeYaw===r.yaw&&template?.actual_source_sha===HOUSE_SOURCE&&template.actual_source_triangles===3980&&template.uniformScale===.74&&template.proof?.profile==='r55-reused-dormer-housing-current-six-hex/1'&&template.proof?.scaledUVForPhysicalTileDensity===true;
}
function exactHouseMesh(node,template,band){
 const mesh=[];node.traverse(x=>{if(x.isMesh&&x.name==='r55:house-'+band)mesh.push(x);});
 need(mesh.length===1,'unique R55 housing '+band);
 const x=mesh[0],m=x.material,row=template.proof.donorRows.find(r=>r.band===band);
 need(x.geometry.index?.count===row?.triangles*3&&x.geometry.attributes?.uv?.count===x.geometry.attributes?.position?.count&&x.geometry.attributes?.uv1?.count===x.geometry.attributes?.uv?.count&&m?.isMeshStandardMaterial&&m.vertexColors===true&&m.name==='r55:authored-house-material:'+band&&row.sourceName===band+'_l1'&&row.assetSha===HOUSE_DONOR&&row.sourcePbr===true&&row.sourceTextureObjectsBorrowed===true&&same(row.sourceRawKtx2DimensionAudit,[256,128,64]),'exact R55 housing standalone metre UV and donor '+band);
 return x;
}
export function bindCompletedHouseArchitecture({a,r,id,mask,fit,template,value}){
 try{
  if(!exactCurrentHouse({a,r,id,mask,fit,template}))return {bound:false,reason:'current completed native housing fit not qualified'};
  if(!owned.has(value)||!['timber','daub'].includes(value.band)||value.preset!=='balanced')return {bound:false,reason:'shared verified 2K semantic triplet unavailable'};
  const pending=[];
  // Validate both independent original bands before changing either. Never
  // alter donor textures, a shared keep mesh or the original authored UVs.
  for(const band of bandsFor(value)){
   const x=exactHouseMesh(template.wrapper,template,band),m=x.material,prior=applied.get(m);
   if(prior===value)continue;
   need(!prior,'immutable housing material');
   const old=[m.map?.image?.width??null,m.normalMap?.image?.width??null,m.roughnessMap?.image?.width??null];
   need(same(old,[256,128,64]),'actual old donor dimensions '+band);
   pending.push({band,m,old});
  }
  for(const {band,m,old} of pending){
   m.map=value.maps[0];m.normalMap=value.maps[1];m.roughnessMap=value.maps[2];m.aoMap=value.maps[2];m.metalnessMap=null;m.metalness=0;m.roughness=1;
   // Different authored oak and weathered wood material color is retained.
   const strength=band==='oak'?.43:band==='daub'?.37:.54;m.normalScale.set(strength,strength);m.aoMapIntensity=.50;m.needsUpdate=true;
   applied.set(m,value);m.userData={...m.userData,r67PriorMapWidths:old};
  }
  template.r67HouseArchitecture??=new Map();template.r67HouseArchitecture.set(value.band,value);
  return {bound:true};
 }catch(e){return {bound:false,reason:String(e)};}
}
export function readCompletedHouseArchitecture({a,r,id,mask,fit,template,node}){
 const result={profile:HOUSE_PROFILE,actualCompletedSiteId:id,actualNativeOwner:r?.owner??null,actualPaidPaymentUnverified:true,actualCurrentNativeFit:exactCurrentHouse({a,r,id,mask,fit,template}),rows:[],actualBoundBands:[],sharedTimberAndDaubPoolTriplets:true,actualAdditionalTextureObjects:0,actualAdditionalTransferBytes:0,nativeMutation:false,actualVisualImprovementUnverified:true};
 if(!result.actualCurrentNativeFit)return result;
 for(const band of HOUSE_BANDS)try{
  const value=template.r67HouseArchitecture?.get(band==='daub'?'daub':'timber');if(!owned.has(value))continue;
  const x=exactHouseMesh(node,template,band),m=x.material,source=exactHouseMesh(template.wrapper,template,band);
  const identity=m===source.material&&applied.get(m)===value&&m.map===value.maps[0]&&m.normalMap===value.maps[1]&&m.roughnessMap===value.maps[2]&&m.aoMap===value.maps[2]&&same(m.userData.r67PriorMapWidths,[256,128,64]);
  result.rows.push({band,actualLiveSharedMaterialAndTextureIdentity:identity,originalDonorWidths:m.userData.r67PriorMapWidths??null,actualWidths:value.maps.map(t=>t.image.width),sourceRows:value.rows,actualTriangles:x.geometry.index.count/3});
  if(identity)result.actualBoundBands.push(band);
 }catch(e){result.rows.push({band,actualLiveSharedMaterialAndTextureIdentity:false,reason:String(e)});}
 return result;
}
