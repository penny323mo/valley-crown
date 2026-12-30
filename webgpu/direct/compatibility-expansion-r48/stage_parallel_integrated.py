#!/usr/bin/env python3
"""Pure exact additive R48 private parallel HUD+masonry route; old native pack unchanged."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,importlib.util
PINS={
 "manifest.json":"93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e",
 "r39-six-stage-vc-r39-six-preview.json":"0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90",
 "r40-six-stage-vc-r40-six-preview.json":"1156d5e83bfb3c04b22c7e3394844855e7a848c4ad2a1f5a1e17418ecec0d679",
 "r41-six-stage-vc-r41-six-preview.json":"d790865fbb542a6f5ef6f5f0b2ae74e008843d6fd3927f18891c40c104aba19a",
 "r42-six-stage-vc-r42-six-preview.json":"821d4ed9e7669712e878cdcaf66aa6cc9cb7770708e14df9b4679d47ca9fe06f",
 "r43-six-stage-vc-r43-six-preview.json":"33a17be73a4b3f3b2d4065d6d97fb7de2321b96d8db287d296d6172899e97986",
 "r44-six-stage-vc-r44-six-preview.json":"955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09",
 "r45-six-stage-vc-r45-six-preview.json":"7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935",
 "parallel-pilot-stage-receipt.json":"5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b",
 "parallel-art-stage-receipt-r47.json":"511499e2ca2de2eb30d677e19ac1ab152e503f29b40c3e0b98572f9b929fe92f"}
HUD='045f5184412a805cdeaa0df57f6b72312ca395e0c9740dcd93ff75a4823b11b8'
STONE='e773da1e0a4c76458d8a813a345c38c6e63bdb16f5748bc4e45a71a14a817ed1'
STONE_APPLY='e4b198e1d26533c91c81459e377b1108f4d2f6010d200cbd5bbd6e11f80cb65e'
def rec(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'bytes':Path(p).stat().st_size,'sha256':h.hexdigest()}
def br(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def claim(p,d):
 if rec(p)['sha256']!=d:raise ValueError('exact pin mismatch '+str(p))
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('exact integrated anchor '+a)
 return s.replace(a,b,1)
def stage(base,manifest,receipt_dir,hud,stone,native,out):
 base,manifest,receipt_dir,hud,stone,native,out=map(Path,(base,manifest,receipt_dir,hud,stone,native,out))
 if out.exists() or out.resolve().is_relative_to(base.resolve()):raise ValueError('new candidate only')
 claim(manifest,PINS[manifest.name]);pins=json.loads(manifest.read_text())['files']
 for n in list(PINS)[1:-2]:
  p=receipt_dir/n;claim(p,PINS[n]);a=json.loads(p.read_text())['added'];assert not set(pins)&set(a);pins.update(a)
 for n in list(PINS)[-2:]:
  p=base/n;claim(p,PINS[n]);r=json.loads(p.read_text());a=r['added'];assert not set(pins)&set(a);pins.update(a);pins[n]=rec(p)
 if set(pins)!={f.relative_to(base).as_posix() for f in base.rglob('*') if f.is_file()}:raise ValueError('original complete file closure')
 for n,r in pins.items():
  if rec(base/n)!=r:raise ValueError('base byte mismatch '+n)
 hs=hud/'detached/compose-receipt.json';ss=stone/'detached/compose-receipt.json'
 claim(hs,HUD);claim(ss,STONE);h=json.loads(hs.read_text());s=json.loads(ss.read_text())
 assert h['prior_stage_sha256']==s['prior_stage_sha256']==PINS['parallel-art-stage-receipt-r47.json'] and h['native_pack_unchanged']['sha256']==s['native_pack_sha256'] and h['native_manifest_sha256']==s['native_manifest_sha256']
 for lane,receipt in [(hud,h),(stone,s)]:
  for n,row in receipt['new_files'].items():
   if rec(lane/'detached'/n)!=row:raise ValueError('detached source mismatch')
 paths={}
 for n in ['runtime/compatibility-parallel-command-hud-r48.mjs','runtime/compatibility-parallel-interaction-r48.mjs']:
  paths[n]=(hud/'detached'/n).read_bytes()
 for n in ['runtime/compatibility-parallel-scene-r48-masonry.mjs','runtime/compatibility-parallel-keep-masonry-r48.mjs']:
  paths[n]=(stone/'detached'/n).read_bytes()
 htext=(hud/'detached/runtime/compatibility-parallel-host-r48-hud.mjs').read_text()
 htext=once(htext,"import('./compatibility-parallel-scene-r47-art.mjs')","import('./compatibility-parallel-scene-r48-masonry.mjs')")
 paths['runtime/compatibility-parallel-host-r48-full.mjs']=htext.encode()
 boot=(hud/'detached/runtime/boot_verified_parallel_r48_hud.mjs').read_text()
 boot=once(boot,"from './compatibility-parallel-host-r48-hud.mjs'","from './compatibility-parallel-host-r48-full.mjs'")
 paths['runtime/boot_verified_parallel_r48_full.mjs']=boot.encode()
 html=(hud/'detached/frontier-six-r48-parallel-hud-pilot.html').read_text()
 html=once(html,"import('./runtime/boot_verified_parallel_r48_hud.mjs')","import('./runtime/boot_verified_parallel_r48_full.mjs')")
 html=once(html,'Parallel Fronts R48 Tactical HUD','Parallel Fronts R48 Tactical Masonry Pilot')
 route='frontier-six-r48-parallel-full-pilot.html';paths[route]=html.encode()
 adds={n:br(b) for n,b in paths.items()}
 for row in s['required_new_assets']:adds[row['path']]={k:row[k] for k in ('bytes','sha256')}
 assert not set(pins)&set(adds)
 claim(stone/'apply.py',STONE_APPLY)
 spec=importlib.util.spec_from_file_location('stone_exact',stone/'apply.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 out.mkdir(parents=True)
 for n in pins:
  d=out/n;d.parent.mkdir(parents=True,exist_ok=True);os.link(base/n,d)
 for n,b in paths.items():
  d=out/n;d.parent.mkdir(parents=True,exist_ok=True)
  with d.open('xb') as f:f.write(b)
 mod.stage_assets(base,out,native)
 for n,row in {**pins,**adds}.items():
  if rec(out/n)!=row:raise ValueError('candidate stage byte mismatch '+n)
 if (set(pins)|set(adds))!={f.relative_to(out).as_posix() for f in out.rglob('*') if f.is_file()}:raise ValueError('new stage closure')
 r={'schema':'vc-r48-private-parallel-integrated-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'route':route,'native_pack':h['native_pack_unchanged'],'native_manifest_sha256':s['native_manifest_sha256'],'native_identity_unchanged':True,'prior_stage_sha256':PINS['parallel-art-stage-receipt-r47.json'],'hud_compose_sha256':HUD,'masonry_compose_sha256':STONE,'inherited_file_count':len(pins),'added':adds}
 (out/'parallel-full-stage-receipt-r48.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps(r,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['base','manifest','receipt_dir','hud','stone','native','out']:p.add_argument(n,type=Path)
 stage(**vars(p.parse_args()))
