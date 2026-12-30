import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const base=process.argv[2],dir=path.dirname(new URL(import.meta.url).pathname),tmp=fs.mkdtempSync(path.join(os.tmpdir(),'vc-r48-hud-fixture-'));
const out=path.join(tmp,'runtime');fs.mkdirSync(out);
for(const name of ['actual-topology.mjs','compatibility-parallel-authority-r46.mjs','compatibility-six-gesture-feedback-r44.mjs'])fs.symlinkSync(path.join(base,'runtime',name),path.join(out,name));
for(const name of ['compatibility-parallel-command-hud-r48.mjs','compatibility-parallel-interaction-r48.mjs'])fs.copyFileSync(path.join(dir,'detached/runtime',name),path.join(out,name));
const tests=[];
try{
 const m=await import(pathToFileURL(path.join(out,'compatibility-parallel-command-hud-r48.mjs')));
 const {createSixInteraction,parseNativeInputSurface,ground,project}=await import(pathToFileURL(path.join(out,'compatibility-parallel-interaction-r48.mjs')));
 const {cellIndex,domain,physicalCenter}=await import(pathToFileURL(path.join(out,'actual-topology.mjs')));
 const {SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL}=await import(pathToFileURL(path.join(out,'compatibility-parallel-authority-r46.mjs')));
 const t={hex:true,radius:168,width:337,cell_m:.85,current:new Uint8Array(337**2),explored:new Uint8Array(337**2),known:new Uint8Array(337**2)};
 for(let r=-168;r<=168;r++)for(let q=-168;q<=168;q++)if(!domain(t,q,r))t.known[(r+168)*337+q+168]=255;
 function mark(q,r,k,cur){const i=cellIndex(t,q,r);t.current[i]=cur?1:0;t.explored[i]=1;t.known[i]=k;}
 for(let q=-5;q<=5;q++)for(let r=-5;r<=5;r++)mark(q,r,1,true);
 mark(40,-20,3,false);mark(-110,40,1,false);
 const sq=Math.SQRT1_2,v={logical_rect:[0,0,800,400],position:[30,37,0],focus:[0,0,0],basis:[[0,0,-1],[-sq,sq,0],[sq,sq,0]],orthographic_size:31,keep_aspect:1,near:.05,far:360};
 // Position aligned to the camera basis preserves exact ground projection.
 v.position=[37,37,0];
 const r={token:'button:123:grand:'+'a'.repeat(64),action:'grand_worker',method:'grand_slot',label:'村民',rect:[1,1,65,44],display_cost:[45,0,0]};
 const raw={session:1,sequence:20,tick:8,view:v,hud:{commands:[r],lifecycle_state:'battle',pending:'',rally:false,world_input_exclusions:[],status:'真實原生狀態',age:1}};
 let a={active:true,session:1,sequence:20,tick:8,proof:{profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,saveMode:'fresh_only_codec_unqualified',actualMapCount:6,currentOnlyEntities:true,nativeMutation:false},terrain:t,view:v,native:{bank:[115,110,24],selected:[1],input_allowed:true,paused:false,winner:-1},rows:{keeps:[],sites:[],stocks:[],flags:[],actors:[{id:1,team:0,seat:0,selected:true,cell:[1,1],world:[...(()=>{let x=physicalCenter(t,1,1);return[x[0],0,x[1]]})()]},{id:2,team:1,seat:3,selected:false,cell:[40,-20],world:[...(()=>{let x=physicalCenter(t,40,-20);return[x[0],0,x[1]]})()]}]}};
 function test(label,fn){fn();tests.push(label);}
 test('exact new private identity only',()=>{assert(m.exactHudScope(a));assert(!m.exactHudScope({...a,proof:{...a.proof,profile:'old'}}));assert(!m.exactHudScope({...a,proof:{...a.proof,model:'old'}}));});
 test('native supplied token, cost, label retained',()=>{const h=m.parseHudRows(raw);assert.equal(h.rows[0].token,r.token);assert.deepEqual(h.rows[0].cost,[45,0,0]);assert.equal(h.rows[0].label,r.label)});
 test('cost omitted not fabricated',()=>{const x={...r};delete x.display_cost;assert.equal(m.parseHudRows({...raw,hud:{...raw.hud,commands:[x]}}).rows[0].cost,null)});
 test('invalid and duplicate or lifecycle native token denied',()=>{for(const cmds of [[r,r],[{...r,token:['button:123']}],[{...r,token:'arbitrary'}],[{...r,action:'debrief_title'}],[{...r,rect:[790,1,65,44]}],[{...r,display_cost:[45,-5,0]}]])assert.equal(m.parseHudRows({...raw,hud:{...raw.hud,commands:cmds}}),null)});
 test('native command semantic equality exact',()=>{const row=m.parseHudRows(raw).rows[0];assert(m.sameCommand(row,{...row}));assert(!m.sameCommand(row,{...row,label:'假'}));assert(!m.sameCommand(row,{...row,token:'button:999'}));});
 test('unknown fog raster no marker and explored-only color is not current',()=>{const map=m.rasterIndex(t,24,21),cols=m.rasterColors(t,map);assert.equal(cols.length,24*21*4);let unknown=false,outside=false;for(let j=0;j<map.indices.length;j++){const i=map.indices[j],rgb=Array.from(cols.slice(j*4,j*4+3));if(i<0){assert.deepEqual(rgb,[12,17,16]);outside=true}else if(!t.explored[i]){assert.deepEqual(rgb,[15,22,20]);unknown=true;}}assert(unknown&&outside);const c=m.visibleMarkers(a);assert.equal(c.length,1);assert.equal(c[0].id,'actor:1')});
 test('raster distinguishes current explored and unknown native bytes',()=>{const indices=Int32Array.from([cellIndex(t,0,0),cellIndex(t,40,-20),cellIndex(t,60,0),-1]);const c=m.rasterColors(t,{indices});assert.deepEqual([...c.slice(0,4)],[102,127,70,255]);assert.deepEqual([...c.slice(4,8)],[79,72,58,255]);assert.deepEqual([...c.slice(8,12)],[15,22,20,255]);assert.deepEqual([...c.slice(12,16)],[12,17,16,255])});
 test('camera outline based on actual ground four corners',()=>{const map=m.rasterIndex(t,24,21),p=m.mapPolygon(v,ground,map.tr);assert(p&&p.length===4&&p.every(z=>z.every(Number.isFinite)));});
 test('map pan explored only, same signed native affine and bounded single step',()=>{const near=physicalCenter(t,2,1),x=m.mapIntent(a,near,project);assert(x&&x.expected.fullDelta);const center=[400,200],g=ground(v,[center[0]+x.pan[0],center[1]+x.pan[1]]),origin=ground(v,center);assert(Math.abs(g[0]-origin[0]-near[0])<1e-7);assert(Math.abs(g[2]-origin[2]-near[1])<1e-7);const far=m.mapIntent(a,physicalCenter(t,-110,40),project);assert(far&&!far.expected.fullDelta&&Math.abs(far.pan[0])<=800&&Math.abs(far.pan[1])<=400);assert.equal(m.mapIntent(a,physicalCenter(t,70,0),project),null);});
 let surface=parseNativeInputSurface(raw),frame={...a,actualFrame:true,actualCamera:v},now=1000,cbLog=[];
 const canvas={isConnected:true,style:{visibility:'visible'},getBoundingClientRect:()=>({width:800,height:400,left:0,top:0}),addEventListener(){},removeEventListener(){}};
 const ix=createSixInteraction({getContext:()=>({a,r:frame,surface,canvas,at:900,epoch:1,startingSession:1}),getCallback:()=>payload=>cbLog.push(JSON.parse(payload)),now:()=>now});
 ix.bind(canvas);
 test('unarmed and untrusted explicit commands denied',()=>{assert(!ix.pressHUD({isTrusted:true},{kind:'command',row:surface.hud.rows[0]}));assert(ix.toggle({isTrusted:true}));assert(!ix.pressHUD({isTrusted:false},{kind:'command',row:surface.hud.rows[0]}));assert.equal(cbLog.length,0)});
 test('stale changed token denied and exact native command dispatched once',()=>{assert(!ix.pressHUD({isTrusted:true},{kind:'command',row:{...surface.hud.rows[0],label:'obsolete'}}));assert(ix.pressHUD({isTrusted:true},{kind:'command',row:surface.hud.rows[0]}));assert.equal(cbLog.length,1);assert.deepEqual(cbLog[0],{schema:'vc-crossroads-render/1',session:1,request_id:1,type:'command',token:r.token});assert(!ix.pressHUD({isTrusted:true},{kind:'command',row:surface.hud.rows[0]}));assert.equal(cbLog.length,1);assert(ix.hudState().pending);});
 test('exact acknowledgement clears gate then one synthetic map-intent callback on same request sequence',()=>{ix.acknowledge({session:1,request_id:1,accepted:true,reason:'routed_native_input'},{...a,sequence:21});assert(!ix.hudState().pending);assert(ix.pressHUD({isTrusted:true},{kind:'map',world:physicalCenter(t,2,1)}));assert.equal(cbLog.length,2);assert.equal(cbLog[1].request_id,2);assert.equal(cbLog[1].type,'camera');assert.equal(cbLog[1].zoom,1)});
 test('one zoom button and wrong zoom denied; native pending disables continued input',()=>{ix.acknowledge({session:1,request_id:2,accepted:true},{...a,sequence:22});assert(!ix.pressHUD({isTrusted:true},{kind:'zoom',zoom:4}));assert(ix.pressHUD({isTrusted:true},{kind:'zoom',zoom:.8}));assert.equal(cbLog.at(-1).request_id,3);assert.equal(cbLog.at(-1).zoom,.8);ix.acknowledge({session:1,request_id:3,accepted:true},{...a,sequence:23});surface={...surface,pending:'housing'};ix.observe();assert(!ix.pressHUD({isTrusted:true},{kind:'zoom',zoom:.8}));});
 // Minimal fake DOM only: proves node content/guard wiring, never physical UI.
 class E{
  constructor(tag){this.tag=tag;this.style={};this.dataset={};this.attrs={};this.children=[];this.listeners={};this.hidden=false;this.textContent='';this.disabled=false;}
  append(...xs){this.children.push(...xs);}replaceChildren(...xs){this.children=xs;}
  setAttribute(k,v){this.attrs[k]=v;}addEventListener(k,fn){this.listeners[k]=fn;}
  getBoundingClientRect(){return {left:0,top:0,width:192,height:166}}
  getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData(){},drawImage(){},clearRect(){},fillRect(){},beginPath(){},arc(){},fill(){},moveTo(){},lineTo(){},closePath(){},stroke(){}}}
 }
 const doc={createElement:tag=>new E(tag)},arena=new E('section'),clicks=[];
 const hud=m.mountParallelHud(doc,arena,(e,i)=>clicks.push(i),ground,project);
 const search=(e,p)=>[...(p(e)?[e]:[]),...e.children.flatMap(x=>search(x,p))];
 const ss=parseNativeInputSurface(raw);
 test('detached HUD synthetic native bank labels and command costs, no speculative control',()=>{hud.update(a,ss,{ready:false,pending:false},null);const nodes=search(hud.element,()=>true),card=nodes.find(n=>n.dataset.nativeToken===r.token);assert.equal(nodes.filter(n=>n.dataset.nativeToken).length,1);assert(card.disabled);assert(nodes.some(n=>n.textContent==='☘ 115'));assert(nodes.some(n=>n.textContent==='▥ 110'));assert(nodes.some(n=>n.textContent==='◆ 24'));assert(nodes.some(n=>n.textContent==='村民'));assert(nodes.some(n=>n.textContent==='☘ 45'));card.listeners.click({isTrusted:true});assert.equal(clicks.length,0);hud.update(a,ss,{ready:true,pending:false},null);assert(!card.disabled);card.listeners.click({isTrusted:false});assert.equal(clicks.length,0);card.listeners.click({isTrusted:true});assert.equal(clicks.length,1);assert.equal(clicks[0].row.token,r.token);});
 test('HUD hides and clears invalid native identity/absence',()=>{hud.update({...a,proof:{...a.proof,geometry:'wrong'}},ss,{ready:true,pending:false},null);assert(hud.element.hidden);assert.equal(search(hud.element,n=>!!n.dataset.nativeToken).length,0);});
 console.log(JSON.stringify({pass:true,checks:tests.length,cases:tests,scope:'synthetic detached exact-authority HUD/camera/request fixtures; no native callback invocation or browser/GPU/mobile proof'},null,2));
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
