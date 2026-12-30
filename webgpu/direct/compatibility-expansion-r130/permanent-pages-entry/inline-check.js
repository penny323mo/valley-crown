/* VC latest gate v2 + R130 migration floor: same-origin, one native title, never start game. */
const SCHEMA='vc-latest-pointer/2', RELEASE='vc-qualified-release/2';
const HEX=/^[a-f0-9]{64}$/;
const R=/^r([1-9]\d{0,8})$/;
const ENTRY=/^frontier-[A-Za-z0-9-]+\.html$/;
const MAX_POINTER=4096,MAX_MANIFEST=524288,MAX_ENTRY=131072;
const validHash=x=>typeof x==='string'&&HEX.test(x);
const positive=x=>Number.isSafeInteger(x)&&x>0;
const keys=(o,k)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).sort().join('|')===k.slice().sort().join('|');
const safeFile=p=>typeof p==='string'&&p.length<=240&&p.split('/').every(s=>/^[A-Za-z0-9._-]+$/.test(s)&&s!=='.'&&s!=='..');
const err=(code,msg)=>Object.assign(new Error(msg),{code});
const utf8=new TextEncoder();
const decode=b=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
async function digest(bytes,cryptoApi=globalThis.crypto){if(!cryptoApi?.subtle)throw err('crypto','secure digest unavailable');return Array.from(new Uint8Array(await cryptoApi.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('')}
function version(r){const m=typeof r==='string'&&r.match(R);if(!m)throw err('version','invalid release');return Number(m[1])}
function exactUrl(base,path){
 if(!safeFile(path))throw err('path','unsafe path');
 const u=new URL(path,base);
 if(u.origin!==base.origin||u.pathname!==base.pathname+path||u.search||u.hash)throw err('path','nonlocal route');
 return u;
}
function cleanBase(base){
 if(!(base instanceof URL)||base.protocol!=='https:'||!base.pathname.endsWith('/')||base.search||base.hash||base.username||base.password)throw err('origin','secure same-origin app root required');
 return base;
}
function validatePointer(p){
 if(p?.schema!==SCHEMA)throw err('pointer','latest pointer absent or incompatible');
 if(p.state==='hold'){
  if(!keys(p,['schema','state','last_known_public_release','candidate','reason'])||!R.test(p.last_known_public_release)||!R.test(p.candidate)||typeof p.reason!=='string'||p.reason.length>240)throw err('pointer','invalid hold pointer');
  return p;
 }
 if(!keys(p,['schema','state','release','closure_sha256','manifest'])||p.state!=='qualified'||!R.test(p.release)||!validHash(p.closure_sha256)||!keys(p.manifest,['path','bytes','sha256'])||!positive(p.manifest.bytes)||p.manifest.bytes>MAX_MANIFEST||!validHash(p.manifest.sha256)||p.manifest.path!=='play/releases/'+p.release+'-'+p.closure_sha256+'/release-manifest.json')throw err('pointer','invalid qualified latest pointer');
 return p;
}
function validProof(p){
 return keys(p,['scope','mode','exact_stage_sha256','native_pack_sha256','actual_browser_receipt_sha256','native_gameplay_receipt_sha256','release_admission_receipt_sha256','actual_browser','actual_native_title_start','actual_paid_gameplay','exact_scope','public_access_approved','fresh_only','no_auto_start'])
 && p.scope==='independently-qualified-exact-release'
 && ['duel','crossroads','parallel'].includes(p.mode)
 && [p.exact_stage_sha256,p.native_pack_sha256,p.actual_browser_receipt_sha256,p.native_gameplay_receipt_sha256,p.release_admission_receipt_sha256].every(validHash)
 && ['actual_browser','actual_native_title_start','actual_paid_gameplay','exact_scope','public_access_approved','fresh_only','no_auto_start'].every(k=>p[k]===true);
}
async function validateManifest(m,p,cryptoApi=globalThis.crypto){
 if(!keys(m,['schema','release','closure_sha256','entry','proof','files'])||m.schema!==RELEASE||m.release!==p.release||m.closure_sha256!==p.closure_sha256||!validProof(m.proof)||!keys(m.entry,['path','bytes','sha256'])||!ENTRY.test(m.entry.path)||!positive(m.entry.bytes)||m.entry.bytes>MAX_ENTRY||!validHash(m.entry.sha256)||!m.files||Array.isArray(m.files)||typeof m.files!=='object')throw err('manifest','release manifest or qualification invalid');
 const rows=Object.entries(m.files).sort(([a],[b])=>a<b?-1:a>b?1:0);
 if(rows.length<2||rows.length>10000)throw err('closure','invalid closure count');
 const lines=[];
 for(const [path,row] of rows){
  if(!safeFile(path)||['release-manifest.json','release-receipt.json'].includes(path)||!keys(row,['bytes','sha256'])||!Number.isSafeInteger(row.bytes)||row.bytes<0||!validHash(row.sha256))throw err('closure','invalid immutable asset');
  lines.push(path+'\0'+row.bytes+'\0'+row.sha256+'\n');
 }
 if(await digest(utf8.encode(lines.join('')),cryptoApi)!==m.closure_sha256)throw err('closure','immutable closure digest mismatch');
 const ent=m.files[m.entry.path];
 if(!ent||ent.bytes!==m.entry.bytes||ent.sha256!==m.entry.sha256)throw err('entry','entry missing from exact closure');
 if(!rows.some(([path,row])=>path.endsWith('.pck')&&row.sha256===m.proof.native_pack_sha256))throw err('pack','exact qualified native pack missing from closure');
 return m;
}
function checkFloor(p,floor){
 if(!floor||!R.test(floor.release)||!validHash(floor.closure_sha256))return;
 const prev=version(floor.release),next=version(p.release);
 if(next<prev)throw err('rollback','server offered older release '+p.release+' after verified '+floor.release);
 if(next===prev&&floor.closure_sha256!==p.closure_sha256)throw err('rollback','same release has a conflicting content digest');
}
async function fetchBounded(url,{limit,expectedBytes=null,expectedSha=null,nonce,fetcher=fetch,cryptoApi=globalThis.crypto,signal,mutable=false}){
 const fresh=new URL(url);fresh.searchParams.set('vc_fresh',nonce);
 const res=await fetcher(fresh.href,{cache:'no-store',redirect:'error',credentials:'same-origin',mode:'same-origin',signal,headers:{'Cache-Control':'no-cache','Pragma':'no-cache'}});
 if(!res.ok||res.redirected||res.url!==fresh.href)throw err('network','latest server response rejected');
 const age=res.headers.get('age');
 // If the edge actually admits serving an old mutable response, hold
 // rather than silently following it. Missing Age is not proof of freshness.
 if(mutable&&age!==null&&(!/^\d+$/.test(age)||Number(age)>60))throw err('edge','latest pointer served from an old edge cache');
 const declared=res.headers.get('content-length');
 if(declared!==null&&(!/^\d+$/.test(declared)||Number(declared)>limit))throw err('size','response too large');
 const reader=res.body?.getReader();if(!reader)throw err('network','bounded response unavailable');
 let n=0,chunks=[];
 try{while(true){const q=await reader.read();if(q.done)break;n+=q.value.byteLength;if(n>limit){await reader.cancel();throw err('size','response too large')}chunks.push(q.value)}}finally{reader.releaseLock()}
 if(expectedBytes!==null&&n!==expectedBytes)throw err('size','exact response size differs');
 const bytes=new Uint8Array(n);let k=0;for(const chunk of chunks){bytes.set(chunk,k);k+=chunk.byteLength}
 if(expectedSha!==null&&await digest(bytes,cryptoApi)!==expectedSha)throw err('integrity','exact response digest differs');
 return {bytes,url:fresh.href,age:age===null?null:Number(age)};
}
async function resolveLatest({base,fetcher=fetch,cryptoApi=globalThis.crypto,nonce,signal,controller=()=>false,floor=null,migration=null}){
 cleanBase(base);
 if(controller())throw err('service-worker','old controlling service worker prevents verified update');
 if(typeof nonce!=='string'||!/^[A-Za-z0-9-]{12,100}$/.test(nonce))throw err('nonce','fresh random nonce required');
 const pointer=validatePointer(decode((await fetchBounded(exactUrl(base,'latest.json'),{limit:MAX_POINTER,nonce,fetcher,cryptoApi,signal,mutable:true})).bytes));
 if(migration!==null&&(!keys(migration,['release','closure_sha256'])||!R.test(migration.release)||!validHash(migration.closure_sha256)))throw err('migration','invalid first-use release anchor');
 if(pointer.state==='hold')return {state:'hold',known:pointer.last_known_public_release,candidate:pointer.candidate,reason:pointer.reason};
 checkFloor(pointer,floor);
 checkFloor(pointer,migration);
 if(controller())throw err('service-worker','old controller appeared during verification');
 const m=await fetchBounded(exactUrl(base,pointer.manifest.path),{limit:MAX_MANIFEST,expectedBytes:pointer.manifest.bytes,expectedSha:pointer.manifest.sha256,nonce,fetcher,cryptoApi,signal});
 const manifest=await validateManifest(decode(m.bytes),pointer,cryptoApi);
 const parent='play/releases/'+pointer.release+'-'+pointer.closure_sha256+'/';
 const route=exactUrl(base,parent+manifest.entry.path);
 const ent=await fetchBounded(route,{limit:MAX_ENTRY,expectedBytes:manifest.entry.bytes,expectedSha:manifest.entry.sha256,nonce,fetcher,cryptoApi,signal});
 if(controller())throw err('service-worker','old controller appeared before launch');
 return {state:'qualified',release:pointer.release,closure_sha256:pointer.closure_sha256,entry_url:ent.url,mode:manifest.proof.mode,native_title_only:true};
}

;(()=>{
 const status=document.getElementById('status'),detail=document.getElementById('detail'),retry=document.getElementById('retry');
 const base=new URL('/valley-crown/',location.origin);
 const validHost=location.origin==='https://penny323mo.github.io'&&[base.pathname,base.pathname+'index.html',base.pathname+'play/',base.pathname+'play/index.html',base.pathname+'builds/vc-e34dd7caadc3/',base.pathname+'builds/vc-e34dd7caadc3/index.html'].includes(location.pathname);
 const requested=new URL(location.href).searchParams.getAll('latest');
 const anchor=requested.length===1&&requested[0].match(/^(r[1-9]\d{0,8})-([a-f0-9]{64})$/);
 const migration=anchor?{release:anchor[1],closure_sha256:anchor[2]}:null;
 base.search='';base.hash='';
 const control=()=>Boolean(navigator.serviceWorker?.controller);
 const floorKey='vc.latest.confirmed.v2:'+base.pathname;
 let epoch=0,active=null,navigated=false,manualUsed=false;
 const show=(headline,note,canRetry)=>{status.textContent=headline;detail.textContent=note;retry.hidden=!canRetry||manualUsed;retry.disabled=!canRetry||manualUsed}
 const readFloor=()=>{try{return JSON.parse(localStorage.getItem(floorKey)||'null')}catch{return null}};
 const writeFloor=x=>{try{localStorage.setItem(floorKey,JSON.stringify({release:x.release,closure_sha256:x.closure_sha256}))}catch{}};
 const errors={
  'service-worker':['舊版仍控制載入','未進入遊戲。請用 Safari 重新開啟最新入口；不會刪除你嘅存檔。'],
  'rollback':['伺服器版本比已確認舊','未載入舊版。請稍後再試。'],
  'edge':['最新版本暫未同步','伺服器回應仍有舊快取，未載入戰局。'],
  'integrity':['遊戲版本核對失敗','未載入舊版或不完整檔案。'],
  'manifest':['遊戲版本未通過驗證','未載入未確認戰局。'],
 };
 async function openLatest(){
  const job=++epoch;active?.abort();const controller=new AbortController();active=controller;navigated=false;
  show('正在確認最新版本','核對遊戲版本；唔會自動載入舊版。',false);
  const timer=setTimeout(()=>controller.abort(),15000);
  try{
   if(!validHost||requested.length>0&&!migration)throw err("migration","unsupported launch or malformed first-use anchor");
   if(!globalThis.isSecureContext||!globalThis.crypto?.randomUUID)throw err('crypto','secure context required');
   const answer=await resolveLatest({base,nonce:crypto.randomUUID(),signal:controller.signal,controller:control,floor:readFloor(),migration});
   if(job!==epoch)return;if(controller.signal.aborted)throw err("timeout","verification timed out");
   if(answer.state==='hold'){show('新版暫未開放','上次已知公開版：'+answer.known.toUpperCase()+'；候選 '+answer.candidate.toUpperCase()+' 尚未通過試玩驗證。',true);return}
   if(control())throw err('service-worker','controller appeared');
   if(navigated)return;navigated=true;writeFloor(answer);
   show('已確認 '+answer.release.toUpperCase(),'進入遊戲主畫面…',false);
   // Exact original native title: user still taps genuine Start once.
   // No JS game command, synthetic click, automatic retry or old fallback.
   location.replace(answer.entry_url);
  }catch(e){
   if(job!==epoch)return;
   const x=errors[e?.code]||['未能確認最新版本','網絡或版本核對失敗，未自動載入任何舊戰局。'];
   show(x[0],x[1],true);
  }finally{clearTimeout(timer);if(active===controller)active=null}
 }
 retry.addEventListener('click',e=>{if(e.isTrusted&&!manualUsed&&!active&&!navigated){manualUsed=true;openLatest()}});
 // Browser back-forward cache may preserve an old launch page. Re-enter
 // only on explicit real return; never poll/reload an active native game.
 addEventListener('pageshow',e=>{if(e.persisted){manualUsed=false;openLatest()}});
 addEventListener('pagehide',()=>{epoch++;active?.abort()});
 openLatest();
})();
