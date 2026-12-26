/** Exact frozen private native Riverwood capture only. No live host, old
 * map relabeling or authority synthesis. Caller also pins actual raw packet. */
export function realRiverwoodFrozen(s){
 const a=s?.riverwood_current,t=s?.terrain;
 return s?.active===true&&s.lineage===4&&s.seat===0&&s.input_allowed===false&&Number.isSafeInteger(s.session)&&s.session>0&&Number.isSafeInteger(s.sequence)&&s.sequence>0&&Number.isSafeInteger(s.tick)&&s.tick>=0&&a?.schema==='vc-riverwood-current-authority/1'&&a.layout==='v23_crossroads_riverwood_4p_v1'&&a.geometry_receipt==='68ada5f8eb6f73fe2b296f7aad5978f2704973e7ed048eabbd338985afbf0741'&&a.input_disabled_private_capture===true&&t?.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6;
}

const LIVE=new WeakMap();
function descriptor(o,k,v){const d=Object.getOwnPropertyDescriptor(o??{},k);return !!d&&d.value===v&&d.writable===false&&d.configurable===false;}
export function exactRiverwoodLiveHost(target,host){
 return host===target?.ValleyCrownRenderBridge&&descriptor(target,"ValleyCrownNewEngineSaveNamespace","vc-three-v1")&&descriptor(host,"save_namespace","vc-three-v1")&&descriptor(host,"riverwood_live","vc-riverwood-live-v1");
}
export function exactRiverwoodLiveHeader(s){
 const a=s?.riverwood_live,t=s?.terrain;
 return s?.active===true&&s.lineage===4&&s.seat===0&&typeof s.input_allowed==="boolean"&&Number.isSafeInteger(s.session)&&s.session>0&&Number.isSafeInteger(s.sequence)&&s.sequence>0&&Number.isSafeInteger(s.tick)&&s.tick>=0&&a?.schema==="vc-riverwood-live-authority/1"&&a.layout==="v23_crossroads_riverwood_4p_v1"&&a.geometry_receipt==="68ada5f8eb6f73fe2b296f7aad5978f2704973e7ed048eabbd338985afbf0741"&&a.actual_product_scope===true&&!("riverwood_current" in s)&&t?.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6;
}
export function markRiverwoodLiveSnapshot(normalized,target,host){
 if(!exactRiverwoodLiveHeader(normalized)||!exactRiverwoodLiveHost(target,host))throw Error("HOLD exact native live Riverwood header/host");
 LIVE.set(normalized,{target,host});
 return normalized;
}
export function unmarkRiverwoodLiveSnapshot(s){if(s&&typeof s==="object")LIVE.delete(s);}
// Inline pre-Engine adapter and imported renderer have distinct module
// instances. Only the immutable current host's closure can attest identity
// across that boundary; never infer from a raw JSON header or graft a marker.
export function bindRiverwoodLiveVerifier(target,host){
 if(!exactRiverwoodLiveHost(target,host)||Object.hasOwn(host,"riverwood_snapshot_authority"))throw Error("HOLD exact one live authority verifier");
 const verify=s=>{const r=LIVE.get(s);return !!r&&r.target===target&&r.host===host&&exactRiverwoodLiveHeader(s)&&exactRiverwoodLiveHost(target,host);};
 Object.defineProperty(host,"riverwood_snapshot_authority",{value:Object.freeze(verify),writable:false,configurable:false});
}
export function realRiverwoodLive(s){
 const r=LIVE.get(s);if(r&&exactRiverwoodLiveHeader(s)&&exactRiverwoodLiveHost(r.target,r.host))return true;
 if(typeof window==="undefined"||!exactRiverwoodLiveHeader(s))return false;
 const h=window.ValleyCrownRenderBridge,d=Object.getOwnPropertyDescriptor(h??{},"riverwood_snapshot_authority");
 return !!d&&d.writable===false&&d.configurable===false&&typeof d.value==="function"&&exactRiverwoodLiveHost(window,h)&&d.value(s)===true;
}
// Private replay copy only. The exact admission module is generated from an actual successful native archive.
import {ACTUAL_NATIVE_REPLAY_PIN as PIN} from "./actual-native-replay-pin.mjs";
const REPLAY_RAW=new WeakSet(),REPLAY_NORMALIZED=new WeakSet();
const stableReplay=x=>Array.isArray(x)?x.map(stableReplay):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stableReplay(x[k])])):x;
const replaySHA=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),n=>n.toString(16).padStart(2,"0")).join("");
export async function readActualNativeReplay(raw,auditRaw){
 if(!PIN||PIN.private!==true||PIN.public!==false||PIN.actual_native_only!==true||PIN.actual_native_full_packet_sha256!==await replaySHA(raw)||PIN.actual_native_full_packet_bytes!==raw.byteLength||PIN.independent_native_audit_sha256!==await replaySHA(auditRaw))throw Error("HOLD exact actual native replay pin");
 const audit=JSON.parse(new TextDecoder().decode(auditRaw)),s=JSON.parse(new TextDecoder().decode(raw));
 if(audit.schema!=="vc-independent-actual-native-current-v4-paid-spear-close-packet/1"||!Number.isSafeInteger(audit.actual_native_current_paid_spear_id)||audit.actual_native_current_paid_spear_id===8||JSON.stringify(audit.actual_native_paid_fee)!=="[30,20,0]"||!(audit.actual_native_paid_spawn_tick>audit.actual_native_paid_order_tick)||!s.actors.some(x=>x.id===audit.actual_native_current_paid_spear_id&&x.kind==="spear"&&x.seat===0&&x.team===0&&x.mode==="idle"&&x.visual?.clip==="idle"&&JSON.stringify(stableReplay(x))===JSON.stringify(stableReplay(audit.actual_current_paid_spear_row)))||audit.actual_native_stage_pass!==true||audit.actual_native_routed_camera!==true||audit.actual_native_camera_not_synthetic!==true||audit.actual_native_raw_browser_touch!==false||audit.actual_webgpu_rendered!==false||audit.public!==false||audit.actual_native_full_packet_sha256!==PIN.actual_native_full_packet_sha256||audit.actual_native_full_packet_bytes!==raw.byteLength||audit.actual_native_frozen_tick!==s.tick||audit.actual_native_frozen_sequence!==s.sequence||JSON.stringify(stableReplay(audit.actual_native_close_view))!==JSON.stringify(stableReplay(s.view))||!exactRiverwoodLiveHeader(s)||!s.paused||s.input_allowed||s.view.orthographic_size!==12)throw Error("HOLD exact actual native replay receipt");
 REPLAY_RAW.add(s);return s;
}
export const isActualNativeReplaySource=s=>REPLAY_RAW.has(s)&&exactRiverwoodLiveHeader(s)&&s.paused&&!s.input_allowed;
export function markActualNativeReplayNormalized(raw,s){
 if(!isActualNativeReplaySource(raw)||!exactRiverwoodLiveHeader(s)||!s.paused||s.input_allowed||s===raw||Object.keys(s).length!==Object.keys(raw).length||Object.keys(raw).some(k=>k!=="terrain"&&s[k]!==raw[k])||Object.keys(raw.terrain).some(k=>s.terrain[k]!==raw.terrain[k]))throw Error("HOLD exact native replay normalization");
 REPLAY_NORMALIZED.add(s);return s;
}
export const realRiverwoodNativeReplay=s=>REPLAY_NORMALIZED.has(s)&&exactRiverwoodLiveHeader(s)&&s.paused&&!s.input_allowed;
export const realRiverwoodCurrent=s=>realRiverwoodFrozen(s)||realRiverwoodLive(s)||realRiverwoodNativeReplay(s);
