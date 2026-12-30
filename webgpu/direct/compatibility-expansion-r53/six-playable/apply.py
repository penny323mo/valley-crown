#!/usr/bin/env python3
"""Additive exact R53 route: raw contextual native input / native handoff."""
import argparse,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={
 'parallel-full-stage-receipt-r48.json':'204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5',
 'runtime/compatibility-parallel-interaction-r48.mjs':'4d60a26eaff1b1de97f16b005d6c246898607abf94758084b6dc792430b9a3d2',
 'runtime/compatibility-parallel-host-r48-full.mjs':'901c188962dbcc149e28587d880683589832f9f252065883e53a269555e502f8',
 'runtime/compatibility-parallel-command-hud-r48.mjs':'738a0a58c26de7ac8f214d63f15425078e5270cb78df94679a4ab0097fb037b4',
 'runtime/compatibility-parallel-authority-r46.mjs':'02317e05ed68a92fba2926bf41e275cd8139344e6fca4645699a1fc698ec48ac',
 'runtime/actual-topology.mjs':'6f1795f981d4b130f51a9c8605facb99c050403f7646ca92fc5f8d1ce626543a',
 'runtime/compatibility-six-gesture-feedback-r44.mjs':'6bd24b31558a40a746b623bc289651c4bb12670537bc6dd95aec8c954966daeb',
 'runtime/boot_verified_parallel_r48_full.mjs':'4ea89fde045c1fb9754fb09dc57b1fe47df02c1fc6c85edb346072952ca93fbf',
 'frontier-six-r48-parallel-full-pilot.html':'76149d8e4a13e852d808d430398bd2fdbc4600cbe98ef9b28f48c80ce790dd3b',
}
CONTEXT='compatibility-parallel-context-r53.mjs'
INTERACTION='compatibility-parallel-interaction-r53.mjs'
HOST='compatibility-parallel-host-r53-context.mjs'
BOOT='boot_verified_parallel_r53_context.mjs'
ROUTE='frontier-six-r53-parallel-context-pilot.html'
def sha(b):return hashlib.sha256(b).hexdigest()
def one(s,a,b):
 if s.count(a)!=1:raise ValueError('nonunique source anchor '+a[:100])
 return s.replace(a,b,1)
def interaction(s):
 s=one(s,"import {cueGeometry} from './compatibility-six-gesture-feedback-r44.mjs';",f"import {{cueGeometry}} from './compatibility-six-gesture-feedback-r44.mjs';\nimport {{classifyNativeContextTap,sameTapIntent}} from './{CONTEXT}';")
 start=s.index('function nearObjects(a,p){');end=s.index('export function classifyBox',start)
 s=s[:start]+'''// Exact native point oracle is still the inherited native controller. This
 // source-only client gate no longer limits all non-ground taps to selection.
 export function classifyTap(ctx,p){return classifyNativeContextTap(ctx,p,{project,ground,blocked});}
 '''+s[end:]
 # Match native select_rectangle's world+0.52 actor anchor; reject unknown
 # physical actor positions rather than silently omit a selection candidate.
 s=one(s,"const own=ctx.a.rows.actors.filter(row=>row.seat===0&&inside(project(ctx.a.view,row.world),box));","if(ctx.a.withheld?.some(w=>w.kind==='actors'))return null;\n const own=ctx.a.rows.actors.filter(row=>row.seat===0&&inside(project(ctx.a.view,[row.world[0],row.world[1]+.52,row.world[2]]),box));")
 s=one(s,"gesture.points.set(e.pointerId,{start:p,end:p,up:false});","gesture.points.set(e.pointerId,{start:p,end:p,up:false,startIntent:classifyTap(c,p)});")
 s=one(s,"command=dist(p[0].start,p[0].end)<=8?classifyTap(c,p[0].end):classifyBox(c,p[0].start,p[0].end);",'''if(dist(p[0].start,p[0].end)<=8){
    const endIntent=classifyTap(c,p[0].end);
    // A moving/vanished/occluded unit or changed selection must never become
    // a different command merely because release now hits something else.
    if(sameTapIntent(p[0].startIntent,endIntent))command=endIntent;
   }else command=classifyBox(c,p[0].start,p[0].end);''')
 s=one(s,"const cb=getCallback();if(pending||!ready()||!cb)return deny('lost input ownership');","const cb=getCallback(),live=ctx();if(pending||!cb||!fresh(live,now())||live.epoch!==c.epoch||!match(live.a,c.a))return deny('lost input ownership');")
 s=one(s,"send(c,command,t,eventTiming(e,t));return true;","return send(c,command,t,eventTiming(e,t))===true;")
 s=one(s,"try{cb(JSON.stringify(request))}catch(err){close('native callback error');}","try{cb(JSON.stringify(request));return true}catch(err){close('native callback error');return false;}")
 s=one(s,"if(packet.request_id!==pending.id&&packet.request_id!==0)return;","if(packet.request_id!==pending.id||packet.request_id<=0)return; // generic zero-id/native error is not a matching ACK")
 s=one(s,"validated.sequence<=pending.sequence||typeof packet.accepted", "validated.sequence<=pending.sequence||validated.tick<pending.tick||typeof packet.accepted")
 s=one(s,"if(packet.request_id!==p.id)endCameraTiming('unmeasured: zero-id acknowledgement');\n   else if(!packet.accepted)","if(!packet.accepted)")
 s=one(s,"reason=packet.accepted?", """if(p.expected?.kind==='select')lastReply.observedOwnSelection=packet.accepted&&validated.native.selected.length===1&&validated.native.selected[0]===p.expected.actor;
  if(p.expected?.kind==='box')lastReply.observedOwnSelection=packet.accepted&&validated.native.selected.length===p.expected.actors.length&&p.expected.actors.every(id=>validated.native.selected.includes(id));
  reason=packet.accepted?""")
 s=one(s,"reason=packet.accepted?'native accepted (semantic result requires observed state)':'native rejected';","reason=packet.accepted?'native accepted (semantic result requires observed state)':'native rejected';\n  return copy(lastReply); // exact ACK metadata, not a semantic outcome")
 s=one(s,"hudState(){return {ready:ready(),pending:!!pending,lastReply:","hudState(){return {ready:ready(),pending:!!pending,reason,lastReply:")
 return s
def host(s):
 s=one(s,"from './compatibility-parallel-interaction-r48.mjs';",f"from './{INTERACTION}';\nimport {{nativePlacementHandoff}} from './{CONTEXT}';")
 s=one(s,"let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null,hud=null,hudFault=null;","let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null,hud=null,hudFault=null,lastNativeHandoff=null;")
 s=one(s,"if(inputNote)inputNote.textContent=i.enabled?(i.ready?'雙指移動／縮放・單指框選':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';","if(inputNote){const h=interaction.hudState();inputNote.textContent=i.enabled?(h.pending?'等候原生回應':h.reason==='no unambiguous eligible native action'?'目標不清楚・請點模型底部或返回原生（未送指令）':i.ready?'點選・採集／進攻明確目標・框選・雙指移動':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';}")
 s=one(s,"detach(){attached=false;nativeCallback=null;inputSurface=null;","detach(){attached=false;nativeCallback=null;inputSurface=null;lastNativeHandoff=null;")
 s=one(s,"function setActive(s){\n  last=s;","function setActive(s){\n  if(!s?.active||last?.session!==s.session)lastNativeHandoff=null;\n  last=s;")
 s=one(s,"let s,p;\n   try{","let s,p,ack=null;\n   try{")
 s=one(s,"if(Number.isSafeInteger(p.request_id))interaction.acknowledge(p,s);","if(Number.isSafeInteger(p.request_id))ack=interaction.acknowledge(p,s);")
 s=one(s,"// Packet success never clears a preview attempt failure.\n   setActive(s);",'''// Exact ACK for a real native placement/rally command automatically
   // returns to the already-running native view; never dispatch placement,
   // payment, duplicate command or fake success. No native viewport lease.
   const handoff=attempt?.shown&&nativePlacementHandoff(ack,s,inputSurface);
   if(handoff){
    last=s;
    lastNativeHandoff={request_id:ack.request_id,session:s.session,sequence:s.sequence,tick:s.tick,pending:inputSurface.pending,rally:inputSurface.rally,nativeCanvasRetained:true,extraRequest:false};
    hide('exact-native-placement-handoff');
   }
   // Packet success never clears a preview attempt failure.
   setActive(s);''')
 s=one(s,"hudMounted:!!hud,hudFault,readOnly:","hudMounted:!!hud,hudFault,lastNativeHandoff:copy(lastNativeHandoff),contextualRawPointLane:true,readOnly:")
 return s
def compose(base,out):
 base,out=Path(base),Path(out)
 if out.exists() or out.resolve().is_relative_to(base.resolve()):raise ValueError('fresh detached output required')
 for n,p in PINS.items():
  if sha((base/n).read_bytes())!=p:raise ValueError('exact input '+n)
 stage=json.loads((base/'parallel-full-stage-receipt-r48.json').read_text())
 if stage.get('route')!='frontier-six-r48-parallel-full-pilot.html' or stage.get('native_identity_unchanged') is not True or stage.get('native_pack',{}).get('sha256')!='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b' or stage.get('native_manifest_sha256')!='2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3':raise ValueError('exact native stage')
 r=base/'runtime'
 files={
  'runtime/'+CONTEXT:(HERE/CONTEXT).read_text(),
  'runtime/'+INTERACTION:interaction((r/'compatibility-parallel-interaction-r48.mjs').read_text()),
  'runtime/'+HOST:host((r/'compatibility-parallel-host-r48-full.mjs').read_text()),
  'runtime/'+BOOT:one((r/'boot_verified_parallel_r48_full.mjs').read_text(),"from './compatibility-parallel-host-r48-full.mjs'",f"from './{HOST}'"),
  ROUTE:one(one((base/'frontier-six-r48-parallel-full-pilot.html').read_text(),'boot_verified_parallel_r48_full.mjs',BOOT),'Parallel Fronts R48 Tactical Masonry Pilot','Parallel Fronts R53 Context Pilot'),
 }
 if any((base/n).exists() for n in files):raise ValueError('additive paths only')
 out.mkdir(parents=True)
 for n,s in files.items():
  f=out/n;f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s)
 result={'schema':'vc-r53-parallel-context-compose/1','prior_stage_sha256':PINS['parallel-full-stage-receipt-r48.json'],'native_pack_unchanged':stage['native_pack'],'native_manifest_sha256':stage['native_manifest_sha256'],'route':ROUTE,'new_files':{n:{'bytes':(out/n).stat().st_size,'sha256':sha((out/n).read_bytes())} for n in files},'scope':'detached source only, not browser/native command or public proof'}
 (out/'compose-receipt.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');a=p.parse_args();print(json.dumps(compose(a.base,a.out),indent=2))
