const SHA=/^[0-9a-f]{64}$/;
const scopes=['private-source-candidate','private-admitted-release'];
const sameKeys=(obj,keys)=>obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).sort().join(',')===keys.slice().sort().join(',');
const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
export function validateManifest(v){
 if(!sameKeys(v,['schema','release','scope','public','fresh_only','latest_entry_reference_sha256','routes'])||v.schema!=='vc-unified-private-menu/1'||!/^r[1-9]\d*$/.test(v.release)||!scopes.includes(v.scope)||v.public!==false||v.fresh_only!==true||!SHA.test(v.latest_entry_reference_sha256)||!Array.isArray(v.routes)||v.routes.length!==3)throw Error('manifest rejected');
 for(let i=0;i<3;i++){
  const r=v.routes[i], n=(i+1)*2;
  if(!sameKeys(r,['id','title','description','scope','label','reason','admission','entry','entry_sha256','entry_bytes','pack_sha256','pack_bytes','stage_sha256','proof_refs','launch_proof','map'])||r.id!==['duel','crossroads','parallel'][i]||![r.title,r.description,r.scope,r.label,r.reason].every(t=>typeof t==='string'&&t.length<=200)||!/^frontier-[A-Za-z0-9-]+\.html$/.test(r.entry)||![r.entry_sha256,r.pack_sha256,r.stage_sha256].every(h=>SHA.test(h))||![r.entry_bytes,r.pack_bytes].every(d=>Number.isSafeInteger(d)&&d>0)||r.entry_bytes>131072||typeof r.proof_refs!=='object'||!Object.values(r.proof_refs).every(x=>SHA.test(x)))throw Error('route rejected');
  if(r.admission==='held'){if(r.launch_proof!==null)throw Error('held proof rejected')}
  else if(r.admission==='private-play'){const p=r.launch_proof;if(v.scope!=='private-admitted-release'||!r.entry.endsWith('-'+r.entry_sha256+'.html')||!sameKeys(p,['entry_sha256','pack_sha256','stage_sha256','exact_browser_receipt_sha256','native_gameplay_receipt_sha256','full_visual_receipt_sha256','private_access_receipt_sha256','exact_scope','actual_browser','gameplay','visual','private_access','fresh_only'])||p.entry_sha256!==r.entry_sha256||p.pack_sha256!==r.pack_sha256||p.stage_sha256!==r.stage_sha256||![p.exact_browser_receipt_sha256,p.native_gameplay_receipt_sha256,p.full_visual_receipt_sha256,p.private_access_receipt_sha256].every(x=>SHA.test(x))||p.exact_scope!==true||p.actual_browser!==true||p.gameplay!==true||p.visual!==true||p.private_access!==true||p.fresh_only!==true)throw Error('admission rejected')}
  else throw Error('unknown admission');
  const m=r.map;
  if(!sameKeys(m,['coordinate','boundary','seats','stocks','flags','roads','ridge_points','known_ring','map_side','source_note','map_source_sha256'])||!['square','axial-projected'].includes(m.coordinate)||![m.seats,m.boundary,m.stocks,m.flags,m.roads,m.ridge_points].every(Array.isArray)||m.stocks.length>512||m.ridge_points.length>10000||m.roads.length>100||!SHA.test(m.map_source_sha256)||typeof m.source_note!=='string'||!Number.isInteger(m.map_side)||m.seats.length!==n||!m.boundary.every(point)||!m.flags.every(point)||!m.ridge_points.every(point)||!m.roads.every(row=>Array.isArray(row)&&row.every(point))||!m.stocks.every(z=>point(z.at)&&[0,1,2].includes(z.kind))||!m.seats.every(z=>point(z.keep)&&point(z.entry)&&[0,1].includes(z.team))||m.seats.filter(z=>z.team===0).length!==n/2)throw Error('map rejected')
 }
 return v;
}
export function canLaunch(m,r){return m.scope==='private-admitted-release'&&r.admission==='private-play'&&r.launch_proof?.actual_browser===true&&r.launch_proof?.exact_scope===true&&r.launch_proof?.gameplay===true&&r.launch_proof?.visual===true&&r.launch_proof?.private_access===true&&r.launch_proof?.fresh_only===true}
export function entryURL(base,route,manifest){
 if(!canLaunch(manifest,route))throw Error('not admitted');
 const u=new URL(route.entry,base);
 if(u.origin!==base.origin||u.pathname!==base.pathname+route.entry||u.search||u.hash)throw Error('invalid route');
 return u;
}
export async function boundedVerified(url,sha,limit,fetcher=fetch){
 if(!SHA.test(sha)||!globalThis.crypto?.subtle)throw Error('secure digest required');
 const fresh=new URL(url);fresh.searchParams.set('verify',crypto.randomUUID());
 const res=await fetcher(fresh,{cache:'no-store',redirect:'error',credentials:'same-origin'});
 if(!res.ok||res.redirected||new URL(res.url).href!==fresh.href)throw Error('unexpected response');
 const len=res.headers.get('content-length');if(len!==null&&(!/^\d+$/.test(len)||Number(len)>limit))throw Error('oversize');
 const reader=res.body?.getReader();if(!reader)throw Error('bounded stream required');
 let chunks=[],size=0;try{while(true){const q=await reader.read();if(q.done)break;size+=q.value.byteLength;if(size>limit){await reader.cancel();throw Error('oversize')}chunks.push(q.value)}}finally{reader.releaseLock()}
 const bytes=new Uint8Array(size);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.byteLength}
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(digest!==sha)throw Error('digest mismatch');return bytes;
}
