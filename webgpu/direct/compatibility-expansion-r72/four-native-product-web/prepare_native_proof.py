#!/usr/bin/env python3
"""Prepare independent R72 native state proof copy only; no Godot execution."""
from pathlib import Path
import argparse,json,shutil,sys
import materialize as m
HERE=Path(__file__).resolve().parent
SOURCE=Path('/workspace/scratch/539b1a9434de/vc-r72-four-native-product-source')
SOURCE_SHA='2a6f041c4ec93d55bc5de6188aab62e509229e4b2afed36d39086790ae968a76'
FULL=[2428,'376092d24a4b21beee73aa86ba11ea21a9c264734132eef60af30fd7894b22d5']
def main():
 ap=argparse.ArgumentParser();ap.add_argument('target',type=Path);a=ap.parse_args()
 old,imports,base_full,expected,raw=m.audit()
 p=SOURCE/'project';r=json.loads((SOURCE/'target-receipt.json').read_text())
 m.need(m.sha(SOURCE/'target-receipt.json')==SOURCE_SHA and m.rows(p)==expected and m.rows(p,'import')==imports and m.manifest(m.rows(p,'full'))==FULL and r['proof_fixture_present'] is False,'exact independent R72 combined source')
 target=a.target.absolute();m.need(not target.exists() and target.parent.is_dir() and not target.resolve().is_relative_to(SOURCE.resolve()) and str(target.resolve()).startswith('/workspace/scratch/'),'fresh independent proof target')
 size=sum(q.stat().st_size for q in p.rglob('*') if q.is_file());m.need(shutil.disk_usage(target.parent).free>=size+128*1024**2,'disk guard')
 target.mkdir();copy=target/'project';shutil.copytree(p,copy,copy_function=shutil.copy2)
 full=m.rows(p,'full');m.need(m.rows(copy,'full')==full,'exact independent copy')
 for q in p.rglob('*'):
  if q.is_file():
   x=copy/q.relative_to(p);m.need((q.stat().st_dev,q.stat().st_ino)!=(x.stat().st_dev,x.stat().st_ino),'no source hardlinks')
 fixture=HERE/'native/proof_r72_native_combined.gd';m.need(m.sha(fixture)==m.FIXTURE,'exact proof-only fixture')
 shutil.copy2(fixture,copy/fixture.name)
 cfg=copy/'export_presets.cfg';data=cfg.read_bytes();marker=b'proof_r62_native_lease.gd.uid"';m.need(data.count(marker)==1,'exact proof-only export fence anchor')
 data=data.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r72_native_combined.gd,proof_r72_native_combined.gd.uid"');cfg.write_bytes(data)
 expected_full={**full,fixture.name:m.FIXTURE,'export_presets.cfg':m.bsha(data)}
 m.need(m.rows(copy,'full')==expected_full and m.rows(copy,'import')==imports and m.rows(p,'full')==full and m.rows(m.BASE,'full')==base_full,'exact proof-only overlay and both source trees unchanged')
 for name in ('data','cache','config'):(target/name).mkdir()
 proof={'schema':'vc-r72-combined-native-proof-target/1','actual_native_run':False,'actual_gpu':False,'browser':False,'screenshot':False,'source_receipt_sha256':SOURCE_SHA,'source':m.manifest(expected),'imports':m.IMPORTS,'proof_full_tree':m.manifest(expected_full),'proof_fixture_sha256':m.FIXTURE,'proof_fixture_export_excluded':True,'proof_copy_not_export_candidate':True,'project':str(copy)}
 m.write(target/'proof-target-receipt.json',proof)
 print(json.dumps({**proof,'proof_target_receipt_sha256':m.sha(target/'proof-target-receipt.json')},indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
