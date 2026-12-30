/** Detached policy fixture, not a native packet, actual input or gameplay proof. */
import assert from 'node:assert/strict';
import {SEMANTIC,wireSemantic,exactSemanticAck,exactSemanticProfile} from './parallel-semantic-request-r71.mjs';
const terrain={radius:168,width:337,hex:true,cell_m:.85,current:new Uint8Array(113569),explored:new Uint8Array(113569),known:new Uint8Array(113569)};
for(const [q,r] of [[0,0],[1,0]]){const i=(r+168)*337+q+168;terrain.current[i]=terrain.explored[i]=terrain.known[i]=1;}
const stamp={session:1,sequence:77,tick:101},actor={id:6,seat:0,cell:[0,0],world:[0,0,0],selected:false};
const view={logical_rect:[0,0,1168,540],position:[0,37,0],basis:[[1,0,0],[0,0,1],[0,1,0]],orthographic_size:31,keep_aspect:1,near:.05,far:360};
const c={a:{...stamp,active:true,terrain,view,native:{selected:[]},rows:{actors:[actor]}},r:{...stamp,actualFrame:true,interactiveScope:true,actualCamera:view,rendered:[{id:'actor:6'}]},surface:{...stamp,semanticInputProfile:SEMANTIC}};
let wire=wireSemantic(c,{type:'world_tap_px',at:[754,221]},{kind:'select',actors:[],actor:6},1,()=>null);
assert.equal(wire.type,'select_actor');assert.deepEqual(wire.actor_world,actor.world);assert.deepEqual(wire.actor_cell,actor.cell);
assert.equal(exactSemanticProfile({six_semantic_input:{schema:SEMANTIC,select_actor:true,ground_move:true}}),true);
const proof={schema:SEMANTIC,type:'select_actor',source_sequence:77,source_tick:101,actual_selected:[6],actual_ordered:[],cell:null};
assert.equal(exactSemanticAck({accepted:true},{native:{selected:[]}},{semanticRequest:wire}),false);
assert.equal(exactSemanticAck({accepted:true,semantic_input:proof},{native:{selected:[]}},{semanticRequest:wire}),false);
assert.equal(exactSemanticAck({accepted:true,semantic_input:proof},{native:{selected:[6]}},{semanticRequest:wire}),true);
c.r.rendered=[];assert.equal(wireSemantic(c,{type:'world_tap_px',at:[754,221]},{kind:'select',actors:[],actor:6},1,()=>null),null);
c.r.rendered=[{id:'actor:6'}];c.a.native.selected=[6];actor.selected=true;
wire=wireSemantic(c,{type:'world_tap_px',at:[780,240]},{kind:'context-ground',actors:[6],cell:[1,0]},2,()=>[.85,0,0]);
assert.equal(wire.type,'ground_move');assert.deepEqual(wire.cell,[1,0]);
const g={schema:SEMANTIC,type:'ground_move',source_sequence:77,source_tick:101,actual_selected:[6],actual_ordered:[6],cell:[1,0]};
assert.equal(exactSemanticAck({accepted:true,semantic_input:g},{native:{selected:[6]}},{semanticRequest:wire}),true);
g.actual_ordered=[];assert.equal(exactSemanticAck({accepted:true,semantic_input:g},{native:{selected:[6]}},{semanticRequest:wire}),false);
c.surface.semanticInputProfile=null;assert.equal(wireSemantic(c,{type:'world_tap_px',at:[780,240]},{kind:'context-ground',actors:[6],cell:[1,0]},2,()=>[.85,0,0]),null);
console.log('detached R71 strict semantic wire and real-state ACK policy PASS; no native/browser inputs');
