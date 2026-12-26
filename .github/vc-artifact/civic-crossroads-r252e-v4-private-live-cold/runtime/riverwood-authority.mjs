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
export const realRiverwoodCurrent=s=>realRiverwoodFrozen(s)||realRiverwoodLive(s);
