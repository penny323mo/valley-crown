/** R55 mobile-first native DTO presentation overlay. No gameplay writes, fabricated order,
 * hidden entity discovery, or direct native callback. Only existing R53 pressHUD consumer. */
import {exactHudScope,rasterIndex,rasterColors,mapPolygon,visibleMarkers,sameCommand} from './compatibility-parallel-command-hud-r48.mjs';
import {current} from './compatibility-parallel-authority-r46.mjs';
import {HUD_CSS} from './compatibility-parallel-mobile-hud-styles-r55.mjs';
export const MOBILE_HUD_PROFILE='vc-r55-mobile-native-deck/1';
const W=192,H=166,F=Number.isFinite,I=Number.isSafeInteger,svgNS='http://www.w3.org/2000/svg';
export const PORTRAIT_PINS=Object.freeze({
 'worker-team0':{file:'worker-team0.png',bytes:25670,sha256:'d467d5a875e2d1f1ab441f9c848e815b51dbc89870b506e4c96b642a500ff91d',size:256},
 'spear-team0':{file:'spear-team0.png',bytes:19721,sha256:'b2f039ed1035e0c02fbe9f84a5c7123a348a88cb0d71a4908ed388885d3e58b9',size:256},
 'bow-team0':{file:'bow-team0.png',bytes:24319,sha256:'b730c6db259197ea30390ac74f49575a75e0379b444d4ae50f15342957b3356c',size:256},
 'tevy-housing':{file:'tevy-housing.png',bytes:52417,sha256:'b28304653f813fe789ea4692d08efb6292860ef37937f56a55147de6c7ac5062',size:256},
 'tevy-market':{file:'tevy-market.png',bytes:55730,sha256:'565ce06f8e6f5492cee86a3e18f5b382895eea5addbc78878ade2d236f130f4b',size:256},
 'complete-barracks':{file:'complete-barracks.png',bytes:60776,sha256:'04c839e3324946c4e0eb51a5390af256dd25f4638b6b817a92b96c6ca5f0dabd',size:256}
});
// Decorative action icon aliases only; no alias can dispatch a gameplay action.
const ACTION_ART=Object.freeze({grand_hire:['worker','worker-team0'],spear:['spear','spear-team0'],bow:['bow','bow-team0'],horse:['horse',null],grand_armour:['shield',null],grand_siege_crew:['shield',null],barracks:['building','complete-barracks'],stable:['horse',null],grand_house:['house','tevy-housing'],grand_market_build:['market','tevy-market'],grand_workshop:['building',null],grand_farm:['food',null],grand_woodlot:['wood',null],grand_replant:['wood',null],grand_guild:['shield',null],grand_age:['crown',null],grand_keep:['building',null],build:['building',null],train:['spear',null],economy:['food',null],rally_point:['flag',null],rally_clear:['flag',null],depot_action:['house',null],storehouse_build:['house',null],watchtower_build:['building',null],deck_open:['commands',null],deck_close:['close',null],deck_next:['right',null],deck_prev:['left',null]});
export function commandArt(row){const a=ACTION_ART[row?.action];return a?{glyph:a[0],portrait:a[1]}:{glyph:'commands',portrait:null};}
const KIND_LABEL=Object.freeze({worker:'村民',spear:'長槍兵',bow:'弓兵',horse:'騎兵',armour:'重裝兵',siege_crew:'攻城兵',housing:'民居',farm:'農田',market:'市集',barracks:'兵營',stable:'馬廄',woodlot:'林場',siege_workshop:'攻城工場',watchtower:'瞭望塔',storehouse:'倉庫'});
const resourceKeys=['food','wood','iron'],resourceLabels=['糧','木','鐵'];
const ageName=n=>['','Ⅰ','Ⅱ','Ⅲ','Ⅳ','Ⅴ','Ⅵ','Ⅶ','Ⅷ','Ⅸ','Ⅹ','Ⅺ','Ⅻ'][n]??String(n);
const paths=Object.freeze({food:['M15 29V9','M15 16C10 17 6 11 8 6c5 0 8 5 7 10','M15 21c1-6 5-10 11-10 0 7-4 10-11 10','M15 10c0-4 1-7 3-8 3 3 2 7-3 8'],wood:['M6 14 14 6l14 14-8 8L6 14Z','M6 14c-4 4 3 11 7 7M14 6l-4-4-8 8 4 4','M24 17c3 1 5 5 1 7'],iron:['M15 3 28 17l-6 11H9L2 17 15 3Z','M15 3 9 17l6 11M15 3l6 14-6 11M2 17h26'],building:['M3 27V12h6v5h5V6h5v11h5v-5h5v15H3','M13 27v-6h6v6'],house:['M3 15 16 4l13 11M7 13v15h18V13M13 28v-9h6v9'],market:['M3 12 6 5h20l3 7M5 12v16h22V12M3 12c0 5 6 5 6 0 0 5 7 5 7 0 0 5 7 5 7 0 0 5 6 5 6 0M10 5l-1 7M22 5l1 7'],spear:['M7 28 23 6M17 8l12-5-4 13-3-8-5 0Z','M11 19l5 4'],bow:['M4 3q30 13 0 26M4 3v26M5 16h23M23 12l5 4-5 4'],horse:['M5 27h22M9 25v-5l-5-4 6-3 4-10 4 6 8 5v11h-7v-8l-5 4v4'],worker:['M16 3a5 5 0 1 1 0 10 5 5 0 0 1 0-10ZM7 28v-7c0-5 4-7 9-7s9 2 9 7v7M3 27h26'],shield:['M4 5l12-2 12 2v11c0 6-6 12-12 15C10 28 4 22 4 16V5ZM16 8v17M10 13h12'],crown:['M4 24 2 8l9 7 5-12 5 12 9-7-2 16H4ZM6 28h20'],flag:['M8 29V3h19l-4 6 4 6H8'],commands:['M4 5h24v24H4ZM8 10h7v7H8ZM18 10h6M18 14h6M8 21h16M8 25h12'],close:['M6 6l20 20M26 6 6 26'],right:['M10 5l10 11-10 11'],left:['M22 5 12 16l10 11']});
function icon(doc,k){const el=doc.createElementNS(svgNS,'svg');el.setAttribute('viewBox','0 0 32 32');el.setAttribute('fill','none');el.setAttribute('stroke','currentColor');el.setAttribute('stroke-width','2.1');el.setAttribute('stroke-linecap','round');el.setAttribute('stroke-linejoin','round');el.setAttribute('aria-hidden','true');for(const d of paths[k]??paths.commands){const p=doc.createElementNS(svgNS,'path');p.setAttribute('d',d);el.append(p);}return el;}
export function selectionSummary(a){
 if(!exactHudScope(a))return null;
 const ids=new Set(a.native.selected),groups=new Map();
 for(const r of a.rows.actors)if(r.seat===0&&r.selected===true&&ids.has(r.id)&&current(a.terrain,r.cell)){
  const label=KIND_LABEL[r.kind]??'單位';groups.set(label,(groups.get(label)??0)+1);
 }
 const visible=Array.from(groups,([label,count])=>({label,count})),visibleCount=visible.reduce((n,r)=>n+r.count,0);
 const selectedSites=a.rows.sites.filter(r=>r.owner===0&&r.selected===true&&current(a.terrain,r.cell));
 const facility=ids.size===0&&selectedSites.length===1?{id:selectedSites[0].id,label:KIND_LABEL[selectedSites[0].kind]??'設施',done:selectedSites[0].done===true}:null;
 return {selected:ids.size,visibleCount,unrepresented:ids.size-visibleCount,groups:visible,facility};
}
export function exploredPercent(a){if(!exactHudScope(a))return null;const r=a.terrain.radius,total=1+3*r*(r-1);const n=a.terrain.knownCells;return I(n)&&n>=0&&n<=total?{known:n,total,percent:n*100/total}:null;}
export function orderedRows(rows){return rows.slice().sort((a,b)=>a.rect[1]-b.rect[1]||a.rect[0]-b.rect[0]||a.token.localeCompare(b.token));}
export function pageLayout(count,viewportWidth,viewportHeight){
 // Conservative extra allowance for 2 notches and margins. CSS independently clamps to actual env insets.
 const w=F(viewportWidth)&&viewportWidth>0?viewportWidth:844,h=F(viewportHeight)&&viewportHeight>0?viewportHeight:390;
 const map=Math.min(h<=430?144:174,Math.max(h<=430?108:110,w*(h<=430?.14:.16))),tile=Math.min(h<=430?73:83,Math.max(h<=430?62:65,w*.08));
 const maxWidth=Math.max(60,Math.min(470,w-map-112)),capacity=Math.max(1,Math.min(5,Math.floor((maxWidth-10)/(tile+4))));
 return {capacity,pages:Math.max(1,Math.ceil(count/capacity)),maxWidth:Math.round(maxWidth)};
}
export function validPortraitBytes(buf,pin){if(!(buf instanceof ArrayBuffer)||buf.byteLength!==pin.bytes||buf.byteLength<33)return false;const a=new Uint8Array(buf),d=new DataView(buf);return [137,80,78,71,13,10,26,10].every((x,i)=>a[i]===x)&&d.getUint32(8)===13&&d.getUint32(12)===0x49484452&&d.getUint32(16)===pin.size&&d.getUint32(20)===pin.size;}
function portraitLoader(doc){
 const view=doc.defaultView??globalThis,cache=new Map(),verified=new Map();let generation=0;
 const get=key=>{const pin=PORTRAIT_PINS[key];if(!pin)return Promise.resolve(null);if(cache.has(key))return cache.get(key);const gen=generation;
  const p=(async()=>{try{const u=new URL('../assets/portraits/icons/'+pin.file,import.meta.url);if(!view.location||u.origin!==view.location.origin||u.search||u.hash||!view.crypto?.subtle)return null;
   const response=await view.fetch(u,{cache:'force-cache',credentials:'same-origin',redirect:'error'});if(!response.ok||response.url!==u.href)return null;
   const b=await response.arrayBuffer();if(!validPortraitBytes(b,pin))return null;const digest=Array.from(new Uint8Array(await view.crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');if(digest!==pin.sha256||generation!==gen)return null;
   const url=view.URL.createObjectURL(new view.Blob([b],{type:'image/png'}));verified.set(key,{key,url,sha256:digest,size:[pin.size,pin.size],bytes:pin.bytes});return url;
  }catch{return null;}})();cache.set(key,p);return p;
 };
 function clear(){generation++;for(const q of verified.values())try{view.URL.revokeObjectURL(q.url)}catch{}cache.clear();verified.clear();}
 return {get,clear,read:()=>Array.from(verified.values(),({url,...v})=>v)};
}
export function mountParallelHud(doc,arena,onIntent,ground,project){
 if(!doc||!arena||typeof onIntent!=='function'||typeof ground!=='function'||typeof project!=='function')throw Error('R55 HUD mount ownership');
 const make=(tag,cls,text='')=>{const el=doc.createElement(tag);if(cls)el.className=cls;if(text)el.textContent=text;return el;};
 const button=(cls,label,text='')=>{const b=make('button','vc55-button '+cls,text);b.type='button';b.setAttribute('aria-label',label);return b;};
 const shell=make('section','');shell.id='vc-r55-civic-hud';shell.hidden=true;shell.setAttribute('aria-label','原生資料戰術介面');
 const style=make('style','');style.textContent=HUD_CSS;shell.append(style);
 const ledger=make('div','vc55-panel vc55-ledger'),bank=resourceKeys.map((k,i)=>{const t=make('div','vc55-resource'),name=make('span','vc55-resource-label',resourceLabels[i]),v=make('strong','vc55-number');t.dataset.resource=String(i);t.setAttribute('aria-label',['糧食','木材','鐵礦'][i]);t.append(icon(doc,k),name,v);ledger.append(t);return v;});
 const age=make('div','vc55-age'),ageLabel=make('small','', '時代'),ageValue=make('strong','');age.append(ageLabel,ageValue);ledger.append(age);
 const mapPanel=make('div','vc55-panel vc55-map'),mapTitle=make('div','vc55-map-title'),mapName=make('span','','戰術圖'),explored=make('span','vc55-explored');mapTitle.append(mapName,explored);
 const canvas=make('canvas','');canvas.width=W;canvas.height=H;canvas.setAttribute('aria-label','點擊已探索地點以移動鏡頭（一次原生指令）');
 const zoom=make('div','vc55-map-zoom'),zi=button('','縮近鏡頭','＋'),zo=button('','拉遠鏡頭','−');zoom.append(zi,zo);mapPanel.append(mapTitle,canvas,zoom);
 const deck=make('div','vc55-panel vc55-deck'),header=make('div','vc55-deck-header'),context=make('div','vc55-context'),contextTitle=make('span','vc55-context-title'),groups=make('span','vc55-context'),pageNav=make('div','vc55-page'),prev=button('','上一頁本地指令顯示','‹'),next=button('','下一頁本地指令顯示','›'),pageLabel=make('span','','1/1');
 pageNav.dataset.localPresentation='true';pageNav.append(prev,pageLabel,next);context.append(contextTitle,groups);header.append(context,pageNav);
 const grid=make('div','vc55-cards'),feedback=make('div','vc55-feedback'),native=make('div','vc55-native');feedback.setAttribute('role','status');deck.append(header,grid,feedback,native);shell.append(ledger,mapPanel,deck);arena.append(shell);
 const bg=doc.createElement('canvas');bg.width=W;bg.height=H;const ctx=canvas.getContext('2d'),bgctx=bg.getContext('2d'),portraits=portraitLoader(doc);
 let map=null,session=null,lastTerrain=null,lastStamp=null,lastRowKey='',a=null,surface=null,ready=false,rows=[],cards=[],page=0,capacity=1,pages=1,lastLayout='',lastFeedback='',lastContext='',lastEnabled=null,currentSelection=null;
 function clear(){shell.hidden=true;ready=false;a=null;surface=null;lastStamp=null;lastTerrain=null;lastRowKey='';lastLayout='';lastFeedback='';lastContext='';lastEnabled=null;session=null;map=null;rows=[];cards=[];page=0;capacity=1;pages=1;currentSelection=null;grid.replaceChildren();groups.replaceChildren();feedback.textContent='';native.textContent='';ctx?.clearRect(0,0,W,H);portraits.clear();}
 function send(e,intent){if(!ready||!e?.isTrusted)return false;return onIntent(e,intent);}
 canvas.addEventListener('click',e=>{if(!map||!a||!ready||!e.isTrusted)return;const r=canvas.getBoundingClientRect();if(!(r.width>0&&r.height>0))return;const p=map.tr.pixelToWorld((e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height);send(e,{kind:'map',world:p});});
 zi.addEventListener('click',e=>send(e,{kind:'zoom',zoom:.8}));zo.addEventListener('click',e=>send(e,{kind:'zoom',zoom:1.25}));
 function draw(aa){
  if(!ctx||!bgctx)return;if(session!==aa.session||!map){session=aa.session;map=rasterIndex(aa.terrain);lastTerrain=null;}
  if(lastTerrain!==aa.terrain){const img=bgctx.createImageData(W,H);rasterColors(aa.terrain,map,img.data);bgctx.putImageData(img,0,0);lastTerrain=aa.terrain;}
  ctx.clearRect(0,0,W,H);ctx.drawImage(bg,0,0);
  for(const r of visibleMarkers(aa)){
   const [x,y]=map.tr.worldToPixel(r.world[0],r.world[2]);ctx.fillStyle=r.kind==='stocks'?['#d5c076','#87b574','#b5b9ca'][r.material]:r.team===1?'#dc805b':r.own?'#81c8e2':r.team===0?'#c0c6be':'#ceb175';
   if(r.kind==='keeps'||r.kind==='sites'){const d=r.kind==='keeps'?5:3;ctx.fillRect(x-d*.5,y-d*.5,d,d);}else{ctx.beginPath();ctx.arc(x,y,r.selected?2.4:r.kind==='actors'?1.25:1.6,0,2*Math.PI);ctx.fill();if(r.selected){ctx.strokeStyle='#fff2ba';ctx.lineWidth=1;ctx.stroke();}}
  }
  const poly=mapPolygon(aa.view,ground,map.tr);if(poly){ctx.beginPath();ctx.moveTo(...poly[0]);for(const p of poly.slice(1))ctx.lineTo(...p);ctx.closePath();ctx.strokeStyle='#faf1c5';ctx.lineWidth=1.2;ctx.stroke();}
 }
 function contextUpdate(q,single){const k=JSON.stringify([q,single]);if(k===lastContext)return;lastContext=k;groups.replaceChildren();contextTitle.textContent=q?.selected?'已選 '+q.selected:q?.facility?q.facility.label+(q.facility.done?'':' · 興建中'):'戰術指令';if(q?.groups)for(const r of q.groups){const b=make('span','vc55-group',r.label+' ×'+r.count);groups.append(b);}if(q?.unrepresented>0)groups.append(make('span','vc55-group','未顯示 ×'+q.unrepresented));header.hidden=single&&!q?.selected&&!q?.facility;}
 function makeCard(row){const art=commandArt(row),b=button('vc55-card',row.label),tile=make('span','vc55-card-icon'),glyph=icon(doc,art.glyph),name=make('span','vc55-card-label',row.label);
  b.dataset.nativeToken=row.token;b.dataset.presentation=String(row.method==='presentation_control'||row.method==='set_deck_category');b.dataset.nativeMethod=row.method;b.dataset.nativeAction=row.action;b.title=row.label;tile.append(glyph);b.append(tile,name);b.disabled=!ready;
  if(row.cost&&row.cost.some(n=>n>0)){const c=make('span','vc55-cost');for(let i=0;i<3;i++)if(row.cost[i]>0){const item=make('span','','');item.append(icon(doc,resourceKeys[i]),doc.createTextNode(String(row.cost[i])));c.append(item);}b.append(c);}
  if(art.portrait){tile.dataset.portraitKey=art.portrait;portraits.get(art.portrait).then(url=>{if(!url||!tile.isConnected||shell.hidden)return;const img=make('img','');img.alt='';img.setAttribute('aria-hidden','true');img.decoding='async';img.hidden=true;img.addEventListener('load',()=>{if(tile.isConnected&&!shell.hidden&&img.naturalWidth===256&&img.naturalHeight===256){img.hidden=false;glyph.style.visibility='hidden';tile.dataset.portraitAdmitted='true';}},{once:true});img.addEventListener('error',()=>img.remove(),{once:true});img.src=url;tile.append(img);});}
  // Capture the precise row bound to this button. The receiving R53 dispatcher rechecks sameCommand against current native packet; never look up a changed action by its old id here.
  b.addEventListener('click',e=>send(e,{kind:'command',row}));return {element:b,row,tile};
 }
 function renderPage(force=false){const l=pageLayout(rows.length,arena.clientWidth,arena.clientHeight),nextCap=l.capacity;capacity=nextCap;pages=l.pages;page=Math.max(0,Math.min(pages-1,page));const selected=rows.slice(page*capacity,(page+1)*capacity),single=rows.length===1&&rows[0].action==='deck_open';
  const key=JSON.stringify([page,capacity,selected]);if(force||key!==lastLayout){lastLayout=key;cards=selected.map(makeCard);grid.replaceChildren(...cards.map(x=>x.element));lastEnabled=null;}
  deck.dataset.empty=String(!rows.length);deck.dataset.singleOpen=String(single);pageNav.hidden=pages<=1;pageLabel.textContent=(page+1)+'/'+pages;prev.disabled=page===0;next.disabled=page>=pages-1;contextUpdate(currentSelection,single);grid.hidden=!rows.length;lastLayout=key;enabledUpdate();}
 function enabledUpdate(){if(lastEnabled===ready)return;lastEnabled=ready;for(const q of cards)q.element.disabled=!ready;zi.disabled=zo.disabled=!ready;canvas.setAttribute('aria-disabled',String(!ready));}
 prev.addEventListener('click',e=>{if(!e.isTrusted||page<=0)return;page--;renderPage();});next.addEventListener('click',e=>{if(!e.isTrusted||page>=pages-1)return;page++;renderPage();});
 let ro=null;const Resize=doc.defaultView?.ResizeObserver;if(typeof Resize==='function'){ro=new Resize(()=>{if(!shell.hidden)renderPage();});ro.observe(arena);}
 function feedbackUpdate(g,reply){let msg='',state='hold';
  if(surface.pending||surface.rally)msg='請返回原生戰局完成選址。';else if(g?.pending)msg='等待指令確認…';else if(reply&&reply.session===a.session){state=reply.accepted?'accepted':'hold';msg=reply.accepted?(reply.expected?.kind==='map-pan'&&!reply.expected.fullDelta?'已接收 · 鏡頭一步平移':'原生已接收；結果以戰局為準'):'未執行 · '+String(reply.reason??'原生拒絕').slice(0,40);}else if(!ready)msg='啟用觸控後使用';else if(!rows.length)msg='沒有當前可用指令';
  const sig=state+':'+msg;if(sig===lastFeedback)return;lastFeedback=sig;feedback.dataset.state=state;feedback.textContent=msg;feedback.hidden=!msg;
 }
 function update(aa,ss,g,reply){
  if(!exactHudScope(aa)||!ss?.hud||!Array.isArray(ss.hud.rows)||aa.session!==ss.session||aa.sequence!==ss.sequence||aa.tick!==ss.tick){if(!shell.hidden)clear();return;}
  shell.hidden=false;ready=g?.ready===true&&g?.pending!==true&&!ss.pending&&!ss.rally;surface=ss;a=aa;
  const stamp=aa.session+':'+aa.sequence;if(lastStamp!==stamp){const differentSession=session!==null&&session!==aa.session;if(differentSession){page=0;lastLayout='';portraits.clear();}
   bank.forEach((b,i)=>b.textContent=String(aa.native.bank[i]));age.hidden=ss.hud.age===null;ageValue.textContent=ss.hud.age===null?'':ageName(ss.hud.age);
   const ep=exploredPercent(aa);explored.textContent=ep?ep.percent.toFixed(1)+'%':'';explored.title=ep?'已探索 '+ep.known+' / '+ep.total+' 格':'';
   const q=selectionSummary(aa),newSelectionKey=JSON.stringify([aa.native.selected,q?.facility?.id??null]),oldSelectionKey=currentSelection?.selectionKey;
   const selectionChanged=newSelectionKey!==oldSelectionKey;if(selectionChanged)page=0;currentSelection={...q,selectionKey:newSelectionKey};
   native.textContent=ss.hud.status;native.title=ss.hud.status;native.hidden=!ss.hud.status;
   const nextRows=orderedRows(ss.hud.rows),k=JSON.stringify(nextRows);if(k!==lastRowKey||differentSession||selectionChanged){lastRowKey=k;rows=nextRows;renderPage();}else {if(!ro)renderPage();contextUpdate(currentSelection,rows.length===1&&rows[0].action==='deck_open');}
   draw(aa);lastStamp=stamp;
  }
  enabledUpdate();feedbackUpdate(g,reply);
 }
 function read(){
  const bounds=el=>{const r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
  const targets=shell.hidden?[]:[...cards.map(x=>x.element),zi,zo,canvas,...(pageNav.hidden?[]:[prev,next])];
  const boxes=targets.map(el=>({token:el.dataset?.nativeToken??null,localPresentation:el===prev||el===next,rect:bounds(el),disabled:!!el.disabled||el.getAttribute('aria-disabled')==='true'}));
  return {profile:MOBILE_HUD_PROFILE,actualNativeStamp:a?{session:a.session,sequence:a.sequence,tick:a.tick}:null,hidden:shell.hidden,ready,nativeRows:rows.length,visibleRows:cards.map(q=>({token:q.row.token,action:q.row.action,method:q.row.method,label:q.row.label,cost:q.row.cost?.slice()??null,rect:bounds(q.element),portraitAdmitted:q.tile.dataset.portraitAdmitted==='true'})),everyCardExactNativeRow:cards.every(q=>rows.some(r=>sameCommand(q.row,r))),page:{localOnly:true,index:page,pages,capacity},selection:currentSelection,explored:a?exploredPercent(a):null,portraitSources:portraits.read(),actualMapRaster:map?[W,H]:null,actualTouchTargets:boxes,allVisibleTargetsAtLeast44:boxes.length>0&&boxes.every(b=>b.rect[2]>=44&&b.rect[3]>=44),nativeMutation:false,directNativeCallback:false,syntheticControls:false};
 }
 return {element:shell,update,clear,read,dispose(){ro?.disconnect();clear();shell.remove();}};
}
