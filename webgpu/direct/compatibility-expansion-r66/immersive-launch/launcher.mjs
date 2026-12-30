import {validateManifest,boundedVerified,entryURL,canLaunch} from './contract.mjs';
const ROOT=new URL('./',location.href), maps=document.getElementById('maps'), status=document.getElementById('status'), retry=document.getElementById('retry'), stage=document.getElementById('stage'),launch=document.getElementById('launch'),shown=document.getElementById('selected-map'),worldArt=document.getElementById('world-art');
const svgNS='http://www.w3.org/2000/svg';
const element=(name,text,clazz)=>{const n=document.createElement(name);if(text!=null)n.textContent=text;if(clazz)n.className=clazz;return n};
function shape(name,attrs,parent){const node=document.createElementNS(svgNS,name);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,String(v));if(parent)parent.append(node);return node}
function schematic(map,id){
 // Only pinned authored map-coordinate data. Decorative lineweight does not imply terrain collision or runtime visibility.
 const xs=map.boundary.map(x=>x[0]),ys=map.boundary.map(x=>x[1]), maxX=Math.max(...xs),minX=Math.min(...xs),maxY=Math.max(...ys),minY=Math.min(...ys);
 const s=Math.min(284/(maxX-minX),173/(maxY-minY)),project=([x,y])=>[160+(x-(minX+maxX)/2)*s,100+(y-(minY+maxY)/2)*s];
 const pts=p=>p.map(project).map(x=>x.join(',')).join(' ');
 const svg=shape('svg',{viewBox:'0 0 320 200',preserveAspectRatio:'xMidYMid meet',role:'img','aria-label':'原始地圖佈局示意；非遊戲截圖'},null);
 const defs=shape('defs',{},svg), clip=shape('clipPath',{id:'clip-'+id},defs);shape('polygon',{points:pts(map.boundary)},clip);
 shape('polygon',{points:pts(map.boundary),fill:'#182e27',stroke:'#d5c589','stroke-width':1.3},svg);
 const g=shape('g',{'clip-path':'url(#clip-'+id+')'},svg);
 shape('polygon',{points:pts(map.boundary),fill:'#4f6140',opacity:.95},g);
 // The square ring is precisely the source inner-ring band with two-cell thickness and exact gate width.
 if(map.known_ring){const r=map.known_ring.radius,k=map.known_ring.gate_half_width;
  for(const x of [-1,1])for(const y of [-1,1]){
   shape('polyline',{points:pts([[x*k,y*r],[x*r,y*r],[x*r,y*k]]),fill:'none',stroke:'#c6c2a0','stroke-width':Math.max(1,5*s),opacity:.7},g);
  }
 }
 for(const road of map.roads)shape('polyline',{points:pts(road),stroke:'#d2c291','stroke-width':1.4,fill:'none',opacity:.78},g);
 if(map.ridge_points.length){const path=map.ridge_points.map(p=>{const [x,y]=project(p);return 'M'+x.toFixed(2)+','+y.toFixed(2)+'h'+Math.max(.8,s).toFixed(2)}).join('');shape('path',{d:path,stroke:'#849382','stroke-width':1,opacity:.82,fill:'none'},g)}
 const palette=['#dfd69c','#9aba72','#a4bac3'];
 for(const z of map.stocks){const [x,y]=project(z.at);shape('circle',{cx:x,cy:y,r:1.9,fill:palette[z.kind],opacity:.95},g)}
 for(const z of map.flags){const [x,y]=project(z);shape('path',{d:`M${x},${y-3.5}l3.5,3.5l-3.5,3.5l-3.5,-3.5z`,fill:'#e3c67c',stroke:'#273527','stroke-width':.7},g)}
 for(const z of map.seats){const [x,y]=project(z.keep),col=z.team===0?'#67bcdb':'#d8876b';shape('circle',{cx:x,cy:y,r:7,fill:z.team===0?'#5393b2':'#a76354',opacity:.32,stroke:col,'stroke-width':1},g);shape('path',{d:`M${x-4},${y+4}v-7l2.3,1.4 1.7-3 1.7,3 2.3-1.4v7z`,fill:col,stroke:'#18271c','stroke-width':.7},g)}
 return svg;
}

let active=null,selected=null,pending=false,artVersion=0,currentArt=null;
const ART=Object.freeze(@ART@);
function clearArt(){artVersion++;worldArt.style.removeProperty('--actual-world-art');if(currentArt)URL.revokeObjectURL(currentArt);currentArt=null;document.getElementById('art-credit').textContent='地圖源於原生佈局；非遊戲截圖';}
async function chooseArt(id){
 clearArt();const generation=artVersion,pin=ART[id];if(!pin)return;
 try {
  const url=new URL(pin.file,ROOT);
  if(url.origin!==ROOT.origin||url.pathname!==ROOT.pathname+pin.file)throw Error('safe art path');
  const bytes=await boundedVerified(url,pin.sha256,1048576);
  if(bytes.length!==pin.bytes||generation!==artVersion)return;
  currentArt=URL.createObjectURL(new Blob([bytes],{type:'image/png'}));
  worldArt.style.setProperty('--actual-world-art','url("'+currentArt+'")');
  document.getElementById('art-credit').textContent=pin.credit;
 }catch(_){/* neutral source map remains; never substitutes synthetic gameplay */}
}
function select(v,r,button){
 if((pending&&v!==active)||selected===r)return;
 selected=r;
 maps.querySelectorAll('button').forEach(b=>{const yes=button===b;b.classList.toggle('selected',yes);b.setAttribute('aria-pressed',String(yes));});
 shown.replaceChildren(schematic(r.map,r.id)); // exact authored geometry only
 document.getElementById('map-count').textContent=(r.map.seats.length/2)+' 對 '+(r.map.seats.length/2)+' · '+r.map.seats.length+' 名玩家';
 document.getElementById('map-title').textContent=r.title;
 document.getElementById('map-description').textContent=r.description;
 document.getElementById('map-source').textContent=r.map.source_note;
 const playable=canLaunch(v,r);launch.disabled=!playable;launch.querySelector('span').textContent=playable?'出征':'未開放';
 document.getElementById('gate-reason').textContent=playable?'此戰場已核准 · 開始新戰局':r.reason;
 chooseArt(r.id);
}
async function enter(manifest,r,button){
 if(pending||manifest!==active||!canLaunch(manifest,r))return;
 pending=true;button.disabled=true;status.textContent='核對所選戰局入口……';maps.querySelectorAll('button').forEach(x=>x.disabled=true);
 try{
  const u=entryURL(ROOT,r,manifest);const bytes=await boundedVerified(u,r.entry_sha256,131072);
  if(bytes.length!==r.entry_bytes)throw Error('entry size mismatch');
  // Mutating query only on verified immutable target; no cross-origin or path substitution.
  u.searchParams.set('release',manifest.release);u.searchParams.set('entry_sha256',r.entry_sha256);u.searchParams.set('pack_sha256',r.pack_sha256);
  if(active!==manifest)throw Error('stale manifest');location.assign(u.href);
 }catch(_){pending=false;button.disabled=false;maps.querySelectorAll('button').forEach(x=>x.disabled=false);status.textContent='入口核對失敗，未開始戰局。請重試。'}
}

function render(v){
 maps.replaceChildren();active=v;selected=null;stage.textContent=v.scope==='private-admitted-release'?'私人試玩':'私人開發';document.getElementById('revision').textContent=v.release.toUpperCase();
 const rows=[];
 for(const [i,r] of v.routes.entries()){
  const b=element('button',null,'route');b.type='button';b.setAttribute('aria-pressed','false');
  const ordinal=element('span',['I','II','III'][i],'number'),name=element('div',r.title,'route-name');
  name.append(element('span',r.map.seats.length+' 人 · '+r.description,'route-sub'));
  const state=element('span',canLaunch(v,r)?'可出征':'未開放','route-state'+(canLaunch(v,r)?' play':''));
  b.append(ordinal,name,state);b.addEventListener('click',e=>{if(e.isTrusted&&!pending)select(v,r,b);});
  maps.append(b);rows.push([r,b]);
 }
 maps.setAttribute('aria-busy','false');const initial=rows.find(([r])=>canLaunch(v,r))??rows.find(([r])=>r.id==='crossroads')??rows[0];select(v,...initial);
 status.textContent=v.routes.some(r=>canLaunch(v,r))?'已核對入口 · 可選擇已開放戰場':'現有入口尚未核准試玩';
}
launch.addEventListener('click',e=>{if(e.isTrusted&&active&&selected)enter(active,selected,launch)});
window.addEventListener('pagehide',clearArt,{once:true});
async function load(){
 if(pending)return;pending=true;maps.setAttribute('aria-busy','true');retry.hidden=true;status.textContent='正在核對版本與戰場來源';
 try{
  if(!globalThis.isSecureContext||navigator.serviceWorker?.controller)throw Error('secure no-controller entry required');
  const sha=document.querySelector('meta[name="vc-manifest-sha256"]').content,url=new URL('manifest-r66-unified.json',ROOT);
  const bytes=await boundedVerified(url,sha,196608);const v=validateManifest(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)));render(v);
 }catch(_){active=null;selected=null;launch.disabled=true;maps.replaceChildren();shown.replaceChildren();clearArt();maps.setAttribute('aria-busy','false');retry.hidden=false;status.textContent='版本不能核對，未開放戰場。';}
 finally{pending=false}
}
retry.addEventListener('click',e=>{if(e.isTrusted)load()});load();
