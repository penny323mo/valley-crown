import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)), runtime=process.argv[2]??'/tmp/vc-r44-six-preview/runtime';
const raw=JSON.parse(fs.readFileSync(process.argv[3]??'/tmp/vc-r39-work/native/proofdata2/godot/app_userdata/Valley Crown Rebuild/r39-six-opening-packet.json','utf8'));
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'r44-six-cue-'));
const checks={},check=(name,v)=>{assert.ok(v,name);checks[name]=true};
class Element{
 constructor(){this.style={visibility:'visible'};this.isConnected=true;this.handlers={};this.captures=new Set();this.children=[];this.attrs={};}
 addEventListener(k,f){this.handlers[k]=f}
 removeEventListener(k,f){if(this.handlers[k]===f)delete this.handlers[k]}
 getBoundingClientRect(){return{left:0,top:0,width:960,height:960}}
 setPointerCapture(id){this.captures.add(id)}
 hasPointerCapture(id){return this.captures.has(id)}
 releasePointerCapture(id){this.captures.delete(id)}
 setAttribute(k,v){this.attrs[k]=String(v)}
 append(...e){this.children.push(...e)}
 fire(type,id,p,trust=true,eventTime=0){const e={timeStamp:eventTime,isTrusted:trust,button:0,pointerType:'touch',currentTarget:this,pointerId:id,clientX:p[0],clientY:p[1],preventDefault(){},stopPropagation(){}};return this.handlers[type]?.(e)}
}
try{
 for(const f of ['compatibility-six-authority-r39.mjs','actual-topology.mjs','compatibility-six-gesture-feedback-r44.mjs'])fs.symlinkSync(path.join(runtime,f),path.join(dir,f));
 for(const f of ['compatibility-six-interaction-r45.mjs','compatibility-six-live-camera-r45.mjs'])fs.copyFileSync(path.join(here,'candidate',f),path.join(dir,f));
 const {createSixInteraction,parseNativeInputSurface}=await import(pathToFileURL(path.join(dir,'compatibility-six-interaction-r45.mjs')));
 const {createSixAuthority}=await import(pathToFileURL(path.join(dir,'compatibility-six-authority-r39.mjs')));
 const {createGestureFeedback,cueGeometry}=await import(pathToFileURL(path.join(dir,'compatibility-six-gesture-feedback-r44.mjs')));
 const a=createSixAuthority().validate(raw), surface=parseNativeInputSurface(raw),canvas=new Element();
 const feedback=createGestureFeedback({createElement:()=>new Element(),createElementNS:()=>new Element()});
 const point=(start,end,up=false)=>({start,end,up}),rect=a.view.logical_rect;
 const box=cueGeometry(rect,[point([200,400],[250,450])],false);
 check('advisory_box_geometry',box?.type==='box'&&JSON.stringify(box.box)===JSON.stringify([200,400,50,50]));
 check('one_tap_no_box',cueGeometry(rect,[point([200,400],[204,405])],false)===null);
 check('out_of_bounds_no_cue',cueGeometry(rect,[point([200,400],[1000,480])],false)===null);
 const initialPair=cueGeometry(rect,[point([250,420],[250,420]),point([400,420],[400,420])],true);
 check('two_touch_pair_advisory_not_native_prediction',initialPair?.type==='pair'&&initialPair.label.includes('放手生效')&&!('camera'in initialPair));
 feedback.show(initialPair);
 check('overlay_nonintercepting_hidden_from_accessibility',feedback.element.style.pointerEvents==='none'&&feedback.element.attrs['aria-hidden']==='true'&&!feedback.element.hidden);
 feedback.clear();check('overlay_clear',feedback.element.hidden===true);
 let now=10;
 const rendered=Object.entries(a.rows).flatMap(([k,rows])=>rows.map(q=>({id:k.replace(/s$/,'')+':'+q.id})));
 const projection=(v,at=now)=>({actualFrame:true,actualCamera:v.view,session:v.session,sequence:v.sequence,tick:v.tick,rendered,drawCommittedAt:at});
 let c={a,r:projection(a),surface,canvas,at:now,epoch:1,startingSession:a.session},out=[],cues=[];
 const i=createSixInteraction({getContext:()=>c,getCallback:()=>x=>out.push(JSON.parse(x)),now:()=>now,onCue:v=>{cues.push(v);feedback.show(v)}});i.bind(canvas);i.toggle({isTrusted:true});
 const p1=[250,420],p2=[400,420],end1=[270,450],end2=[440,450];
 function pair(start=now){
  now=start;canvas.fire('pointerdown',1,p1,true,now);
  now+=1;canvas.fire('pointerdown',2,p2,true,now);
  now+=2;canvas.fire('pointermove',1,end1,true,now);
  now+=3;canvas.fire('pointermove',2,end2,true,now);
 }
 function release(){
  now+=5;canvas.fire('pointerup',1,end1,true,now-1);
  now+=5;canvas.fire('pointerup',2,end2,true,now-2);
 }
 pair();check('trusted_pair_cue_before_release_no_callback',cues.at(-1)?.type==='pair'&&cues.at(-1).label.includes('113%')&&out.length===0&&i.read().cueActive&&!feedback.element.hidden);
 check('finger_cue_tracks_endpoints',JSON.stringify(cues.at(-1).end)===JSON.stringify([end1,end2]));
 release();const releasedAt=now;check('single_camera_command_cue_cleared',out.length===1&&out[0].type==='camera'&&feedback.element.hidden&&cues.at(-1)===null);
 check('awaiting_exact_ack_no_timing_claim',i.read().cameraTiming.at(-1).status==='awaiting-exact-ack'&&!i.read().cameraTiming.at(-1).frame);
 const n={...a,sequence:a.sequence+1,tick:a.tick+1,view:{...a.view,orthographic_size:a.view.orthographic_size*.9}};
 now=50;i.acknowledge({session:a.session,request_id:out[0].request_id,accepted:true},n);
 check('ack_alone_not_visible_timing',i.read().cameraTiming.at(-1).status==='awaiting-exact-frame');
 c={...c,a:n,surface:{...surface,sequence:n.sequence,tick:n.tick},at:now};
 i.observe();check('stale_projection_not_measured',!i.read().cameraTiming.at(-1).frame);
 c={...c,r:projection(n,now-1)};i.observe();check('frame_predating_ack_not_measured',!i.read().cameraTiming.at(-1).frame);
 now=55;c={...c,r:projection(n,now)};canvas.style.visibility='hidden';i.observe();check('hidden_canvas_not_measured',!i.read().cameraTiming.at(-1).frame);
 canvas.style.visibility='visible';c={...c,r:{...projection(n),actualCamera:a.view}};i.observe();check('wrong_camera_not_measured',!i.read().cameraTiming.at(-1).frame);
 c={...c,r:projection(n,56)};now=60;i.observe();
 const measured=i.read().cameraTiming.at(-1);
 check('first_exact_visible_render_commit_measured',measured.status==='matching-visible-render-committed'&&measured.frame.sequence===n.sequence&&measured.frame.releaseToFrameCommitMs===56-releasedAt&&measured.frame.releaseToObservationMs===60-releasedAt&&measured.frame.eventReleaseToFrameCommitMs===58-releasedAt&&measured.frame.ackToFrameCommitMs===6);
 now=70;i.observe();check('measurement_immutable_after_first_matching_observation',JSON.stringify(measured)===JSON.stringify(i.read().cameraTiming.at(-1)));
 // No new command on motion, no cue after exact frame invalidation; original command gates remain unchanged.
 pair(80);c={...c,r:{actualFrame:false,invalidated:'new-packet'}};i.observe();check('projection_invalidation_hides_active_cue',!i.read().cueActive&&feedback.element.hidden);
 canvas.fire('pointercancel',1,end1);check('cancel_clears_without_command',out.length===1&&canvas.captures.size===0);
 c={...c,r:projection(n,now),at:now};
 pair(90);release();const n2={...n,sequence:n.sequence+1,tick:n.tick+1,view:{...n.view,orthographic_size:n.view.orthographic_size*.9}};
 i.acknowledge({session:a.session,request_id:0,accepted:true},n2);
 check('zero_id_legacy_retirement_not_exact_camera_witness',i.read().cameraTiming.at(-1).status==='unmeasured: zero-id acknowledgement'&&!i.read().cameraTiming.at(-1).frame&&i.read().accepted===2);
 c={...c,a:n2,r:projection(n2),surface:{...surface,sequence:n2.sequence,tick:n2.tick},at:now};
 pair(now+10);release();i.acknowledge({session:a.session,request_id:out.at(-1).request_id,accepted:true},{...n2,sequence:n2.sequence+1});
 check('unchanged_camera_not_measured',i.read().cameraTiming.at(-1).status==='unmeasured: camera unchanged');
 now+=10;canvas.fire('pointerdown',1,p1,false);check('untrusted_no_cue',!i.read().cueActive);
 canvas.fire('pointerdown',1,p1);canvas.fire('pointermove',1,[300,460]);check('one_finger_selection_box_cue',i.read().cueActive&&cues.at(-1).type==='box'&&out.length===3);
 i.unbind();check('unbind_clears_cue_and_capture',feedback.element.hidden&&canvas.captures.size===0);
 check('no_gate_deadline_change',JSON.stringify(i.read().gestureTimingLimits)===JSON.stringify({maxAgeMs:700,maxGestureMs:2500,ackMs:2000}));
 console.log(JSON.stringify({scope:'detached fake DOM, exact saved R39 opening authority/projection basis, mock draw/ack/timing. No actual browser, GPU, native command or physical display evidence.',checks,passCount:Object.keys(checks).length,pass:true,exampleTiming:measured},null,2));
}finally{fs.rmSync(dir,{recursive:true,force:true})}
