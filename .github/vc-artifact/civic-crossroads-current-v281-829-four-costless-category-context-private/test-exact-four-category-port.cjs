"use strict";
const fs=require("node:fs"),vm=require("node:vm"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const p=process.argv[2],source=fs.readFileSync(p,"utf8"),sha=crypto.createHash("sha256").update(source).digest("hex");assert.equal(sha,"8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756");
const a=source.indexOf(" function nativeControlContext(b){"),z=source.indexOf(" function nativeButtonAt(e)",a);assert(a>=0&&z>a);
const exact=source.slice(a,z);
let context;
const fresh=(action="train",method="set_deck_category",cost=null)=>({active:true,session:1,input_allowed:true,hud:{lifecycle_state:"battle",commands:[{action,method,token:"exact",label:action,rect:[320,230,63,61],display_cost:cost}],selected:[9],pending:"",facility:-1,bank:[131,134,40],deck_category:"build"},view:{size:31,focus:[72.25,0,0]},terrain:{current_b64:"fog-1",explored_b64:"known-1"}});
const clone=x=>JSON.parse(JSON.stringify(x));
function sig(n,d=n,change={}){const row=n.hud.commands[0],b={isConnected:true,hidden:false,disabled:false,dataset:{actualAction:row.action,actualToken:row.token},getBoundingClientRect:()=>({x:320,y:230,width:63,height:61}),getAttribute:()=>row.label,...change};context=vm.createContext({closed:false,host:{hidden:false,contains:()=>true},renderReady:()=>true,available:()=>true,client:{snapshot:n},snapshot:d});vm.runInContext(exact+";result=nativeControlContext",context);return context.result(b);}
let results=[];function test(name,f){f();results.push(name);}
for(const action of ["build","train","economy"]){
 const x=fresh(action),y=clone(x);y.terrain.current_b64="fog-2";y.hud.bank=[139,134,40];test(action+" exact costless scope across unrelated current fog and bank",()=>{assert(sig(x));assert.equal(sig(x),sig(y));});
 test(action+" current/displayed stale fog rejected",()=>assert.equal(sig(y,x),null));const b=clone(x);b.hud.bank=[0,0,0];test(action+" current/displayed stale bank rejected",()=>assert.equal(sig(b,x),null));
}
for(const [n,mutate] of Object.entries({selection:x=>x.hud.selected=[8],facility:x=>x.hud.facility=1,pending:x=>x.hud.pending="barracks",view:x=>x.view.focus=[71,0,0],category:x=>x.hud.deck_category="economy",explored:x=>x.terrain.explored_b64="known-2",nativeRect:x=>x.hud.commands[0].rect[0]++,token:x=>x.hud.commands[0].token="other",label:x=>x.hud.commands[0].label="other",nativeMethod:x=>x.hud.commands[0].method="command",session:x=>x.session=2})){
 const x=fresh(),y=clone(x);mutate(y);test("changed "+n+" invalidates held signature",()=>{assert.notEqual(sig(x),sig(y));assert.equal(sig(x,y),null);});
}
for(const [n,ctor] of [["paid train",()=>fresh("train","command",[35,20,0])],["cost-bearing category",()=>fresh("train","set_deck_category",[0,1,0])],["non-allowlisted category",()=>fresh("grand_age","set_deck_category",null)],["actual paid research",()=>fresh("grand_age","grand_slot",null)],["method mismatch",()=>fresh("train","command",null)]]){
 const x=ctor(),y=clone(x);y.terrain.current_b64="fog-2";y.hud.bank=[130,134,40];test(n+" retains held bank/fog strict",()=>{assert(sig(x));assert(sig(y));assert.notEqual(sig(x),sig(y));assert.equal(sig(x,y),null);});}
test("DOM 43px rejected",()=>assert.equal(sig(fresh(),fresh(),{getBoundingClientRect:()=>({x:320,y:230,width:43,height:61})}),null));
test("disabled rejected",()=>assert.equal(sig(fresh(),fresh(),{disabled:true}),null));
test("missing true input rejected",()=>{const x=fresh();x.input_allowed=false;assert.equal(sig(x),null);});
test("4P prior deck open held bank/fog still strict",()=>{const x=fresh("deck_open","presentation_control",null),y=clone(x);y.terrain.current_b64="fog-2";y.hud.bank=[140,134,40];assert.notEqual(sig(x),sig(y));});
console.log(JSON.stringify({schema:"vc-costless-native-category-context-adverse-cpu/1",candidate_sha256:sha,exact_function_extracted:true,actual_browser_claim:false,checks:results,passed:results.length}));
