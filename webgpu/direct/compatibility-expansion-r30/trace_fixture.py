"""Bounded pure diagnostic fixture (no WebGL/native or live browser claim)."""
import trace
import subprocess
from pathlib import Path
import json
import tempfile
TEST=r'''
import assert from 'node:assert/strict';
let clock=0,visibility='visible';
const t=createR30FrameTrace({capacity:16,clock:()=>++clock,visibility:()=>visibility});
let checks=0;
const check=(value,message)=>{assert.ok(value,message);++checks;};
const s={active:true,paused:false,input_allowed:true,session:1,tick:10,sequence:40,actors:[{secret:'must not collect'}],native_viewport_recovery:{hold:false}};
t.enterFrame(1);t.mark('scene-sync-enter',s);t.mark('render-call-enter',s);t.mark('render-call-return',s);t.mark('fence-submit-return',s,null,2);t.mark('visible-lease-return',s,'visible',true);t.leaveFrame(s,true);
let r=t.read();check(r.tail.length===7,'actual call stages');check(r.tail[0][2]===1&&r.tail[6][2]===1,'frame identity');check(r.tail[1][3]===1&&r.tail[1][4]===10&&r.tail[1][5]===40,'source sequence identity');check(!JSON.stringify(r).includes('must not collect'),'snapshot never retained');
t.mark('native-receive-enter',s,null,1234);check(t.read().tail.at(-1)[2]===null,'receive outside frame not falsely linked');
visibility='hidden';t.mark('native-snapshot-return',s);check(t.read().tail.at(-1)[6]==='hidden','actual visibility state');
const held={...s,sequence:41,paused:true,input_allowed:false,native_viewport_recovery:{generation:7,hold:true,actual_paused:true,actual_hold_tick:10,actual_tick:10,reason:'heartbeat_expired'}};
t.onSnapshot({...held,tick:11});check(t.read().lastHold===null,'hold/tick mismatch rejected');
t.onSnapshot(held);r=t.read();check(r.holdDumpCount===1&&r.lastHold.generation===7,'first actual hold');const first=JSON.stringify(r.lastHold);
t.onSnapshot({...held,sequence:42});check(t.read().holdDumpCount===1,'duplicate actual hold never copies');
for(let i=0;i<64;i++)t.mark('gpu-poll-result',s,'pending',0);
r=t.read();check(r.tail.length===16,'bounded ring');check(JSON.stringify(r.lastHold)===first,'dump stable after ring overwrite');check(r.tail.every((x,i,a)=>!i||x[12]>a[i-1][12]),'chronological wrap ordering');
r.lastHold.rows[0][1]='mutated';r.tail[0][1]='mutated';check(JSON.stringify(t.read().lastHold)===first&&t.read().tail[0][1]!=='mutated','read copy is isolated');
t.onSnapshot({...held,native_viewport_recovery:{...held.native_viewport_recovery,generation:8}});check(t.read().holdDumpCount===2,'independent generation dumps once');
const large=createR30FrameTrace({capacity:1e6,clock:()=>1,visibility:()=>''});for(let i=0;i<530;i++)large.mark('x',s);check(large.read().tail.length===512,'hard 512 cap');
const unsafe=createR30FrameTrace({clock:()=>{throw Error('clock');}});unsafe.mark('x',s);check(unsafe.read().tail.length===0,'timing failures isolated');
console.log(JSON.stringify({checks,allPassed:true,pureDiagnosticFixture:true,liveBrowser:false,native:false}));
'''
def main():
 src=trace.TRACE.split('const r30FrameTrace=createR30FrameTrace();')[0]
 with tempfile.TemporaryDirectory(prefix='r30-trace-fixture-') as d:
  p=Path(d)/'trace.mjs';p.write_text(src+TEST)
  out=subprocess.run(['node',str(p)],check=True,capture_output=True,text=True)
  print(out.stdout,end='')
if __name__=='__main__':main()
