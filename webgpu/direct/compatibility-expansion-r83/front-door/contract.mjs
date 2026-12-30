const HEX=/^[a-f0-9]{64}$/;
const isHash=x=>typeof x==='string'&&HEX.test(x);
const sized=x=>Number.isSafeInteger(x)&&x>0;
const modeIds=['duel','crossroads','parallel'];
const teams=[1,2,3];
const routePattern=/^play\/releases\/r[1-9]\d*-[a-f0-9]{64}\/frontier-[A-Za-z0-9-]+\.html$/;
export function validate(m){
 if(m?.schema!=='vc-single-front-door/1'||m?.scope!=='private-source-candidate'&&m?.scope!=='approved-release'||m?.fresh_only!==true||!/^r[1-9]\d*$/.test(m?.release)||m?.modes?.length!==3)throw Error('bad manifest');
 if(m.observedPreview!==null&&m.observedPreview!==undefined){const v=m.observedPreview;if(m.scope!=='private-source-candidate'||v.id!=='crossroads'||!isHash(v.sha256)||v.filename!=='observed-'+v.sha256+'.png'||!sized(v.bytes)||v.bytes>1200000||!isHash(v.capture_receipt_sha256)||v.stage_sha256!==m.modes[1].stage_sha256||v.capture_receipt_sha256!==m.modes[1].observed_receipt_sha256||v.actual_native_battle!==true)throw Error('bad observational preview');}
 for(let i=0;i<3;i++){
 const r=m.modes[i];if(r.id!==modeIds[i]||r.perTeam!==teams[i]||typeof r.name!=='string'||typeof r.holdReason!=='string'||!isHash(r.stage_sha256)||!isHash(r.entry_sha256)||!isHash(r.pack_sha256)||!sized(r.entry_bytes)||r.entry_bytes>131072||!sized(r.pack_bytes)||!isHash(r.observed_receipt_sha256))throw Error('bad mode');
 if(r.admission==='held'){if(r.route!==null||r.admissionProof!==null||r.preview!==null)throw Error('held route exposed');continue}
 const p=r.admissionProof;
 if(m.scope!=='approved-release'||r.admission!=='single-start-qualified'||!routePattern.test(r.route)||!r.route.includes('/frontier-')||!p||p.entry_sha256!==r.entry_sha256||p.pack_sha256!==r.pack_sha256||p.stage_sha256!==r.stage_sha256||!isHash(p.immutable_closure_sha256)||!isHash(p.actual_browser_receipt_sha256)||!isHash(p.native_start_receipt_sha256)||!isHash(p.access_receipt_sha256)||!isHash(p.actual_publication_receipt_sha256)||!r.route.includes('-'+p.immutable_closure_sha256+'/')||p.trusted_one_start!==true||p.actual_battle!==true||p.actual_paid_gameplay!==true||p.same_native_model!==true||p.scope_exact!==true||p.fresh_only!==true)throw Error('not qualified');
 const v=r.preview;if(v!==null&&(!isHash(v?.sha256)||v.filename!=='preview-'+v.sha256+'.webp'||!sized(v.bytes)||v.bytes>1200000||v.stage_sha256!==r.stage_sha256||v.entry_sha256!==r.entry_sha256||!isHash(v.capture_receipt_sha256)||v.actual_native_battle!==true))throw Error('invalid preview');
 }
 return m;
}
export const admitted=(m,r)=>m.scope==='approved-release'&&r.admission==='single-start-qualified'&&m.modes.includes(r);
export function exactRoute(base,m,r){
 if(!admitted(m,r))throw Error('held');
 const u=new URL(r.route,base);if(u.origin!==base.origin||u.pathname!==base.pathname+r.route||u.search||u.hash)throw Error('bad route');return u;
}
export async function verifiedBytes(url,hash,limit,exactSize=null,fetcher=fetch){
 if(!isHash(hash)||!globalThis.crypto?.subtle||!sized(limit))throw Error('secure digest required');
 const fresh=new URL(url);fresh.searchParams.set('verify',crypto.randomUUID());const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),12000);
 try{
 const res=await fetcher(fresh,{cache:'no-store',redirect:'error',credentials:'same-origin',signal:ctrl.signal});
 if(!res.ok||res.redirected||res.url!==fresh.href)throw Error('unexpected response');
 const claimed=res.headers.get('content-length');if(claimed!==null&&(!/^\d+$/.test(claimed)||+claimed>limit))throw Error('oversize');
 const reader=res.body?.getReader();if(!reader)throw Error('bounded body unavailable');let chunks=[],n=0;
 try{while(true){const q=await reader.read();if(q.done)break;n+=q.value.byteLength;if(n>limit){await reader.cancel();throw Error('oversize')}chunks.push(q.value)}}finally{reader.releaseLock()}
 if(exactSize!==null&&n!==exactSize)throw Error('size mismatch');
 const bytes=new Uint8Array(n);let k=0;for(const c of chunks){bytes.set(c,k);k+=c.byteLength}
 const actual=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');if(actual!==hash)throw Error('integrity mismatch');return bytes;
 }finally{clearTimeout(timer)}
}
