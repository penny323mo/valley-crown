from pathlib import Path
import sys,hashlib,json
live,liveReceipt,road,boundary,ui,uiReceipt,out=map(Path,sys.argv[1:8])
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
l=liveReceipt.read_bytes();u=uiReceipt.read_bytes();rd=road.read_bytes();bd=boundary.read_bytes()
assert H(l)=='f85cddaa5c0a6abff32f93c28390fd6d461d41277550a62dcf6a969e87adc971' and H(u)=='78ef63df11d479617593149c73c34036f12af942e40fffacace735cbd369dc6f'
assert H(rd)=='df24f3cd93e118bec1fcdb3c46c71d89be9ffe49308d6355610dc27989edcdce' and H(bd)=='354d82c052efaf8b743dcf44acb1d89819ca4fda68fcea413404960d5b87f1f1'
lr=json.loads(l);ur=json.loads(u);assert len(lr['added'])==16 and len(ur['added'])==3 and lr['changed']==ur['changed']=={} and not lr['public'] and not ur['public'] and not lr['playable'] and not ur['playable']
count={k:(live/k).read_bytes()for k in lr['added']};ux={k:(ui/k).read_bytes()for k in ur['added']};assert all(row(v)==lr['added'][k]for k,v in count.items()) and all(row(v)==ur['added'][k]for k,v in ux.items())
assert not(set(count)&set(ux));assert H(count['runtime/dynamic-battle-scene-count-safe.mjs'])=='d2f4fee28a36789f0ce96cda86e64f9fe5c467d06225d94d4d061f1aca919dd1'
assert H(ux['runtime/hosted-integrate-count-console-v2.mjs'])=='aee163730be8b67c5a26c998b33f2fe31ecc09b7f720aed19aea20228eee805c'
def R(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
k='runtime/dynamic-battle-scene-count-safe.mjs';s=count[k].decode()
s=R(s,'countAware?await createCurrentTerrainPbrR199({renderer,assetBase:terrainAssetBase,mapCount})','countAware?await (countAwarePilots.createTerrain??createCurrentTerrainPbrR199)({renderer,assetBase:terrainAssetBase,mapCount})')
s=R(s,'actualNewOrganicRoadCountArt:false,','actualNewOrganicRoadCountArt:terrainArt?.actualConnectedRoadContinuity===true,')
count[k]=s.encode()
assert 'runtime/current-terrain-pbr-count-connected.mjs' not in count and 'runtime/current-physical-connected-road-continuity.mjs' not in count
count['runtime/current-terrain-pbr-count-connected.mjs']=rd;count['runtime/current-physical-connected-road-continuity.mjs']=bd
k='runtime/hosted-integrate-count-console-v2.mjs';s=ux[k].decode()
s=R(s,'import {createCurrentWoodsPilot as createWoods} from "./current-woods-pilot-count.mjs";','import {createCurrentWoodsPilot as createWoods} from "./current-woods-pilot-count.mjs";\nimport {createCurrentWoodsPilot as createMatureWoods} from "./current-woods-pilot-count-mature.mjs";\nimport {createCurrentTerrainPbrR199 as createConnectedRoad} from "./current-terrain-pbr-count-connected.mjs";')
s=R(s,'compactCountConsole=true,privateLayoutReview=false}){','compactCountConsole=true,privateLayoutReview=false,candidateMatureCountCanopy=false,candidateConnectedRoad=false}){\n if(typeof candidateMatureCountCanopy!=="boolean"||typeof candidateConnectedRoad!=="boolean")throw Error("HOLD explicit private count art flags");')
s=R(s,'countAwarePilots:{createSettlement,createWoods},','countAwarePilots:{createSettlement,createWoods:candidateMatureCountCanopy?(o=>createMatureWoods({...o,composition:"mature-five-canopy"})):createWoods,createTerrain:candidateConnectedRoad?createConnectedRoad:null},')
ux[k]=s.encode()
assert len(count)==18 and len(ux)==3
# UI exact 844-only qualified artifacts, 568 source not mounted in this proof.
lr['schema']='vc-r727-private-combined-count-mature-canopy-connected-road-source/1';lr['actual_connected_road_count_frozen_qualified']=True;lr['actual_connected_road_live_pending']=True;lr['actual_connected_road_frozen_run']=51994849695;lr['actual_mature_canopy_live_run']=51992501943;lr['actual_844_only_compact_context_pending']=True;lr['prior_live_mature_count_overlay_sha256']=H(l);lr['added']={k:row(v)for k,v in count.items()}
ur['schema']='vc-r727-private-combined-count-compact-844-source/1';ur['actual_existing_count_overlay_sha256']=H((json.dumps(lr,sort_keys=True,indent=2)+'\n').encode());ur['prior_844_compact_console_source_sha256']=H(u);ur['actual_844_and_568_browser_pending']=False;ur['actual_844_combined_browser_pending']=True;ur['actual_568_scope_excluded']=True;ur['actual_prior_844_compact_console_run']=51990857617;ur['actual_current_727_native_and_scene_unchanged']=False;ur['actual_current_727_native_bytes_unchanged']=True;ur['actual_pair_frozen_native_pause_only']=False;ur['actual_combined_live_opening_resume_context_pending']=True;ur['added']={k:row(v)for k,v in ux.items()}
for tag,files in [('count-delta',count),('ui-delta',ux)]:
 for k,v in files.items():
  f=out/tag/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
for name,r in [('combined-count-overlay-receipt.json',lr),('combined-compact-ui-receipt.json',ur)]:
 b=(json.dumps(r,sort_keys=True,indent=2)+'\n').encode();(out/name).write_bytes(b);print(name,len(b),H(b))
for k in ('runtime/dynamic-battle-scene-count-safe.mjs','runtime/current-terrain-pbr-count-connected.mjs','runtime/current-physical-connected-road-continuity.mjs'):print(k,row(count[k]))
print('runtime/hosted-integrate-count-console-v2.mjs',row(ux['runtime/hosted-integrate-count-console-v2.mjs']))
