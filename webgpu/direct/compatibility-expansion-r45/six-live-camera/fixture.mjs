import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
const home=path.dirname(fileURLToPath(import.meta.url)),runtime='/tmp/vc-r44-six-preview/runtime';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'r45-live-camera-'));
const checks={},check=(k,v)=>{assert.ok(v,k);checks[k]=true},clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),delta=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
class Element{
 constructor(){this.style={visibility:'visible'};this.handlers={};this.captures=new Set();this.isConnected=true;this.layout={left:0,top:0,width:960,height:960};}
 addEventListener(k,f){this.handlers[k]=f}
 removeEventListener(k,f){if(this.handlers[k]===f)delete this.handlers[k]}
 getBoundingClientRect(){return this.layout}
 setPointerCapture(i){this.captures.add(i)}
 hasPointerCapture(i){return this.captures.has(i)}
 releasePointerCapture(i){this.captures.delete(i)}
 fire(type,id,p,trust=true,t=0){return this.handlers[type]?.({isTrusted:trust,timeStamp:t,button:0,pointerType:'touch',pointerId:id,currentTarget:this,clientX:p[0],clientY:p[1],preventDefault(){},stopPropagation(){}})}
}
try{
 for(const f of ['compatibility-six-authority-r39.mjs','actual-topology.mjs','compatibility-six-gesture-feedback-r44.mjs'])fs.symlinkSync(path.join(runtime,f),path.join(dir,f));
 for(const f of ['compatibility-six-live-camera-r45.mjs','compatibility-six-interaction-r45.mjs'])fs.copyFileSync(path.join(home,'candidate',f),path.join(dir,f));
 const {createSixAuthority}=await import(pathToFileURL(path.join(dir,'compatibility-six-authority-r39.mjs')));
 const {createSixInteraction,parseNativeInputSurface,project}=await import(pathToFileURL(path.join(dir,'compatibility-six-interaction-r45.mjs')));
 const {absoluteGestureTarget,stepToward,makeLiveCamera,screenDeltaToGround,groundDeltaToScreen,LIMITS}=await import(pathToFileURL(path.join(dir,'compatibility-six-live-camera-r45.mjs')));
 const p='/tmp/vc-r39-work/native/proofdata2/godot/app_userdata/Valley Crown Rebuild/r39-six-opening-packet.json',raw=JSON.parse(fs.readFileSync(p)),native=createSixAuthority().validate(raw),base=native.view,bound=native.terrain.radius*native.terrain.cell_m;
 // Independent translation from native source: camera.unproject_position
 // yields screen axes for world X and Z, then cross/determinant inverse.
 function nativeStep(v,cmd){
  const size=clamp(v.orthographic_size*cmd.zoom,12,145),u={...v,orthographic_size:size},p0=project(u,v.focus),px=project(u,v.focus.map((x,i)=>x+(i===0?1:0))),pz=project(u,v.focus.map((x,i)=>x+(i===2?1:0))),ax=px.map((x,i)=>x-p0[i]),az=pz.map((x,i)=>x-p0[i]);
  const cross=(a,b)=>a[0]*b[1]-a[1]*b[0],d=cross(ax,az),p=cmd.pan;
  const f=[clamp(v.focus[0]+cross(p,az)/d,-bound,bound),v.focus[1],clamp(v.focus[2]+cross(ax,p)/d,-bound,bound)];
  return {...v,orthographic_size:size,focus:f,position:v.position.map((x,i)=>x+f[i]-v.focus[i])};
 }
 const mk=(a,b)=>[{start:[250,420],end:a},{start:[400,420],end:b}];
 const start=mk([250,420],[400,420]),first=mk([225,440],[455,440]),end=mk([310,470],[450,470]);
 const gesture=absoluteGestureTarget(base,bound,end),expected=nativeStep(base,{pan:gesture.displacement,zoom:clamp(gesture.d0/gesture.d1,.5,2)});
 check('base_target_matches_native_release_math',delta(gesture.focus,expected.focus)<1e-5&&Math.abs(gesture.size-expected.orthographic_size)<1e-9);
 const d=[70,-40],world=screenDeltaToGround(base,42,d);
 check('pixel_ground_inverse_exact_actual_basis',delta(d,groundDeltaToScreen(base,42,world))<1e-4);
 const t1=absoluteGestureTarget(base,bound,first),s1=stepToward(base,t1,bound),after1=nativeStep(base,s1),s2=stepToward(after1,gesture,bound),after2=nativeStep(after1,s2);
 check('mixed_zoom_pan_reversal_anchored_final_not_integrated_drift',delta(after2.focus,expected.focus)<1e-5&&Math.abs(after2.orthographic_size-expected.orthographic_size)<1e-8);
 // At extreme reversal, preserve exact target without illegally exceeding
 // per-command zoom limit; a residual step may be needed.
 const wide=mk([100,420],[550,420]),narrow=mk([300,420],[350,420]),lo=absoluteGestureTarget(base,bound,wide),hi=absoluteGestureTarget(base,bound,narrow),v1=nativeStep(base,stepToward(base,lo,bound));
 const r1=stepToward(v1,hi,bound),v2=nativeStep(v1,r1),r2=stepToward(v2,hi,bound),v3=nativeStep(v2,r2);
 check('reversal_residual_bounded_zoom_steps_no_overdivision',r1.zoom===2&&r2.zoom===2&&delta(v3.focus,hi.focus)<1e-5&&Math.abs(v3.orthographic_size-hi.size)<1e-8);
 const edge={...base,focus:[bound-.1,0,bound-.1],position:base.position.map((x,i)=>x+([bound-.1,0,bound-.1][i]-base.focus[i]))};
 const edgeTarget=absoluteGestureTarget(edge,bound,mk([900,900],[950,900]));
 const edgeActual=nativeStep(edge,{pan:edgeTarget.displacement,zoom:clamp(edgeTarget.d0/edgeTarget.d1,.5,2)});
 check('native_focus_clamp_target_exact',delta(edgeActual.focus,edgeTarget.focus)<1e-5&&edgeTarget.focus.every(x=>Math.abs(x)<=bound));
 check('collapsed_pair_rejected',absoluteGestureTarget(base,bound,mk([250,420],[255,420]))===null);
 const surface=parseNativeInputSurface(raw),canvas=new Element(),projection=(a,t)=>({actualFrame:true,...{session:a.session,sequence:a.sequence,tick:a.tick},actualCamera:Object.fromEntries(Object.entries(a.view).filter(([k])=>k!=='focus')),drawCommittedAt:t,drawBeganAt:t,rendered:[]});
 let now=10,c={epoch:1,a:native,r:projection(native,10),canvas,startingSession:native.session,surface,at:10};
 const create=()=>makeLiveCamera({epoch:c.epoch,session:c.a.session,serial:1,baseView:base,bound,startedAt:now});
 let m=create();m.intent(first,false,now);let step=m.propose(c,now);m.sent(1,step,now);
 check('single_in_flight_until_exact_ack',m.propose(c,now+1)===null&&m.phase()==='awaiting-ack');
 let next={...native,sequence:native.sequence+1,tick:native.tick+1,view:nativeStep(base,step)};
 now=20;m.ack({request_id:1,session:native.session,accepted:true},next,now);
 check('exact_ack_still_no_new_step_without_render',m.phase()==='awaiting-frame'&&m.propose(c,now)===null);
 c={...c,a:next,surface:{...surface,sequence:next.sequence,tick:next.tick},at:now,r:{actualFrame:false}};
 m.intent(end,true,now);check('coalesced_final_intent_not_dispatched_during_in_flight',m.propose(c,now)===null&&m.read().steps.length===1);
 c={...c,r:projection(next,now-1)};check('pre_ack_frame_denied',m.frame(c,now)===false);
 c={...c,r:projection(next,now)};canvas.style.visibility='hidden';check('hidden_projection_denied',m.frame(c,now)===false);
 canvas.style.visibility='visible';c={...c,r:{...projection(next,now),actualCamera:{...projection(next,now).actualCamera,orthographic_size:31}}};check('wrong_render_camera_denied',m.frame(c,now)===false);
 c={...c,r:projection(next,now)};check('exact_render_allows_next_step',m.frame(c,now)&&m.phase()==='ready');
 step=m.propose(c,now);m.sent(2,step,now);next={...next,sequence:next.sequence+1,tick:next.tick+1,view:nativeStep(next.view,step)};
 now=30;m.ack({request_id:2,session:native.session,accepted:true},next,now);c={...c,a:next,surface:{...surface,sequence:next.sequence,tick:next.tick},at:now,r:projection(next,now)};
 m.frame(c,now);check('native_exact_final_target_confirmed_only_after_frame',m.read().finalConfirmed&&m.read().steps.length===2&&delta(next.view.focus,gesture.focus)<1e-5);
 // Native rejection/zero-id/pose mismatch/deadline cannot recursively retry.
 c={...c,a:native,r:projection(native,now),surface,at:now};
 m=create();m.intent(first,false,now);step=m.propose(c,now);m.sent(3,step,now);
 m.ack({request_id:0,session:native.session,accepted:true},{...native,sequence:native.sequence+1,view:nativeStep(base,step)},now);
 check('zero_id_terminal_unconfirmed',m.phase()==='aborted'&&!m.read().finalConfirmed&&m.propose(c,now)===null);
 m=create();m.intent(first,false,now);step=m.propose(c,now);m.sent(4,step,now);
 m.ack({request_id:4,session:native.session,accepted:true},{...native,sequence:native.sequence+1,view:base},now);
 check('accepted_but_wrong_pose_terminal',m.phase()==='aborted');
 m=create();m.intent(first,false,now);step=m.propose(c,now);m.sent(5,step,now);m.deadline(now+2501);
 check('no_residual_dispatch_beyond_original_deadline',m.phase()==='aborted'&&m.propose(c,now+2501)===null);
 m=create();m.intent(first,true,now);step=m.propose(c,now);m.sent(6,step,now);m.deadline(now+2501);
 check('already_sent_final_can_confirm_after_lifetime_no_new_send',m.phase()==='awaiting-ack'&&m.propose(c,now+2501)===null);
 // Integrated mock trusted pointers with real R45 interaction. A synchronous
 // native receive is mimicked only for exact reason/step/ACK; explicit fake
 // scheduled macrotask and exact projection commit stand in for browser.
 let tasks=[],requests=[],cues=[],busy=false,guarded=false;
 now=100;c={...c,epoch:2,a:native,r:projection(native,now),surface,at:now};
 let interaction;
 const cb=encoded=>{
  assert.equal(busy,false,'never call native callback from busy receive');
  const q=JSON.parse(encoded);requests.push(q);
  busy=true;const a={...c.a,sequence:c.a.sequence+1,tick:c.a.tick+1,view:nativeStep(c.a.view,q)};
  interaction.acknowledge({request_id:q.request_id,session:a.session,accepted:true},a);
  c={...c,a,r:{actualFrame:false},surface:{...surface,session:a.session,sequence:a.sequence,tick:a.tick},at:now};
  interaction.observe();guarded=tasks.length===0;busy=false;
 };
 interaction=createSixInteraction({getContext:()=>c,getCallback:()=>cb,now:()=>now,onCue:v=>cues.push(v),schedule:f=>tasks.push(f)});
 interaction.bind(canvas);interaction.toggle({isTrusted:true});
 check('explicit_live_default_off',!interaction.read().liveMode&&!interaction.toggleLive({isTrusted:false}));
 check('trusted_live_opt_in_only',interaction.toggleLive({isTrusted:true})&&interaction.read().liveMode);
 const fire=(type,id,p)=>canvas.fire(type,id,p,true,now);
 fire('pointerdown',1,[250,420]);fire('pointerdown',2,[400,420]);now=110;fire('pointermove',1,[225,440]);fire('pointermove',2,[455,440]);
 check('real_pointer_path_defers_one_coalesced_step',tasks.length===1&&requests.length===0&&cues.at(-1)?.label.includes('同步原生鏡頭'));
 tasks.shift()();check('first_step_before_release_single_native_callback',requests.length===1&&guarded&&interaction.read().liveAttempt.phase==='awaiting-frame');
 now=120;fire('pointermove',1,[270,460]);fire('pointermove',2,[460,460]);check('moving_during_pending_frame_only_coalesces',tasks.length===0&&requests.length===1);
 // Invalidation while moving is not a command. Committed actual frame is
 // required before another native-authoritative step is dispatched.
 now=230;c={...c,r:projection(c.a,now),at:now};interaction.observe();
 check('next_exact_frame_schedules_coalesced_latest_once',tasks.length===1&&requests.length===1);
 tasks.shift()();check('second_substep_before_release_bounded',requests.length===2&&interaction.read().liveAttempt.liveCount===2);
 now=400;c={...c,r:projection(c.a,now),at:now};interaction.observe();
 if(tasks.length)tasks.shift()();
 now=420;fire('pointerup',1,[310,470]);now=421;fire('pointerup',2,[450,470]);
 check('final_residual_scheduled_after_both_exact_release_edges',tasks.length===1&&requests.length===2);
 tasks.shift()();now=500;c={...c,r:projection(c.a,now),at:now};interaction.observe();
 let record=interaction.read().liveHistory.at(-1);
 check('full_mock_live_camera_exact_final_frame_and_no_capture',record?.finalConfirmed&&record.steps.length===3&&requests.length===3&&canvas.captures.size===0&&delta(c.a.view.focus,gesture.focus)<1e-5);
 check('original_command_deadlines_unchanged',JSON.stringify(interaction.read().gestureTimingLimits)===JSON.stringify({maxAgeMs:700,maxGestureMs:2500,ackMs:2000}));
 // Aborted release while current projection missing. No forced final,
 // no resumed substep and no interpretation as achieved final target.
 now=700;c={...c,r:projection(c.a,now),at:now};fire('pointerdown',1,[250,420]);fire('pointerdown',2,[400,420]);fire('pointermove',1,[220,450]);fire('pointermove',2,[440,450]);tasks.shift()();
 now=710;fire('pointerup',1,[220,450]);fire('pointerup',2,[440,450]);
 record=interaction.read().liveHistory.at(-1);
 check('stale_release_aborts_without_residual_or_final_claim',record?.phase==='aborted'&&!record.finalConfirmed&&requests.length===4&&tasks.length===0);
 now=720;c={...c,r:projection(c.a,now),at:now};interaction.observe();
 check('aborted_gesture_never_retries_on_later_frame',requests.length===4&&tasks.length===0);
 interaction.close('fixture close');check('opt_in_clears_on_close',!interaction.read().liveMode);
 console.log(JSON.stringify({scope:'actual saved R39 native camera/authority, independent source-matched native camera arithmetic, detached fake DOM/scheduler/ACK/projection, no browser/GPU/native runtime/phone timing claim',checks,passCount:Object.keys(checks).length,pass:true,target:{focus:gesture.focus,size:gesture.size},lastActualMock:record},null,2));
}finally{fs.rmSync(dir,{recursive:true,force:true})}
