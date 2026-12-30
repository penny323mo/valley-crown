#!/usr/bin/env python3
"""Source-only future private 6P housing UI; no default route or pack changes."""
import argparse, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
HOST="compatibility-six-host-r44.mjs"
INPUT="compatibility-six-interaction-r44.mjs"
PINS={
  HOST:"caf84a0eb2b1b3c0e6fc6a56f4b4fc17babe7dec13d6eb58249108f3d5fc1e36",
  INPUT:"f26602c7c6d0fba605983180aee0ec620f9f265881c6613d96b715b5b89b8119",
  "compatibility-six-scene-r44.mjs":"2f4eec6e2b932d78309b4f01c92621fc0fb8e9a38900b1fc27ff13f2b63433cd",
}
MODULE="compatibility-six-housing-r45.mjs"
CONSUMER="compatibility-six-ground-preview-consumer-r45.mjs"
CONSUMER_PIN="0edbf40b07a64d79c0e0d7728f797617b843a5ecd04bec9ba50f4736438867ba"
def sha(data):return hashlib.sha256(data).hexdigest()
def transform(text,items):
 for old,new in items:
  if text.count(old)!=1:raise ValueError(f"expected exact single anchor: {old}")
  text=text.replace(old,new,1)
 return text
def patch_input(s):
 return transform(s,[
  ("return {bind,unbind,close,toggle,observe,acknowledge,uiState()", "return {bind,unbind,close,toggle,observe,acknowledge,canHousingHandoff(){return !pending&&!gesture;},reserveHousingRequestId(){return enabled||pending||gesture?null:++seq;},uiState()"),
 ])
def patch_host(s):
 return transform(s,[
  ("from './compatibility-six-interaction-r44.mjs';","from './compatibility-six-interaction-r45.mjs';\nimport {admitSixHousing,createSixHousing} from './compatibility-six-housing-r45.mjs';\nimport {GROUND_PREVIEW_PROFILE} from './compatibility-six-ground-preview-consumer-r45.mjs';"),
  ("authorityFactory=createSixAuthority,now=()=>performance.now()}={}","authorityFactory=createSixAuthority,now=()=>performance.now(),groundPreviewAdmission=null}={}"),
  ("let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null;","let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null,lastRaw=null;"),
  (" function inputUI(){",''' const housing=admitSixHousing(groundPreviewAdmission)?createSixHousing({doc,now,getCallback:()=>nativeCallback,getContext:()=>{
  const a=attempt;return a?.shown&&!a.fault?{epoch:a.epoch,startingSession:a.startingNative.session,canvas:a.canvas,a:last,raw:lastRaw,r:readProjection(a),at:lastPacketAt,surface:inputSurface}:null;
 },legacyHandoff:()=>{if(!interaction.canHousingHandoff())return false;interaction.close('housing advisory handoff');return true;},reserveId:()=>interaction.reserveHousingRequestId()}):null;
 function inputUI(){'''),
  ("interaction.observe();const i=interaction.uiState();","interaction.observe();housing?.update();const i=interaction.uiState();"),
  ("inputToggle.disabled=!i.enabled&&!i.available;","inputToggle.disabled=!!housing?.busy()||!i.enabled&&!i.available;"),
  ("interaction.unbind();attempt=null;","housing?.unbind();interaction.unbind();attempt=null;"),
  ("  updateRenderer(a);\n  if(owned(a)&&a.shown)a.frame=raf(()=>refresh(a));","  updateRenderer(a);\n  // Only owned RAF, never the synchronous native host.receive call.\n  housing?.update({allowQuery:true});\n  if(owned(a)&&a.shown)a.frame=raf(()=>refresh(a));"),
  ("a.shown=true;interaction.bind(a.canvas);phase(a,'waiting_frame');","a.shown=true;interaction.bind(a.canvas);housing?.bind(a.canvas);phase(a,'waiting_frame');"),
  ("inputToggle.addEventListener('click',e=>{interaction.toggle(e);inputUI()});","inputToggle.addEventListener('click',e=>{if(!housing?.busy())interaction.toggle(e);inputUI()});"),
  ("arena.append(inputNote);inputUI();doc.body.append(arena);","arena.append(inputNote);housing?.mount(arena);inputUI();doc.body.append(arena);"),
  ("const host={enabled:true,protocol:PROTOCOL,six_authority_profile:SIX_PROFILE,attach", "const host={enabled:true,protocol:PROTOCOL,six_authority_profile:SIX_PROFILE,...(housing?{ground_preview_profile:GROUND_PREVIEW_PROFILE}:{}),attach"),
  ("nativeCallback=null;inputSurface=null;authority.clear();last=null;hide('native-detach');","nativeCallback=null;inputSurface=null;lastRaw=null;authority.clear();last=null;hide('native-detach');housing?.unbind();"),
  ("inputSurface=s.active?parseNativeInputSurface(raw):null;\n    if(Number.isSafeInteger(p.request_id))interaction.acknowledge(p,s);","inputSurface=s.active?parseNativeInputSurface(raw):null;\n    if(housing)lastRaw=s.active?raw:null;\n    if(Number.isSafeInteger(p.request_id)){interaction.acknowledge(p,s);housing?.acknowledge(p,s);}"),
  ("authority.clear();last=null;inputSurface=null;hide('packet-rejected');","authority.clear();last=null;lastRaw=null;inputSurface=null;hide('packet-rejected');"),
  ("interaction:interaction.read(),readOnly:","interaction:interaction.read(),...(housing?{housing:housing.read()}:{}),readOnly:"),
 ])
def apply(src,out):
 src=src.resolve();out=out.resolve()
 if src==out or src in out.parents or out in src.parents or out.exists() and any(out.iterdir()):raise ValueError("distinct empty output required")
 inputs={}
 for p,expected in PINS.items():
  data=(src/p).read_bytes()
  if sha(data)!=expected:raise ValueError("source pin "+p)
  inputs[p]=data
 consumer=(HERE/CONSUMER).read_bytes()
 if sha(consumer)!=CONSUMER_PIN:raise ValueError("detached qualified decoder pin")
 out.mkdir(parents=True,exist_ok=True)
 files={
  "compatibility-six-host-r45.mjs":patch_host(inputs[HOST].decode()).encode(),
  "compatibility-six-interaction-r45.mjs":patch_input(inputs[INPUT].decode()).encode(),
  MODULE:(HERE/MODULE).read_bytes(),
  CONSUMER:consumer,
 }
 for name,data in files.items():(out/name).write_bytes(data)
 return {"schema":"r45-six-housing-host-source-stage/1","source_pins":PINS,"native_consumer_pin":CONSUMER_PIN,"outputs":{p:sha(b) for p,b in files.items()},"native_qualified_pack_pin":None,"will_activate":False,"old_native_pack_changed":False,"exported":False,"browser":False}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("output",type=Path);a=p.parse_args();print(json.dumps(apply(a.source,a.output),indent=2))
