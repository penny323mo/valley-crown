/** Exact, additive high-resolution source material loader. No geometry, native
 * state, shader, gameplay or camera mutation. No generated/upscaled imagery.
 * The caller owns these textures until all attached materials and clones have
 * been detached. Preserve the existing explicitly-labelled fallback on error. */
import {HD_RUNTIME_PINS} from './hd-runtime-pins-r54.mjs';
export const HD_SOURCE_PROFILE='vc-r54-real-cc0-photo-hd/1';
export const HD_PRESETS=Object.freeze(['balanced','full']);
const need=(q,msg)=>{if(!q)throw new Error('R54 HD source admission: '+msg)};
const hex=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
const rowCopy=r=>({...r,sourceDimensions:[...r.sourceDimensions]});
const FIELDS=Object.freeze({wall:['fort_wall_diff','fort_wall_normal','fort_wall_arm'],ground:['meadow_diff','earth_diff','meadow_normal','earth_normal']});
export function hdPins(kind,preset='balanced'){
 need(Object.hasOwn(FIELDS,kind)&&HD_PRESETS.includes(preset),'known requested source set and tier');
 const rows=HD_RUNTIME_PINS[kind+':'+preset];
 need(Array.isArray(rows)&&rows.length===FIELDS[kind].length&&rows.every((r,i)=>r.role===FIELDS[kind][i]&&r.sourceDimensions[0]===2048&&r.sourceDimensions[1]===2048&&r.width===r.height&&[1024,2048].includes(r.width)&&r.license==='CC0 1.0'&&/^[0-9a-f]{64}$/.test(r.sha256)&&/^[0-9a-f]{64}$/.test(r.officialSha256)&&r.bytes>0&&r.bytes<=12000000&&r.file.startsWith('hd-material-r54/')&&r.original_url.startsWith('https://dl.polyhaven.org/file/ph-assets/')), 'exact source pins');
 return Object.freeze(rows.map(r=>Object.freeze(rowCopy(r))));
}
export function verifiedHDTexture(T,image,row,{wall=false}={}){
 // Same underlying format, dimensions and filtering irrespective of GPU.
 // This is request settings, not measured sampling quality/performance.
 need(image&&image.width===row.width&&image.height===row.height,'exact actual decoded '+row.role+' dimensions');
 const t=new T.Texture(image);
 t.colorSpace=row.color?T.SRGBColorSpace:T.NoColorSpace;
 t.flipY=!wall; t.channel=0; t.wrapS=t.wrapT=T.RepeatWrapping;
 t.generateMipmaps=true;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;
 t.anisotropy=4; t.needsUpdate=true;
 return t;
}
export function disposeHDTextures(textures){
 const images=new Set();for(const t of new Set(textures??[])){if(!t)continue;if(t.image)images.add(t.image);t.dispose?.();}
 for(const b of images)b.close?.();
}
async function loadOne(T,assetBase,pinned,row,wall){
 const actualURL=new URL(row.file,assetBase);
 need(actualURL.origin===location.origin&&!actualURL.search&&!actualURL.hash,'same-origin immutable path');
 // Existing scene verified-fetch implementation checks URL, length and SHA.
 // Recheck here so a different parent caller cannot weaken this gate.
 const b=await pinned(assetBase,row);
 need(b instanceof ArrayBuffer&&b.byteLength===row.bytes&&await hex(b)===row.sha256,'exact byte identity '+row.role);
 let image=null;
 try{image=await createImageBitmap(new Blob([b],{type:row.encoding}));return verifiedHDTexture(T,image,row,{wall});}
 catch(e){image?.close?.();throw e;}
}
async function loadSet({T,assetBase,pinned,preset='balanced'},kind){
 need(T&&typeof pinned==='function','verified texture helper required');
 const pins=hdPins(kind,preset),q=await Promise.allSettled(pins.map(row=>loadOne(T,assetBase,pinned,row,kind==='wall')));
 const textures=q.filter(x=>x.status==='fulfilled').map(x=>x.value);
 if(textures.length!==pins.length){disposeHDTextures(textures);throw new Error('R54 '+kind+' HOLD: '+q.filter(x=>x.status==='rejected').map(x=>String(x.reason)).join('; '));}
 const proof=Object.freeze({profile:HD_SOURCE_PROFILE,preset,kind,actualRuntimeDecoded:true,actualExactByteIdentity:true,actualSourceDimensionsVerified:true,sourceRows:pins.map(rowCopy),actualImageDimensions:textures.map(t=>[t.image.width,t.image.height]),requestedAnisotropy:4,requestedMinification:'linear_mipmap_linear',requestedMagnification:'linear',tiling:'repeat',gpuMemoryEstimateRGBA8MipsBytes:pins.reduce((sum,r)=>sum+Math.round(r.width*r.height*4*4/3),0),sourceTransferBytes:pins.reduce((sum,r)=>sum+r.bytes,0),higherResolutionMapSourceNotUpscaled:true,actualHardwareSamplingNotMeasured:true,actualDrawCallsNotMeasured:true,scope:'Exact image-byte and decoded-size admission only. Not claim of visual improvement until runtime scene binding and capture independently proven.'});
 return {textures,pins,proof};
}
export const loadHDWallSet=args=>loadSet(args,'wall');
export const loadHDGroundSet=args=>loadSet(args,'ground');
