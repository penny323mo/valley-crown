/** R90 source-only private optional renderer admission. No native state or
 * GPU fence changes; estimates from exact pinned original asset inventory.
 * No fake runtime GPU/heap measurement and no automatic HD downgrade. */
const MiB=1024*1024;
const need=(x,m)=>{if(!x)throw Error('R90 resource HOLD: '+m)};
const valid=(x)=>Number.isSafeInteger(x)&&x>=0;
const hex=/^[a-f0-9]{64}$/;
const total=(rows,k)=>rows.reduce((n,r)=>n+r[k],0);
export const PRIVATE_RESEARCH_CAPS=Object.freeze({
 // Scope: optional renderer estimated allocations only, not total system.
 // Explicit fail-closed research policy ceilings, NOT known device limits.
 estimatedMipBytes:192*MiB, estimatedResidentCpuBytes:192*MiB,
 temporaryCpuBytes:32*MiB, maxConcurrentDecodes:1, startupWallMs:30000
});
function exactRecord(index,path){
 const r=index.records?.[path];
 need(r&&r.path===path&&hex.test(r.sha256)&&['bytes','image_slots','decoded_rgba8_bytes','estimated_mip_bytes','declared_glb_buffer_bytes'].every(k=>valid(r[k])),'unknown/unbudgeted asset '+path);
 return r;
}
function estimate(rows){return {
 estimatedMipBytes:total(rows,'estimated_mip_bytes'),
 estimatedResidentCpuBytes:total(rows,'decoded_rgba8_bytes')+total(rows,'declared_glb_buffer_bytes'),
 encodedSourceBytes:total(rows,'bytes')
};}
export function currentRoleRows({snapshot,catalog,isCurrentVisible,cameraNear,currentFlagKey}){
 need(snapshot?.active===true&&Array.isArray(catalog?.roles)&&Array.isArray(catalog?.statics)&&typeof isCurrentVisible==='function'&&typeof cameraNear==='function'&&typeof currentFlagKey==='function','actual admitted current snapshot and existing scene predicates');
 const rows=[...catalog.roles,...catalog.statics],byKey=new Map(rows.map(r=>[r.key,r]));
 need(byKey.size===rows.length&&rows.every(r=>r.actual_reusable_audit&&Array.isArray(r.source_license_pins)&&r.source_license_pins.length&&!r.world_geometry),'original audited role catalogue unchanged');
 // R33 current nonwood factory actually requires both static source templates
 // even if one is off camera. Their real dependencies remain.
 const requested=new Set(['stock:0','stock:2']);
 const near=a=>isCurrentVisible(snapshot,a.cell)&&cameraNear(snapshot.view,a.world);
 for(const a of snapshot.actors??[])if(near(a))requested.add('actor:'+a.kind+':'+a.team);
 for(const a of snapshot.flags??[])if(near(a)){const k=currentFlagKey(a);need(k,'visible flag lacks exact source family');requested.add(k);}
 for(const a of snapshot.sites??[])if(near(a)||a.footprint?.some(c=>isCurrentVisible(snapshot,c)&&cameraNear(snapshot.view,[c[0]*snapshot.terrain.cell_m,0,c[1]*snapshot.terrain.cell_m]))){
  const k='site:'+a.kind+':'+a.team+':'+(a.done?'complete':'construction');
  // Other buildings remain on current exact dedicated paid/settlement lanes.
  if(byKey.has(k))requested.add(k);
 }
 need([...requested].every(k=>byKey.has(k)),'unsupported visible role family; no generic substitute');
 return Object.freeze({keys:[...requested].sort(),rows:rows.filter(r=>requested.has(r.key)),omitted:rows.filter(r=>!requested.has(r.key)).map(r=>r.key)});
}
export function preflightOpening({index,mode,rolePlan,caps=PRIVATE_RESEARCH_CAPS}){
 need(index?.schema==='vc-r90-optional-source-byte-budget-rows/1'&&hex.test(index.source_stage_sha256)&&hex.test(index.source_browser_sha256),'exact audited index contract');
 need(Object.hasOwn(index.hd_mode_files,mode),'explicit HD tier required');
 // Known exact R87 opening graph; unknown future paid sources must receive
 // a new explicit audited inventory before allocation, not arbitrary proxies.
 const rolePaths=new Set(rolePlan.rows.map(r=>r.file));
 const fixed=Object.keys(index.records).filter(p=>!p.startsWith('roles/')&&!p.startsWith('statics/')&&!p.startsWith('flags/')&&!p.startsWith('hd-material-r54/'));
 const paths=[...new Set([...fixed,...rolePaths,...index.hd_mode_files[mode]])];
 const rows=paths.map(p=>exactRecord(index,p));
 for(const r of rolePlan.rows){const a=exactRecord(index,r.file);need(a.sha256===r.sha256&&a.bytes===r.bytes,'role exact catalogue bytes '+r.key);}
 const estimates=estimate(rows);
 const eligible=estimates.estimatedMipBytes<=caps.estimatedMipBytes&&estimates.estimatedResidentCpuBytes<=caps.estimatedResidentCpuBytes&&rows.every(r=>r.bytes+r.decoded_rgba8_bytes+r.declared_glb_buffer_bytes<=caps.temporaryCpuBytes);
 return Object.freeze({eligible,mode,paths,roleKeys:rolePlan.keys.slice(),omittedRoleKeys:rolePlan.omitted.slice(),estimates,caps:{...caps},scope:'preflight estimate only; actual capacity unknown; no native fallback disabled'});
}
export function createScopedBudget({index,plan,assertCurrent,onDiagnostic=()=>{},clock=()=>performance.now()}){
 need(plan?.eligible===true&&typeof assertCurrent==='function','preflight not admitted');
 const cap=plan.caps,whitelist=new Set(plan.paths),controller=new AbortController(),deadline=clock()+cap.startupWallMs;
 let active=null,closed=false,serial=0,residentMip=0,residentCPU=0,phase='preparing';
 const owners=new Map();
 const report=(kind,extra={})=>onDiagnostic({kind:'r90-resource-budget',event:kind,phase,estimatedResidentMipBytes:residentMip,estimatedResidentCpuBytes:residentCPU,activeEstimatedTemporaryCpuBytes:active?.temporary??0,reservations:owners.size,scope:'optional estimates only, no actual memory measurement',...extra});
 function abort(reason){if(closed)return;closed=true;phase='aborted';controller.abort(reason);report('abort',{reason});}
 function check(){try{need(!closed&&!controller.signal.aborted,'budget closed');need(assertCurrent()===true,'native session/model changed or hidden');need(phase!=='preparing'||clock()<deadline,'bounded startup expired');}catch(e){abort(String(e));throw e}}
 function reserve(path,pin){
  try{check();need(whitelist.has(path),'unplanned future resource '+path);const r=exactRecord(index,path);
   need(pin?.sha256===r.sha256&&pin?.bytes===r.bytes,'exact caller source pin mismatch '+path);
   need(!active&&cap.maxConcurrentDecodes===1,'one bounded parse/decode lane');
   const temporary=r.bytes+r.decoded_rgba8_bytes+r.declared_glb_buffer_bytes;
   const cpu=r.decoded_rgba8_bytes+r.declared_glb_buffer_bytes;
   need(temporary<=cap.temporaryCpuBytes&&residentMip+r.estimated_mip_bytes<=cap.estimatedMipBytes&&residentCPU+cpu<=cap.estimatedResidentCpuBytes,'estimated allocation ceiling before decode '+path);
   const token=Object.freeze({id:++serial,path,temporary,cpu,mip:r.estimated_mip_bytes});active=token;report('reserved',{path,estimatedTemporaryCpuBytes:temporary});return token;
  }catch(e){abort(String(e));throw e}
 }
 function settle(token,disposeActual){
  need(active===token,'exact reservation identity');active=null;
  // Even cancellation may leave an object from an uninterruptible parse:
  // dispose it before throwing or scheduling another source.
  if(closed||controller.signal.aborted){disposeActual?.();throw Error('R90 resource HOLD: parse settled after abort');}
  need(typeof disposeActual==='function','actual creator-owned disposer required');
  residentMip+=token.mip;residentCPU+=token.cpu;owners.set(token.id,{token,disposeActual});report('committed',{path:token.path});
 }
 function failed(token,reason){need(active===token,'exact reservation identity');active=null;abort(String(reason));}
 function release(id){const x=owners.get(id);if(!x)return false;try{x.disposeActual()}catch(e){abort('actual resource disposer fault '+String(e));throw e}owners.delete(id);residentMip-=x.token.mip;residentCPU-=x.token.cpu;report('released',{path:x.token.path});return true;}
 function completeStartup(){check();need(!active,'unsettled decode lane');phase='ready';report('startup_ready');}
 function dispose(reason='optional renderer closed'){abort(reason);for(const id of [...owners.keys()].reverse())release(id);}
 return Object.freeze({signal:controller.signal,check,reserve,settle,failed,release,completeStartup,abort,dispose,diagnostics:()=>({closed,phase,residentMip,residentCPU,pending:!!active,deadline})});
}
