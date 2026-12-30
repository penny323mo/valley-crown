import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const base=process.argv[2],dir=path.dirname(new URL(import.meta.url).pathname),tmp=fs.mkdtempSync(path.join(os.tmpdir(),'vc-r53-context-fixture-')),out=path.join(tmp,'runtime');
fs.mkdirSync(out);
for(const name of ['actual-topology.mjs','compatibility-parallel-authority-r46.mjs','compatibility-six-gesture-feedback-r44.mjs','compatibility-parallel-command-hud-r48.mjs'])fs.symlinkSync(path.join(base,'runtime',name),path.join(out,name));
for(const name of ['compatibility-parallel-context-r53.mjs','compatibility-parallel-interaction-r53.mjs'])fs.copyFileSync(path.join(dir,'detached/runtime',name),path.join(out,name));
const tests=[];
try{
 const {nativePlacementHandoff,sameTapIntent}=await import(pathToFileURL(path.join(out,'compatibility-parallel-context-r53.mjs')));
 const {classifyTap,classifyBox,createSixInteraction,parseNativeInputSurface,ground,project}=await import(pathToFileURL(path.join(out,'compatibility-parallel-interaction-r53.mjs')));
 const {cellIndex,physicalCenter,domain}=await import(pathToFileURL(path.join(out,'actual-topology.mjs')));
 const {SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL}=await import(pathToFileURL(path.join(out,'compatibility-parallel-authority-r46.mjs')));
 const t={hex:true,radius:168,width:337,cell_m:.85,current:new Uint8Array(337**2),explored:new Uint8Array(337**2),known:new Uint8Array(337**2)};
 for(let r=-168;r<=168;r++)for(let q=-168;q<=168;q++)if(!domain(t,q,r))t.known[(r+168)*337+q+168]=255;
 for(let q=-35;q<=35;q++)for(let r=-35;r<=35;r++){let i=cellIndex(t,q,r);t.current[i]=t.explored[i]=t.known[i]=1;}
 const ss=Math.SQRT1_2,v={logical_rect:[0,0,800,400],position:[40,80*ss,40],focus:[0,0,0],basis:[[ss,0,-ss],[-.5,ss,-.5],[.5,ss,.5]],orthographic_size:31,keep_aspect:1,near:.05,far:360};
 const nativeWorld=c=>{const [x,z]=physicalCenter(t,...c);return [x,0,z]};
 const pp=c=>project(v,nativeWorld(c));
 const actor=(id,cell,seat,team,kind,selected=false)=>({id,kind,seat,team,selected,cell,world:nativeWorld(cell)});
 const ap=row=>project(v,[row.world[0],row.world[1]+.52,row.world[2]]);
 const mask=(cell,r=1)=>{let out=[];for(let x=-r;x<=r;x++)for(let y=-r;y<=r;y++)if(Math.max(Math.abs(x),Math.abs(y),Math.abs(x+y))<=r)out.push([cell[0]+x,cell[1]+y]);return out};
 const worker=actor(1,[0,0],0,0,'worker',true),spear=actor(1,[0,0],0,0,'spear',true),foe=actor(5,[15,0],3,1,'spear'),stock={id:21,kind:1,owner:0,left:300,cell:[15,0],world:nativeWorld([15,0])};
 const proof={profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,saveMode:'fresh_only_codec_unqualified',actualMapCount:6,currentOnlyEntities:true,nativeMutation:false};
 const baseRows={actors:[],stocks:[],keeps:[],sites:[],flags:[]};
 const rowIds=rows=>Object.entries(rows).flatMap(([k,list])=>list.map(x=>({id:k.slice(0,-1)+':'+x.id})));
 const packet=(rows={},selected=[],masks=new Map(),patch={})=>{
  const a={active:true,session:1,sequence:20,tick:8,proof,terrain:t,view:v,native:{bank:[115,110,24],selected,input_allowed:true,paused:false,winner:-1},rows:{...baseRows,...rows},masks,withheld:[],...patch};
  const r={actualFrame:true,actualCamera:v,session:a.session,sequence:a.sequence,tick:a.tick,rendered:rowIds(a.rows)};
  const surface={session:a.session,sequence:a.sequence,tick:a.tick,exclusions:[],pending:'',rally:false};
  return {a,r,surface};
 };
 function test(label,fn){fn();tests.push(label);}
 let c=packet({actors:[{...worker,selected:false}]});
 test('native actor +0.52 anchor, own raw selection not target-id dispatch',()=>{let q=classifyTap(c,ap(worker));assert.equal(q.expected.actor,1);assert.equal(q.type,'world_tap_px');assert.deepEqual(q.at,ap(worker));assert.equal(q.actor,undefined);});
 test('actor overlap, missing visual, unknown physical actor, stale camera all fail closed',()=>{
  for(const z of [packet({actors:[{...worker,selected:false},actor(7,[0,0],0,0,'worker')]}),{...c,r:{...c.r,rendered:[]}},{...c,a:{...c.a,withheld:[{kind:'actors',id:9}]}},{...c,r:{...c.r,sequence:19}},{...c,r:{...c.r,actualCamera:{...v,orthographic_size:30}}},{...c,surface:{...c.surface,pending:'housing'}}])assert.equal(classifyTap(z,ap(worker)),null);
 });
 c=packet({actors:[worker],stocks:[stock]},[1],new Map([['stock:21',mask(stock.cell)]]));
 test('exact current raw owned wood-cell gathers with selected worker; intent not outcome',()=>{const p=pp(stock.cell),q=classifyTap(c,p);assert.equal(q.expected.kind,'context-gather');assert.equal(q.expected.target,21);assert.equal(q.expected.material,1);assert.deepEqual(q.expected.cell,stock.cell);assert.deepEqual(q.at,p);assert.equal(q.target,undefined);});
 test('stock hidden, unrendered, no mask, unowned, selected military or UI exclusion fail',()=>{
  for(const z of [{...c,r:{...c.r,rendered:[{id:'actor:1'}]}},{...c,a:{...c.a,masks:new Map()}},packet({actors:[worker],stocks:[{...stock,owner:-1}]},[1],c.a.masks),packet({actors:[spear],stocks:[stock]},[1],c.a.masks),{...c,surface:{...c.surface,exclusions:[[pp(stock.cell)[0]-4,pp(stock.cell)[1]-4,8,8]]}}])assert.equal(classifyTap(z,pp(stock.cell)),null);
  const i=cellIndex(t,...stock.cell);t.current[i]=0;assert.equal(classifyTap(c,pp(stock.cell)),null);t.current[i]=1;
 });
 test('near native actor within actual direct radius blocks a stock tap',()=>{let w=actor(2,[15,0],0,0,'worker');assert.equal(classifyTap(packet({actors:[worker,w],stocks:[stock]},[1],c.a.masks),pp(stock.cell)),null);});
 test('native material identity is food/wood/iron, unique nearest and no mask inflation',()=>{
  for(const material of [0,1,2]){const z=packet({actors:[worker],stocks:[{...stock,kind:material}]},[1],c.a.masks);assert.equal(classifyTap(z,pp(stock.cell)).expected.material,material);}
  const other={...stock,id:22,cell:[16,0],world:nativeWorld([16,0])};
  assert.equal(classifyTap(packet({actors:[worker],stocks:[stock,other]},[1],new Map([...c.a.masks,['stock:22',mask(other.cell)]])),pp(stock.cell)),null);
  assert.equal(classifyTap(packet({actors:[worker],stocks:[stock]},[1],new Map([['stock:21',[stock.cell]]])),pp(stock.cell)),null);
 });
 c=packet({actors:[spear,foe]},[1]);
 test('unique hostile current actor attack by selected military only',()=>{
  assert.equal(classifyTap(c,ap(foe)).expected.kind,'context-attack-unit');
  assert.equal(classifyTap(packet({actors:[worker,foe]},[1]),ap(foe)),null);
  assert.equal(classifyTap(packet({actors:[spear,{...foe,team:0}]},[1]),ap(foe)),null);
  assert.equal(classifyTap(packet({actors:[spear,foe,actor(6,[15,0],3,1,'bow')]},[1]),ap(foe)),null);
 });
 const keep={id:0,team:0,alive:true,cell:[15,0],world:nativeWorld([15,0])};
 test('own keep exact center selection without selected units',()=>{
  const z=packet({keeps:[keep]},[],new Map([['keep:0',mask(keep.cell,2)]]));
  assert.equal(classifyTap(z,pp(keep.cell)).expected.kind,'context-own-keep');
  assert.equal(classifyTap(z,pp([16,0])),null);
 });
 test('enemy keep attack only full visible native mask and currently selected military',()=>{
  const k={...keep,id:4,team:1};
  const z=packet({actors:[spear],keeps:[k]},[1],new Map([['keep:4',mask(k.cell,2)]]));
  assert.equal(classifyTap(z,pp(k.cell)).expected.kind,'context-attack-keep');
  assert.equal(classifyTap({...z,a:{...z.a,masks:new Map()}},pp(k.cell)),null);
 });
 c=packet({actors:[spear]},[1]);
 test('only current empty grass cell movement; blocked topography or no selected actor fails',()=>{
  const z=classifyTap(c,pp([15,0]));assert.equal(z.expected.kind,'context-ground');
  const i=cellIndex(t,15,0);t.known[i]=3;assert.equal(classifyTap(c,pp([15,0])),null);t.known[i]=1;
  assert.equal(classifyTap(packet({actors:[{...spear,selected:false}]}),pp([15,0])),null);
 });
 test('box uses native +0.52 actor projection and rejects UI sweep',()=>{
  const p=ap(spear),a=[p[0]-5,p[1]-5],b=[p[0]+5,p[1]+5];
  assert.deepEqual(classifyBox(c,a,b).expected.actors,[1]);assert.equal(classifyBox({...c,surface:{...c.surface,exclusions:[[p[0]-1,p[1]-1,2,2]]}},a,b),null);
 });
 test('tap intent bound to down/release same selected set, kind, target, material and raw cell',()=>{
  let i=classifyTap(c,pp([15,0]));assert(sameTapIntent(i,{...i,at:i.at.map(x=>x+.1)}));
  for(let e of [{kind:'select'},{actors:[2]},{cell:[14,0]},{target:2},{material:1}])assert(!sameTapIntent(i,{...i,expected:{...i.expected,...e}}));
  assert(!sameTapIntent(null,i));
 });
 // Detached fake canvas only proves callback contract. No actual native
 // bridge, browser, trusted physical event or rendered geometry used.
 const listeners={},canvas={isConnected:true,style:{visibility:'visible'},getBoundingClientRect:()=>({width:800,height:400,left:0,top:0}),addEventListener(k,f){listeners[k]=f;},removeEventListener(){},setPointerCapture(){},hasPointerCapture(){return false;}};
 c=packet({actors:[worker],stocks:[stock]},[1],new Map([['stock:21',mask(stock.cell)]]));
 const callbacks=[];let tm=1000;
 const ix=createSixInteraction({getContext:()=>({...c,canvas,at:950,epoch:1,startingSession:1}),getCallback:()=>payload=>callbacks.push(JSON.parse(payload)),now:()=>tm});
 ix.bind(canvas);assert(ix.toggle({isTrusted:true}));
 const event=(p,id=1)=>({isTrusted:true,button:0,pointerType:'touch',pointerId:id,clientX:p[0],clientY:p[1],currentTarget:canvas,timeStamp:tm,preventDefault(){},stopPropagation(){}});
 test('one same-target raw physical-point callback after bound down/up, no target id payload',()=>{
  const p=pp(stock.cell);listeners.pointerdown(event(p));listeners.pointerup(event(p));assert.deepEqual(callbacks,[{schema:'vc-crossroads-render/1',session:1,request_id:1,type:'world_tap_px',at:p}]);assert(ix.hudState().pending);
  listeners.pointerdown(event(p,2));listeners.pointerup(event(p,2));assert.equal(callbacks.length,1);
 });
 test('generic zero ACK and stale other id do not resolve or claim acceptance',()=>{
  ix.acknowledge({session:1,request_id:0,accepted:true},{...c.a,sequence:21});assert(ix.hudState().pending);
  ix.acknowledge({session:1,request_id:99,accepted:true},{...c.a,sequence:21});assert(ix.hudState().pending);
  assert.equal(ix.read().accepted,0);
 });
 test('matching native exact ACK only, still merely routed expected gather',()=>{
  const ack=ix.acknowledge({session:1,request_id:1,accepted:true,reason:'routed_native_input'},{...c.a,sequence:21,tick:9});assert(!ix.hudState().pending);assert.equal(ix.read().accepted,1);assert.equal(ack.expected.kind,'context-gather');assert.equal(ack.expected.target,stock.id);assert.equal(ack.reason,'routed_native_input');
 });
 test('changed target between down/release cannot reinterpret as ground or another tap',()=>{
  const p=pp(stock.cell);listeners.pointerdown(event(p,3));c=packet({actors:[worker]},[1],new Map(),{sequence:21,tick:9});listeners.pointerup(event(p,3));assert.equal(callbacks.length,1);
 });
 test('native placement handoff only exact positive current accepted real HUD command',()=>{
  const ack={accepted:true,request_id:4,session:1,sequence:23,tick:12,expected:{kind:'native-command'}},a={active:true,session:1,sequence:23,tick:12},z={session:1,sequence:23,tick:12,pending:'housing',rally:false};
  assert(nativePlacementHandoff(ack,a,z));assert(nativePlacementHandoff(ack,a,{...z,pending:'',rally:true}));
  for(const q of [{...ack,request_id:0},{...ack,accepted:false},{...ack,sequence:22},{...ack,expected:{kind:'context-gather'}}])assert(!nativePlacementHandoff(q,a,z));
  assert(!nativePlacementHandoff(ack,a,{...z,pending:'',rally:false}));assert(!nativePlacementHandoff(ack,a,{...z,session:2}));
 });
 console.log(JSON.stringify({pass:true,checks:tests.length,cases:tests,scope:'detached synthetic DTO/current-camera/command callbacks; no actual browser, native action, rendering or deployment'},null,2));
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
