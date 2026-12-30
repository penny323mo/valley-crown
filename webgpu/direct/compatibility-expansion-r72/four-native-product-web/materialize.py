#!/usr/bin/env python3
"""Read-only exact combined R70 audit or independent readback-only overlay.
No Godot, export, browser or deployment."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
HERE=Path(__file__).resolve().parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r70-four-native-hd-hud-source/project')
HUD=Path('/tmp/vc-r70-prep/native-battle-hud-layout')
HD=Path('/tmp/vc-r70-prep/four-native-hd-art')
PINS={HUD/'source-receipt.json':'9a4650a0cbcd68d922130c2785e36fbd9c07831fb1ce348481cc0968acbde7b6',HUD/'combined-source-files.json':'b64867b9182f9081761875d588a9a4ff07ba13191d1c35c2fdb9c5f19479596d',HUD/'combined-import-files.json':'4e8c49b905e52677da0b58bf550b3182b013c4d2b07824eb0dbb94d5ab4adbd3',HUD/'check-only.log':'a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da',HD/'source-receipt.json':'1d7a7c4cde7b6741f52beb784c565433b97112b48e11fd6ded89ed6a85aa9a9e'}
BASE_SOURCE=[1898,'6814ab6ec36b2a4d9ed8237773d8628b2ea1e36d0eaedd6a00d9e6b14dc1afab']
IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
READBACK='a12883640b4aad10711c40795f9c92912ed7bd18b5729a6deb826e62f37ab58a'
FIXTURE='69489afdaeb5f48ee8cde79a6c2f52a0b81184762b33125c8c013b64b6bfcf70'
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
 for p,h in PINS.items():need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact R70 pin '+str(p))
 hs=json.loads((HUD/'source-receipt.json').read_text());a=json.loads((HD/'source-receipt.json').read_text())
 need(hs['check_only']['actual_process_exit']==0 and hs['check_only']['not_runtime'] is True and not hs['native_game_runtime'] and hs['native_title_identical'] and a['actual_native_binding'] is False and a['raw_assets']==5,'actual combined check-only and raw HD assets, not runtime proof')
 src=rows(BASE);imports=rows(BASE,'import');full=rows(BASE,'full')
 need(src==json.loads((HUD/'combined-source-files.json').read_text()) and imports==json.loads((HUD/'combined-import-files.json').read_text()) and manifest(src)==BASE_SOURCE and manifest(imports)==IMPORTS,'exact actual final combined source/import closure')
 need(src['frontier_r51_spacing_view.gd']=='3bda76250089461bb8142fb35df99781b41945836fa1f96dc97ab22325c03123' and src['frontier_r69_startup_transition_bridge.gd']=='c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92','exact final combined view and R69 freeze bridge')
 view=HERE/'native/frontier_r51_spacing_view.gd';proof=HERE/'native/proof_r72_native_combined.gd'
 need(sha(view)==READBACK and sha(proof)==FIXTURE,'exact independent readback and proof-only fixture source')
 raw={n:h for n,h in src.items() if n.startswith('art/native-r70-hd/')}
 need(len(raw)==6 and sum((BASE/n).stat().st_size for n in raw if n.endswith('.bin'))==15166415 and 'art/native-r70-hd/*.bin' in (BASE/'export_presets.cfg').read_text(),'exact raw HD five assets and credits')
 expect={**src,'frontier_r51_spacing_view.gd':READBACK}
 return src,imports,full,expect,raw
def materialize(out):
 src,imports,full,expect,raw=audit();out=out.absolute()
 need(not out.exists() and out.parent.is_dir() and str(out.resolve()).startswith('/workspace/scratch/') and not out.resolve().is_relative_to(BASE.resolve()),'fresh independent scratch source')
 size=sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file());need(shutil.disk_usage(out.parent).free>=size+128*1024**2,'disk guard')
 out.mkdir();p=out/'project';shutil.copytree(BASE,p,copy_function=shutil.copy2)
 need(rows(p,'full')==full,'exact independent combined base')
 for q in BASE.rglob('*'):
  if q.is_file():
   x=p/q.relative_to(BASE);need((q.stat().st_dev,q.stat().st_ino)!=(x.stat().st_dev,x.stat().st_ino),'no source hardlinks')
 shutil.copy2(HERE/'native/frontier_r51_spacing_view.gd',p/'frontier_r51_spacing_view.gd')
 need(rows(p)==expect and rows(p,'import')==imports and rows(BASE,'full')==full,'exact evidence-only overlay and original unchanged')
 r={'schema':'vc-r72-combined-native-product-source/1','source_only':True,'base_source':BASE_SOURCE,'base_combined_receipt_sha256':PINS[HUD/'source-receipt.json'],'source':manifest(expect),'imports':IMPORTS,'full_tree':manifest(rows(p,'full')),'raw_hd_files':raw,'proof_fixture_present':False,'actual_native_run':False,'actual_export':False,'browser':False,'public':False,'project':str(p)}
 write(out/'target-receipt.json',r);return r
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--materialize',type=Path);a=ap.parse_args()
 if a.materialize:r=materialize(a.materialize)
 else:
  src,i,f,e,raw=audit();r={'audit_pass':True,'base':manifest(src),'base_full_tree':manifest(f),'imports':manifest(i),'expected_readback_source':manifest(e),'raw_hd_files':raw,'actual_native_run':False,'actual_export':False}
 print(json.dumps(r,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
