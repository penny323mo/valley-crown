const SHA=/^[0-9a-f]{64}$/;
const scopes=['private-source-candidate','private-admitted-release'];
const sameKeys=(obj,keys)=>obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).sort().join(',')===keys.slice().sort().join(',');
const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
function validateManifest(v){
 if(!sameKeys(v,['schema','release','scope','public','fresh_only','latest_entry_reference_sha256','routes'])||v.schema!=='vc-unified-private-menu/1'||!/^r[1-9]\d*$/.test(v.release)||!scopes.includes(v.scope)||v.public!==false||v.fresh_only!==true||!SHA.test(v.latest_entry_reference_sha256)||!Array.isArray(v.routes)||v.routes.length!==3)throw Error('manifest rejected');
 for(let i=0;i<3;i++){
  const r=v.routes[i], n=(i+1)*2;
  if(!sameKeys(r,['id','title','description','scope','label','reason','admission','entry','entry_sha256','entry_bytes','pack_sha256','pack_bytes','stage_sha256','proof_refs','launch_proof','map'])||r.id!==['duel','crossroads','parallel'][i]||![r.title,r.description,r.scope,r.label,r.reason].every(t=>typeof t==='string'&&t.length<=200)||!/^frontier-[a-z0-9-]+\.html$/.test(r.entry)||![r.entry_sha256,r.pack_sha256,r.stage_sha256].every(h=>SHA.test(h))||![r.entry_bytes,r.pack_bytes].every(d=>Number.isSafeInteger(d)&&d>0)||r.entry_bytes>131072||typeof r.proof_refs!=='object'||!Object.values(r.proof_refs).every(x=>SHA.test(x)))throw Error('route rejected');
  if(r.admission==='held'){if(r.launch_proof!==null)throw Error('held proof rejected')}
  else if(r.admission==='private-play'){const p=r.launch_proof;if(v.scope!=='private-admitted-release'||!r.entry.endsWith('-'+r.entry_sha256+'.html')||!sameKeys(p,['entry_sha256','pack_sha256','stage_sha256','exact_browser_receipt_sha256','native_gameplay_receipt_sha256','full_visual_receipt_sha256','private_access_receipt_sha256','exact_scope','actual_browser','gameplay','visual','private_access','fresh_only'])||p.entry_sha256!==r.entry_sha256||p.pack_sha256!==r.pack_sha256||p.stage_sha256!==r.stage_sha256||![p.exact_browser_receipt_sha256,p.native_gameplay_receipt_sha256,p.full_visual_receipt_sha256,p.private_access_receipt_sha256].every(x=>SHA.test(x))||p.exact_scope!==true||p.actual_browser!==true||p.gameplay!==true||p.visual!==true||p.private_access!==true||p.fresh_only!==true)throw Error('admission rejected')}
  else throw Error('unknown admission');
  const m=r.map;
  if(!sameKeys(m,['coordinate','boundary','seats','stocks','flags','roads','ridge_points','known_ring','map_side','source_note','map_source_sha256'])||!['square','axial-projected'].includes(m.coordinate)||![m.seats,m.boundary,m.stocks,m.flags,m.roads,m.ridge_points].every(Array.isArray)||m.stocks.length>512||m.ridge_points.length>10000||m.roads.length>100||!SHA.test(m.map_source_sha256)||typeof m.source_note!=='string'||!Number.isInteger(m.map_side)||m.seats.length!==n||!m.boundary.every(point)||!m.flags.every(point)||!m.ridge_points.every(point)||!m.roads.every(row=>Array.isArray(row)&&row.every(point))||!m.stocks.every(z=>point(z.at)&&[0,1,2].includes(z.kind))||!m.seats.every(z=>point(z.keep)&&point(z.entry)&&[0,1].includes(z.team))||m.seats.filter(z=>z.team===0).length!==n/2)throw Error('map rejected')
 }
 return v;
}
function canLaunch(m,r){return m.scope==='private-admitted-release'&&r.admission==='private-play'&&r.launch_proof?.actual_browser===true&&r.launch_proof?.exact_scope===true&&r.launch_proof?.gameplay===true&&r.launch_proof?.visual===true&&r.launch_proof?.private_access===true&&r.launch_proof?.fresh_only===true}
function entryURL(base,route,manifest){
 if(!canLaunch(manifest,route))throw Error('not admitted');
 const u=new URL(route.entry,base);
 if(u.origin!==base.origin||u.pathname!==base.pathname+route.entry||u.search||u.hash)throw Error('invalid route');
 return u;
}
async function boundedVerified(url,sha,limit,fetcher=fetch){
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

const ROOT=new URL('./',location.href), maps=document.getElementById('maps'), status=document.getElementById('status'), retry=document.getElementById('retry'), stage=document.getElementById('stage');
const svgNS='http://www.w3.org/2000/svg';
const element=(name,text,clazz)=>{const n=document.createElement(name);if(text!=null)n.textContent=text;if(clazz)n.className=clazz;return n};
function shape(name,attrs,parent){const node=document.createElementNS(svgNS,name);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,String(v));if(parent)parent.append(node);return node}
function schematic(map,id){
 // Only pinned authored map-coordinate data. Decorative lineweight does not imply terrain collision or runtime visibility.
 const xs=map.boundary.map(x=>x[0]),ys=map.boundary.map(x=>x[1]), maxX=Math.max(...xs),minX=Math.min(...xs),maxY=Math.max(...ys),minY=Math.min(...ys);
 const s=Math.min(284/(maxX-minX),173/(maxY-minY)),project=([x,y])=>[160+(x-(minX+maxX)/2)*s,100+(y-(minY+maxY)/2)*s];
 const pts=p=>p.map(project).map(x=>x.join(',')).join(' ');
 const svg=shape('svg',{viewBox:'0 0 320 200',role:'img','aria-label':'原始地圖佈局示意；非遊戲截圖'},null);
 const defs=shape('defs',{},svg), clip=shape('clipPath',{id:'clip-'+id},defs);shape('polygon',{points:pts(map.boundary)},clip);
 shape('polygon',{points:pts(map.boundary),fill:'#142820',stroke:'#9a874d','stroke-width':1.3},svg);
 const g=shape('g',{'clip-path':'url(#clip-'+id+')'},svg);
 shape('polygon',{points:pts(map.boundary),fill:'#385337',opacity:.9},g);
 // The square ring is precisely the source inner-ring band with two-cell thickness and exact gate width.
 if(map.known_ring){const r=map.known_ring.radius,k=map.known_ring.gate_half_width;
  for(const x of [-1,1])for(const y of [-1,1]){
   shape('polyline',{points:pts([[x*k,y*r],[x*r,y*r],[x*r,y*k]]),fill:'none',stroke:'#a8ab81','stroke-width':Math.max(1,5*s),opacity:.7},g);
  }
 }
 for(const road of map.roads)shape('polyline',{points:pts(road),stroke:'#b7a77b','stroke-width':1.4,fill:'none',opacity:.78},g);
 if(map.ridge_points.length){const path=map.ridge_points.map(p=>{const [x,y]=project(p);return 'M'+x.toFixed(2)+','+y.toFixed(2)+'h'+Math.max(.8,s).toFixed(2)}).join('');shape('path',{d:path,stroke:'#849382','stroke-width':1,opacity:.82,fill:'none'},g)}
 const palette=['#dfd69c','#9aba72','#a4bac3'];
 for(const z of map.stocks){const [x,y]=project(z.at);shape('circle',{cx:x,cy:y,r:1.9,fill:palette[z.kind],opacity:.95},g)}
 for(const z of map.flags){const [x,y]=project(z);shape('path',{d:`M${x},${y-3.5}l3.5,3.5l-3.5,3.5l-3.5,-3.5z`,fill:'#e3c67c',stroke:'#273527','stroke-width':.7},g)}
 for(const z of map.seats){const [x,y]=project(z.keep),col=z.team===0?'#67bcdb':'#d8876b';shape('circle',{cx:x,cy:y,r:7,fill:z.team===0?'#5393b2':'#a76354',opacity:.32,stroke:col,'stroke-width':1},g);shape('path',{d:`M${x-4},${y+4}v-7l2.3,1.4 1.7-3 1.7,3 2.3-1.4v7z`,fill:col,stroke:'#18271c','stroke-width':.7},g)}
 return svg;
}
let active=null,pending=false;
async function enter(manifest,r,button){
 if(pending||manifest!==active||!canLaunch(manifest,r))return;
 pending=true;button.disabled=true;status.textContent='核對戰局入口……';
 try{
  const u=entryURL(ROOT,r,manifest);const bytes=await boundedVerified(u,r.entry_sha256,131072);
  if(bytes.length!==r.entry_bytes)throw Error('entry size mismatch');
  // Mutating query only on verified immutable target; no cross-origin or path substitution.
  u.searchParams.set('release',manifest.release);u.searchParams.set('entry_sha256',r.entry_sha256);u.searchParams.set('pack_sha256',r.pack_sha256);
  if(active!==manifest)throw Error('stale manifest');location.assign(u.href);
 }catch(_){pending=false;button.disabled=false;status.textContent='入口核對失敗，未開始戰局。請重試。'}
}
function render(v){
 maps.replaceChildren();active=v;stage.textContent=v.scope==='private-admitted-release'?'私人已核准版本':'私人工程候選';
 for(const r of v.routes){
  const tile=element('section',null,'tile'),frame=element('div',null,'mapframe'),n=r.map.seats.length,format=element('span',n/2+'V'+n/2,'format');
  frame.append(format,schematic(r.map,r.id));tile.append(frame);
  const detail=element('article');detail.append(element('h3',r.title),element('h4',r.description),element('p',r.map.source_note,'source'),element('span',r.label,'state'),element('p',r.reason,'reason'));tile.append(detail);
  const b=element('button',canLaunch(v,r)?'開始戰局':'尚未開放','launch');b.type='button';b.disabled=!canLaunch(v,r);b.setAttribute('aria-label',r.title+'：'+(b.disabled?r.reason:'開始戰局'));b.addEventListener('click',e=>{if(e.isTrusted)enter(v,r,b)});tile.append(b);maps.append(tile)
 }
 maps.setAttribute('aria-busy','false');
 status.textContent=v.routes.some(r=>canLaunch(v,r))?'已核准的戰場可直接開始；新戰局不沿用舊存檔。':'此乃私人候選入口設計，未完成的戰場不開放。';
}
async function load(){
 if(pending)return;pending=true;maps.setAttribute('aria-busy','true');retry.hidden=true;status.textContent='正在核對候選資料';
 try{
  const sha=document.querySelector('meta[name="vc-manifest-sha256"]').content,url=new URL('manifest-r56-unified.json',ROOT);
  const bytes=await boundedVerified(url,sha,196608);const v=validateManifest(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)));render(v);
 }catch(_){active=null;maps.replaceChildren();maps.setAttribute('aria-busy','false');retry.hidden=false;status.textContent='版本不能核對，未開放戰場。';}
 finally{pending=false}
}
retry.addEventListener('click',e=>{if(e.isTrusted)load()});load();
