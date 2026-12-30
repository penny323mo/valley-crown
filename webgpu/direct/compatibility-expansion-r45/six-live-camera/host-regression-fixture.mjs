import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),root='/tmp/vc-r44-six-preview/runtime';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'r42-six-input-'));
const raw=JSON.parse(fs.readFileSync('/tmp/vc-r39-work/native/proofdata2/godot/app_userdata/Valley Crown Rebuild/r39-six-opening-packet.json','utf8'));
for(const f of ['compatibility-six-authority-r39.mjs','actual-topology.mjs','compatibility-six-work-pump-r40.mjs','compatibility-six-gesture-feedback-r44.mjs'])fs.symlinkSync(path.join(root,f),path.join(dir,f));
for(const f of ['compatibility-six-host-r45.mjs','compatibility-six-interaction-r45.mjs','compatibility-six-live-camera-r45.mjs'])fs.copyFileSync(path.join(here,'candidate',f),path.join(dir,f));
const {installSixHost}=await import(pathToFileURL(path.join(dir,'compatibility-six-host-r45.mjs')));
const {createSixWorkPump}=await import(pathToFileURL(path.join(dir,'compatibility-six-work-pump-r40.mjs')));
const {createSixAuthority}=await import(pathToFileURL(path.join(dir,'compatibility-six-authority-r39.mjs')));
const {classifyTap,project}=await import(pathToFileURL(path.join(dir,'compatibility-six-interaction-r45.mjs')));
const checks={};const check=(name,v)=>{assert.ok(v,name);checks[name]=true;};
class Element{
 constructor(){this.children=[];this.style={};this.isConnected=true;this.hidden=false;this.handlers={};this.captures=new Set();}
 addEventListener(k,f){this.handlers[k]=f}
 removeEventListener(k,f){if(this.handlers[k]===f)delete this.handlers[k]}
 getBoundingClientRect(){return{left:0,top:0,width:960,height:960}}
 append(...e){this.children.push(...e)}
 insertBefore(e,b){this.children.splice(this.children.indexOf(b),0,e)}
 remove(){this.isConnected=false}
 setAttribute(k,v){this[k]=v}
 setPointerCapture(id){this.captures.add(id)}
 hasPointerCapture(id){return this.captures.has(id)}
 releasePointerCapture(id){this.captures.delete(id)}
 fire(type,id,p,trust=true,eventTime=0){if(type==='click'&&this.disabled)return;const e={timeStamp:eventTime,isTrusted:trust,button:0,pointerType:'touch',currentTarget:this,pointerId:id,clientX:p[0],clientY:p[1],preventDefault(){},stopPropagation(){}};return this.handlers[type]?.(e);}
}
try{
 const body=new Element(),native=new Element(),deep=id=>{const find=n=>n.id===id?n:n.children.map(find).find(Boolean);return id==='canvas'?native:find(body)};
 const doc={body,createElement:()=>new Element(),createElementNS:()=>new Element(),getElementById:deep};
 let now=10,raf=[],micro=[],sent=[],reads=0,drawFault=false,projection=null,committed=null;
 let observer;
 class PO{static supportedEntryTypes=['longtask'];constructor(cb){this.cb=cb;observer=this;}observe(){}disconnect(){}}
 const target={document:doc,devicePixelRatio:1,PerformanceObserver:PO,requestAnimationFrame:f=>(raf.push(f),raf.length),cancelAnimationFrame(){}};
 // Actual scene's projection code is evaluated verbatim against a deterministic
 // producer with exact saved native snapshots and the real work pump.
 const code=fs.readFileSync('/tmp/vc-r42-six-preview/runtime/compatibility-six-scene-r42.mjs','utf8');
 const helper=code.slice(code.indexOf(' let inputProjection='),code.indexOf(' const stockFitCache='));
 const sceneFactory=({canvas,onPhase})=>{
  let receipt={actualFrame:false},disposed=false;
  const projectionCode=new Function('performance','canvas','onPhase','createSixWorkPump','enqueue','getDrawFault','getReceipt',`
   ${helper}
   let receipt={actualFrame:false};
   const pump=createSixWorkPump({enqueue,now:()=>performance.now(),invalidate(reason){inputProjection=Object.freeze({actualFrame:false,invalidated:reason});canvas.style.visibility='hidden';},
    draw(a){if(getDrawFault())throw Error('detached draw failure');const rendered=Object.entries(a.rows).flatMap(([k,rows])=>rows.map(q=>({id:k.replace(/s$/,'')+':'+q.id})));receipt={actualFrame:true,actualCamera:a.view,session:a.session,sequence:a.sequence,tick:a.tick,rendered,missing:[]};canvas.style.visibility='visible';},
    onPhase(state){if(state.stage==='draw')drawBeganAt=performance.now();if(state.stage==='presented')commitProjection(state);onPhase(state);},
    onFault(fault){inputProjection=Object.freeze({actualFrame:false,error:fault.message,invalidated:'draw-fault'});}
   });
   return {sync:a=>pump.submit(a),readInputProjection:()=>inputProjection,read:()=>getReceipt(receipt),dispose:()=>pump.dispose()};
  `);
  committed=projectionCode({now:()=>now},canvas,onPhase,createSixWorkPump,f=>micro.push(f),()=>drawFault,r=>(reads++,r));
  return committed;
 };
 installSixHost(target,{now:()=>now,loadScene:async()=>({createSixScene:sceneFactory})});
 const host=target.ValleyCrownRenderBridge,debug=()=>target.ValleyCrownSixPresentation.read();
 host.attach(x=>sent.push(JSON.parse(x)));
 const rawPacket=(r,extra={})=>JSON.stringify({schema:'vc-crossroads-render/1',snapshot:r,...extra});
 host.receive(rawPacket(raw));
 await deep('vc-r39-six-preview').fire('click',0,[0,0]);
 const canvas=deep('vc-r39-six-render'),toggle=deep('vc-r41-six-input-mode');
 check('new_packet_invalidates_before_draw',committed.readInputProjection().actualFrame===false&&micro.length===1);
 micro.shift()();
 check('projection_after_exact_pump_commit',committed.readInputProjection().actualFrame&&committed.readInputProjection().sequence===raw.sequence&&Object.isFrozen(committed.readInputProjection()));
 check('toggle_enabled_without_RAF_or_debug',toggle.disabled===false);
 const a=createSixAuthority().validate(raw),surface={exclusions:raw.hud.world_input_exclusions};
 const eligible=a.rows.actors.filter(x=>x.seat===0).map(row=>({row,p:project(a.view,row.world)})).find(x=>classifyTap({a,r:committed.readInputProjection(),surface},x.p));
 check('actual_opening_actor_eligible',eligible);
 // No RAF, no read() and no debug polling between draw and trusted pointer.
 toggle.fire('click',0,[0,0]);canvas.fire('pointerdown',1,eligible.p,true,8);canvas.fire('pointermove',1,eligible.p,true,8.5);canvas.fire('pointermove',1,eligible.p,true,9);canvas.fire('pointerup',1,eligible.p,true,9.5);
 check('draw_commit_to_trusted_pointer_without_raf_or_full_reader',sent.length===1&&sent[0].type==='world_tap_px'&&reads===0);
 const newRaw={...raw,sequence:raw.sequence+1};
 host.receive(rawPacket(newRaw,{request_id:sent[0].request_id,session:raw.session,accepted:true}));
 check('new_packet_clears_ready_projection_before_microtask',!committed.readInputProjection().actualFrame);
 canvas.fire('pointerdown',2,eligible.p);
 now=30;micro.shift()();
 check('exact_new_packet_recommit',committed.readInputProjection().sequence===newRaw.sequence);
 canvas.fire('pointerdown',3,eligible.p);canvas.fire('pointerup',3,eligible.p);
 check('fresh_new_draw_routes_without_raf_or_full_reader',sent.length===2&&reads===0);
 const thirdRaw={...raw,sequence:raw.sequence+2};
 host.receive(rawPacket(thirdRaw,{request_id:sent[1].request_id,session:raw.session,accepted:true}));micro.shift()();
 now=800;canvas.fire('pointerdown',4,eligible.p);
 check('draw_commit_does_not_reset_native_packet_age',sent.length===2);
 observer.cb({getEntries:()=>[{name:'self',startTime:40,duration:120}]});
 const d=debug(),trace=d.interaction.pointerTrace;
 check('source_event_timestamp_latency_measured_not_used_as_gate',trace.some(x=>x.pointerId===1&&x.event==='pointerdown'&&x.eventTimestampMs===8&&x.eventDispatchLagMs===2));
 const move=d.interaction.motionTiming.find(x=>x.pointerId===1);
 check('bounded_first_last_move_timing',move?.count===2&&move.first.eventTimestampMs===8.5&&move.last.eventTimestampMs===9);
 check('host_longtask_timing_witness',d.previewAttempt.timingWitness.longTaskSupport===true&&d.previewAttempt.timingWitness.longTasks[0].duration===120);
 check('host_sync_timing_stamp',d.previewAttempt.timingWitness.syncTiming.some(x=>x.sequence===newRaw.sequence&&x.sceneSyncMs>=0&&x.hostUpdateMs>=0));
 check('all_original_timing_limits',JSON.stringify(d.interaction.gestureTimingLimits)===JSON.stringify({maxAgeMs:700,maxGestureMs:2500,ackMs:2000}));

 check('explicit_debug_only_full_receipt_read',reads===1);
 check('trace_named_uncommitted',trace.some(x=>x.pointerId===2&&x.predicate==='projection-uncommitted'));
 check('trace_named_stale_packet',trace.some(x=>x.pointerId===4&&x.predicate==='packet-expired'&&x.packetAgeMs>700));
 check('trace_real_commit_and_native_stamp',trace.some(x=>x.pointerId===1&&x.predicate==='exact-current'&&x.hostCached===null&&x.projection.sequence===raw.sequence&&x.drawCommittedAt===10&&x.cameraMatches));
 check('last_request_exact_projection_and_camera',d.interaction.lastRequest.projection.sequence===newRaw.sequence&&d.interaction.lastRequest.camera.orthographic_size===raw.view.orthographic_size&&d.interaction.lastRequest.drawCommittedAt===30);
 // Browser event timestamp is old but exact native projection is refreshed:
 // handler-time lifetime must still refuse a 4.43-second gesture.
 const fourthRaw={...raw,sequence:raw.sequence+3};now=810;host.receive(rawPacket(fourthRaw));micro.shift()();
 canvas.fire('pointerdown',6,eligible.p,true,810);
 const fifthRaw={...raw,sequence:raw.sequence+4};now=5240;host.receive(rawPacket(fifthRaw));micro.shift()();
 canvas.fire('pointerup',6,eligible.p,true,860);
 const expiry=debug().interaction.pointerTrace.find(x=>x.pointerId===6&&x.event==='pointerup');
 check('old_event_timestamp_never_extends_gesture_lifetime',expiry?.predicate==='gesture-expired'&&expiry.gestureAgeMs>2500&&expiry.eventDispatchLagMs>4000&&expiry.packetAgeMs===0&&sent.length===2);
 // Draw fault must invalidate instead of publishing the preceding geometry.
 const sixthRaw={...raw,sequence:raw.sequence+5};now=5250;drawFault=true;host.receive(rawPacket(sixthRaw));micro.shift()();
 check('draw_fault_closes_projection',committed.readInputProjection().actualFrame===false&&committed.readInputProjection().error.includes('detached draw failure'));
 canvas.fire('pointerdown',5,eligible.p);
 check('draw_fault_no_forward',sent.length===2);
 console.log(JSON.stringify({scope:'actual saved 6P authority packet, real host/interaction/work pump, scene projection helper verbatim; detached fake DOM, draw and callbacks only; no real GPU/native/browser claim',checks,passCount:Object.keys(checks).length,pass:true},null,2));
}finally{fs.rmSync(dir,{recursive:true,force:true})}
