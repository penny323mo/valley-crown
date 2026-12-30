#!/usr/bin/env python3
"""Independent R66 native product-source compose, no export/browser/deploy."""
from pathlib import Path
import hashlib,json,shutil,subprocess,os
P=Path('/tmp/vc-r66-prep')
BASE=Path('/workspace/scratch/539b1a9434de/vc-r65-native-lease-post-proof')
DEST=BASE.parent/'vc-r66-native-product-source'
OUT=P/'native-product-integration'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root,mode='source'):
 out={}
 for p in root.rglob('*'):
  assert not p.is_symlink(),f'symlink {p}'
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='imports' and rel.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  out[str(rel)]=sha(p)
 return out
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
assert not DEST.exists()
proof=BASE/'post-export-native-state-proof.json'
assert sha(proof)=='41c3c317b8335469a3d7b9064d9df7c6d4b4bb79a4aa0f78db33f23fae9cf37e'
rec=json.loads(proof.read_text());src=BASE/'project'
assert rec['pass'] and rec['source_unchanged']
source,imports,allfiles=[rows(src,q) for q in ('source','imports','all')]
assert manifest(source)==rec['source'] and manifest(imports)==rec['imports']
assert source['frontier_r51_spacing_view.gd']=='0ae8fedb3d3b83ce3018b7f517982315f0ab396c3e3b3ed2cdcdc8d4c999ff4f'
assert source['frontier_r61_native_presentation_bridge.gd']=='0f1ff13a8f2423399fe09383b9ab42f4ed09145fc4909fcd851796cfd4dbf4fa'
team=P/'team-strategy';squad=P/'squad-quality';hud=P/'command-art-hud'
ai=json.loads((team/'source-proof.json').read_text())
assert all(source[n]==r['r62']['sha256'] for n,r in ai['source_pins'].items())
assert all(sha(team/n)==r['sha256'] for n,r in ai['candidate_files'].items())
assert sha(squad/'r51-view.patch')=='93c96ab1e91d547fed5db3dba18923becee8150455f3ace49fbb6866b6fd3683'
assert sha(squad/'frontier_r66_spacing_squad_formation.gd')=='4758d752319a28cf1c14f711bdcbf42edc5bda0ea0b4d2b401eec7b6602829b8'
assert sha(hud/'apply.py')=='ea6cfcdf13deee002d7f4ecdd4627e4727b5fb0afb8a788a8c774e8b49f3f915'
assert source['frontier_team_view.gd']=='3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3'
assert shutil.disk_usage(DEST.parent).free>200*1024**2
DEST.mkdir();target=DEST/'project';shutil.copytree(src,target,copy_function=shutil.copy2)
assert rows(target,'all')==allfiles
for k in allfiles:
 a,b=(src/k).stat(),(target/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
# Patch only the additive view override. Do not replace the lease-aware source.
subprocess.run(['patch','-p1','--fuzz=0','--batch','--forward','-i',str(squad/'r51-view.patch')],cwd=target,check=True)
for n in ai['candidate_files']:shutil.copy2(team/n,target/n)
shutil.copy2(squad/'frontier_r66_spacing_squad_formation.gd',target/'frontier_r66_spacing_squad_formation.gd')
subprocess.run(['python',str(hud/'apply.py'),str(target)],check=True)
changed=rows(target)
expected={'frontier_r51_spacing_view.gd','frontier_team_view.gd','frontier_r51_spacing_ai.gd','frontier_r66_spacing_squad_formation.gd','frontier_r66_tactical_regroup.gd','frontier_r66_command_art_hud.gd'}
delta={k:{'before':source.get(k),'after':changed.get(k)} for k in set(source)|set(changed) if changed.get(k)!=source.get(k)}
assert set(delta)==expected,delta
assert rows(target,'imports')==imports and rows(src,'all')==allfiles
assert changed['frontier_r61_native_presentation_bridge.gd']==source['frontier_r61_native_presentation_bridge.gd']
assert changed['frontier_team_match.gd']==source['frontier_team_match.gd']
assert changed['export_presets.cfg']==source['export_presets.cfg']
assert (target/'frontier_r51_spacing_view.gd').read_bytes().startswith((src/'frontier_r51_spacing_view.gd').read_bytes())
for q in ('config','cache','data'):(DEST/q).mkdir()
out={'schema':'vc-r66-native-composed-product-source/1','base_receipt_sha256':sha(proof),'base_source':manifest(source),'base_imports':manifest(imports),'candidate_source':manifest(changed),'candidate_imports':manifest(imports),'exact_source_differences':delta,'independent_no_hardlinks':True,'base_source_imports_all_unchanged':True,'native_lease_and_model_pins_unchanged':True,'export_presets_unchanged':True,'native_runtime_tested':False,'browser':False,'export':False,'push':False,'deploy':False}
(OUT/'source-files.json').write_text(json.dumps(changed,sort_keys=True,indent=2)+'\n')
(OUT/'import-files.json').write_text(json.dumps(imports,sort_keys=True,indent=2)+'\n')
(OUT/'source-receipt.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out,indent=2))
