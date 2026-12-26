from pathlib import Path
import hashlib,sys,difflib
p,out=map(Path,sys.argv[1:3]);b=p.read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
assert H(b)=='7cc3b3d58d593f6052cacf1689f13d996bf16340bd0cd592bf7e320cf18cda3e'
s=b.decode()
a='''  witness={d0,ds,dAt,d1,before};
 }
 A(witness,"actual bounded fresh context diagnostic before one raw dispatch; no stale touch");
 const {d0,ds,dAt,d1,before}=witness;check(JSON.stringify(d0)===JSON.stringify(d1),"actual context opener exact current token/rect");A(Date.now()-dAt<=10000);
 rec.actual568ContextDiagnostic={before,rawOnce:{point:d1.point,token:d1.token,selected:d1.selected,startedAtMs:Date.now(),completedAtMs:null}};save();
 // Guard against additional diagnostic latency, keep original <10s screenshot threshold.
 if(Date.now()-dAt>10000)throw Error("actual context diagnostic stale before raw dispatch; no touch");
 await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:d1.point[0],y:d1.point[1],radiusX:1,radiusY:1,force:1,id:0}]});'''
b2='''  // Persist full actual diagnostic witness in the SAME bounded pre-dispatch
  // loop. A disk save is not an input; discard and reacquire if it consumed
  // the 10s freshness lease, never dispatch or repeat a stale action.
  const gate={name:"actual context opener exact current token/rect",ok:true};
  rec.checks.push(gate);rec.actual568ContextDiagnostic={before,rawOnce:{point:d1.point,token:d1.token,selected:d1.selected,authorizedAtMs:Date.now(),startedAtMs:null,completedAtMs:null}};save();
  const persistedAge=Date.now()-dAt;
  if(persistedAge<0||persistedAge>10000){A(rec.checks.pop()===gate);delete rec.actual568ContextDiagnostic;(rec.actualContextWitnessDiscards??=[]).push({ageMs:persistedAge,same:true,reason:"actual diagnostic persistence consumed fresh screenshot lease; no touch"});save();await page.waitForTimeout(200);continue;}
  witness={d0,ds,dAt,d1,before};
 }
 A(witness,"actual bounded fresh context diagnostic before one raw dispatch; no stale touch");
 const {d0,ds,dAt,d1,before}=witness;A(JSON.stringify(d0)===JSON.stringify(d1)&&Date.now()-dAt>=0&&Date.now()-dAt<=10000,"actual context opener exact current token/rect and fresh persisted witness; no stale touch");
 rec.actual568ContextDiagnostic.rawOnce.startedAtMs=Date.now();
 await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:d1.point[0],y:d1.point[1],radiusX:1,radiusY:1,force:1,id:0}]});'''
assert s.count(a)==1;s=s.replace(a,b2)
if str(out)!='-':assert not out.exists();out.write_bytes(s.encode())
print(H(s.encode()))
