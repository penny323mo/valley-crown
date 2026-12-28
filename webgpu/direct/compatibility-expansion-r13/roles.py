"""R13 role atelier and measured bounded native presentation.
No actor or simulation authority change, no new role draw calls.
"""
from pathlib import Path
MOTION='runtime/compatibility-native-motion-r13.mjs'
ART='runtime/compatibility-role-atelier-r13.mjs'
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R13 role anchor mismatch '+a[:120])
 return s.replace(a,b,1)
def transform_scene(s):
 s=once(s,'import {restoreNativePose,commitNativePose,advanceNativePose,resetNativePose} from "./compatibility-native-motion-r12.mjs";','import {restoreNativePose,commitNativePose,advanceNativePose,resetNativePose,confirmNativePoseFrame} from "./compatibility-native-motion-r13.mjs";')
 s=once(s,'./compatibility-role-atelier-r11.mjs','./compatibility-role-atelier-r13.mjs')
 s=once(s,'commitNativePose(row,a,s,phase,clip.duration,performance.now())','commitNativePose(row,a,s,phase,clip.duration,performance.now(),cameraVisible(s.view,a.world))')
 s=once(s,'actualR12NativeMotion:motion','actualR13NativeMotion:motion')
 s=once(s,'r11_period_tailoring:dressed.r11Tailoring??null','r11_period_tailoring:dressed.r11Tailoring??null,actualR13RoleTailoring:dressed.r13Tailoring??null')
 # Count a blended intermediate pose only after an actual renderer.render has returned.
 # Additional frame path only; initial sync and final exact pose do not count.
 s=once(s,'renderer.info.reset();renderer.render(scene,cam);if(r11Perf){r11Perf.frames++;','renderer.info.reset();renderer.render(scene,cam);for(const row of live.values())confirmNativePoseFrame(row);if(r11Perf){r11Perf.frames++;')
 return s

def motion(p):
 s=(p/'runtime/compatibility-native-motion-r12.mjs').read_text().replace('R12','R13').replace('r12','r13')
 s=once(s,'frames:0,intervals:0,terminal:false','frames:0,intervals:0,intermediateFrames:0,currentIntermediate:0,framePending:false,evidence:null')
 s=once(s,'function evidence(m,n,detail={}){\n return {','function evidence(m,n,detail={}){\n const result={')
 s=once(s,'prior_interpolated_intervals:m?.intervals??0,prior_additional_pose_frames:m?.frames??0,...detail};\n}', '''prior_interpolated_intervals:m?.intervals??0,prior_additional_pose_frames:m?.frames??0,
  prior_actual_intermediate_rendered_frames:m?.intermediateFrames??0,actual_intermediate_rendered_frames:0,
  additional_intermediate_frame_semantics:"on-camera actor pose, renderer.render returned; not GPU presentation or refresh proof",...detail};
 if(m)m.evidence=result;return result;
}''')
 s=once(s,'export function commitNativePose(row,a,s,phase,duration,now){','export function commitNativePose(row,a,s,phase,duration,now,onCamera=false){')
 s=once(s,'phase,duration,playing:a.visual.playing,paused:!!s.paused,speed:a.visual.speed,now};','phase,duration,playing:a.visual.playing,paused:!!s.paused,speed:a.visual.speed,now,onCamera:!!onCamera};')
 s=once(s,' const prior=m.native;',''' const prior=m.native,priorFrames=m.currentIntermediate;
 const gap=prior&&finite(n.now-prior.now)?n.now-prior.now:null;
 const priorEvidence={native_arrival_gap_ms:gap,native_arrival_gap_class:gap===null?"unavailable":gap<8?"under-8ms":gap>180?"over-180ms":"within-8-to-180ms",
  prior_native_sample:prior?{session:prior.session,sequence:prior.sequence,tick:prior.tick,clip:prior.clip,phase:prior.phase,duration:prior.duration,playing:prior.playing,paused:prior.paused,speed:prior.speed,on_camera:prior.onCamera}:null,
  current_native_sample:{session:n.session,sequence:n.sequence,tick:n.tick,clip:n.clip,phase:n.phase,duration:n.duration,playing:n.playing,paused:n.paused,speed:n.speed,on_camera:n.onCamera},prior_interval_actual_intermediate_rendered_frames:priorFrames};
 m.currentIntermediate=0;m.framePending=false;''')
 s=once(s,'actual_presented_pose_exact:true,source_pose_blend_weight:1});','actual_presented_pose_exact:true,source_pose_blend_weight:1,...priorEvidence});')
 s=once(s,'maximum_convergence_ms:m.duration,source_motion_range:[prior.phase,n.phase]});','maximum_convergence_ms:m.duration,source_motion_range:[prior.phase,n.phase],...priorEvidence});')
 s=once(s,' const t=clamp((now-m.start)/m.duration,0,1);',' const t=clamp((now-m.start)/m.duration,0,1);m.framePending=false;')
 s=once(s,' else {const w=m.initial+(1-m.initial)*(1-(1-t)*(1-t));blend(m.bones,m.from,m.to,w);m.blended=true;}\n m.frames++;return true;',''' else {const w=m.initial+(1-m.initial)*(1-(1-t)*(1-t));blend(m.bones,m.from,m.to,w);m.blended=true;m.framePending=t>0&&m.native.onCamera;}
 return true;''')
 s += '''
// Called only after successful render submission. A convergence-to-exact frame
// does not masquerade as an actual intermediate frame; off-camera actors are
// excluded. Counters remain attached to last accepted native snapshot evidence.
export function confirmNativePoseFrame(row){
 const m=row.r13NativeMotion;if(!m?.framePending)return false;
 m.framePending=false;m.frames++;m.intermediateFrames++;m.currentIntermediate++;
 if(m.evidence){m.evidence.actual_intermediate_rendered_frames=m.currentIntermediate;m.evidence.actual_lifetime_intermediate_rendered_frames=m.intermediateFrames;}
 return true;
}
'''
 return s

def attire(p):
 s=(p/'runtime/compatibility-role-atelier-r11.mjs').read_text()
 # Original role-specific wool tailoring, no extra mesh or material bucket. 
 # Two differentiated silhouettes: wool cap with light cloth crown; archer
 # leather-edged dark mantle with a visible asymmetric broad rear drape.
 s=once(s,'const N=28;','const N=28;let roleFeatures=[];')
 s=once(s,'  const rows=[\n   ring(.109,.143,.127,p.linen,0,1,.002,.14),','''  roleFeatures=["warm flax-linen domed cap crown","dyed wool roll","six cut crown panels"];
  // Broad warm linen crown differentiates civilians from both military roles
  // at overhead camera; faction-specific dyed band remains unmistakable.
  const crown=team===0?0xd3bf97:0xbda47e;
  const rows=[
   ring(.109,.143,.127,p.linen,0,1,.002,.14),''')
 s=once(s,'ring(.166,.148,.131,p.linen,0,.91,.004,.42),\n   ring(.201,.143,.127,p.deep,0,.98,.006,.57),\n   ring(.254,.112,.103,p.deep,0,1,.004,.75),\n   ring(.280,.054,.050,p.cloth,0,1,.002,.93)','''ring(.166,.148,.131,p.hide,1,.93,.004,.42),
   ring(.201,.144,.128,crown,0,.98,.006,.57),
   ring(.254,.114,.105,crown,0,1,.004,.75),
   ring(.280,.054,.050,crown,0,1,.002,.93)''')
 s=once(s,'const c=v(0,.292,.006,p.deep,1,0,.5,.99);','const c=v(0,.292,.006,crown,1,0,.5,.99);')
 s=once(s,'  const spear=role==="spear",segments=24;', '''  const spear=role==="spear",segments=24;
  roleFeatures=spear?["short faction mantle","contrast rolled steel or hardened leather shoulder plates","woven neck binding"]:["dark field wool long asymmetric half-mantle","warm leather hem and opening edge","faction shoulder band"];
  const archerWool=team===0?0x3e5146:0x72523d,archerShadow=team===0?0x293b34:0x493427;''')
 s=once(s,'const asym=spear?0:offset*(.72*Math.cos(a)+.28*Math.sin(a)),edge=(i===0||i===segments)?.025:0;', 'const asym=spear?0:offset*(.60*Math.cos(a)+.65*Math.sin(a)),edge=(i===0||i===segments)?.025:0;')
 s=once(s,'mantle(.139,.237,.191,-.035,spear?p.cloth:p.field,.36,.011,.012),\n    mantle(spear?-.052:-.199,spear?.187:.224,spear?.181:.231,-.042,spear?p.cloth:p.field,.73,.012,.022),\n    mantle(spear?-.082:-.239,spear?.180:.218,spear?.182:.230,-.043,p.deep,.85,.012,.021),\n    mantle(spear?-.097:-.254,spear?.178:.215,spear?.181:.229,-.044,p.trim,.91,.011,.018),\n    mantle(spear?-.108:-.258,spear?.174:.211,spear?.178:.225,-.044,p.deep,.98,.011,.014)', '''mantle(.139,.237,.191,-.035,spear?p.cloth:archerWool,.36,.011,.012),
    mantle(spear?-.052:-.185,spear?.187:.224,spear?.181:.241,-.042,spear?p.cloth:archerWool,.73,.012,.036),
    mantle(spear?-.082:-.219,spear?.180:.218,spear?.182:.240,-.043,spear?p.deep:archerShadow,.85,.012,.037),
    mantle(spear?-.097:-.246,spear?.178:.215,spear?.181:.236,-.044,p.trim,.91,.011,.032,spear?0:1),
    mantle(spear?-.108:-.252,spear?.174:.211,spear?.178:.232,-.044,spear?p.deep:p.hide,.98,.011,.026,spear?0:1)''')
 s=once(s,'name:"VC_R11_FIELD_ATELIER"','name:"VC_R13_FIELD_ATELIER"')
 s=once(s,'extent,r11Tailoring:{','extent,r13Tailoring:{status:"ACTUAL_R13_NATIVE_ROLE_TAILORING",role,team,role_features:roleFeatures,source_skin_rig_unchanged:true,same_existing_one_draw:true},r11Tailoring:{')
 return s

def overlay(p):
 return {MOTION:motion(p).encode(),ART:attire(p).encode()}
