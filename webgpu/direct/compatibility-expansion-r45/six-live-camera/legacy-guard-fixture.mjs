import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const here=path.dirname(fileURLToPath(import.meta.url));
const runtime=process.argv[2]??'/tmp/vc-r40-six-preview/runtime';
const packetFile=process.argv[3]??'/tmp/vc-r39-work/native/proofdata2/godot/app_userdata/Valley Crown Rebuild/r39-six-opening-packet.json';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'r41-six-input-'));
for(const x of ['compatibility-six-interaction-r45.mjs','compatibility-six-host-r45.mjs','compatibility-six-live-camera-r45.mjs'])fs.copyFileSync(path.join(here,'candidate',x),path.join(dir,x));
for(const x of ['compatibility-six-authority-r39.mjs','actual-topology.mjs','compatibility-six-gesture-feedback-r44.mjs'])fs.symlinkSync(path.join(runtime,x),path.join(dir,x));
const {createSixInteraction,project,ground,parseNativeInputSurface,classifyTap,classifyBox}=await import(pathToFileURL(path.join(dir,'compatibility-six-interaction-r45.mjs')));
const {createSixAuthority}=await import(pathToFileURL(path.join(dir,'compatibility-six-authority-r39.mjs')));
const checks={};const check=(name,v)=>{assert.ok(v,name);checks[name]=true};
class El{
 constructor(){this.isConnected=true;this.style={visibility:'visible'};this.handlers={};this.captures=new Set();}
 addEventListener(k,f){this.handlers[k]=f}
 removeEventListener(k,f){if(this.handlers[k]===f)delete this.handlers[k]}
 getBoundingClientRect(){return{left:0,top:0,width:960,height:960}}
 setPointerCapture(id){this.captures.add(id)}
 hasPointerCapture(id){return this.captures.has(id)}
 releasePointerCapture(id){this.captures.delete(id)}
 fire(type,id,p,trusted=true){const e={isTrusted:trusted,button:0,pointerType:'touch',currentTarget:this,pointerId:id,clientX:p[0],clientY:p[1],preventDefault(){},stopPropagation(){}};return this.handlers[type]?.(e)}
}
try{
 const raw=JSON.parse(fs.readFileSync(packetFile,'utf8')),authority=createSixAuthority(),a=authority.validate(raw);
 const surface=parseNativeInputSurface(raw),canvas=new El();let now=10;
 let r={actualFrame:true,actualCamera:a.view,session:a.session,sequence:a.sequence,tick:a.tick,rendered:Object.entries(a.rows).flatMap(([k,rows])=>rows.map(q=>({id:k.replace(/s$/,'')+':'+q.id})))};
 let c={a,r,surface,canvas,at:now,epoch:1,startingSession:a.session},out=[],callback=s=>out.push(JSON.parse(s));
 const i=createSixInteraction({getContext:()=>c,getCallback:()=>callback,now:()=>now});i.bind(canvas);
 check('exact_saved_native_packet_authority',a.proof.actualMapCount===6&&surface.lifecycle_state===undefined&&surface.exclusions.length>0);
 check('current_orthographic_ground_roundtrip',a.rows.actors.filter(row=>{const p=project(a.view,[row.world[0],0,row.world[2]]);return p.every(q=>q>=0&&q<960);}).every(row=>{const w=[row.world[0],0,row.world[2]],p=ground(a.view,project(a.view,w));return p&&Math.abs(p[0]-w[0])<1e-4&&Math.abs(p[2]-w[2])<1e-4;}));
 check('only_native_battle_surface',!parseNativeInputSurface({...raw,hud:{...raw.hud,lifecycle_state:'map'}}));
 check('malformed_native_UI_blocked',!parseNativeInputSurface({...raw,hud:{...raw.hud,world_input_exclusions:[[0,0,0,50]]}}));
 check('disabled_default',!i.read().enabled&&i.read().available&&!i.read().ready);
 check('untrusted_toggle_denied',!i.toggle({isTrusted:false})&&!i.read().enabled);
 i.toggle({isTrusted:true});check('trusted_current_activation',i.read().ready&&i.read().enabled);
 const ui=[surface.exclusions[0][0]+3,surface.exclusions[0][1]+3];canvas.fire('pointerdown',1,ui);canvas.fire('pointerup',1,ui);check('native_GUI_excluded',out.length===0);
 // Real camera basis + actual opening visibility packet; detached pointer and callback only.
 const own=a.rows.actors.filter(x=>x.seat===0).map(row=>({row,p:project(a.view,row.world)}));const safe=own.find(x=>classifyTap(c,x.p));
 console.error('eligible own actor',safe?.row.id,own.map(x=>[x.row.id,x.p.map(Math.round),classifyTap(c,x.p)?.expected]));
 check('real_opening_has_unambiguous_own_actor',safe);
 let target=safe.p;
 canvas.fire('pointerdown',2,target,false);canvas.fire('pointerup',2,target,false);check('untrusted_canvas_does_not_forward',!out.length);
 canvas.fire('pointerdown',1,target);canvas.fire('pointerup',1,target);
 check('trusted_select_uses_native_raw_tap_once',out.length===1&&out[0].type==='world_tap_px'&&out[0].session===a.session&&i.read().lastRequest.expected.actor===safe.row.id);
 canvas.fire('pointerdown',1,target);canvas.fire('pointerup',1,target);check('pending_request_no_duplicate',out.length===1);
 // Explicitly detached ACK standing in for native reply; not game acceptance evidence.
 const n={...a,sequence:a.sequence+1,tick:a.tick,native:{...a.native,selected:[safe.row.id]}};
 i.acknowledge({session:a.session,request_id:out[0].request_id,accepted:true,reason:'routed_native_input'},n);
 check('exact_ack_receipt',!i.read().pending&&i.read().accepted===1&&i.read().lastReply.selected[0]===safe.row.id);
 // Same camera and latest packet, two owned pointers produce one native bounded request.
 c={...c,a:n,r:{...r,sequence:n.sequence},surface:{...surface,sequence:n.sequence}};
 const p1=[250,420],p2=[400,420];canvas.fire('pointerdown',1,p1);canvas.fire('pointerdown',2,p2);canvas.fire('pointermove',1,[270,450]);canvas.fire('pointermove',2,[440,450]);canvas.fire('pointerup',1,[270,450]);check('first_up_does_not_route',out.length===1);
 canvas.fire('pointerup',2,[440,450]);
 check('two_pointer_camera_one_native_request',out.length===2&&out[1].type==='camera'&&out[1].pan[0]===30&&out[1].pan[1]===30&&out[1].zoom<1&&out[1].zoom>=.5);
 check('release_has_no_pointer_capture',canvas.captures.size===0);
 i.acknowledge({session:a.session,request_id:out[1].request_id,accepted:false,reason:'native_control_exclusion'},{...n,sequence:n.sequence+1});
 check('native_rejection_not_claimed',i.read().rejected===1&&i.read().lastReply.accepted===false);
 // Stale frame, changed camera, stale arrival, and invalid surface should not accept new pointer.
 const before=out.length;c={...c,r:{...c.r,sequence:c.r.sequence-1}};
 canvas.fire('pointerdown',9,target);canvas.fire('pointerup',9,target);check('old_render_sequence_blocked',out.length===before);
 c={...c,r:{...c.r,sequence:n.sequence,actualCamera:{...a.view,orthographic_size:40}}};
 canvas.fire('pointerdown',9,target);canvas.fire('pointerup',9,target);check('camera_mismatch_blocked',out.length===before);
 c={...c,r:{...c.r,actualCamera:a.view}};now=1000;
 canvas.fire('pointerdown',9,target);canvas.fire('pointerup',9,target);check('freshness_deadline_blocked',out.length===before);
 now=10;canvas.fire('pointerdown',10,target);c={...c,epoch:2};i.observe();canvas.fire('pointerup',10,target);check('old_attempt_pointer_never_routes',out.length===before&&!i.read().enabled&&canvas.captures.size===0);
 c={...c,epoch:3,at:10};i.toggle({isTrusted:true});canvas.fire('pointerdown',1,target);canvas.fire('pointerup',1,target);
 // The context still has rendered actor; detached request from new attempt can be issued, monotonic ID.
 check('request_id_monotonic_on_reopen',out.length===before+1&&out.at(-1).request_id>out.at(-2).request_id);
 now=3000;i.observe();check('ack_timeout_releases_no_retry',!i.read().enabled&&!i.read().pending&&i.read().unknown===1&&out.length===before+1);
 i.unbind();check('unbind_removes_all_listeners',Object.keys(canvas.handlers).length===0);
 console.log(JSON.stringify({scope:'detached exact R39 saved opening packet plus mock DOM/callback; no real browser/native acceptance claimed',checks,passCount:Object.keys(checks).length,pass:true},null,2));
}finally{fs.rmSync(dir,{recursive:true,force:true})}
