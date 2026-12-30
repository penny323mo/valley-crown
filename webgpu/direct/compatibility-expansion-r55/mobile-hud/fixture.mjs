import assert from 'node:assert/strict';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import crypto from 'node:crypto';import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url)),base='/tmp/vc-r54-parallel-private/runtime',tmp=fs.mkdtempSync(path.join(os.tmpdir(),'r55-hud-fixture-'));let checks=[];
function test(name,fn){assert.ok(fn(),name);checks.push(name)}
try{
 for(const f of ['compatibility-parallel-mobile-hud-r55.mjs','compatibility-parallel-mobile-hud-styles-r55.mjs'])fs.copyFileSync(path.join(root,f),path.join(tmp,f));for(const f of ['compatibility-parallel-command-hud-r48.mjs','compatibility-parallel-authority-r46.mjs'])fs.symlinkSync(path.join(base,f),path.join(tmp,f));
 const {mountParallelHud,commandArt,selectionSummary,exploredPercent,orderedRows,pageLayout,validPortraitBytes,PORTRAIT_PINS}=await import(pathToFileURL(path.join(tmp,'compatibility-parallel-mobile-hud-r55.mjs')).href);
 const {SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL}=await import(pathToFileURL(path.join(base,'compatibility-parallel-authority-r46.mjs')).href);
 const {HUD_CSS}=await import(pathToFileURL(path.join(tmp,'compatibility-parallel-mobile-hud-styles-r55.mjs')).href);
 test('scoped CSS module byte-for-byte source',()=>HUD_CSS===fs.readFileSync(path.join(root,'compatibility-parallel-mobile-hud-r55.css'),'utf8'));
 test('touch and safe inset constraints expressed as source',()=>HUD_CSS.includes('min-width:44px;min-height:44px')&&['left','right','top','bottom'].every(x=>HUD_CSS.includes('safe-area-inset-'+x))&&HUD_CSS.includes('width:max-content;min-width:0;max-width:calc(100% - var(--map-w)'));
 const manifest=JSON.parse(fs.readFileSync('/tmp/vc-r54-parallel-private/assets/portraits/command-portraits.json','utf8'));
 for(const [key,pin] of Object.entries(PORTRAIT_PINS)){
  const b=fs.readFileSync('/tmp/vc-r54-parallel-private/assets/portraits/icons/'+pin.file),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),sha=crypto.createHash('sha256').update(b).digest('hex');test('exact existing portrait '+key,()=>pin.sha256===sha&&manifest.entries[key].sha256===sha&&manifest.entries[key].actual_source_render&&validPortraitBytes(ab,pin));
 }
 test('specific native action icon and unknown fallback',()=>commandArt({action:'grand_hire'}).portrait==='worker-team0'&&commandArt({action:'barracks'}).portrait==='complete-barracks'&&commandArt({action:'new_unseen_action'}).portrait===null);
 const W=337,N=W*W,known=new Uint8Array(N),current=new Uint8Array(N),explored=new Uint8Array(N);for(const [q,r] of [[0,0],[1,0],[0,1],[-1,0],[0,-1],[1,-1],[-1,1]]){const i=(r+168)*W+q+168;known[i]=current[i]=explored[i]=1;}
 const a={active:true,session:1,sequence:1,tick:9,proof:{profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,saveMode:'fresh_only_codec_unqualified',currentOnlyEntities:true,nativeMutation:false,actualMapCount:6},terrain:{hex:true,width:W,radius:168,cell_m:.85,current,explored,known,knownCells:7,currentCells:7},native:{bank:[155,158,48],selected:[10,11,12]},view:{logical_rect:[0,0,1168,540],position:[0,37,0],focus:[0,0,0],basis:[[1,0,0],[0,0,1],[0,1,0]],near:.1,far:360,orthographic_size:31,keep_aspect:1},rows:{actors:[{id:10,seat:0,team:0,kind:'worker',cell:[0,0],world:[0,0,0],selected:true},{id:11,seat:0,team:0,kind:'spear',cell:[1,0],world:[.85,0,0],selected:true},{id:12,seat:1,team:0,kind:'bow',cell:[-1,0],world:[-.85,0,0],selected:true}],sites:[{id:4,owner:0,kind:'barracks',cell:[0,1],world:[.425,0,.7361215932167728],selected:true,done:true,team:0}],stocks:[],flags:[],keeps:[]}};
 const s=selectionSummary(a);test('selection displays only native own current checked unit IDs',()=>s.selected===3&&s.visibleCount===2&&s.unrepresented===1&&s.groups.length===2&&!s.groups.some(q=>q.label==='弓兵')&&s.facility===null);
 const site=selectionSummary({...a,native:{...a.native,selected:[]}});test('facility derived only from selected own current native site',()=>site.facility?.id===4&&site.facility?.done===true);
 test('explored uses exact strict domain count',()=>exploredPercent(a).total===84169&&exploredPercent(a).known===7);
 test('same scoped proof only',()=>selectionSummary({...a,proof:{...a.proof,geometry:'unqualified'}})===null&&exploredPercent({...a,active:false})===null);
 test('narrow/wide page cap includes each row with local page',()=>pageLayout(12,844,390).capacity<=5&&pageLayout(12,568,320).pages>=pageLayout(12,1168,540).pages);
 const row=(id,action,x=10,y=10,label=action,cost=null)=>({token:'button:'+id,action,method:action==='deck_open'?'presentation_control':'command',label,rect:[x,y,50,60],cost});
 test('native rows sorted visually without altering exact identities',()=>orderedRows([row(2,'spear',200),row(1,'bow',100)])[0].token==='button:1');
 class El{
  constructor(tag){this.tagName=tag;this.children=[];this.dataset={};this.style={};this.attributes={};this.events={};this.hidden=false;this.disabled=false;this.clientWidth=844;this.clientHeight=390;this.isConnected=true;this.textContent='';}
  append(...xs){for(const x of xs){if(typeof x==='object'){x.parent=this;x.isConnected=true;}this.children.push(x)}}
  replaceChildren(...xs){for(const x of this.children)if(typeof x==='object')x.isConnected=false;this.children=[];this.append(...xs)}
  setAttribute(k,v){this.attributes[k]=String(v)}getAttribute(k){return this.attributes[k]??null}addEventListener(k,v){this.events[k]=v}
  getBoundingClientRect(){return {x:0,y:0,left:0,top:0,width:this.tagName==='canvas'?136:72,height:this.tagName==='canvas'?117:50}}
  getContext(){return {clearRect(){},drawImage(){},createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4)}},putImageData(){},fillRect(){},beginPath(){},arc(){},fill(){},stroke(){},moveTo(){},lineTo(){},closePath(){}}}
  fire(event,e){return this.events[event]?.(e)}remove(){this.isConnected=false;}
 }
 const doc={createElement:t=>new El(t),createElementNS:(_,t)=>new El(t),createTextNode:t=>String(t),defaultView:{}};const arena=new El('arena'),intents=[];
 const hud=mountParallelHud(doc,arena,(e,i)=>{intents.push(i);return true},(v,p)=>[p[0]*.002,0,p[1]*.002],()=>[0,0]);
 const find=(el,p)=>p(el)?el:el.children.filter(x=>x&&typeof x==='object').map(x=>find(x,p)).find(Boolean),scope=rows=>({session:a.session,sequence:a.sequence,tick:a.tick,pending:'',rally:false,hud:{rows,age:1,status:'攻陷敵方主城。'}});
 const openRow=row(1,'deck_open',10,10,'指令 +');hud.update({...a,native:{...a.native,selected:[]},rows:{...a.rows,sites:[]}},scope([openRow]),{ready:false,pending:false},null);
 let r=hud.read(),card=find(hud.element,e=>e.dataset.nativeToken==='button:1');test('single native folded-deck card is only one valid row and disabled when touch off',()=>r.nativeRows===1&&r.visibleRows.length===1&&card.disabled&&find(hud.element,e=>e.className==='vc55-panel vc55-deck').dataset.singleOpen==='true');card.fire('click',{isTrusted:true});test('disabled HUD refuses real-source intent',()=>intents.length===0);
 hud.update({...a,native:{...a.native,selected:[]},rows:{...a.rows,sites:[]}},scope([openRow]),{ready:true,pending:false},null);card.fire('click',{isTrusted:false});test('untrusted DOM event never emits intent',()=>intents.length===0);card.fire('click',{isTrusted:true});test('only exact existing native row is passed to outer host',()=>intents.length===1&&intents[0].row===openRow&&intents[0].kind==='command');
 const list=Array.from({length:10},(_,i)=>row(20+i,i%2?'bow':'spear',i*51,20,'原生 '+i,i===0?[35,15,0]:null)),nextA={...a,sequence:2,tick:10};const nextS={...scope(list),sequence:2,tick:10};hud.update(nextA,nextS,{ready:true,pending:false},null);r=hud.read();test('actual current command pages preserve every current row',()=>r.nativeRows===10&&r.visibleRows.length===r.page.capacity&&r.page.pages>1&&r.everyCardExactNativeRow);
 const localNext=find(hud.element,e=>e.attributes['aria-label']==='下一頁本地指令顯示');localNext.fire('click',{isTrusted:true});r=hud.read();test('local page only, no native action synthesized',()=>r.page.index===1&&intents.length===1&&r.visibleRows.every(x=>list.some(y=>y.token===x.token)));
 const first=find(hud.element,e=>e.dataset.nativeToken===r.visibleRows[0].token);first.fire('click',{isTrusted:true});test('current second page card routes same exact row',()=>intents.length===2&&intents[1].row===list.find(x=>x.token===first.dataset.nativeToken));
 hud.update(nextA,{...nextS,sequence:1},{ready:true,pending:false},null);test('mismatched native stamp clears and hides entire overlay',()=>hud.read().hidden&&hud.read().visibleRows.length===0);first.fire('click',{isTrusted:true});test('cleared stale card emits no native intent',()=>intents.length===2);
 console.log(JSON.stringify({pass:true,checks:checks.length,scope:'actual local source byte proof + detached synthetic DOM/DTO tests only; no real browser, gameplay action, actual measured CSS or screenshot',passed:checks},null,2));
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
