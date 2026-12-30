import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const pkg=process.argv[2];
if(!pkg)throw Error('exact R44 package path required');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'vc-r45-command-belt-fixture-'));
try{
 const mod='compatibility-command-belt-r45.mjs';
 fs.copyFileSync(new URL('./'+mod,import.meta.url),path.join(temp,mod));
 for(const name of ['contextual-command-r31.mjs','contextual-command-r30.mjs','compatibility-command-desk-r20.mjs'])fs.symlinkSync(path.join(pkg,'runtime',name),path.join(temp,name));
 const {createR45ContextDeck,deriveBelt,beltAdmission,auditBeltLayout}=await import(pathToFileURL(path.join(temp,mod)).href);
 const {createR31ContextDeck}=await import(pathToFileURL(path.join(pkg,'runtime','contextual-command-r31.mjs')).href);
 const rows=[
  {token:'build',method:'set_deck_category',action:'build',label:'集結',rect:[0,0,44,44]},
  {token:'train',method:'set_deck_category',action:'train',label:'訓練',rect:[44,0,44,44]},
  {token:'economy',method:'set_deck_category',action:'economy',label:'資源',rect:[88,0,44,44]},
  {token:'close',method:'presentation_control',action:'deck_close',label:'收起指令',rect:[132,0,44,44]},
  {token:'spear',method:'command',action:'spear',label:'長矛兵',display_cost:[30,20,0],rect:[0,44,44,44]},
  {token:'bow',method:'command',action:'bow',label:'弓兵',display_cost:[25,35,0],rect:[44,44,44,44]}
 ];
 const dom=rows.map((r,i)=>({token:r.token,method:r.method,action:r.action,label:r.label,rail:i<4?'nav':'action'}));
 const raw={active:true,input_allowed:true,paused:false,session:1,sequence:15,tick:10,seat:0,terrain:{width:257,radius:128,hex:false,cell_m:.85,current:new Uint8Array(257*257).fill(1),known:new Uint8Array(257*257).fill(1),explored:new Uint8Array(257*257).fill(1)},sites:[{id:2,owner:0,kind:'barracks',done:true,selected:true,cell:[0,0]}],actors:[],keeps:[],hud:{selected:[],facility:2,pending:'',rally:false,lifecycle_state:'battle',status:'已選兵營。',commands:rows,deck_category:'train',bank:[115,110,24]}};
 const next=(change={})=>({...raw,...change,hud:{...raw.hud,...change.hud}});
 const accepted=next({sequence:16,hud:{status:'已排入所選兵營訓練。',bank:[85,90,24]}});
 const p={request_id:7,session:1,accepted:true,reason:'routed_native_input',snapshot:accepted};
 const checks=[];
 function test(name,fn){fn();checks.push(name);}
 test('actual R31 emits automatic close after exact selected-production enqueue',()=>{const a=createR31ContextDeck();assert.equal(a.observe(raw,true,0),null);a.trackTraining(7,raw,rows[4],100);assert.equal(a.reply(p,accepted,200),true);const i=a.observe(accepted,true,210);assert.equal(i.action,'deck_close');assert.equal(i.origin,'r31-native-training-deck-collapse');});
 test('R45 preserves same exact native success but consumes no automatic close',()=>{const a=createR45ContextDeck();assert.equal(a.observe(raw,true,0),null);a.trackTraining(7,raw,rows[4],100);assert.equal(a.reply(p,accepted,200),true);assert.equal(a.observe(accepted,true,210),null);assert.equal(a.readLast(raw),null);const q=a.readLast(accepted);assert.equal(q.exactNativeEnqueue,true);assert.equal(q.role,'長矛步兵');assert.equal(q.id,7);assert(!('queueCount' in q));assert(!('eta' in q));assert.equal(a.observe(accepted,true,220),null);});
 test('R45 retains explicit repeated training as separate exact paid acknowledgements only',()=>{const a=createR45ContextDeck();a.observe(raw,true,0);a.trackTraining(7,raw,rows[4],100);a.reply(p,accepted,200);a.observe(accepted,true,210);const second=next({sequence:17,hud:{status:accepted.hud.status,bank:[55,70,24]}});a.trackTraining(8,accepted,rows[4],220);assert.equal(a.readLast(accepted),null);assert.equal(a.reply({...p,request_id:8,snapshot:second},second,230),true);assert.equal(a.observe(second,true,240),null);assert.equal(a.readLast(second).id,8);});
 test('routed transport without exact native enqueue cannot become success',()=>{const a=createR45ContextDeck();a.observe(raw,true,0);a.trackTraining(7,raw,rows[4],100);const bad=next({sequence:16,hud:{status:'已送達'}});assert.equal(a.reply({...p,snapshot:bad},bad,200),false);assert.equal(a.readLast(bad),null);});
 test('wrong request and session never record enqueue',()=>{const a=createR45ContextDeck();a.observe(raw,true,0);a.trackTraining(7,raw,rows[4],100);assert.equal(a.reply({...p,request_id:3},accepted,200),false);assert.equal(a.readLast(accepted),null);});
 test('last exact historical enqueue cleared on own selected facility change',()=>{const a=createR45ContextDeck();a.observe(raw,true,0);a.trackTraining(7,raw,rows[4],100);a.reply(p,accepted,200);a.observe(accepted,true,210);const other=next({sequence:17,sites:[{...raw.sites[0],id:5}],hud:{facility:5}});a.observe(other,true,220);assert.equal(a.readLast(other),null);});
 const opened=next({hud:{commands:[{...rows[3],action:'deck_open',label:'指令 +'}]}});
 test('new selected facility retains exact native presentation open',()=>{const a=createR45ContextDeck(),i=a.observe(opened,true,0);assert.equal(i.action,'deck_open');assert.equal(a.resolve(opened,opened,i).action,'deck_open');assert.equal(a.observe(opened,true,10),null);});
 test('selected combat-only actor retains existing presentation collapse',()=>{const a=createR45ContextDeck(),s=next({sites:[],actors:[{id:3,seat:0,kind:'spear',selected:true,hp:50,cell:[0,0]}],hud:{facility:-1,selected:[3]}});const i=a.observe(s,true,0);assert.equal(i.action,'deck_close');assert.equal(i.origin,'r31-native-combat-deck-collapse');assert.equal(a.resolve(s,s,i).action,'deck_close');});
 const plan=deriveBelt(raw,raw,true,dom);
 test('one exact grouped native belt includes two real actions four native nav including manual close',()=>{assert.equal(plan.actions,2);assert.equal(plan.nav,4);assert.equal(plan.title,'兵營');assert.equal(plan.category,'訓練');assert.equal(plan.actualNativeCardsOnly,true);});
 for(const [name,ch] of [['paused',{paused:true}],['native modal',{hud:{lifecycle_state:'map'}}],['no input',{input_allowed:false}],['pending construction',{hud:{pending:'housing'}}],['rally targeting remains baseline',{hud:{rally:true}}],['changed category',{hud:{deck_category:'build'}}],['tick lag > 8',{tick:19}],['session changed',{session:3}],['sequence reversed',{sequence:14}],['site selection changed',{hud:{facility:5}}],['token revoked',{hud:{commands:rows.slice(0,5)}}],['action price changed',{hud:{commands:rows.map((r,i)=>i===4?{...r,display_cost:[31,20,0]}:r)}}],['native command rectangle changed',{hud:{commands:rows.map((r,i)=>i===4?{...r,rect:[1,44,44,44]}:r)}}]]){
  test(name,()=>assert.equal(deriveBelt(raw,next(ch),true,dom),null));
 }
 test('no fabricated or duplicate DOM rows',()=>{assert.equal(deriveBelt(raw,raw,true,[...dom,{...dom[4],token:'fake'}]),null);assert.equal(deriveBelt(raw,raw,true,[...dom.slice(0,5),dom[4]]),null);});
 test('original native label must remain unchanged',()=>assert.equal(deriveBelt(raw,raw,true,dom.map((r,i)=>i===4?{...r,label:'假名'}:r)),null));
 test('unknown rail cannot be promoted to action',()=>assert.equal(deriveBelt(raw,raw,true,dom.map((r,i)=>i===4?{...r,rail:'nav'}:r)),null));
 test('width preadmission preserves 44px nav + 70px action slots',()=>{assert.equal(beltAdmission(plan,180),false);assert.equal(beltAdmission(plan,194),true);assert.equal(beltAdmission({nav:6,actions:4},297),false);assert.equal(beltAdmission({nav:6,actions:4},301),true);});
 const rect=(left,top,width,height)=>({left,top,right:left+width,bottom:top+height,width,height});
 const good={host:rect(0,0,844,390),bottom:rect(8,240,828,142),deck:rect(420,240,416,142),header:rect(426,245,404,18),controls:[...Array.from({length:2},(_,i)=>({rect:rect(426+i*202,266,200,64),fits:true})),...Array.from({length:4},(_,i)=>({rect:rect(426+i*101,334,99,44),fits:true}))],hit:()=>true,portrait:false};
 test('synthetic landscape geometry fits safe-area bounds and all control hitboxes',()=>assert.equal(auditBeltLayout(good),true));
 test('synthetic portrait geometry fits safe-area bounds',()=>{const q={host:rect(0,0,390,844),bottom:rect(8,610,374,226),deck:rect(8,680,374,156),header:rect(14,685,362,18),controls:[...Array.from({length:2},(_,i)=>({rect:rect(14+i*181,707,179,76),fits:true})),...Array.from({length:4},(_,i)=>({rect:rect(14+i*90,788,88,44),fits:true}))],hit:()=>true,portrait:true};assert.equal(auditBeltLayout(q),true);});
 test('too narrow, too short, clipping, overlap, occlusion and unsafe bounds all fail audit',()=>{for(const bad of [{...good,controls:[{rect:rect(430,320,43,44),fits:true}]},{...good,controls:[{rect:rect(430,320,44,43),fits:true}]},{...good,controls:[{...good.controls[0],fits:false}]},{...good,controls:[good.controls[0],good.controls[0]]},{...good,hit:()=>false},{...good,deck:rect(420,200,416,182)},{...good,deck:rect(415,195,426,190)}])assert.equal(auditBeltLayout(bad),false);});
 const a=fs.readFileSync(new URL('./console-candidate.mjs',import.meta.url),'utf8'),module=fs.readFileSync(new URL('./'+mod,import.meta.url),'utf8');
 const base=fs.readFileSync(path.join(pkg,'runtime','compatibility-expansion-r44-console.mjs'),'utf8');
 const paid=s=>(s.match(/client\.command\(cmd\.token\)/g)||[]).length;
 test('one original native actual command handler only, no clones or synthetic input',()=>{assert.equal(paid(base),1);assert.equal(paid(a),1);assert(!module.includes('client.command('));assert(!module.includes('dispatchEvent('));assert(!module.includes('.click('));assert(!module.includes('cloneNode('));});
 test('R44 exact world tap rejection and edge diagnostic preserved',()=>{for(const q of ['r44TouchDiagnostic','host.dataset.r44TouchDiagnostic=JSON.stringify(r44TouchRows)','"contextual_resolution"','"native_world_tap"'])assert(a.includes(q)&&base.includes(q));assert.equal((a.match(/r44TouchDiagnostic\(/g)||[]).length,(base.match(/r44TouchDiagnostic\(/g)||[]).length);});
 test('no new button elements and existing deck structure untouched',()=>{assert(!module.includes("createElement('button')"));assert(a.includes('cmds.replaceChildren(frag);refreshCommandCards()'));assert(a.includes('r45Belt.sync(s,client.snapshot,renderReady())'));assert(a.includes('r45Belt.dispose()'));});
 console.log(JSON.stringify({schema:'vc-r45-command-belt-detached/1',scope:'Synthetic pure native contract/geometry fixtures and exact R44 source checks, not browser or phone layout verification',pass:true,passed:checks.length,checks},null,2));
}finally{fs.rmSync(temp,{recursive:true,force:true});}
