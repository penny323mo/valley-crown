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
