import assert from 'node:assert/strict';
import {installTimingProfile} from './overlay/runtime/compatibility-six-timing-profile-r46.mjs';
import {createSixWorkPump as profiledPump} from './overlay/runtime/compatibility-six-work-pump-r46-profile.mjs';
import {pathToFileURL} from 'node:url';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const oldPath=process.argv[2]??'/tmp/vc-r45-six-preview/runtime/compatibility-six-work-pump-r40.mjs';
assert.equal(createHash('sha256').update(await readFile(oldPath)).digest('hex'),'06fdd6ff46dde854021fa54aae2359827c87546d4a0634a31de3d55e5f340a79');
const {createSixWorkPump:oldPump}=await import(pathToFileURL(oldPath));
let pass=0;const ok=(v,msg)=>{assert.ok(v,msg);pass++};
function context(){let t=50;let marks=[];const h={performance:{now:()=>t,timeOrigin:1000,mark:name=>marks.push(name)}};return {h,marks,advance:x=>t+=x,profile:installTimingProfile(h)}}
const x=context(),p=x.profile;
ok(p.begin('host.receive')===null&&p.read().rows.length===0,'default off');
ok(!p.arm({durationMs:999})&&!p.arm({durationMs:4001})&&!p.arm({durationMs:NaN}),'bad deadline denied');
ok(p.arm({durationMs:1000, userTiming:true})&&!p.arm({durationMs:1000}),'single arm');
ok(p.begin('irrelevant')===null,'allowlist');
const seq={session:1,sequence:2,tick:3,hidden:'must not log'};
let id=p.begin('host.receive',seq);x.advance(4);p.tag(id,{session:1,sequence:3,tick:4,secret:42});p.end(id,seq);
let r=p.read();ok(r.rows.length===1&&JSON.stringify(r.rows[0].stamp)==='{"session":1,"sequence":3,"tick":4}'&&r.rows[0].endMs-r.rows[0].startMs===4,'numeric stamp and time');
ok(r.rows[0].consumedStamp.sequence===2&&x.marks.length===2,'opt-in user timing');
const late=p.begin('native.iter');x.advance(1100);ok(p.begin('native.iter')===null,'deadline rejects new span');
p.end(late);ok(p.read().rows[1].endMs>p.read().deadline&&p.read().incomplete===0,'started span may close after deadline');
ok(p.stop()&&!p.stop()&&!p.arm(),'cannot rearm');
const z=context();z.profile.arm();for(let i=0;i<300;i++){const k=z.profile.begin('pump.draw');z.advance(1);z.profile.end(k)}
let cap=z.profile.read();ok(cap.rows.length===192&&cap.dropped===108&&z.marks.length===0,'bounded capture and default marks off');
let copy=cap.rows[0];copy.stamp={session:0,sequence:0,tick:0};ok(z.profile.read().rows[0].stamp===null,'read independent clone');
ok(cap.nativeMutation===false&&cap.physicalDisplayMeasured===false,'scope');
function exercise(create,profile=null){
 const queue=[],calls=[],phases=[],invalid=[],fault=[];let clock=0;
 const pump=create({enqueue:fn=>queue.push(fn),now:()=>++clock,draw:a=>{calls.push(a.sequence);if(a.sequence===9)throw Error('detached draw fault');return null},invalidate:why=>invalid.push(why),onPhase:p=>phases.push(p.stage),onFault:f=>fault.push(f.message),profile});
 const state=sequence=>({session:1,sequence,tick:sequence,active:true});
 pump.submit(state(1));pump.submit(state(2));pump.submit(state(1));ok(queue.length===1,'one coalesced callback');queue.shift()();
 pump.refresh();queue.shift()();pump.submit(state(9));queue.shift()();pump.submit(state(10));
 pump.clear();pump.dispose();return {calls,phases,invalid,fault,diag:pump.read(),queued:queue.length};
}
const w=context();w.profile.arm();const base=exercise(oldPump),changed=exercise(profiledPump,w.profile);
ok(JSON.stringify(base)===JSON.stringify(changed),'exact pump behavior unchanged detached sequence');
ok(JSON.stringify(changed.calls)==='[2,2,9]'&&changed.diag.staleRejected===1,'exact-latest and fault semantics');
const wr=w.profile.read();const waits=wr.rows.filter(r=>r.label==='pump.queued');
ok(waits.length===3&&waits[0].stamp.sequence===1&&waits[0].consumedStamp.sequence===2,'scheduled and consumed coalesced stamps retained');
ok(wr.incomplete===0&&wr.rows.every(r=>r.endMs>=r.startMs),'spans close on draw fault');
console.log(JSON.stringify({checks_passed:pass,scope:'detached fake clock + old/profiled pump parity; no browser or native engine'},null,2));
