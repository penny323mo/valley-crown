#!/usr/bin/env python3
"""Exact anchored R48 transform; never writes frozen R47."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).parent
CONSOLE='runtime/compatibility-expansion-r47-console.mjs'
MODULE='compatibility-selection-provenance-r48.mjs'
PINS={
 CONSOLE:'0c4bb9480548329baab93221572e03b510994ba416692fde44d3e1c627a63b83',
 'runtime/compatibility-recent-worker-r23.mjs':'d8fd3a9418b747fd3406127989dae0332dcacf03b02e4e09d7b3a31a77643c73',
 'runtime/console-contract.mjs':'255db09e3a7e45312d3a753fd778d3b3ef9b15dce1b9cde905645e33ac5b1fac',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('non-unique anchor: '+a[:120])
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'import {createRecentWorkerIntent} from "./compatibility-recent-worker-r23.mjs";','import {createRecentWorkerIntent} from "./compatibility-recent-worker-r23.mjs";\nimport {createSelectionProvenance} from "./'+MODULE+'";')
 s=once(s,'const recentWorker=createRecentWorkerIntent();','const recentWorker=createRecentWorkerIntent(),r48Selection=createSelectionProvenance();')
 s=once(s,'recentWorker.observe(s,r,performance.now(),renderReady());','recentWorker.observe(s,r,performance.now(),renderReady());r48Selection.observe(s,r,performance.now(),renderReady());')
 s=once(s,'active.set(e.pointerId,{rallyAtDown,rallyIntent,ironIntent,a:p,','const r48WorkerWitness=!rallyAtDown&&active.size===0&&e.pointerType==="touch"&&sameVisibleCamera()&&!blockedWorld(p)?r48Selection.begin(snapshot,client.snapshot,result,p,canvas.getBoundingClientRect(),e.timeStamp,performance.now(),renderReady()):null;active.set(e.pointerId,{r48WorkerWitness,rallyAtDown,rallyIntent,ironIntent,a:p,')
 # All pre-existing non-single-tap branches are outside this changed tail.
 s=once(s,'}else if(!q.hostileIntent&&placement?.scope(client.snapshot)){worldFeedback.cancel();placement.tap(p);}else{const direct=','}else if(!q.hostileIntent&&placement?.scope(client.snapshot)){worldFeedback.cancel();placement.tap(p);}else{const r48Witness=r48Selection.finish(q.r48WorkerWitness,snapshot,client.snapshot,result,p,canvas.getBoundingClientRect(),e.timeStamp,performance.now(),renderReady());const direct=')
 s=once(s,'const target=direct??(q.hostileIntent?resolveHostileContact(q.hostileIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):q.groundIntent?resolveMilitaryGround(q.groundIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):recentWorker.resolve(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld));if(target.at){','const target=r48Selection.admit(r48Witness,r48Witness?.hold?null:direct??(q.hostileIntent?resolveHostileContact(q.hostileIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):q.groundIntent?resolveMilitaryGround(q.groundIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):recentWorker.resolve(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld)));if(target.at){')
 s=once(s,'routed_at:target.at,corrected:target.corrected===true});','routed_at:target.at,corrected:target.corrected===true,...(target.r48?{r48Selection:target.r48}:{})});')
 s=once(s,'resolver_reason:target.reason??null,actor_intent:q.actorIntent?.id??null,','resolver_reason:target.reason??null,...(target.r48?{r48Selection:target.r48}:{}),actor_intent:q.actorIntent?.id??null,')
 s=once(s,'worldFeedback.reject(xy,q.hostileIntent?"敵軍位置已更新 · 未有發出指令":','worldFeedback.reject(xy,target.r48?.hold?"單位重疊或畫面已更新 · 請點選分開的村民或框選":q.hostileIntent?"敵軍位置已更新 · 未有發出指令":')
 return s
def overlay(src):
 src=Path(src)
 for n,d in PINS.items():
  if sha((src/n).read_bytes())!=d:raise ValueError('R47 source pin mismatch '+n)
 return {'runtime/'+MODULE:(ROOT/MODULE).read_bytes()}
def main(src,out):
 src=Path(src);out=Path(out);out.mkdir(parents=True,exist_ok=True)
 if out.resolve().is_relative_to(src.resolve()):raise ValueError('cannot write frozen package')
 files=overlay(src);files['runtime/compatibility-expansion-r48-selection-console.mjs']=transform_console((src/CONSOLE).read_text()).encode()
 for n,b in files.items():
  p=out/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 result={'profile':'vc-r48-selection-source-transform/1','source_only':True,'input_pins':PINS,'output':{n:{'bytes':len(b),'sha256':sha(b)} for n,b in files.items()}}
 (out/'apply-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
