/** Explicit mobile texture source negotiation. No compressed output is claimed;
 * this module keeps every diffuse map at source 2K, and the optional balanced
 * normal/ARM derivatives are separately named and witnessed. R56 byte cache is
 * injected, never replaces latest pointer nor authorizes stale fallback. */
import {R57_MOBILE_PROFILES} from './mobile-profile-pins-r57.mjs';
const need=(ok,s)=>{if(!ok)throw Error('HOLD_R57_MATERIAL_PROFILE '+s)};
const SHA=/^[0-9a-f]{64}$/;const MODE=['full-2k','mobile-balanced-2k-diffuse'];
const GROUPS={wall:['fort_wall_diff','fort_wall_normal','fort_wall_arm'],ground:['meadow_diff','earth_diff','meadow_normal','earth_normal'],linen:['linen_diffuse','linen_normal']};
const hex=a=>Array.from(new Uint8Array(a),v=>v.toString(16).padStart(2,'0')).join('');
export function probeActualGLTextureSupport(gl){
 need(gl&&typeof gl.getParameter==='function','actual WebGL capability object required');
 const maxTextureSize=gl.getParameter(gl.MAX_TEXTURE_SIZE);need(Number.isInteger(maxTextureSize)&&maxTextureSize>0,'actual MAX_TEXTURE_SIZE missing');
 const ext=name=>{try{return Boolean(gl.getExtension(name))}catch{return false}};
 return Object.freeze({maxTextureSize,astc:ext('WEBGL_compressed_texture_astc'),etc2:ext('WEBGL_compressed_texture_etc'),capabilityProbeOnly:true,measuredGPUMemory:false});
}
export function selectR57Profile(mode,capabilities){
 need(MODE.includes(mode),'choose explicit full-2k or mobile-balanced-2k-diffuse; no silent auto downgrade');
 const p=R57_MOBILE_PROFILES[mode];need(p&&p.pins.length===9&&p.compressedArtifactAvailable===false,'exact source profile pins');
 need(Number.isInteger(capabilities?.maxTextureSize)&&capabilities.maxTextureSize>=p.maxTextureDimension,'device cannot hold original 2K diffuse dimensions; no resize or baseline fallback');
 need(p.pins.every(x=>SHA.test(x.sha256)&&SHA.test(x.officialSha256)&&Number.isInteger(x.bytes)&&x.bytes>0&&x.license==='CC0 1.0'&&x.width<=capabilities.maxTextureSize&&x.height<=capabilities.maxTextureSize&&(!x.color||(x.width>=2048&&x.height>=2048))),'invalid source pin or reduced diffuse');
 return Object.freeze({mode,sourceTransferBytes:p.sourceTransferBytes,requestedRGBA8MipPayloadEstimateBytes:p.requestedRGBA8MipPayloadEstimateBytes,normalArmResolution:p.normalArmResolution,diffuseResolutionUnchanged:true,actualMaxTextureSize:capabilities.maxTextureSize,reportedCompressedCapability:{astc:Boolean(capabilities.astc),etc2:Boolean(capabilities.etc2)},compressedArtifactAvailable:false,compressionApplied:false,actualMobileMemoryUnmeasured:true,explicitQualityLabel:mode==='full-2k'?'2K diffuse + original 2K normal/ARM':'2K diffuse + explicit 1K normal/ARM (mobile balanced)'});
}
export function profilePinsForGroup(mode,group){
 need(MODE.includes(mode)&&Object.hasOwn(GROUPS,group),'unknown requested profile group');
 const rows=R57_MOBILE_PROFILES[mode].pins.filter(x=>x.group===group);
 need(rows.map(x=>x.role).join(',')===GROUPS[group].join(','),'exact role order');
 return Object.freeze(rows.map(r=>Object.freeze({...r,sourceDimensions:Object.freeze([...r.sourceDimensions])})));
}
export function disposeR57Maps(textures){const images=new Set();for(const t of new Set(textures??[])){if(t?.image)images.add(t.image);t?.dispose?.()}for(const i of images)i.close?.()}
export async function loadR57MaterialGroup({T,assetBase,mode,capabilities,group,cache,env=globalThis}){
 const policy=selectR57Profile(mode,capabilities);const rows=profilePinsForGroup(mode,group);
 need(typeof cache?.read==='function'&&env.crypto?.subtle&&typeof env.createImageBitmap==='function','R56 verified byte cache and image decode required');
 need(!env.navigator?.serviceWorker?.controller,'stale service worker control');
 const base=new URL(assetBase);need(base.origin===env.location?.origin&&!base.search&&!base.hash&&base.pathname.endsWith('/'),'same-origin assets base');
 const textures=[];
 try{
  for(const r of rows){
   const u=new URL(r.file,base);need(u.origin===base.origin&&u.pathname.startsWith(base.pathname)&&!u.hash&&!u.search,'exact asset path');
   const b=await cache.read(u.href,{bytes:r.bytes,sha256:r.sha256});need(b instanceof ArrayBuffer&&b.byteLength===r.bytes&&hex(await env.crypto.subtle.digest('SHA-256',b))===r.sha256,'exact encoded source bytes '+r.role);
   let image;try{image=await env.createImageBitmap(new Blob([b],{type:r.encoding}));need(image.width===r.width&&image.height===r.height,'actual decoded dimensions '+r.role);const t=new T.Texture(image);t.colorSpace=r.color?T.SRGBColorSpace:T.NoColorSpace;t.flipY=group==='ground';t.channel=0;t.wrapS=t.wrapT=group==='linen'?T.ClampToEdgeWrapping:T.RepeatWrapping;if(group==='linen'){t.repeat.set(4,4);t.offset.set(-3,-1)}t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;textures.push(t)}catch(e){if(image&&!textures.some(t=>t.image===image))image.close?.();throw e}
  }
  return {textures,pins:rows,proof:Object.freeze({profile:'vc-r57-exact-mobile-material-profile/1',mode,group,policy,allExactEncodedBytes:true,actualDecodedDimensions:textures.map(t=>[t.image.width,t.image.height]),sourceRows:rows,actualTexturesBoundToLiveMaterial:false,actualGpuFormatUnmeasured:true,actualRenderUnmeasured:true,no512Fallback:true})};
 }catch(e){disposeR57Maps(textures);throw e}
}
/** Live binding check is a separate operation, to prevent source-only proof
 * passing as material evidence. Each caller must supply all owned exact fields. */
export function verifyR57Binding(loaded,bindings){
 need(loaded?.proof?.allExactEncodedBytes===true&&Array.isArray(bindings),'exact source loader proof and binding list');
 const checked=loaded.pins.map((p,i)=>{const b=bindings.filter(x=>x.role===p.role);return {role:p.role,count:b.length,actualIdentity:b.length>0&&b.every(x=>x.material?.[x.field]===loaded.textures[i]),actualDimensions:[loaded.textures[i].image.width,loaded.textures[i].image.height]}});
 return Object.freeze({profile:loaded.proof.profile,mode:loaded.proof.mode,group:loaded.proof.group,actualBindings:checked,allRolesBound:checked.every(x=>x.actualIdentity),actualVisualQualityUnmeasured:true});
}
