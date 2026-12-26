// Historical, immutable paid-armour admission only. No live bridge, no model mutation.
const PACKET="ef841543921bb059bcfdb4824c0968a1b9711fcb5dcc7bff9e6cee917034f448";
const SOURCE="bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468";
const ASSET="2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a";
const STAGE="f4a227c23056a9705091b7c20dc32fab63c29ed57dd749dfd7e3a6e752a77675";
const GPU="00e7e338e4d84da7235dda1303e952c70005556344050ae7f57507f89989cf63";
const CREDIT="398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3";
const leases=new WeakMap(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),C=(v,m)=>{if(!v)throw Error("HOLD actual historical armour "+m);};
const hex=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
function current(s,a){
 const t=s.terrain,[x,z]=a.cell,r=t.radius;
 if(!Number.isSafeInteger(x)||!Number.isSafeInteger(z)||Math.max(Math.abs(x),Math.abs(z))>=r||t.hex||t.radius!==128||t.width!==257||!t.current||!t.explored||!t.known)return false;
 const i=(z+r)*t.width+x+r;
 return t.current[i]===255&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);
}
function sameSourcePacket(s,r){
 if(!s||Object.keys(s).length!==Object.keys(r).length)return false;
 return Object.keys(r).every(k=>k==="terrain"?Object.keys(r.terrain).every(x=>same(s.terrain[x],r.terrain[x]))&&Object.keys(s.terrain).length===Object.keys(r.terrain).length+3&&[["current","current_b64"],["explored","explored_b64"],["known","known_terrain_b64"]].every(([a,b])=>{const v=s.terrain[a],raw=atob(r.terrain[b]);return v instanceof Uint8Array&&v.length===raw.length&&v.every((n,i)=>n===raw.charCodeAt(i));}):same(s[k],r[k]));
}
export async function openHistoricalArmourAuthority(packetBytes,snapshot){
 C(packetBytes instanceof ArrayBuffer&&packetBytes.byteLength===535697&&await hex(packetBytes)===PACKET,"immutable original paid native packet bytes");
 const raw=JSON.parse(new TextDecoder().decode(packetBytes));
 C(sameSourcePacket(snapshot,raw)&&raw.active&&raw.lineage===3&&raw.seat===0&&raw.session===1&&raw.sequence===5&&raw.tick===866&&raw.hud.age===2&&raw.view.orthographic_size===12,"exact historical scope");
 const rows=raw.actors.filter(a=>a.kind==="armour");
 C(same(rows.map(a=>a.id),[37,38])&&rows.every(a=>a.team===0&&[0,1].includes(a.seat)&&a.hp===145&&a.mode==="idle"&&a.visual?.clip==="Idle"&&a.visual.phase===1.108081&&current(snapshot,a)),"actual paid current actors only");
 const lease=Object.freeze({profile:"vc-private-historical-paid-armour-866-close-native-camera/1",packetSha256:PACKET,stageSha256:STAGE,actualNativeCloseReceiptSha256:'30d0d0172cf1fe960bd5f61f3e4424c259c52dcf338dfe5b6f73ede62bc32a3e',actualNativeClosePngSha256:'7f5a025b4d0e4411bdb90d0d6277fc9839b43411426109e4925a76b3cb37e0da',priorActualGpuReceiptSha256:GPU,public:false,live:false});
 leases.set(lease,{snapshot,raw,ids:new Set(rows.map(a=>a.id))});return lease;
}
export function validateHistoricalArmourSnapshot(lease,s){
 const p=leases.get(lease);C(p&&p.snapshot===s&&sameSourcePacket(s,p.raw),"exact original snapshot lease");return true;
}
export function historicalArmourRoleRows(lease,catalog){
 const p=leases.get(lease);C(p&&catalog?.schema==="vc-r181-live-assembled-catalog-v1"&&catalog.public_admission===false&&catalog.actual_role_export_audited&&!catalog.roles.some(r=>r.key.startsWith("actor:armour:")),"exact base catalog, no duplicate");
 const credit=catalog.roles[0].source_license_pins.filter(r=>r.source_path==="rebuild/art/frontier_donor/ASSET-CREDITS.txt"&&r.sha256===CREDIT&&r.bytes===7377);C(credit.length===1,"exact original licensed CC BY4 source credit");
 return [{key:"actor:armour:0",category:"actor",file:"mounted-current/rider0.glb",bytes:1492360,sha256:ASSET,source_sha256:SOURCE,source_git_blob:"10edac939d2c9e774ff12bc8bade1dd3d35c1166",source_skin_count:1,source_triangles:6199,source_animations:["Attack","Idle","Run","Walk"],native_root_scale:.78,actual_reusable_audit:true,actual_native_paid_role_stage_sha256:STAGE,actual_native_close_receipt_sha256:'30d0d0172cf1fe960bd5f61f3e4424c259c52dcf338dfe5b6f73ede62bc32a3e',actual_historical_prior_gpu_receipt_sha256:GPU,actual_native_runtime_mesh_export_pending:true,actual_historical_role_only:true,source_license_pins:credit,world_geometry:false,public:false}];
}
export function authorizeHistoricalArmourActor(lease,s,a){
 const p=leases.get(lease);C(p&&p.snapshot===s&&p.ids.has(a?.id)&&a===s.actors.find(x=>x.id===a.id)&&same(a,p.raw.actors.find(x=>x.id===a.id))&&current(s,a),"only exact original current actor row (no hidden/relabelled role)");
 return true;
}
