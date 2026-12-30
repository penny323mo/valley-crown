"""Additive R46 contextual readback/field receipt lane; no routing or model edits."""
from pathlib import Path
import hashlib,sys
HERE=Path(__file__).resolve().parent
PINS={'runtime/compatibility-expansion-r45-console.mjs':'03422b81b3ed92d04be5b24f639795fcfac756d935b10a8dcd01c3c8f19d1b2a','runtime/compatibility-world-feedback-r28.mjs':'95d1bec24a8f360cacdb5363cdb9cf8b03218aca07074e98c915cc79d8fee1a3','runtime/field-command-hud-r31.mjs':'11392828ba6ccf98652f335a78d0966fc9fd69dc80976c17d2787a18fc2f04d8','runtime/compatibility-resource-orders-r43.mjs':'b3ec8298d85c1f040127ed7152a16c95cb1fbffdc80e0b15b24f18dd86468cac'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R46 feedback exact anchor {a[:110]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_console(s):
 s=one(s,'import {makeResourceRelief,mountFieldCommandHUD} from "./field-command-hud-r31.mjs";','import {makeResourceRelief} from "./field-command-hud-r31.mjs";\nimport {mountFeedbackRail as mountFieldCommandHUD} from "./compatibility-feedback-rail-r46.mjs";')
 s=one(s,'import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r28.mjs";','import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r46.mjs";')
 s=one(s,'from "./compatibility-resource-orders-r43.mjs";','from "./compatibility-resource-orders-r46.mjs";')
 s=one(s,'onKeepReceipt:v=>onGesture(v)}),boxPreview=','onKeepReceipt:v=>onGesture(v),onContextualReceipt:v=>onGesture(v)}),boxPreview=')
 s=one(s,'hostileContact:target.hostileContact??null,keep:','hostileContact:target.hostileContact??null,directIron:target.directIron??null,keep:')
 s=one(s,'worldFeedback.sent(rid,state,{type:"tap",actor:null,xy:q.xy,at:q.at,shown:snapshot});onGesture({type:"r40-native-resource-order"','worldFeedback.sent(rid,state,{type:"tap",actor:null,xy:q.xy,at:q.at,shown:snapshot,resource:q});onGesture({type:"r40-native-resource-order"')
 return s
def transform_world(s):
 s='import {captureFeedbackIntent,pendingFeedback,compactReply,feedbackIcon} from "./compatibility-contextual-feedback-r46.mjs";\n'+s
 s=one(s,'onKeepReceipt=()=>{}})','onKeepReceipt=()=>{},onContextualReceipt=()=>{}})')
 s=one(s,"body=make('span','vc-world-feedback-copy');","body=make('span','vc-world-feedback-copy'),lead=make('strong','vc-r46-feedback-title'),detail=make('small','vc-r46-feedback-detail');body.append(lead,detail);")
 s=one(s,'function clear(){clearTimer();last=null;ring.hidden=label.hidden=true;delete ring.dataset.intent;started=false;}','function clear(){clearTimer();last=null;ring.hidden=label.hidden=true;delete ring.dataset.intent;delete ring.dataset.r46Kind;for(const k of ["r46Request","r46Session","r46Material","r46Proof","r46NativeEcho"])delete label.dataset[k];started=false;}')
 s=one(s,'function show(tone,text,xy,ttl=0){','function show(tone,text,xy,ttl=0,compact=null){')
 s=one(s,"if(text){label.dataset.tone=tone;glyph.textContent={waiting:'⌛',success:'✓',error:'!',neutral:'◇'}[tone]??'◇';body.textContent=text;label.hidden=false;}else label.hidden=true;",
 '''if(text){const a=compact??{kind:"world",title:tone==="error"?"未確認指令":"戰場回覆",sub:text,proof:"uncorrelated",raw:text};label.dataset.tone=tone;label.dataset.r46Proof=a.proof??"uncorrelated";ring.dataset.r46Kind=a.kind??"world";if(a.requestId!=null)label.dataset.r46Request=String(a.requestId);else delete label.dataset.r46Request;if(a.session!=null)label.dataset.r46Session=String(a.session);else delete label.dataset.r46Session;if(a.material!=null)label.dataset.r46Material=String(a.material);else delete label.dataset.r46Material;if(a.nativeEcho)label.dataset.r46NativeEcho=a.nativeEcho;else delete label.dataset.r46NativeEcho;glyph.replaceChildren(feedbackIcon(a.kind));lead.textContent=a.title;detail.textContent=a.sub??"";detail.hidden=!detail.textContent;label.title=a.raw??text;label.setAttribute("aria-label",[a.title,a.sub,a.raw??text].filter(Boolean).join("；"));label.hidden=false;}else{label.hidden=true;delete ring.dataset.r46Kind;}''')
 s=one(s,'hostileContact=null,prospective=null,keep=null})','hostileContact=null,prospective=null,keep=null,directIron=null,resource=null})')
 s=one(s,"gather:captureDirectGather(s,type,actor),keep};","gather:captureDirectGather(s,type,actor),keep,feedbackIntent:(()=>{try{return captureFeedbackIntent(s,{type,actor,build,keep,militaryGround,hostileContact,directIron,resource})}catch{return null}})()};")
 s=one(s,"type==='box'?'等待原生框選結果':'等待原生戰場回覆',xy);","type==='box'?'等待原生框選結果':'等待原生戰場回覆',xy,0,{...pendingFeedback(last.feedbackIntent),requestId:id,session:s.session});")
 s=one(s,"else reject(own.xy,'暫時未有回覆 · 請再點擊');","else{last=null;show('neutral','暫未確認 · 先查看戰場',own.xy,3000);}")
 s=one(s,"show(out.tone,out.text,q.xy,2400);return true;","let compact=null;try{compact=compactReply(p,q,live,out)}catch{}if(compact){const {kind,...detail}=compact;onContextualReceipt({type:'r46-native-contextual-feedback',feedback_kind:kind,...detail})}show(compact?.tone??out.tone,out.text,q.xy,2400,compact);return true;")
 return s
def transform_resource(s):
 s=one(s,"status.textContent='';}","status.textContent='';delete status.dataset.r46Request;delete status.dataset.r46Session;delete status.dataset.r46Phase;}")
 s=one(s,"pending=null;status.textContent='原生未確認';","pending=null;delete status.dataset.r46Request;delete status.dataset.r46Session;delete status.dataset.r46Phase;status.textContent='原生未確認';")
 s=one(s,"status.textContent='已觀察實際載貨 '+materials[c.material]+' '+c.amount;","delete status.dataset.r46Request;delete status.dataset.r46Session;delete status.dataset.r46Phase;status.textContent='已觀察實際載貨 '+materials[c.material]+' '+c.amount;")
 s=one(s,"stamp=performance.now();status.textContent='等待原生確認';","stamp=performance.now();status.dataset.r46Request=String(rid);status.dataset.r46Session=String(q.session);status.dataset.r46Phase='waiting';status.textContent='等待原生確認';")
 s=one(s,"record={order:q,receipt:r};status.textContent='原生確認 '+materials[q.kind];","record={order:q,receipt:r};status.dataset.r46Request=String(r.request_id);status.dataset.r46Session=String(r.session);status.dataset.r46Phase='material-ack';status.textContent='原生確認 '+materials[q.kind];")
 s=one(s,"else status.textContent='原生未確認採集';","else{delete status.dataset.r46Request;delete status.dataset.r46Session;delete status.dataset.r46Phase;status.textContent='原生未確認採集';}")
 s=one(s,"status.textContent='來源已更新 · 未下令';","delete status.dataset.r46Request;delete status.dataset.r46Session;delete status.dataset.r46Phase;status.textContent='來源已更新 · 未下令';")
 s=one(s,"status.textContent='未送出原生指令';","delete status.dataset.r46Request;delete status.dataset.r46Session;delete status.dataset.r46Phase;status.textContent='未送出原生指令';")
 return s
def overlay(src):
 src=Path(src)
 for k,v in PINS.items():
  if hashlib.sha256((src/k).read_bytes()).hexdigest()!=v:raise ValueError('exact R46 input '+k)
 return {'runtime/compatibility-contextual-feedback-r46.mjs':(HERE/'compatibility-contextual-feedback-r46.mjs').read_bytes(),'runtime/compatibility-feedback-rail-r46.mjs':(HERE/'compatibility-feedback-rail-r46.mjs').read_bytes(),'runtime/compatibility-world-feedback-r46.mjs':transform_world((src/'runtime/compatibility-world-feedback-r28.mjs').read_text()).encode(),'runtime/compatibility-resource-orders-r46.mjs':transform_resource((src/'runtime/compatibility-resource-orders-r43.mjs').read_text()).encode()}
if __name__=='__main__':
 root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
 for k,v in overlay(root).items():(out/Path(k).name).write_bytes(v)
 (out/'console-candidate.mjs').write_text(transform_console((root/'runtime/compatibility-expansion-r45-console.mjs').read_text()))
