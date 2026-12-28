#!/usr/bin/env python3
"""Apply actor-only local-source presentation changes to isolated compatibility scene.
Pass the composite candidate scene as --input and a distinct file as --output.
No changes to native bridge, gameplay, fog, geometry, authored assets or live deploy.
"""
import argparse
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected anchor '+a[:120])
    return s.replace(a,b,1)

def transform(s):
    if 'explicitCastleGL' not in s or 'expectedBackend==="webgl2"' not in s:
        raise ValueError('isolated castle compatibility scene required')
    # Exact phase on all six current, pinned role assets. Sample existing clip
    # each received native snapshot without running animation wall-clock ahead.
    anchor='function gearMaterial(){'
    s=once(s, anchor, '''function unitSurfaceDetail(model,role){
 // Reuse existing source atlas/normal maps; preserve RGBA, team pigment, UVs,
 // alpha, geometry and topology. Texture anisotropy is capped by backend.
 const seen=new Set(),maps=new Set();let plates=0,shields=0;
 model.traverse(n=>{
  if(!n.isMesh)return;
  for(const m of Array.isArray(n.material)?n.material:[n.material]){
   if(!m||seen.has(m))continue;seen.add(m);
   for(const k of ["map","normalMap","roughnessMap","metalnessMap","aoMap"]){
    const t=m[k];if(!t?.isTexture||maps.has(t))continue;maps.add(t);
    t.anisotropy=Math.max(t.anisotropy??1,4);t.needsUpdate=true;
   }
   if(!m.isMeshStandardMaterial)continue;
   // Named exact-source plate and shield only; do not modify team colors,
   // weapon pigment, atlas factors, skin or unidentified material.
   if(role.startsWith("actor:spear:")&&m.name==="Plate"){m.metalness=.38;m.roughness=.58;plates++;}
   if(role.startsWith("actor:spear:")&&(m.name==="Shield_C"||m.name==="Shield_Back")){m.roughness=.78;shields++;}
  }
 });
 return {source_materials:seen.size,source_maps_anisotropy_4:maps.size,plate_surfaces:plates,shield_surfaces:shields,source_color_unchanged:true,added_draws:0};
}
const nativeRoleClips={worker:new Set(["Idle","Run","Walk","build","carry_walk","gather_food","gather_wood","repair"]),spear:new Set(["idle","walk","attack","hit","death"]),bow:new Set(["idle","walk","attack","hit","death"])};
function exactNativeUnitSample(row,a,s){
 const v=a.visual,allowed=nativeRoleClips[a.kind],clip=row.clips.get(v?.clip);
 if(!allowed||!v||!allowed.has(v.clip)||!clip||!Number.isFinite(v.phase)||v.phase<0||v.phase>clip.duration+1e-5||!Number.isFinite(v.speed)||v.speed<=0||typeof v.playing!=="boolean")return null;
 // Existing loaded, hash-validated native animation source only. Apply one
 // sampled pose at native time using zero delta. No attack phase prediction,
 // extra entity, bone transform injection or hidden target access.
 const loop=!["attack","hit","death"].includes(v.clip);
 if(!row.nativeExactCurrentClip||row.playing!==v.clip){
  row.mixer.stopAllAction();
  const action=row.mixer.clipAction(clip).reset().setLoop(loop?T.LoopRepeat:T.LoopOnce,loop?Infinity:1);
  action.clampWhenFinished=!loop;action.play();row.playing=v.clip;
 }
 const action=row.mixer.clipAction(clip),phase=Math.min(v.phase,clip.duration);
 action.enabled=true;action.stopFading();action.stopWarping();action.setEffectiveWeight(1);action.setEffectiveTimeScale(v.speed);action.paused=true;action.time=phase;
 row.mixer.update(0);row.nativeExactCurrentClip=true;row.previous=a.world.slice();
 return {name:v.clip,phase:v.phase,exact:true,actual_source_phase_applied:true,actual_effective_phase:action.time,actual_source_playing:v.playing,actual_source_speed:v.speed,actual_native_snapshot_sample:true,actual_renderer_time_advance:false,actual_full_native_blend_equivalence:false};
}
function gearMaterial(){''')
    # Retain source colors; texture filtering improves oblique weapon/shield readability.
    s=once(s,'const family=r.category==="actor"?portRoleFamilies(g.scene):null;templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family});','const unitDetail=r.category==="actor"&&/^actor:(worker|spear|bow):[01]$/.test(r.key)?unitSurfaceDetail(g.scene,r.key):null;const family=r.category==="actor"?portRoleFamilies(g.scene):null;templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family,unitDetail});')
    s=once(s,'const row={node,key,mixer,clips,playing:null,previous:null,template:t.row};','const row={node,key,mixer,clips,playing:null,previous:null,template:t.row,unitDetail:t.unitDetail,nativeExactCurrentClip:false,nativeFallbackPaused:false};')
    anchor='  const choice=chooseClip(a,row.previous,row.clips,dt);'
    s=once(s,anchor,'''  if(nativeRoleClips[a.kind]&&row.unitDetail){
   const pose=exactNativeUnitSample(row,a,s);
   if(pose)return {...pose,unit_surface_detail:row.unitDetail};
   // Missing or out-of-range pose telemetry retains existing current-position
   // fallback; never extrapolate a stale exact attack/gather clip or present a
   // fabricated exact receipt.
   if(row.nativeExactCurrentClip){row.mixer.stopAllAction();row.playing=null;row.nativeExactCurrentClip=false;}
   row.nativeFallbackPaused=!!s.paused;
  }
  const choice=chooseClip(a,row.previous,row.clips,dt);
  if(row.unitDetail&&choice.exact){ // malformed/mismatched native telemetry
   const fallback=chooseClip({...a,visual:undefined},row.previous,row.clips,dt);
   Object.assign(choice,fallback,{exact:false});
  }''')
    s=once(s,'  return choice;\n }','  return row.unitDetail?{...choice,unit_surface_detail:row.unitDetail,actual_native_snapshot_sample:false}:choice;\n }')
    s=once(s,'if(!row.nativeExactCurrentClip)row.mixer?.update(dt);','if(!row.nativeExactCurrentClip&&!row.nativeFallbackPaused)row.mixer?.update(dt);')
    return s

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.input.resolve()==a.output.resolve():raise ValueError('distinct output required')
    a.output.write_text(transform(a.input.read_text()))
