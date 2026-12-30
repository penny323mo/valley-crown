/** Detached R40 lifecycle test. Mock DOM, asset init and packet adapter only;
 * no actual engine/browser render or native gameplay claim. R39 exact
 * authority module is imported unchanged and separately qualified. */
import {mkdtempSync,copyFileSync,symlinkSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join,dirname,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const here=dirname(fileURLToPath(import.meta.url));
const runtime=resolve(process.argv[2]??'/tmp/vc-r39-six-preview/runtime');
const dir=mkdtempSync(join(tmpdir(),'r40-six-host-fixture-'));
copyFileSync(join(here,'compatibility-six-host-r40.mjs'),join(dir,'compatibility-six-host-r40.mjs'));
symlinkSync(join(runtime,'compatibility-six-authority-r39.mjs'),join(dir,'compatibility-six-authority-r39.mjs'));
const {installSixHost}=await import(pathToFileURL(join(dir,'compatibility-six-host-r40.mjs')));
const checks={};
const ck=(key,v)=>{assert.ok(v,key);checks[key]=true;};
class Element{
 constructor(tag){this.tagName=tag;this.style={};this.children=[];this.handlers={};this.parentNode=null;this.hidden=false;this.id='';}
 setAttribute(k,v){this[k]=v} addEventListener(k,f){this.handlers[k]=f}
 append(el){el.parentNode=this;this.children.push(el)}
 insertBefore(el,b){el.parentNode=this;this.children.splice(this.children.indexOf(b),0,el)}
 remove(){if(this.parentNode){const p=this.parentNode;p.children=p.children.filter(x=>x!==this);this.parentNode=null;}}
 get isConnected(){return this.tagName==='body'||!!this.parentNode?.isConnected}
 getBoundingClientRect(){return {left:2,top:3,width:844,height:390}}
 click(isTrusted=true){return this.handlers.click?.({isTrusted})}
}
function fakeTarget(){
 const body=new Element('body'),n=new Element('canvas');n.id='canvas';body.append(n);
 const find=(root,id)=>root.id===id?root:root.children.map(x=>find(x,id)).find(Boolean);
 let id=0;const frames=new Map();
 return {document:{body,createElement:t=>new Element(t),getElementById:x=>find(body,x)},devicePixelRatio:1,requestAnimationFrame:f=>{frames.set(++id,f);return id},cancelAnimationFrame:i=>frames.delete(i),frames,native:n};
}
function defer(){let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return{promise,resolve,reject}}
const settle=async()=>{for(let i=0;i<6;i++)await Promise.resolve()};
const packet=(sequence,active=true)=>JSON.stringify({schema:'vc-crossroads-render/1',snapshot:{active,session:active?1:0,sequence,tick:sequence,proof:{},rows:{actors:[{}]},masks:new Map()}});
function bind(target,loads){
 let i=0,t=0;
 const host=installSixHost(target,{loadScene:()=>loads[i++].promise,authorityFactory:()=>({validate:a=>a,clear(){}}),now:()=>++t});
 host.attach(()=>{});host.receive(packet(1));return host;
}
function scene(canvas){return {canvas,disposed:false,syncs:0,readFault:null,sync(){this.syncs++},read(){return {actualFrame:!this.disposed,session:1,sequence:this.syncs,tick:this.syncs,rendered:[],missing:[],error:this.readFault}},dispose(){this.disposed=true;canvas.style.visibility='hidden'}}}
const r=t=>t.ValleyCrownSixPresentation.read(),button=t=>t.document.getElementById('vc-r39-six-preview'),close=t=>t.document.getElementById('vc-r39-six-preview-close'),canvas=t=>t.document.getElementById('vc-r39-six-render');
try{
 const a=defer(),b=defer(),ta=defer(),tb=defer(),t=fakeTarget(),host=bind(t,[a,b]);
 button(t).click(false);ck('untrusted_open_refused',!r(t).previewOpening&&!canvas(t));
 const pa=button(t).click(),ca=canvas(t);a.resolve({createSixScene:({canvas,onPhase})=>{onPhase({stage:'init_webgl2',elapsedMs:1});return ta.promise}});await settle();ck('A_initializes_own_canvas',ca.isConnected&&r(t).previewAttempt.epoch===1&&r(t).previewPhase==='scene:init_webgl2');
 close(t).click(false);ck('untrusted_close_refused',ca.isConnected&&r(t).previewOpening);
 close(t).click();ck('A_close_detaches_canvas',!ca.isConnected&&!r(t).previewOpening);
 const pb=button(t).click(),cb=canvas(t);b.resolve({createSixScene:({canvas})=>tb.promise});await settle();const sb=scene(cb);tb.resolve(sb);await pb;ck('B_has_new_canvas',cb!==ca&&cb.isConnected&&r(t).previewOpen&&r(t).previewAttempt.epoch===2);
 cb.style.visibility='visible';ta.reject(new Error('A late failed'));await pa;
 ck('A_late_rejection_does_not_hide_B',cb.isConnected&&cb.style.visibility==='visible'&&r(t).previewOpen&&!sb.disposed&&r(t).previewAttempt.epoch===2&&r(t).previewFault===null);
 ck('A_late_failure_preserved_separately',r(t).previewAttemptHistory.some(x=>x.epoch===1&&x.staleOutcome==='late-failure'&&x.staleFault.includes('A late failed')));
 host.receive(packet(2));ck('valid_packet_advances_live_B',r(t).acceptedPackets===2&&r(t).previewAttempt.latestNative.sequence===2&&sb.syncs>=2);
 host.receive(packet(2));ck('stale_packet_not_replayed',r(t).stalePackets===1&&r(t).acceptedPackets===2);
 sb.readFault='asset hash failed';r(t);host.receive(packet(3));ck('preview_fault_survives_valid_native_packet',r(t).packetFault===null&&r(t).previewFault==='asset hash failed'&&r(t).previewAttempt.phase==='scene_error');
 close(t).click();ck('trusted_close_returns_native',!r(t).previewOpen&&r(t).active&&t.native.isConnected&&sb.disposed&&!cb.isConnected&&r(t).lastPreviewAttempt.renderer.error==='asset hash failed');
 host.receive(packet(4));ck('native_receive_after_close_keeps_receipt',r(t).sequence===4&&r(t).lastPreviewAttempt.fault==='asset hash failed');
 host.detach();ck('detach_hides_preview_control',button(t).hidden&&!r(t).nativeAttached);
 const c=defer(),d=defer(),tc=defer(),td=defer(),u=fakeTarget(),h=bind(u,[c,d]);
 const pc=button(u).click(),cc=canvas(u);c.resolve({createSixScene:()=>tc.promise});await settle();close(u).click();
 const pd=button(u).click(),cd=canvas(u);d.resolve({createSixScene:()=>td.promise});await settle();const sd=scene(cd);td.resolve(sd);await pd;cd.style.visibility='visible';
 const sc=scene(cc);tc.resolve(sc);await pc;
 ck('stale_success_disposes_own_canvas_only',sc.disposed&&!cc.isConnected&&cd.isConnected&&cd.style.visibility==='visible'&&!sd.disposed&&r(u).previewOpen&&r(u).previewAttempt.epoch===2);
 ck('stale_success_receipt_separate',r(u).previewAttemptHistory.some(x=>x.epoch===1&&x.staleOutcome==='late-success-disposed'));
 h.receive(JSON.stringify({schema:'bad'}));ck('invalid_packet_closes_preview_fail_closed',r(u).rejectedPackets===1&&r(u).packetFault&&r(u).active===false&&!r(u).previewOpen&&sd.disposed&&button(u).hidden);
 h.receive(packet(2));ck('packet_fault_recovers_independently',r(u).packetFault===null&&r(u).active&&!button(u).hidden);
 const e=defer(),f=defer(),v=fakeTarget(),vh=bind(v,[e,f]);const pe=button(v).click();close(v).click();const pf=button(v).click();const cf=canvas(v);e.reject(new Error('late import'));await pe;
 ck('late_import_failure_cannot_hide_new_loading_attempt',r(v).previewOpening&&r(v).previewAttempt.epoch===2&&cf.isConnected&&!button(v).title);
 f.reject(new Error('current init import'));await pf;vh.receive(packet(2));
 ck('current_init_failure_diagnostic_durable_on_packet_success',r(v).active&&r(v).previewFault.includes('current init import')&&r(v).lastPreviewAttempt.fault.includes('current init import')&&r(v).packetFault===null&&!r(v).previewOpen);
 ck('bounded_phase_receipts',r(v).lastPreviewAttempt.events.length<=24&&Object.keys(r(v).lastPreviewAttempt.timings).length>=1&&r(v).lastPreviewAttempt.closedReason==='initialization-failed');
 console.log(JSON.stringify({scope:'detached DOM/async lifecycle fixture, exact authority import but mock validator; no native/browser render',checks,passCount:Object.values(checks).filter(Boolean).length,pass:true},null,2));
}finally{rmSync(dir,{recursive:true,force:true});}
