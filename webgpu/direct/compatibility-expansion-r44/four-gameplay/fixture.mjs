import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const pkg=process.argv[2];
if(!pkg)throw Error('exact R43 package path required');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'vc-r44-rally-fixture-'));
try {
 // Node resolves symlinks to originals, so dependencies of actual topology
 // remain exact package modules; no candidate/runtime package modified.
 const file='compatibility-rally-target-r44.mjs';
 fs.copyFileSync(new URL('./'+file,import.meta.url),path.join(temp,file));
 for(const p of ['console-contract.mjs','actual-topology.mjs','compatibility-native-map-topology-r6.mjs'])fs.symlinkSync(path.join(pkg,'runtime',p),path.join(temp,p));
 const {rallyContext,rallyTap,rallyArmed,classifyRallyReceipt}=await import(pathToFileURL(path.join(temp,file)).href);
 const reports=[];
 function test(name,check){check();reports.push(name);}
 const raw={active:true,paused:false,input_allowed:true,session:7,sequence:11,tick:20,lineage:3,seat:0,terrain:{width:257,radius:128,hex:false,cell_m:.85,current:new Uint8Array(257*257).fill(1),explored:new Uint8Array(257*257).fill(1),known:new Uint8Array(257*257).fill(1)},settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true},view:{position:[0,50,0],logical_rect:[0,0,200,200],basis:[[1,0,0],[0,0,-1],[0,1,0]],orthographic_size:31,keep_aspect:1},hud:{lifecycle_state:'battle',rally:true,pending:'',facility:2,selected:[],commands:[{rect:[0,0,10,10]}],world_input_exclusions:[[180,180,20,20]],status:'點可見空地，設定新兵集合點。'},sites:[{id:2,owner:0,kind:'barracks',cell:[-3,-3],done:true,selected:true}],actors:[{id:1,kind:'worker',seat:0,world:[0,0,0],cell:[0,0],hp:60}]};
 const ev=s=>({session:s.session,sequence:s.sequence,actual_backend:'webgl2',status:'PRIVATE_PLAYABLE_RENDERER_RESEARCH',missing:[]});
 const next=(change={})=>({...raw,...change,hud:{...raw.hud,...change.hud}});
 const same=next();
 const ready=()=>rallyContext(raw,same,ev(raw));
 test('native rally pair and selected completed owned barracks admitted',()=>assert.equal(ready().facility,2));
 test('rally mode recognized at either edge',()=>{assert.equal(rallyArmed(raw,next({hud:{rally:false}})),true);assert.equal(rallyArmed(next({hud:{rally:false}}),next({hud:{rally:false}})),false);});
 test('raw finger point not snapped to coincident actor',()=>{const p=[100.2,99.7];const q=rallyTap(raw,same,ev(raw),p);assert.deepEqual(q.at,p);assert.deepEqual(q.preview_cell,[0,0]);assert.equal(q.coordinate_corrected,false);});
 test('fog affects preview only, no readback from hidden cell',()=>{const t={...raw.terrain,current:raw.terrain.current.slice()};t.current[128*257+128]=0;const q=rallyTap(raw,next({terrain:t}),ev(raw),[100,100]);assert.equal(q.preview_current_terrain,false);assert.equal(q.preview_cell,null);assert.deepEqual(q.at,[100,100]);});
 test('water visible does not imply passability',()=>{const t={...raw.terrain,known:raw.terrain.known.slice()};t.known[128*257+128]=2;const q=rallyTap(raw,next({terrain:t}),ev(raw),[100,100]);assert.equal(q.preview_current_terrain,true);assert(!('passable' in q));});
 test('native controls excluded on both shown and current',()=>{assert.equal(rallyTap(raw,same,ev(raw),[5,5]),null);assert.equal(rallyTap(raw,next({hud:{world_input_exclusions:[[95,95,20,20]]}}),ev(raw),[100,100]),null);});
 test('outside logical rectangle rejected',()=>assert.equal(rallyTap(raw,same,ev(raw),[201,50]),null));
 for(const [name,change] of [['session changed',{session:8}],['closed mode',{hud:{rally:false}}],['wrong facility',{hud:{facility:22}}],['paused',{paused:true}],['inactive',{active:false}],['native lifecycle map',{hud:{lifecycle_state:'map'}}],['pending construction',{hud:{pending:'housing'}}],['selected actors',{hud:{selected:[1]}}],['camera changed',{view:{...raw.view,orthographic_size:32}}],['stale live tick',{tick:29}],['backward sequence',{sequence:10}],['unfinished site',{sites:[{...raw.sites[0],done:false}]}],['enemy site',{sites:[{...raw.sites[0],owner:1}]}],['duplicate site',{sites:[raw.sites[0],raw.sites[0]]}],['wrong building kind',{sites:[{...raw.sites[0],kind:'housing'}]}]]){
  test(name,()=>assert.equal(rallyContext(raw,next(change),ev(raw)),null));
 }
 test('missing renderer asset rejects exact admission',()=>assert.equal(rallyContext(raw,same,{...ev(raw),missing:['site:2']}),null));
 test('nonmatching renderer sequence rejected',()=>assert.equal(rallyContext(raw,same,{...ev(raw),sequence:10}),null));
 const lock=rallyTap(raw,same,ev(raw),[100,100]);
 test('same native site and camera permit newer raw release',()=>{const q=rallyTap(raw,next({sequence:14,tick:22}),ev(raw),[100.5,99.9],lock);assert.equal(q.sequence,14);assert.deepEqual(q.at,[100.5,99.9]);});
 test('press identity not silently swapped',()=>assert.equal(rallyTap(raw,same,ev(raw),[100,100],{...lock,facility:3}),null));
 test('press sequence cannot go backward',()=>assert.equal(rallyTap(raw,same,ev(raw),[100,100],{...lock,sequence:12}),null));
 const pending={...lock,request_id:10};
 const good={request_id:10,session:7,accepted:true,reason:'routed_native_input',snapshot:next({sequence:12,tick:20,hud:{rally:false,status:'已設集合點，新兵會自動行過去。'}})};
 test('exact native transition and status confirms only native target status',()=>{const q=classifyRallyReceipt(good,pending);assert.equal(q.rally_confirmed,true);assert.equal(q.target_coordinate_not_exported,true);assert(!('native_cell' in q));});
 for(const [name,packet] of [['different request',{...good,request_id:11}],['zero request',{...good,request_id:0}],['different session',{...good,session:8}],['stale sequence',{...good,snapshot:{...good.snapshot,sequence:11}}],['backward tick',{...good,snapshot:{...good.snapshot,tick:19}}]])test(name,()=>assert.equal(classifyRallyReceipt(packet,pending),null));
 test('accepted transport alone never confirms order',()=>assert.equal(classifyRallyReceipt({...good,snapshot:next({sequence:12,hud:{rally:true,status:'已送達'}})},pending).rally_confirmed,false));
 test('specific routed native rejection retains rally mode',()=>{const q=classifyRallyReceipt({...good,snapshot:next({sequence:12,hud:{rally:true,status:'集合點要揀可見、行得到嘅空地。'}})},pending);assert.equal(q.native_target_rejected,true);assert.equal(q.rally_confirmed,false);});
 test('transport rejection cannot turn stale native status into success',()=>{const q=classifyRallyReceipt({...good,accepted:false},pending);assert.equal(q.rally_confirmed,false);});
 test('facility not preserved cannot confirm',()=>assert.equal(classifyRallyReceipt({...good,snapshot:next({sequence:12,hud:{facility:4,rally:false,status:'已設集合點，新兵會自動行過去。'}})},pending).rally_confirmed,false));
 const candidate=fs.readFileSync(new URL('./console-candidate.mjs',import.meta.url),'utf8');
 test('integration bypasses all four coordinate corrections while rally armed',()=>{assert(candidate.includes('actorIntent=!rallyAtDown&&active.size===0'));assert(candidate.includes('hostileIntent=!rallyAtDown&&active.size===0'));assert(candidate.includes('groundIntent=!rallyAtDown&&active.size===0'));assert(candidate.includes('ironIntent=!rallyAtDown&&active.size===0'));});
 test('one raw worldTap only in rally-specific branch; no command or auto retry',()=>{const b=candidate.split('else if(q.rallyAtDown||rallyArmed(snapshot,client.snapshot)){')[1].split('}else if(!q.hostileIntent&&placement?.scope(client.snapshot)){')[0];assert.equal((b.match(/client\.worldTap\(/g)||[]).length,1);assert(b.includes('client.worldTap(t.at)'));assert(!b.includes('client.command('));});
 console.log(JSON.stringify({schema:'vc-r44-rally-source-detached/1',scope:'Pure fixtures and integration source assertions; no browser or native simulation; not actual gameplay',pass:true,passed:reports.length,checks:reports},null,2));
}finally{fs.rmSync(temp,{recursive:true,force:true});}
