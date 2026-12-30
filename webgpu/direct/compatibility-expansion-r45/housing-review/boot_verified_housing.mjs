/** Private loader; stage script pins immutable manifest bytes. Never reuse old pack or implicit startGame() URL. */
import {installSixHost} from './compatibility-six-host-r45-housing-pilot.mjs';
const HEX=/^[a-f0-9]{64}$/;
const MANIFEST_SHA='__PILOT_MANIFEST_SHA__'; // replaced only by offline isolated stage
const OLD='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1';
const sameOriginURL=(value,base)=>{const x=new URL(value,base);if(x.origin!==location.origin||!['http:','https:'].includes(x.protocol))throw Error('HOLD housing non-local pack URL');return x;};
const hex=bytes=>Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,'0')).join('');
async function verifiedBytes(u,digest,size){if(!crypto?.subtle||!HEX.test(digest))throw Error('HOLD housing integrity unavailable');const res=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});if(!res.ok)throw Error('HOLD housing '+res.status);const bytes=await res.arrayBuffer();if(size!=null&&bytes.byteLength!==size)throw Error('HOLD housing byte-length mismatch');if(hex(await crypto.subtle.digest('SHA-256',bytes))!==digest)throw Error('HOLD housing SHA mismatch');return bytes;}
export async function bootVerifiedHousing(engine,progress={}){
 const here=new URL('../',import.meta.url), manifestURL=sameOriginURL('housing-pilot-manifest.json',here);
 const mb=await verifiedBytes(manifestURL,MANIFEST_SHA,null), m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(mb));
 if(m.schema!=='r45-private-six-housing-pilot/1'||m.private!==true||m.public!==false||m.pack.sha256===OLD||!HEX.test(m.pack.sha256)||m.pack.path!==('frontier-six-r45-housing-'+m.pack.sha256+'.pck')||m.executable!=='frontier-six-r39')throw Error('HOLD housing manifest scope');
 const packURL=sameOriginURL(m.pack.path,here), bytes=await verifiedBytes(packURL,m.pack.sha256,m.pack.bytes);
 const admission={private:true,public:false,profile:'r44-current-ground-preview-v1',sourceModuleSha256:m.sourceModuleSha256,sourceBridgeSha256:m.sourceBridgeSha256,sourceQualificationSha256:m.sourceQualificationSha256,loadedPckSha256:m.pack.sha256,manifestPckSha256:m.pack.sha256};
 // Install only once actual exact bytes are present, prior to Godot callMain;
 // preload identical ArrayBuffer into Godot FS and pass the same explicit path.
 // Do NOT call startGame(), which would fetch mainPack a second time.
 installSixHost(window,{groundPreviewAdmission:Object.freeze(admission)});
 if(window.ValleyCrownRenderBridge?.ground_preview_profile!==admission.profile)throw Error('HOLD housing host admission refused');
 await engine.init(m.executable);
 await engine.preloadFile(bytes,m.pack.path);
 await engine.start({...progress,args:['--main-pack',m.pack.path],mainPack:m.pack.path});
}
