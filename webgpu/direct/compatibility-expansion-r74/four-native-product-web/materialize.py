#!/usr/bin/env python3
"""Exact corrected R74 source audit and separate proof-only copy. No Godot."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
HERE=Path(__file__).resolve().parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r74-four-native-hud-corrected-source/project')
OLD=Path('/workspace/scratch/539b1a9434de/vc-r72-four-native-product-source/project')
R74=Path('/tmp/vc-r74-prep/native-hud-scale-correction')
R72=Path('/workspace/scratch/539b1a9434de/vc-r72-four-native-product-source/target-receipt.json')
SOURCE=[1898,'0f387dcb98ed3932cfd888dfac38c74d69859f32e38e712e0ed6179d6204b772']
IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
OLD_FULL=[2428,'376092d24a4b21beee73aa86ba11ea21a9c264734132eef60af30fd7894b22d5']
FIXTURE_SHA='286b2fc52b8632b68d80e1ed5e4779576c476a32a4386316907d531de9e90674'
PINS={R74/'source-receipt.json':'4000540debba902cdc3607efceba12801e27c0c051ed67a081a4646316ffc9ab',R74/'check-only.log':'a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da',R72:'2a6f041c4ec93d55bc5de6188aab62e509229e4b2afed36d39086790ae968a76',Path('/workspace/scratch/539b1a9434de/vc-r72-four-native-product-proof/native.log'):'9cccb0818fbf5ab4f3f5365568cb4b15de259a31e6a6541d5ce7962a4a552f06',HERE/'native/proof_r74_native_combined.gd':FIXTURE_SHA}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def rows(root,mode='source'):
 out={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'unexpected symlink '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='import':
   if rel.parts[:2]!=('.godot','imported'):continue
  elif mode=='source' and any(k.startswith('.') for k in rel.parts):continue
  out[str(rel)]=sha(p)
 return out
def manifest(d):return [len(d),bsha(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode())]
def write(p,d):
 with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
def audit():
 for p,h in PINS.items():need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact R74 source/held proof pin '+str(p))
 r=json.loads((R74/'source-receipt.json').read_text());oldr=json.loads(R72.read_text())
 need(r['schema']=='vc-r74-native-hud-scale-correction-source/1' and r['headless_reference_scale']==1.0 and r['headless_claim_css_measurement'] is False and r['combined']['held_source_unchanged'] and r['combined']['no_hardlinks'] and r['check_only']['actual_process_exit']==0 and r['check_only']['not_runtime'] and not r['native_game_runtime'] and not r['export'] and not r['browser'],'actual R74 source-only correction')
 old=rows(OLD);oldfull=rows(OLD,'full');src=rows(BASE);imports=rows(BASE,'import');full=rows(BASE,'full')
 need(manifest(oldfull)==OLD_FULL and manifest(old)==r['combined']['base_source'] and src==json.loads((R74/'corrected-source-files.json').read_text()) and imports==json.loads((R74/'unchanged-import-files.json').read_text()) and manifest(src)==SOURCE and manifest(imports)==IMPORTS,'exact corrected source/import closure and held baseline unchanged')
 changes={k:{'before':oldfull.get(k),'after':full.get(k)} for k in set(oldfull)|set(full) if oldfull.get(k)!=full.get(k)}
 need(changes==r['combined']['exact_full_delta'] and set(changes)=={'frontier_r51_spacing_view.gd','frontier_r70_native_battle_hud_layout.gd'},'only actual HUD scale helper and readback changed')
 for n,v in r['inputs'].items():need(old.get(n)==v['sha256'],'exact old input '+n)
 for n,v in r['outputs'].items():need(src.get(n)==v['sha256'],'exact R74 output '+n)
 need(src['frontier_r69_startup_transition_bridge.gd']=='c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92','exact R69 startup native bridge')
 raw=oldr['raw_hd_files'];need(all(src.get(n)==h for n,h in raw.items()) and len(raw)==6,'all five actual raw HD assets and credits unchanged')
 return src,imports,full,raw
def prepare(target):
 src,imports,full,raw=audit();target=target.absolute()
 need(not target.exists() and target.parent.is_dir() and str(target.resolve()).startswith('/workspace/scratch/') and not target.resolve().is_relative_to(BASE.resolve()),'fresh independent scratch proof target')
 size=sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file());need(shutil.disk_usage(target.parent).free>=size+128*1024**2,'disk guard')
 target.mkdir();copy=target/'project';shutil.copytree(BASE,copy,copy_function=shutil.copy2)
 need(rows(copy,'full')==full,'exact independent proof base')
 for p in BASE.rglob('*'):
  if p.is_file():
   q=copy/p.relative_to(BASE);need((p.stat().st_dev,p.stat().st_ino)!=(q.stat().st_dev,q.stat().st_ino),'no source hardlinks')
 fixture=HERE/'native/proof_r74_native_combined.gd';shutil.copy2(fixture,copy/fixture.name)
 cfg=copy/'export_presets.cfg';data=cfg.read_bytes();marker=b'proof_r62_native_lease.gd.uid"';need(data.count(marker)==1,'exact proof-only exclude anchor');data=data.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r74_native_combined.gd,proof_r74_native_combined.gd.uid"');cfg.write_bytes(data)
 expected={**full,fixture.name:FIXTURE_SHA,'export_presets.cfg':bsha(data)}
 need(rows(copy,'full')==expected and rows(copy,'import')==imports and rows(BASE,'full')==full and manifest(rows(OLD,'full'))==OLD_FULL,'exact fixture-only changes, both source trees unchanged')
 for name in ('data','cache','config'):(target/name).mkdir()
 r={'schema':'vc-r74-native-product-proof-target/1','source_receipt_sha256':PINS[R74/'source-receipt.json'],'source':SOURCE,'imports':IMPORTS,'source_full_tree':manifest(full),'proof_full_tree':manifest(expected),'proof_fixture_sha256':FIXTURE_SHA,'proof_fixture_export_excluded':True,'proof_copy_not_export_candidate':True,'actual_native_run':False,'actual_gpu':False,'browser':False,'screenshot':False,'project':str(copy)}
 write(target/'proof-target-receipt.json',r);return {**r,'proof_target_receipt_sha256':sha(target/'proof-target-receipt.json')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--proof-target',type=Path);a=p.parse_args()
 if a.proof_target:r=prepare(a.proof_target)
 else:
  s,i,f,raw=audit();r={'audit_pass':True,'source':manifest(s),'imports':manifest(i),'full_tree':manifest(f),'actual_native_run':False,'actual_export':False}
 print(json.dumps(r,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
