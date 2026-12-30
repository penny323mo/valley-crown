#!/usr/bin/env python3
"""Generate isolated future housing pilot source; no engine run, no package changes."""
import argparse, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={
 'compatibility-six-housing-r45.mjs':'3ca9fd1339895fc657f1a9cb18d18bd0cb4c1f62f72e9566007daaf4e2b76edc',
 'compatibility-six-host-r45.mjs':'b7380f0a3936851f747e3f190d0361361cd1dcb0775675ba4659dc37c5c9dd92',
 'compatibility-six-interaction-r45.mjs':'e287334eabf32922c34fd1cc0bbc581e243c87d464a574e987a2d11aa3176696',
 'compatibility-six-ground-preview-consumer-r45.mjs':'0edbf40b07a64d79c0e0d7728f797617b843a5ecd04bec9ba50f4736438867ba',
}
def sha(x):return hashlib.sha256(x).hexdigest()
def replace(s,a,b):
 if s.count(a)!=1:raise ValueError('source anchor mismatch: '+a)
 return s.replace(a,b,1)
def prepare(src,out):
 src=Path(src).resolve();out=Path(out).resolve()
 if src==out or src in out.parents or out.exists() and any(out.iterdir()):raise ValueError('fresh isolated directory required')
 files={}
 for n,p in PINS.items():
  b=(src/n).read_bytes()
  if sha(b)!=p:raise ValueError('source pin mismatch '+n)
  files[n]=b.decode()
 host=files['compatibility-six-host-r45.mjs']
 host=replace(host,"./compatibility-six-interaction-r45.mjs","./compatibility-six-interaction-r45-housing-pilot.mjs")
 host=replace(host,"./compatibility-six-housing-r45.mjs","./compatibility-six-placement-r45-housing-pilot.mjs")
 host=replace(host,"./compatibility-six-ground-preview-consumer-r45.mjs","./compatibility-six-ground-preview-consumer-r45-housing-pilot.mjs")
 controller=files['compatibility-six-housing-r45.mjs']
 controller=replace(controller,"./compatibility-six-interaction-r45.mjs","./compatibility-six-interaction-r45-housing-pilot.mjs")
 controller=replace(controller,"./compatibility-six-ground-preview-consumer-r45.mjs","./compatibility-six-ground-preview-consumer-r45-housing-pilot.mjs")
 # Read-only candidate remains neutral once payment is in-flight/uncertain.
 # Old implementation could repaint a green/amber candidate after commit()
 # called clearVisual(), because the next update still held the old candidate.
 old="""   const result=x.reply?decodeGroundPreview(x.reply.packet,x.reply.request,{snapshot:h.c.raw,mapCount:6,nativeHex:true,now:q=>current(h.c.a.terrain,q),latestKey:x.key}):null;
   show(h,result,x);
   if(note)note.textContent=result?.label??(pending?.kind==='preview'?'正在確認原生地基…':'已選地點｜尚未付款');"""
 new="""   const result=x.reply?decodeGroundPreview(x.reply.packet,x.reply.request,{snapshot:h.c.raw,mapCount:6,nativeHex:true,now:q=>current(h.c.a.terrain,q),latestKey:x.key}):null;
   if(x.paidAttempted||pending?.kind==='paid'||unknownPay){
    clearVisual();
    if(note)note.textContent=lastResult??(pending?.kind==='paid'?'原生建造確認中…':'建造結果未確認｜回原生戰局核對');
   }else{
    show(h,result,x);
    if(note)note.textContent=lastResult??(pending?.kind==='preview'?'正在確認原生地基…':result?.label??'已選地點｜尚未付款');
   }"""
 controller=replace(controller,old,new)
 # Explicit local refusal is not a sent or uncertain native request; do not
 # lock a user's candidate simply because native handoff/reservation failed.
 controller=replace(controller,"function request(h,type,details,extra){","function request(h,type,details,extra,beforeSend=()=>{}){")
 controller=replace(controller,"if(pending||!h||!getCallback()||!legacyHandoff())return false;\n  const id=reserveId();", "const cb=getCallback();\n  if(pending||!h||typeof cb!=='function'||!legacyHandoff())return false;\n  const id=reserveId();")
 controller=replace(controller,"  pending=p;\n  const req=", "  pending=p;beforeSend();\n  const req=")
 controller=replace(controller,"try{getCallback()(JSON.stringify(req));return true}","try{cb(JSON.stringify(req));return true}")
 controller=replace(controller,"  const c=candidate; c.paidAttempted=true;clearVisual();\n  request(h,'world_tap_px',{at:c.point.slice()},{kind:'paid',worker:h.worker,cell:c.cell.slice(),bank:h.c.a.native.bank.slice(),priorIds:h.c.a.rows.sites.map(s=>s.id)});", "  const c=candidate;\n  const sent=request(h,'world_tap_px',{at:c.point.slice()},{kind:'paid',worker:h.worker,cell:c.cell.slice(),bank:h.c.a.native.bank.slice(),priorIds:h.c.a.rows.sites.map(s=>s.id)},()=>{c.paidAttempted=true;lastResult=null;clearVisual();});\n  if(!sent&&!c.paidAttempted)lastResult='原生操作未就緒｜可再次確認';")
 controller=replace(controller,"    x.asked=true;request(h,'placement_preview_current_v1',{kind:'housing',at:x.point.slice(),view_sequence:h.c.a.sequence},{kind:'preview',key:x.key,cell:x.cell.slice(),worker:h.worker});", "    x.asked=true;const sent=request(h,'placement_preview_current_v1',{kind:'housing',at:x.point.slice(),view_sequence:h.c.a.sequence},{kind:'preview',key:x.key,cell:x.cell.slice(),worker:h.worker});\n    if(!sent&&!lastResult)lastResult='未能確認地基｜請選其他位置，或由原生確認建造';")
 # Proof of native semantics: native dispatch's successful world_tap_px
 # always reports routed_native_input. Never accept another ACK reason merely
 # because a coincidentally matching site and balance happened to appear.
 controller=replace(controller,"packet.accepted!==true||packet.session!==p.session", "packet.accepted!==true||packet.reason!=='routed_native_input'||packet.session!==p.session")
 outputs={
  'compatibility-six-host-r45-housing-pilot.mjs':host,
  'compatibility-six-interaction-r45-housing-pilot.mjs':files['compatibility-six-interaction-r45.mjs'],
  'compatibility-six-placement-r45-housing-pilot.mjs':controller,
  'compatibility-six-ground-preview-consumer-r45-housing-pilot.mjs':files['compatibility-six-ground-preview-consumer-r45.mjs'],
 }
 out.mkdir(parents=True,exist_ok=True)
 for n,s in outputs.items():(out/n).write_text(s)
 result={'schema':'r45-six-housing-review-source/1','inputs':PINS,'outputs':{n:sha(s.encode()) for n,s in outputs.items()},'nativePackPin':None,'browserExecuted':False,'exported':False,'scope':'renamed source modules; native placement and model unchanged'}
 (out/'source-receipt.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src');p.add_argument('out');a=p.parse_args();print(json.dumps(prepare(a.src,a.out),indent=2))
