#!/usr/bin/env python3
"""Generate only additive parallel-specific source, never touch old package."""
from pathlib import Path
import hashlib,json,argparse
HERE=Path(__file__).resolve().parent
PINS={
'compatibility-six-authority-r39.mjs':'02e773cdb05e1408a37c1a54fa6cc286327cc010886442c9ae0239237e29bceb',
'compatibility-six-host-r44.mjs':'caf84a0eb2b1b3c0e6fc6a56f4b4fc17babe7dec13d6eb58249108f3d5fc1e36',
'compatibility-six-scene-r45.mjs':'734d39912d8bcd710e85584f862cf9e91742116e6666ba5184a6d561ff6ce0d1',
'compatibility-six-interaction-r44.mjs':'f26602c7c6d0fba605983180aee0ec620f9f265881c6613d96b715b5b89b8119',
'compatibility-six-art-r41.mjs':'f1b5a69588522ddeec2fc9481374b1bafd2aba85cf35ffd59c769b0a96a13498',
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def repl(s,a,b):
 if s.count(a)!=1:raise ValueError('exact transform anchor mismatch '+a)
 return s.replace(a,b,1)
def generate(base,out):
 base=base.resolve();out=out.resolve()
 if base==out or base in out.parents or out in base.parents:raise ValueError("separate source output required")
 out.mkdir(parents=True,exist_ok=True)
 for name,pin in PINS.items():
  if sha(base/name)!=pin:raise ValueError('unexpected base '+name)
 a=(base/'compatibility-six-authority-r39.mjs').read_text()
 a=repl(a,"export const SIX_PROFILE='vc-r39-food-access-six/1';","export const SIX_PROFILE='vc-r46-parallel-fronts-six/1';")
 a=repl(a,"export const SIX_GEOMETRY='v35_civic_crossroads_6p_food_access_geometry_v1';","export const SIX_GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';\nexport const SIX_MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';")
 a=repl(a,"s.lineage===39","s.lineage===46")
 a=repl(a,"a.geometry===SIX_GEOMETRY&&a.coordinate_space","a.geometry===SIX_GEOMETRY&&a.model===SIX_MODEL&&a.save_mode==='fresh_only_codec_unqualified'&&a.coordinate_space")
 a=repl(a,"HOLD_R39_SIX ","HOLD_R46_PARALLEL ")
 a=repl(a,"function staticPosition(row,t)",'''// Require actual full physical native stock mask. Captured neutral rows
// may acquire a player owner, therefore do not infer neutral provenance
// from ownership; neutral/unowned must be radius-one, owned starts may
// be radius-one or radius-two. Never synthesize or inflate missing masks.
export function exactPhysicalStockMask(t,cs,c,owner){
 if(!full(t,cs,c)||![7,19].includes(cs.length)||owner===-1&&cs.length!==7)return false;
 const radius=cs.length===7?1:2;
 return cs.every(([q,r])=>Math.max(Math.abs(q-c[0]),Math.abs(r-c[1]),Math.abs(q-c[0]+r-c[1]))<=radius);
}
function currentRoad(s,t){
 const raw=s.settlement_authority;
 need(raw?.schema==='vc-r183-settlement-authority/1'&&raw.eligible===true&&b64OK(raw.road_current_b64),'exact current road source');
 need(raw.road_encoding?.none_or_not_current===0&&raw.road_encoding?.actual_current_reserved_artery===1,'native road encoding');
 const bytes=decode(raw.road_current_b64);need(bytes.length===N,'exact native road length');
 let count=0,highlands=0,currentHighlands=0;
 for(let i=0;i<N;i++){
  const q=bytes[i];
  need(q===0||q===1&&t.current[i]&&t.explored[i]&&t.known[i]===1,'road outside current native plain');
  if(q)count++;
  if(t.explored[i]&&t.known[i]===3){highlands++;if(t.current[i])currentHighlands++}
 }
 return {bytes,b64:raw.road_current_b64,count,highlands,currentHighlands};
}
function staticPosition(row,t)''')
 a=repl(a,"||!full(t,r.cells,n.cell)){withheld.push({kind:field","||!exactPhysicalStockMask(t,r.cells,n.cell,n.owner)){withheld.push({kind:field")
 a=repl(a,"cached={session:s.session,fog:fb,terrain:t};","const road=currentRoad(s,t);\n  cached={session:s.session,fog:fb,terrain:t};")
 a=repl(a,"view:s.view,terrain:t,rows,masks,withheld,","view:s.view,terrain:t,road,rows,masks,withheld,")
 a=repl(a,"profile:SIX_PROFILE,geometry:SIX_GEOMETRY,actualMapCount","profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,saveMode:'fresh_only_codec_unqualified',nativeCurrentRoadCells:road.count,nativeKnownHighlandCells:road.highlands,nativeCurrentHighlandCells:road.currentHighlands,actualMapCount")
 p='compatibility-parallel-authority-r46.mjs';(out/p).write_text(a)
 h=(base/'compatibility-six-host-r44.mjs').read_text()
 h=repl(h,"import {createSixAuthority,SIX_PROFILE} from './compatibility-six-authority-r39.mjs';","import {createSixAuthority,SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL} from './compatibility-parallel-authority-r46.mjs';\nimport {assertParallelPackAdmission} from './parallel-pack-admission-r46.mjs';")
 h=repl(h,"./compatibility-six-scene-r44.mjs","./compatibility-parallel-scene-r46.mjs")
 h=repl(h,"export function installSixHost(target=window,{loadScene=DEFAULT_LOAD,authorityFactory=createSixAuthority,now=()=>performance.now()}={}){","export function installParallelHost(target=window,{packAdmission}={}){\n assertParallelPackAdmission(packAdmission);\n const loadScene=DEFAULT_LOAD,authorityFactory=createSixAuthority,now=()=>performance.now();")
 h=repl(h,"six_authority_profile:SIX_PROFILE,attach", "six_authority_profile:SIX_PROFILE,six_authority_geometry:SIX_GEOMETRY,attach")
 h=repl(h,"target.ValleyCrownSixPresentation=", "target.ValleyCrownParallelPresentation=")
 h=repl(h,"return {profile:SIX_PROFILE,nativeAttached:", "return {profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,pack:packAdmission.loadedPckSha256,nativeAttached:")
 h=h.replace("vc-r39-six-","vc-r46-parallel-").replace("vc-r41-six-input-mode","vc-r46-parallel-input-mode").replace("HOLD_R41_SIX","HOLD_R46_PARALLEL")
 (out/'compatibility-parallel-host-r46.mjs').write_text(h)
 s=(base/'compatibility-six-scene-r45.mjs').read_text()
 s=repl(s,"import {sixGroundBuffers,fullStaticBounds,SIX_PROFILE,current} from './compatibility-six-authority-r39.mjs';","import {sixGroundBuffers,fullStaticBounds,SIX_PROFILE,current,SIX_MODEL} from './compatibility-parallel-authority-r46.mjs';\nimport {gradeParallelGround} from './parallel-ground-r46.mjs';")
 s=repl(s,"const art=sixGroundPigments(a,g);","const art=gradeParallelGround(a,g,sixGroundPigments(a,g));")
 s=repl(s,"a.proof?.profile===SIX_PROFILE","a.proof?.profile===SIX_PROFILE&&a.proof?.model===SIX_MODEL")
 s=repl(s,"a.terrain.known_terrain_b64];","a.terrain.known_terrain_b64,a.road.b64];")
 s=repl(s,"actualMapCount:6,actualCamera:a.view","actualMapCount:6,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualNativeCurrentRoadCells:a.road.count,actualNativeKnownBlockedHighlandCells:a.road.highlands,actualNativeCurrentBlockedHighlandCells:a.road.currentHighlands,actualCamera:a.view")
 (out/'compatibility-parallel-scene-r46.mjs').write_text(s)
 files={p.name:sha(p) for p in sorted(out.glob('*.mjs'))}
 receipt={'schema':'r46-parallel-web-source-transform/1','sourceOnly':True,'public':False,'inputs':PINS,'outputs':files}
 (out/'source-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base_runtime',type=Path);p.add_argument('--out',type=Path,default=HERE/'prepared');a=p.parse_args();print(json.dumps(generate(a.base_runtime,a.out),indent=2))
