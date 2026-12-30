#!/usr/bin/env python3
"""Read-only exact input and synthetic recipe checks. No export/stage."""
import json,re,hashlib,ast
from pathlib import Path
import build_spacing_web as b
import stage_spacing_web as s
from inspect_spacing_pck import inspect_spacing,PackError
root=Path('/tmp/vc-r51-native-route-proof')
base=Path('/tmp/vc-r38-work/native/project')
r39=Path('/tmp/vc-r39-work/native/delivery')
checks=[]
def check(name,value):
 assert value,name;checks.append(name)
p,source,proof=b.source_equivalence(base,root/'project',Path('/tmp/vc-r51-prep/native-spacing-route/actual-native-route-proof.json'),root/'run.log',Path('/tmp/vc-r50-traffic-native-proof/run.log'),r39)
check('exact original R38 source/import match',p['r38_source']==[1833,'93c9ab6f83ffc72e0b1b4b442c69249102da6aff1a85a5213764396dbb6182dd'] and p['r38_imports']==p['actual_r51_imports'])
check('actual R51 full source manifest exact',b.manifest(source)==[1856,'f146927333cff555afcacd9d0b62d3293a9bc0f358139342ee473473bc2c26f3'])
local=b.HERE
_,bundled,bundled_proof=b.source_equivalence(base,None,local/'evidence/actual-r51-native-route-proof.json',local/'evidence/actual-r51-native-route.log',local/'evidence/actual-r50-native-model.log',local/'exact-r39-replay')
check('bundled exact proof source closure reconstructs identical full manifest without old proof clone',bundled==source and bundled_proof==proof)
check('no removed source; only exact R39 prior view changes',p['removed']==[] and set(p['changed'])=={'frontier_v37_food_access_view.gd'} and len(p['added'])==23)
check('actual native proof qualified no rerun required',proof['pass'] and proof['process_exit']==0 and proof['move']['owned_overlap_ticks']==0)
check('exact R49/R50/R51 runtime source included and R48 withheld',all(n in source for n in b.PACK_SCRIPTS) and 'frontier_r48_timber_worker_spacing_candidate.gd' in b.EXCLUDED)
project,preset=b.route_config((base/'project.godot').read_text(),(base/'export_presets.cfg').read_text())
check('export-only main scene distinct',f'run/main_scene="{b.SCENE}"' in project and 'run/main_scene="res://frontier_v37_food_access_view.tscn"' not in project)
check('all added proof and failed source excluded',all(n in preset and n+'.uid' in preset for n in b.EXCLUDED))
check('original WebGL/nonthreaded/no PWA config preserved','variant/thread_support=false' in preset and 'progressive_web_app/enabled=false' in preset and 'renderer/rendering_method="gl_compatibility"' in project)
old=Path('/tmp/vc-r46-native-parallel-export')
try:
 inspect_spacing(old/'frontier-parallel-r46.pck',b.SCENE,b.PACK_SCRIPTS,b.EXCLUDED)
except PackError:old_rejected=True
else:old_rejected=False
check('real old R46 pack rejected by exact packed main scene',old_rejected and b.sha(old/'frontier-parallel-r46.pck') in b.OLD_PACKS)
js=(old/'frontier-parallel-r46.js').read_text()
check('actual prior generated 4.6.3 JS retains response for init','loadPromise = preloader.loadPromise(`${loadPath}.wasm`, size, true);' in js and 'const cloned = new Response(response.clone().body' in js and 'initPromise = doInit(loadPromise);' in js)
check('actual prior generated JS supports disabling persistent paths',"this.persistentPaths = parse('persistentPaths', this.persistentPaths);" in js)
# In-memory HTML transformation fixture only (not actual new export).
raw=(old/'frontier-parallel-r46.html').read_text().replace('frontier-parallel-r46',b.STEM)
config=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',raw)[0])
config.update(mainPack=b.STEM+'-'+'a'*64+'.pck',persistentPaths=[],ensureCrossOriginIsolationHeaders=False)
new=s.prepare_html(raw,config,'sha256-js-fixture','sha256-boot-fixture')
check('synthetic shell preserves actual native canvas and SRI scripts',new.count('<canvas id="canvas">')==1 and 'integrity="sha256-js-fixture"' in new and 'integrity="sha256-boot-fixture"' in new)
check('synthetic shell removes implicit old loader/startGame and SW path','engine.startGame(' not in new and 'engine.installServiceWorker(' not in new and 'ValleyCrownRenderBridge' not in new)
check('synthetic shell explicit isolated native config','"persistentPaths":[]' in new and '"mainPack":"'+b.STEM in new)
build=(Path(__file__).parent/'build_spacing_web.py').read_text()
stage=(Path(__file__).parent/'stage_spacing_web.py').read_text()
check('future export one invocation no native proof reruns',build.count('subprocess.run(')==1 and "'--export-release','Web'" in build and "'native_proof_runs':0" in build and "'export_runs':1" in build)
check('future proof-equivalent clone before config edit and export','rows(clone)!=expected' in build and 'rows(clone)!=before' in build)
check('no actual export prior to recipe entry; isolated output',ast.parse(build) is not None and 'out.exists()' in build and 'copytree(base,clone)' in build)
check('future stage exact independent pack reinspection', 'actual=verify_pack_and_html(export)' in stage and 'os.link(export/n,out/name)' in stage)
check('future content-addressed stage no old site copy','spacing-r52-'+'' in stage and 'out=parent/' in stage and 'copytree(' not in stage)
fixture=json.loads((Path(__file__).parent/'boot-fixture-result.json').read_text())
check('verified byte synthetic boot cases pass',fixture['checks']==8 and not fixture['actual_browser'] and not fixture['actual_export'])
print(json.dumps({'checks':len(checks),'assertions':checks,'actual_r51_source':p['actual_r51_source'],'actual_r51_imports':p['actual_r51_imports'],'actual_native_route_proof_sha256':p['actual_r51_receipt_sha256'],'actual_R50_model_log_sha256':p['actual_r50_receipt_log_sha256'],'actual_export':False,'actual_stage':False,'actual_browser':False,'native_proof_reruns':0},indent=2))
