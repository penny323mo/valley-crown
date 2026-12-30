#!/usr/bin/env python3
"""Compose R67 native presentation on exact R66 independent cloud source; no export."""
from pathlib import Path
import hashlib,json,shutil,subprocess,re
R=Path('/workspace/scratch/539b1a9434de')
P=Path('/tmp/vc-r67-prep')
BASE=R/'vc-r66-native-product-source/project'
DEST=R/'vc-r67-four-native-product-source'
OUT=P/'four-product-integration'
R66=Path('/tmp/vc-r66-prep/native-product-integration')
TITLE=P/'native-immersive-title';MOTION=P/'unit-motion-quality'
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
p=R66/'source-receipt.json';assert sha(p)=='8e9b499247ea546efb7676a40854bc202a07d1672ed9081f0eb504ea48de60ca';r66=json.loads(p.read_text())
source,imports,allfiles=[rows(BASE,q) for q in ('source','imports','all')]
assert source==json.loads((R66/'source-files.json').read_text()) and imports==json.loads((R66/'import-files.json').read_text())
assert manifest(source)==r66['candidate_source'] and manifest(imports)==r66['candidate_imports']
proof=R/'vc-r66-native-squad-proof/native.log';assert sha(proof)=='cbb0d5ce7c20b117d95744a11214c0f243b4909f6b143cccc5014f3a5cbf1971'
assert (proof.parent/'native.exit').read_text().strip()=='0'
proof_result=json.loads(next(x for x in proof.read_text().splitlines() if x.startswith('R66_SQUAD_FORMATION_PROOF ')).split(' ',1)[1])
assert proof_result['pass'] and proof_result['arrived']==12 and proof_result['ordered']==12 and proof_result['distinct_goals']==12
t=TITLE/'source-receipt.json';assert sha(t)=='e5d2acda79e902e72ab9b46ff3d2b4b2a4258c7c287eea9cbe5240f5b8eba9c5';tr=json.loads(t.read_text())
m=MOTION/'composed-r66-receipt.json';assert sha(m)=='f5d3bb37445ac1661c635f2ccb91da7cd4e60e5bdf3e0d169b3a935b9d015dee';mr=json.loads(m.read_text())
assert sha(MOTION/'compose.py')=='3deda7ecc43c7039826667cc7c7958667d11e87a6229c5907e2e866bc4b38675'
assert all(source[n]==v['sha256'] for n,v in tr['inputs'].items())
assert all(sha(TITLE/n)==v['sha256'] for n,v in tr['outputs'].items())
assert all(source.get(n)==v['old_sha256'] for n,v in mr.items())
assert tr['start_callback_unchanged'] and tr['view_after_start_lab_identical']
assert shutil.disk_usage(DEST.parent).free>250*1024**2
DEST.mkdir();target=DEST/'project';shutil.copytree(BASE,target,copy_function=shutil.copy2)
assert rows(target,'all')==allfiles
for k in allfiles:
 a,b=(BASE/k).stat(),(target/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
subprocess.run(['python',str(MOTION/'compose.py'),str(target),'apply'],check=True)
assert all(sha(target/n)==v['new_sha256'] for n,v in mr.items())
for n in tr['outputs']:shutil.copy2(TITLE/n,target/n)
changed=rows(target);delta={k:{'before':source.get(k),'after':changed.get(k)} for k in set(source)|set(changed) if changed.get(k)!=source.get(k)}
assert set(delta)==set(mr)|set(tr['outputs']),delta
assert rows(target,'imports')==imports and rows(BASE,'all')==allfiles
unchanged=['frontier_r66_spacing_squad_formation.gd','frontier_r66_tactical_regroup.gd','frontier_r66_command_art_hud.gd','frontier_r51_spacing_ai.gd','frontier_r61_native_presentation_bridge.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_scope.gd','export_presets.cfg','project.godot']
assert all(changed[n]==source[n] for n in unchanged)
old=(BASE/'frontier_r51_spacing_view.gd').read_text();new=(target/'frontier_r51_spacing_view.gd').read_text();mark='\nfunc start_lab('
assert old[old.index(mark):]==new[new.index(mark):]
callback='title_new.pressed.connect(request_lab_new.bind(4,true))'
assert old.count(callback)==new.count(callback)==1
assert 'R66CommandArtHUD.refresh(self)' in (target/'frontier_team_view.gd').read_text()
assert not (target/'frontier_r67_four_policy_checkpoint.gd').exists()
for q in ('config','cache','data'):(DEST/q).mkdir()
out={'schema':'vc-r67-four-native-composed-product-source/1','base_r66_source_receipt_sha256':sha(p),'base_actual_r66_squad_proof_log_sha256':sha(proof),'base_actual_r66_squad_proof':proof_result,'base_source':manifest(source),'base_imports':manifest(imports),'candidate_source':manifest(changed),'candidate_imports':manifest(imports),'exact_source_differences':delta,'unchanged_critical_pins':{n:changed[n] for n in unchanged},'independent_no_hardlinks':True,'base_source_imports_all_unchanged':True,'title_start_callback_unchanged':True,'all_derived_view_authority_after_start_identical':True,'save_policy_codec_excluded_and_legacy_fences_unchanged':True,'motion_read_only_visual_observer_source_not_runtime_tested':True,'source_inputs':{'motion_receipt_sha256':sha(m),'title_receipt_sha256':sha(t)},'native_runtime_tested':False,'browser':False,'export':False,'push':False,'deploy':False}
(OUT/'source-files.json').write_text(json.dumps(changed,sort_keys=True,indent=2)+'\n')
(OUT/'import-files.json').write_text(json.dumps(imports,sort_keys=True,indent=2)+'\n')
(OUT/'source-receipt.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out,indent=2))
