import assert from "node:assert/strict";
import {decodeGroundPreview} from "./preview-consumer.mjs";
const tests=[];
function fixture({count=4,kind="housing",state="allowed",reason="clear_current_sample"}={}){
 const n=count===6?(kind==="housing"?13:19):(kind==="housing"?9:21);
 const cells=[[0,0],...Array.from({length:n-1},(_,i)=>[i+1,0])];
 const req={session:2,request_id:7,view_sequence:24,kind,worker:5,expectedCell:[0,0],key:"fresh"};
 const sample={active:true,input_allowed:true,session:2,sequence:25,tick:11,seat:0,hud:{pending:kind,selected:[5],rally:false},actors:[{id:5,kind:"worker",seat:0,cell:[3,2]}]};
 const row={schema:"vc-current-ground-preview/1",session:2,sample_sequence:24,tick:11,kind,state,reason,advisory:true,payment:false,model_mutated:false,worker:5,cell:[0,0],footprint:cells};
 const reply={accepted:true,reason:"read_only_current_ground_preview",request_id:7,session:2,snapshot:structuredClone(sample),placement_preview_current_v1:row};
 const frame={snapshot:sample,mapCount:count,nativeHex:count===6,now:()=>true,latestKey:"fresh"};
 return {req,reply,frame,row,sample};
}
function test(name,expected,change=()=>{},options={}){
 const x=fixture(options);change(x);const result=decodeGroundPreview(x.reply,x.req,x.frame);assert.equal(result.tone,expected,name);tests.push(name);
}
for(const count of [2,4,6])for(const kind of ["housing","barracks"])test("exact "+count+"P "+kind,"green",()=>{},{count,kind});
test("visible occupancy red","red",()=>{},{state:"blocked",reason:"occupied"});
test("route generic red","red",()=>{},{state:"blocked",reason:"placement_restricted"});
test("worker delivering red","red",()=>{},{state:"blocked",reason:"worker_delivery"});
const unknown=(x,state,reason)=>{x.row.state=state;x.row.reason=reason;delete x.row.cell;delete x.row.footprint;delete x.row.worker;};
test("unsupported exact reserved yard neutral","neutral",x=>unknown(x,"unsupported","reserved_pad_route"));
test("unknown rate limiter neutral","neutral",x=>unknown(x,"unknown","rate_limited"));
test("unknown partial sight neutral","neutral",x=>unknown(x,"unknown","not_current"));
test("legacy missing receipt neutral","neutral",x=>delete x.reply.placement_preview_current_v1);
test("rejected native transport neutral","neutral",x=>x.reply.accepted=false);
test("stale request ID neutral","neutral",x=>x.reply.request_id=8);
test("stale pointer candidate neutral","neutral",x=>x.frame.latestKey="new");
test("stale rendered sequence neutral","neutral",x=>x.sample.sequence++);
test("wrong sampled sequence neutral","neutral",x=>x.row.sample_sequence--);
test("mismatched native tick neutral","neutral",x=>x.row.tick++);
test("stale rendered session neutral","neutral",x=>x.sample.session++);
test("rearmed kind neutral","neutral",x=>x.sample.hud.pending="stable");
test("wrong worker neutral","neutral",x=>x.sample.hud.selected=[6]);
test("actor hidden neutral","neutral",x=>x.frame.now=c=>c[0]!==3||c[1]!==2);
test("partial footprint visibility neutral","neutral",x=>x.frame.now=c=>c[0]!==6);
test("duplicate footprint cell neutral","neutral",x=>x.row.footprint[1]=[0,0]);
test("incorrect native cell neutral","neutral",x=>x.row.cell=[1,0]);
test("incorrect typed mask count neutral","neutral",x=>x.row.footprint.pop());
test("incorrect native topology neutral","neutral",x=>x.frame.nativeHex=true);
test("unknown failure reason neutral","neutral",x=>x.row.reason="enemy_hidden_actor", {state:"blocked",reason:"occupied"});
test("unexpected payment neutral","neutral",x=>x.row.payment=true);
test("unexpected mutation neutral","neutral",x=>x.row.model_mutated=true);
test("false advisory neutral","neutral",x=>x.row.advisory=false);
test("unadmitted unknown footprint neutral","neutral",x=>x.row.state="unknown");
test("actual camera frame absent neutral","neutral",x=>x.frame.snapshot=null);
console.log(JSON.stringify({schema:"r44-ground-preview-detached-wire-check/1",pass:true,count:tests.length,cases:tests,scope:"pure fabricated packet fixture only; no browser/model/rendered game/PCK"},null,2));
