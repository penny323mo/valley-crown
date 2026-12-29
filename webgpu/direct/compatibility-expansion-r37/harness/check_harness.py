#!/usr/bin/env python3
"""Detached source/syntax probes; never boot game, never claim actual play."""
import ast,json,subprocess
from pathlib import Path
root=Path(__file__).parent
source=root/'smoke.py'
tree=ast.parse(source.read_text())
vals={}
for n in ast.walk(tree):
 if isinstance(n,ast.Assign):
  value=n.value
  if isinstance(value,ast.Call) and isinstance(value.func,ast.Attribute) and value.func.attr=='replace' and isinstance(value.func.value,ast.Constant):value=value.func.value
  if isinstance(value,ast.Constant) and isinstance(value.value,str):
   for t in n.targets:
    if isinstance(t,ast.Name):vals[t.id]=value.value
common=vals['common_js']
scripts=[]
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str):
  v=n.value.strip()
  if (v.startswith(('()=>','() =>','a=>','tick=>','async()=>','async (arg)=>','({domain,','({domain,token,','({domain,action,','({ids,')) and '=>' in v):
   v=v.replace('COMMON',common).replace('EXPR','(()=>false)')
   if len(v)>10:scripts.append(v)
js='const scripts='+json.dumps(scripts,ensure_ascii=False)+'; for (let i=0;i<scripts.length;i++) { try { new Function("return ("+scripts[i]+")"); } catch(e){console.error("FAIL",i,scripts[i].slice(0,100),e);process.exit(1)} };console.log(JSON.stringify({parseChecks:scripts.length}))'
r=subprocess.run(['node','-e',js],check=True,text=True,capture_output=True)
result=json.loads(r.stdout)
fixture='''const fn=(ACTION);
const aim={session:7,priorRequest:3,type:'tap'};
const req={request_id:4,session:7,type:'tap',at:[20,34]};
const ack={request_id:4,session:7,accepted:true,reason:'routed_native_input',tick:18,sequence:21,selected:[1,2],native_status:'村民已出發採集木材。',own_selected_workers:[{id:1,mode:'gather',cargo_amount:0},{id:2,mode:'gather',cargo_amount:0}]};
const group={request_id:4,session:7,type:'r36-group-gather-receipt',native_status:ack.native_status,actualAccepted:true,worker_ids:[1,2],selected_ids:[1,2]};
const native={session:7,tick:18,sequence:21,paused:true,active:true,input_allowed:false,hud:{selected:[1,2]},native_viewport_recovery:{hold:true}};
const state={native,displayed:{...native,sequence:20},evidence:{session:7,sequence:20,status:'PRIVATE_PLAYABLE_RENDERER_RESEARCH'},fatal:false,actualNativeFallback:false,requests:[req,group],replies:[ack]};
let count=0,floor=-1;globalThis.ValleyCrownRenderStatus={readActionProbe:id=>{floor=id;count++;return state},readMatch:()=>{throw Error('narrow required')}};globalThis.document={querySelectorAll:()=>[]};
const res=fn(aim);if(count!==1||floor!==3||res.request!==req||res.reply!==ack||res.groupReceipt!==group||res.native.paused!==true||res.reply.native_status!=='村民已出發採集木材。')throw Error('exact held group receipt lost');
state.replies=[{...ack,session:8}];if(fn(aim).reply!==null)throw Error('wrong session accepted');
state.requests=[req,{...group,request_id:5}];if(fn(aim).groupReceipt!==null)throw Error('wrong group receipt accepted');
state.requests=[{...req,type:'box'},group];if(fn(aim).request!==null)throw Error('wrong action type accepted');
console.log(JSON.stringify({rawHeldReceiptPreserved:true,wrongSessionRejected:true,wrongGroupIdRejected:true,wrongActionRejected:true}));
'''.replace('ACTION',vals['action_expression'])
r=subprocess.run(['node','-e',fixture],check=True,text=True,capture_output=True);result.update(json.loads(r.stdout));result['scope']='Python/JS syntax and detached narrow receipt projection only; no actual game or native command'
(root/'harness-check-result.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
