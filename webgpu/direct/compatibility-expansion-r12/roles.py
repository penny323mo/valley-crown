"""R12 source-authoritative skeletal motion continuity.

The source motion is sampled from the existing exact GLB mixer at the
native clip and phase. Only render-only bone transforms can cross-fade
between that pair of *already observed* source poses, never beyond them.
No actor location, selection, model, clip selection, gameplay clock, or
source data changes. Paused, discontinuous or slow snapshots remain exact.
"""
from pathlib import Path

MODULE='runtime/compatibility-native-motion-r12.mjs'

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R12 motion anchor mismatch: '+a[:110])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {restoreNativePose,commitNativePose,advanceNativePose,resetNativePose} from "./compatibility-native-motion-r12.mjs";')
    # Undo any previous presentation-only blend before mixer sampling. The
    # mixer can skip writes of unchanged tracks, so restoration is essential.
    s=once(s,' const v=a.visual,allowed=nativeRoleClips[a.kind],clip=row.clips.get(v?.clip);',
        ' restoreNativePose(row);\n const v=a.visual,allowed=nativeRoleClips[a.kind],clip=row.clips.get(v?.clip);')
    s=once(s,' row.mixer.update(0);row.nativeExactCurrentClip=true;row.previous=a.world.slice();\n return {name:v.clip,phase:v.phase,exact:true,actual_source_phase_applied:true,actual_effective_phase:action.time,actual_source_playing:v.playing,actual_source_speed:v.speed,actual_native_snapshot_sample:true,actual_renderer_time_advance:false,actual_full_native_blend_equivalence:false};',
        ''' row.mixer.update(0);row.nativeExactCurrentClip=true;row.previous=a.world.slice();
 const motion=commitNativePose(row,a,s,phase,clip.duration,performance.now());
 return {name:v.clip,phase:v.phase,exact:true,actual_source_phase_applied:true,actual_effective_phase:action.time,actual_source_playing:v.playing,actual_source_speed:v.speed,actual_native_snapshot_sample:true,actual_renderer_time_advance:false,actual_full_native_blend_equivalence:false,actualR12NativeMotion:motion};''')
    s=once(s,'   if(row.nativeExactCurrentClip){row.mixer.stopAllAction();row.playing=null;row.nativeExactCurrentClip=false;}',
        '   resetNativePose(row);\n   if(row.nativeExactCurrentClip){row.mixer.stopAllAction();row.playing=null;row.nativeExactCurrentClip=false;}')
    # Native positions and selection routines stay as before. Warm/fade
    # between observed samples only on genuinely additional frames.
    s=once(s,'for(const row of live.values()){if(!row.nativeExactCurrentClip&&!row.nativeFallbackPaused)row.mixer?.update(dt);if(row.mounted)row.mounted.update(row.snapshot,row.actor,dt,row.mountedFrame);}',
        'for(const row of live.values()){if(row.nativeExactCurrentClip)advanceNativePose(row,performance.now());else if(!row.nativeFallbackPaused)row.mixer?.update(dt);if(row.mounted)row.mounted.update(row.snapshot,row.actor,dt,row.mountedFrame);}')
    return s

def overlay(p):
    return {MODULE:JS.encode()}

JS=r'''
// Original R12 presentation adapter. Existing actual source GLB clips,
// attribution, geometry and rig remain as-is. There is no renderer clock
// phase advancement or extrapolation: q/p/s are only evaluated on the
// existing source action at actual native phases, then interpolated.
// Bone-space only; node.position, native target, hitbox and selection remain
// latest native. Never blend a paused, stale, hard-impact or unseen actor.
const HARD = new Set(["hit","death"]);
const ACTION = new Set(["attack"]);
const ACTIVE = new Set(["Walk","Run","carry_walk","gather_food","gather_wood","build","repair","walk","attack"]);
const finite = Number.isFinite;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function storage(bones){return bones.map(b=>({p:b.position.clone(),q:b.quaternion.clone(),s:b.scale.clone()}));}
function copyOut(bones,out){
 for(let i=0;i<bones.length;i++){const b=bones[i],p=out[i];p.p.copy(b.position);p.q.copy(b.quaternion);p.s.copy(b.scale);}
}
function apply(bones,poses){
 for(let i=0;i<bones.length;i++){const b=bones[i],p=poses[i];b.position.copy(p.p);b.quaternion.copy(p.q);b.scale.copy(p.s);}
}
function blend(bones,from,to,w){
 for(let i=0;i<bones.length;i++){
  const b=bones[i],a=from[i],z=to[i];
  b.position.lerpVectors(a.p,z.p,w);
  b.quaternion.copy(a.q).slerp(z.q,w);
  b.scale.lerpVectors(a.s,z.s,w);
 }
}
function state(row){
 if(row.r12NativeMotion)return row.r12NativeMotion;
 const bones=[];row.node.traverse(n=>{if(n.isBone===true)bones.push(n)});
 // Bind to only one admitted finite source rig. Not an alternative skeleton.
 if(!bones.length||bones.length>64)return null;
 const m={bones,from:storage(bones),to:storage(bones),native:null,active:false,blended:false,frames:0,intervals:0,terminal:false};
 row.r12NativeMotion=m;return m;
}
function evidence(m,n,detail={}){
 return {status:"ACTUAL_R12_NATIVE_SOURCE_BOUNDED_PRESENTATION",kind:n.kind,clip:n.clip,native_phase:n.phase,
  observed_source_poses:m?.native?2:1,native_session:n.session,native_sequence:n.sequence,
  presentation_interpolation_only:true,native_root_position_preserved:true,native_clock_advanced:false,
  native_clip_time_extrapolated:false,source_geometry_skin_license_unchanged:true,extra_draws:0,
  prior_interpolated_intervals:m?.intervals??0,prior_additional_pose_frames:m?.frames??0,...detail};
}
export function restoreNativePose(row){
 const m=row.r12NativeMotion;if(m?.blended){apply(m.bones,m.to);m.blended=false;}
}
export function resetNativePose(row){
 restoreNativePose(row);delete row.r12NativeMotion;
}
function classify(a,b){
 if(!a)return "first-native-sample";
 if(a.session!==b.session||a.kind!==b.kind||a.id!==b.id||a.sequence>=b.sequence||a.tick>b.tick||b.tick-a.tick>3)return "native-discontinuity";
 if(b.paused||a.paused||!b.playing||!a.playing)return "native-paused";
 if(HARD.has(a.clip)||HARD.has(b.clip))return "native-hit-death-exact";
 const wall=b.now-a.now;
 // Never add latency to already slow software rendering and never invent
 // intermediate frames after a long gap. Gameplay and hit detection are
 // not changed; walking actor root remains at latest coordinate.
 if(!finite(wall)||wall<8||wall>180)return "native-arrival-gap";
 if(a.clip===b.clip){
  if(!ACTIVE.has(b.clip))return "stationary-source";
  let step=b.phase-a.phase;
  if(step<0&&!ACTION.has(b.clip)&&Math.abs(a.duration-b.duration)<1e-5)step+=b.duration;
  if(step<1e-4||step>Math.min(.30,wall/1000*Math.max(a.speed,b.speed)*4+.05))return "native-phase-gap";
  return "adjacent-motion-samples";
 }
 // Start a genuine native clip; never generate an attack or even keep a
 // previous swing visible after the current clip has changed away.
 if(ACTION.has(a.clip)||b.phase>.13||(!ACTIVE.has(a.clip)&&!ACTIVE.has(b.clip)))return "native-clip-cut";
 return "actual-clip-transition";
}
export function commitNativePose(row,a,s,phase,duration,now){
 const n={session:s.session,sequence:s.sequence,tick:s.tick,id:a.id,kind:a.kind,clip:a.visual.clip,
  phase,duration,playing:a.visual.playing,paused:!!s.paused,speed:a.visual.speed,now};
 const m=state(row);
 if(!m)return evidence(null,n,{mode:"source-rig-unavailable",actual_presented_pose_exact:true});
 const prior=m.native;
 // Caller has evaluated the latest unmodified native source mixer and
 // restored the previous target *before* this step. Both arrays contain
 // actual source-sampled joint transforms, not earlier blended outputs.
 const prevBuffer=m.from;m.from=m.to;m.to=prevBuffer;
 copyOut(m.bones,m.to);
 const mode=classify(prior,n);
 m.active=false;m.blended=false;
 m.native=n;
 if(mode!=="adjacent-motion-samples"&&mode!=="actual-clip-transition"){
  return evidence(m,n,{mode,observed_source_poses:prior?2:1,actual_presented_pose_exact:true,source_pose_blend_weight:1});
 }
 const elapsed=n.now-prior.now;
 const base=ACTION.has(n.clip)?.76:mode==="actual-clip-transition"?.48:.50;
 m.start=n.now;m.duration=clamp(elapsed*.76,24,72);m.initial=base;m.active=true;m.blended=true;m.intervals++;
 blend(m.bones,m.from,m.to,base);
 return evidence(m,n,{mode,actual_presented_pose_exact:false,observed_source_poses:2,source_pose_blend_weight:base,
  prior_native_sequence:prior.sequence,prior_native_clip:prior.clip,prior_native_phase:prior.phase,
  maximum_convergence_ms:m.duration,source_motion_range:[prior.phase,n.phase]});
}
export function advanceNativePose(row,now){
 const m=row.r12NativeMotion;if(!m?.active||!finite(now))return false;
 const t=clamp((now-m.start)/m.duration,0,1);
 if(t>=1){apply(m.bones,m.to);m.active=false;m.blended=false;}
 else {const w=m.initial+(1-m.initial)*(1-(1-t)*(1-t));blend(m.bones,m.from,m.to,w);m.blended=true;}
 m.frames++;return true;
}
'''
