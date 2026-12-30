#!/usr/bin/env python3
"""Future one private candidate, no browser/export/network/deploy."""
from pathlib import Path
import argparse,json,os,re,sys,shutil,subprocess
HERE=Path(__file__).resolve().parent
R78=Path('/tmp/vc-r78-prep/six-environment-art')
sys.path.insert(0,str(R78))
import scope_r78 as old
from package_r78 import inventory,sha,row
BASE=Path('/workspace/scratch/539b1a9434de/vc-r78-exact-six-stage/stage')
BASE_PIN='1fa652b015ee146f5ded8c3dccb892292a238e20cd62dc064be87d523071892a'
MANIFEST_PIN='0e437596b4c790403b90662d5c8ba8c9797922e7a31cd10fb11fab042ebcb47b'
ROUTE='frontier-six-r82-depth-native-first-pilot.html'
RECEIPT='parallel-depth-native-first-stage-receipt-r82.json'
BOOT='boot_verified_parallel_r82_depth.mjs'
SOURCES=sorted(p.name for p in (HERE/'runtime').glob('*.mjs'))
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def parent_scope():
 assert sha(BASE.parent/'stage-manifest-r78.json')==MANIFEST_PIN
 return old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,BASE_PIN)
def package(output):
 assert not output.exists()
 parent=parent_scope()
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=HERE,check=True)
 assert parent['pack']['sha256']=='2afcbb620ca628bd7c73783c1cdd545fa11bf5463a2ac036588ac20260aa1cce' and parent['pack']['bytes']==58401364 and parent['semanticInputProfile']=='vc-r73-six-semantic-context/1'
 output.mkdir(parents=True);stage=output/'stage';stage.mkdir()
 inherited=inventory(BASE);excluded={old.ROUTE,old.STAGE_RECEIPT}
 for n in sorted(set(inherited)-excluded):
  dest=stage/n;dest.parent.mkdir(parents=True,exist_ok=True);os.link(BASE/n,dest)
 inherited={n:v for n,v in inherited.items() if n not in excluded}
 assert all(row(stage/n)==r and (BASE/n).stat().st_ino==(stage/n).stat().st_ino for n,r in inherited.items())
 shutil.copytree(BASE.parent/'evidence',output/'evidence',copy_function=os.link)
 for n in SOURCES:
  p=stage/'runtime'/n;assert not p.exists();shutil.copy2(HERE/'runtime'/n,p)
  assert sha(p)==sha(HERE/'runtime'/n)
 (stage/ROUTE).write_text(once((BASE/old.ROUTE).read_text(),'boot_verified_parallel_r78_environment.mjs',BOOT))
 cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',(stage/ROUTE).read_text())[0])
 assert cfg['mainPack']==parent['pack']['path'] and cfg['fileSizes'][cfg['mainPack']]==parent['pack']['bytes']
 assert list(stage.glob('*.pck'))==[stage/parent['pack']['path']] and list(stage.glob('*.html'))==[stage/ROUTE]
 assert sha(stage/'parallel-pilot-manifest-r75.json')==parent['manifest_sha256'] and row(stage/parent['pack']['path'])=={'bytes':parent['pack']['bytes'],'sha256':parent['pack']['sha256']}
 for n in SOURCES:
  f=stage/'runtime'/n;subprocess.run(['node','--check',str(f)],check=True)
  for link in re.findall(r"""(?:from\s*|import\s*\()?['"]([.]{1,2}/[^'"]+?\.mjs)['"]""",f.read_text()):
   dest=(f.parent/link).resolve();assert dest.is_relative_to(stage) and dest.is_file(),(n,link)
 actual=inventory(stage);adds={n:r for n,r in actual.items() if n not in inherited}
 assert set(adds)=={ROUTE,*('runtime/'+n for n in SOURCES)} and all(actual[n]==r for n,r in inherited.items())
 m=output/'stage-manifest-r82.json';m.write_text(json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n')
 receipt={'schema':'vc-r82-private-six-landscape-depth-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'push':False,'deployment':False,'route':ROUTE,'prior_r78_stage_sha256':BASE_PIN,'stage_manifest_sha256':sha(m),'native_manifest_sha256':parent['manifest_sha256'],'native_pack':parent['pack'],'semanticInputProfile':parent['semanticInputProfile'],'native_proof_sha256':parent['target_native_proof_sha256'],'post_export_native_proof_sha256':parent['post_export_native_proof_sha256'],'native_authority_unchanged':True,'native_pack_hardlinked':True,'inherited_files':len(inherited),'inherited_hardlink_verified':True,'excluded_prior_root_route_and_stage_receipt':sorted(excluded),'added':adds,'evidence':inventory(output/'evidence'),'new_visual_asset_transfer_bytes':0,'source_only_syntax_checked':True,'environment_actual_browser_binding_unverified':True}
 (stage/RECEIPT).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print('EXACT R82 stage',stage,'receipt SHA',sha(stage/RECEIPT),'manifest SHA',sha(m),'new sources',len(adds),'inherited',len(inherited),'same pack',parent['pack']['sha256'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();package(a.output.resolve())
