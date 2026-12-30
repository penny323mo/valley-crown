#!/usr/bin/env python3
"""Stage additive private R47 parallel presentation route; exact old main pack and paths retained."""
import argparse,hashlib,json,os,shutil
from pathlib import Path
PINS={
 "manifest.json":"93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e",
 "r39-six-stage-vc-r39-six-preview.json":"0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90",
 "r40-six-stage-vc-r40-six-preview.json":"1156d5e83bfb3c04b22c7e3394844855e7a848c4ad2a1f5a1e17418ecec0d679",
 "r41-six-stage-vc-r41-six-preview.json":"d790865fbb542a6f5ef6f5f0b2ae74e008843d6fd3927f18891c40c104aba19a",
 "r42-six-stage-vc-r42-six-preview.json":"821d4ed9e7669712e878cdcaf66aa6cc9cb7770708e14df9b4679d47ca9fe06f",
 "r43-six-stage-vc-r43-six-preview.json":"33a17be73a4b3f3b2d4065d6d97fb7de2321b96d8db287d296d6172899e97986",
 "r44-six-stage-vc-r44-six-preview.json":"955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09",
 "r45-six-stage-vc-r45-six-preview.json":"7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935",
 "parallel-pilot-stage-receipt.json":"5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b"
}
COMPOSE="97f45ca46e52add799ea493dc1f288976d2ee9f5bf881d8d35a9e8e422064d0f"
def rec(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def checked(p):
 if rec(p)['sha256']!=PINS[p.name]:raise ValueError('lineage mismatch '+p.name)
 return json.loads(p.read_text())
def stage(base,manifest,receipt_dir,detached,ore,helm,out):
 base,manifest,receipt_dir,detached,ore,helm,out=map(Path,(base,manifest,receipt_dir,detached,ore,helm,out))
 if out.exists() or out.resolve().is_relative_to(base.resolve()):raise ValueError('fresh isolated stage required')
 pins=checked(manifest)['files']
 for n in list(PINS)[1:-1]:
  add=checked(receipt_dir/n)['added']
  if set(pins)&set(add):raise ValueError('lineage duplicate')
  pins.update(add)
 prior=base/'parallel-pilot-stage-receipt.json';old=checked(prior)
 if set(pins)&set(old['added']):raise ValueError('prior pilot path collision')
 pins.update(old['added'])
 pins[prior.name]=rec(prior)
 if set(pins)!={f.relative_to(base).as_posix() for f in base.rglob('*') if f.is_file()}:raise ValueError('exact base closure mismatch')
 for f,row in pins.items():
  if rec(base/f)!=row:raise ValueError('base mismatch '+f)
 comp=detached/'compose-receipt.json'
 if rec(comp)['sha256']!=COMPOSE:raise ValueError('exact detached composition receipt')
 d=json.loads(comp.read_text())
 if d['prior_stage_sha256']!=PINS[prior.name] or d['native_pack_sha256']!=old['pack']['sha256'] or d['native_manifest_sha256']!=old['manifest_sha256'] or d['old_route_unchanged'] is not True:raise ValueError('not same native identity')
 added=d['new_files'].copy()
 if len(added)!=9:raise ValueError('nine exact presentation additions required')
 for n,row in added.items():
  if rec(detached/n)!=row:raise ValueError('presentation mismatch '+n)
 sources={d['required_new_assets'][0]['path']:ore,d['required_new_assets'][1]['path']:helm}
 for row in d['required_new_assets']:
  q=sources[row['path']]
  if rec(q)!={k:v for k,v in row.items() if k!='path'}:raise ValueError('exact licensed donor asset')
  added[row['path']]=rec(q)
 if set(added)&set(pins):raise ValueError('additive only')
 out.mkdir(parents=True)
 for n in pins:
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True);os.link(base/n,q)
 for n in added:
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(sources.get(n,detached/n),q)
 for n,row in {**pins,**added}.items():
  if rec(out/n)!=row:raise ValueError('stage closure mismatch '+n)
 if set(pins)|set(added)!={f.relative_to(out).as_posix() for f in out.rglob('*') if f.is_file()}:raise ValueError('unexpected staged additions')
 result={'schema':'vc-r47-private-parallel-art-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'prior_stage_sha256':PINS[prior.name],'compose_sha256':COMPOSE,'native_pack':old['pack'],'native_manifest_sha256':old['manifest_sha256'],'route':d['route'],'inherited_file_count':len(pins),'added':added,'prior_routes_exact':True}
 receipt=out/'parallel-art-stage-receipt-r47.json';receipt.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['base','manifest','receipt_dir','detached','ore','helm','out']:p.add_argument(n,type=Path)
 a=p.parse_args();stage(**vars(a))
