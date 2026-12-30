#!/usr/bin/env python3
"""Read-only exact small source/receipt and existing R39 PCK directory checks.
No target engine execution, new package, full source hashing, or large copy.
"""
import json,sys
from pathlib import Path
from build_private_parallel import *
from inspect_pck import Pack,PackError,project_config
checks={}
def check(k,v):
 if not v:raise ValueError(k)
 checks[k]=True
root=Path('/tmp');r39=root/'vc-r32-repo/webgpu/direct/compatibility-expansion-r39/native';route=root/'vc-r46-prep/native-map-integration';geometry=root/'vc-r45-prep/six-map-native';model=root/'vc-r45-prep/native-review';base=root/'vc-r38-work/native/project';old_project=root/'vc-r39-work/native/project';old_pack=root/'vc-r39-work/native/web/frontier-six-r39.pck'
# Real source pins (small) from actual R45/R46 prior receipts; full R38
# source/import manifest and large engine hash deliberately deferred to build.
source=inputs(route,geometry,model,r39);check('all exact prior and qualified source inputs',len(source)==14 and set(source)==set(SOURCE_PINS))
for n,d in BASE_PINS.items():claim(old_project/n,d)
check('exact inherited R39 source pin tuple',len(BASE_PINS)==15)
claim(base/'project.godot',PROJECT_PIN);claim(base/'export_presets.cfg',EXPORT_PRESET_PIN)
project,preset=route_config((base/'project.godot').read_text(),(base/'export_presets.cfg').read_text())
check('new explicit native main scene only',f'run/main_scene="{SCENE}"' in project and 'run/main_scene="res://frontier_v37_food_access_view.tscn"' not in project)
check('raw runtime JSON candidate manifest include',any(line.startswith('include_filter=') and line.endswith(',candidate-layout.json"') for line in preset.splitlines()))
check('new native proof excluded from output',any(line.startswith('exclude_filter=') and 'proof_parallel_route_native.gd' in line for line in preset.splitlines()))
check('no-threads and no PWA original preset',all(x in preset for x in ['variant/thread_support=false','progressive_web_app/enabled=false','script_export_mode=2']))
check('clone retains all existing include licenses',all(x in preset for x in ['GODOT-LICENSE.txt','ASSET-CREDITS.md','ROYAL-FONT-CREDITS.md']))
q=json.loads((route/'actual-native-route-qualification.json').read_text());check('actual prior native qualification source record verified',validate_route(q)['checks']==20)

def reject(k,fun):
 try:fun()
 except (ValueError,PackError,KeyError):checks[k]=True
 else:raise ValueError(k+' unexpectedly passed')
reject('refuses false target native proof',lambda:validate_route({**q,'pass':False}))
reject('refuses wrong mount scope',lambda:validate_route({**q,'mount':{**q['mount'],'no_legacy_save_button':False}}))
reject('refuses old map despite same width',lambda:validate_route({**q,'opening':{**q['opening'],'geometry':'v35'}}))
reject('refuses hidden data mismatch',lambda:validate_route({**q,'opening':{**q['opening'],'map_hidden_violations':1}}))
reject('refuses missing model tick advance',lambda:validate_route({**q,'end_tick':q['opening']['tick']}))
# Actual old R39 pack format directory only, not running PCK or reading 58MB.
p=Pack(old_pack);cfg=project_config(p.read('project.binary'))
check('actual old PCK v3 directory parse',p.header['pack_format']==3 and p.header['engine']==[4,6,3] and p.header['entry_count']==1835)
check('actual old project main scene known',cfg['application/run/main_scene']=='res://frontier_v37_food_access_view.tscn')
check('actual old packed scene remap valid',p.read(p.remap('frontier_v37_food_access_view.tscn')).startswith(b'RSRC'))
check('actual old compiled script magic and remap valid',p.read(p.remap('frontier_r39_six_render_bridge.gd')).startswith(b'GDSC'))
reject('old pack cannot qualify as new route',lambda:inspect_parallel(old_pack,SCENE,MODEL_PINS['candidate-layout.json'],[]))
reject('old pack lacks candidate-layout runtime bytes',lambda:p.read('candidate-layout.json'))
check('new housing route absent from source tuple',all('ground_preview' not in n for n in SOURCE_PINS))
print(json.dumps({'schema':'vc-r46-private-parallel-export-recipe-check/1','scope':'read-only exact small source pins and existing old R39 PCK directory/selected entry bytes; no full source/import hash, Godot, new PCK or browser','checks':checks,'count':len(checks),'pass':True,'existing_old_pck_directory':p.header,'existing_old_pck_scene':cfg['application/run/main_scene']},indent=2))
