#!/usr/bin/env python3
"""Detached syntax and narrow action-readback projection checks; NOT live game proof."""
import ast,json,subprocess
from pathlib import Path
root=Path(__file__).parent
tree=ast.parse((root/'smoke.py').read_text())
vals={}
for n in ast.walk(tree):
 if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str):
  for t in n.targets:
   if isinstance(t,ast.Name): vals[t.id]=n.value.value
geom=vals['geometry_js'];action=vals['action_expression']
scripts=[]
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str):
  v=n.value.strip()
  if v.startswith(('()=>','() =>','sel=>','a=>','tick=>','async()=>','async (arg)=>','(b)=>','({domain,','({domain,token,','({domain,action,')) and '=>' in v:
   v=v.replace('GEOMETRY',geom).replace('EXPR','(()=>false)')
   if len(v)>10:scripts.append(v)
script='const scripts='+json.dumps(scripts,ensure_ascii=False)+'; for (let i=0;i<scripts.length;i++) { try { new Function("return ("+scripts[i]+")"); } catch(e){console.error("FAIL",i,scripts[i].slice(0,100),e);process.exit(1)} };console.log(JSON.stringify({parseChecks:scripts.length}))'
p=subprocess.run(['node','-e',script],check=True,text=True,capture_output=True)
result=json.loads(p.stdout)
# Detached action observer sees raw acknowledgement while native is held;
# rendering active status is intentionally independent in Python.
fixture='''const fn = (ACTION);
let reads=0, argSeen=null, visible=false;
const aim={session:7,priorRequest:3};
const request={request_id:4,type:'strategic-atlas-camera',source:'survey-scout-42',cell:[7,-2],pan:[4,8]};
const reply={request_id:4,session:7,accepted:true,reason:'ok',tick:18,sequence:21,selected:[9],currentBuildEvidence:{actual:true}};
const native={session:7,tick:18,sequence:21,paused:true,active:true,input_allowed:false,view:{focus:[7,0,-2]},hud:{selected:[9],facility:-1},native_viewport_recovery:{hold:true}};
const displayed={...native,sequence:20};
const state={native,displayed,evidence:{session:7,sequence:20,status:'PRIVATE_PLAYABLE_RENDERER_RESEARCH'},fatal:false,actualNativeFallback:false,requests:[{request_id:3,type:'snapshot'},request],replies:[{request_id:3,session:7},reply]};
globalThis.document={querySelector:()=>visible?{}:null};globalThis.window={ValleyCrownRenderStatus:{readActionProbe:id=>{argSeen=id;reads++;return state},readMatch:()=>{throw Error('must prefer narrow probe')}}};
const got=fn(aim);if(argSeen!==3||reads!==1||got.request!==request||got.reply!==reply||!got.native.paused||!got.native.hold||got.native.inputAllowed||got.requests.length!==1||got.replies.length!==1||got.atlasVisible||got.native.selected[0]!==9||got.displayed.focus[2]!==-2)throw Error('hold readback not preserved');
state.replies=[{...reply,session:8}];if(fn(aim).reply!==null)throw Error('wrong session accepted');
delete window.ValleyCrownRenderStatus.readActionProbe;window.ValleyCrownRenderStatus.readMatch=()=>state;const f=fn(aim);if(f.observer!=='readMatch'||f.reply!==null)throw Error('fallback wrong');
state.replies=[reply];visible=true;if(!fn(aim).atlasVisible||fn(aim).reply!==reply)throw Error('fallback ACK missing');
console.log(JSON.stringify({detachedObserverCases:4,heldReceiptPreserved:true,wrongSessionRejected:true,narrowProbePreferred:true,fallbackAvailable:true}));
'''.replace('ACTION',action)
q=subprocess.run(['node','-e',fixture],check=True,text=True,capture_output=True)
result.update(json.loads(q.stdout));result['scope']='JS parse and detached projection only; no actual game or camera command'
(root/'harness-check-result.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
