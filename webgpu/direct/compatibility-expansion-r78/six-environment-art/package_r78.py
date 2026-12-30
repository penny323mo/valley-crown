#!/usr/bin/env python3
"""Actual private R78 stage from exact immutable R75 authoritative pack."""
from pathlib import Path
import argparse,json,os,re,sys,shutil,tempfile,subprocess
HERE=Path(__file__).resolve().parent
R75=Path('/tmp/vc-r73-prep/semantic-actual-aim')
sys.path.insert(0,str(R75))
import scope_r75 as old
from package_r75 import inventory,sha,row
BASE=Path('/workspace/scratch/539b1a9434de/vc-r75-exact-six-stage/stage')
BASE_PIN='9a0f849f8b3a4eeea4cffacfd8c2bc733082f3d69f527e5592dff5b8d99d5477'
ROUTE='frontier-six-r78-environment-native-first-pilot.html'
RECEIPT='parallel-environment-native-first-stage-receipt-r78.json'
HOST='compatibility-parallel-host-r78-environment.mjs'
BOOT='boot_verified_parallel_r78_environment.mjs'
SCENE='compatibility-parallel-scene-r78-environment.mjs'
MODULE='parallel-current-meadow-tufts-r78.mjs'
def once(s,a,b):assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def package(output):
 assert not output.exists()
 parent=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,BASE_PIN)
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=HERE,check=True)
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t);subprocess.run(['python',str(HERE/'compose.py'),str(BASE/'runtime/compatibility-parallel-scene-r70-visible-priority.mjs'),str(tmp)],check=True)
  for n in (SCENE,MODULE):assert sha(tmp/n)==sha(HERE/'runtime'/n)
  assert sha(BASE/'runtime/compatibility-parallel-host-r73-semantic-context.mjs')=='b614fcfbc9167a235cd69c1202b58abe69fd9852fd70fc703ed67e0f324efb47'
  assert sha(BASE/'runtime/boot_verified_parallel_r73_semantic_context.mjs')=='44e947276e7c8bcf52d670da63d284b1e859fccf226e67e233352ae995ae62e4'
  output.mkdir(parents=True);stage=output/'stage';stage.mkdir()
  inherited=inventory(BASE)
  # Single root route for new art, exact same native PCK; do not carry prior
  # old stage route/receipt as a possible stale visual entry.
  excluded={old.ROUTE,old.STAGE_RECEIPT}
  for n in sorted(set(inherited)-excluded):
   dest=stage/n;dest.parent.mkdir(parents=True,exist_ok=True);os.link(BASE/n,dest)
  inherited={n:v for n,v in inherited.items() if n not in excluded}
  assert all(row(stage/n)==r and (BASE/n).stat().st_ino==(stage/n).stat().st_ino for n,r in inherited.items())
  # Actual native proof/evidence unchanged and hardlinked from scratch.
  shutil.copytree(BASE.parent/'evidence',output/'evidence',copy_function=os.link)
  for n in (SCENE,MODULE):shutil.copy2(tmp/n,stage/'runtime'/n)
  (stage/'runtime'/HOST).write_text(once((BASE/'runtime/compatibility-parallel-host-r73-semantic-context.mjs').read_text(),'compatibility-parallel-scene-r70-visible-priority.mjs',SCENE))
  (stage/'runtime'/BOOT).write_text(once((BASE/'runtime/boot_verified_parallel_r73_semantic_context.mjs').read_text(),'compatibility-parallel-host-r73-semantic-context.mjs',HOST))
  (stage/ROUTE).write_text(once((BASE/old.ROUTE).read_text(),'boot_verified_parallel_r73_semantic_context.mjs',BOOT))
  cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',(stage/ROUTE).read_text())[0])
  assert cfg['mainPack']==parent['pack']['path'] and cfg['fileSizes'][cfg['mainPack']]==parent['pack']['bytes'] and list(stage.glob('*.pck'))==[stage/parent['pack']['path']] and list(stage.glob('*.html'))==[stage/ROUTE]
  assert sha(stage/'parallel-pilot-manifest-r75.json')==parent['manifest_sha256'] and row(stage/parent['pack']['path'])=={'bytes':parent['pack']['bytes'],'sha256':parent['pack']['sha256']}
  for n in (SCENE,MODULE,HOST,BOOT):
   f=stage/'runtime'/n;subprocess.run(['node','--check',str(f)],check=True)
   for link in re.findall(r"(?:from\s*|import\s*\()?['\"]([.]{1,2}/[^'\"]+?\.mjs)['\"]",f.read_text()):
    dest=(f.parent/link).resolve();assert dest.is_relative_to(stage) and dest.is_file(),(n,link)
  actual=inventory(stage);adds={n:r for n,r in actual.items() if n not in inherited}
  assert set(adds)=={ROUTE,*('runtime/'+n for n in (SCENE,MODULE,HOST,BOOT))} and all(actual[n]==r for n,r in inherited.items())
  m=output/'stage-manifest-r78.json';m.write_text(json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n')
  receipt={'schema':'vc-r78-private-six-current-environment-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'push':False,'deployment':False,'route':ROUTE,'prior_r75_stage_sha256':BASE_PIN,'stage_manifest_sha256':sha(m),'native_manifest_sha256':parent['manifest_sha256'],'native_pack':parent['pack'],'semanticInputProfile':parent['semanticInputProfile'],'native_proof_sha256':parent['target_native_proof_sha256'],'post_export_native_proof_sha256':parent['post_export_native_proof_sha256'],'native_authority_unchanged':True,'native_pack_hardlinked':True,'inherited_files':len(inherited),'inherited_hardlink_verified':True,'excluded_prior_root_route_and_stage_receipt':sorted(excluded),'added':adds,'evidence':inventory(output/'evidence'),'new_visual_asset_transfer_bytes':0,'source_composition_byte_exact':True,'source_only_syntax_checked':True,'environment_actual_browser_binding_unverified':True}
  (stage/RECEIPT).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
  print('EXACT R78 stage',stage,'receipt SHA',sha(stage/RECEIPT),'manifest SHA',sha(m),'new sources',len(adds),'inherited',len(inherited),'same pack',parent['pack']['sha256'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();package(a.output.resolve())
