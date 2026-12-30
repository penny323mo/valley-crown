#!/usr/bin/env python3
"""One exact additive private R57 six visual stage. No browser, export or publication."""
from pathlib import Path
import hashlib,importlib.util,json,os,shutil,tempfile,sys
HERE=Path(__file__).resolve().parent
BASE=Path('/tmp/vc-r55-parallel-private'); OUT=Path('/tmp/vc-r57-parallel-private')
PRIOR_SCRIPT=Path('/tmp/vc-r55-prep/integration/stage_integrated_r55.py')
R55_RECEIPT='parallel-visual-stage-receipt-r55.json'
R55_SHA='37b7e5171f283ee1f4c57187070e1c2fb79d6728e6d6cb4d911eeee3c9125fc4'
R55_RAW=Path('/tmp/vc-r55-parallel-visual-smoke/receipt.json')
R55_RAW_SHA='827a3da2ac1c465df3cc1588c497306ed295fb5783883293c1e374ac4d2d5b19'
WOOD=Path('/tmp/vc-r56-prep/woodland-correction'); ROAD=Path('/tmp/vc-r57-prep/road-material')
WOOD_SHA='15961dedca6e4b381b411aa911ada9033ac3656795a0a501e98fda3c3979cddb'
ROAD_SHA='5c5e1264be3ba02ac7cc0de47760e14934dc17a4bc02b018d772a6dca34077f9'
R55_ROUTE='frontier-six-r55-parallel-visual-pilot.html'; R55_SCENE='runtime/compatibility-parallel-scene-r55-visual.mjs'; R55_HOST='runtime/compatibility-parallel-host-r55-visual.mjs'; R55_BOOT='runtime/boot_verified_parallel_r55_visual.mjs'
ROUTE='frontier-six-r57-parallel-corrected-visual-pilot.html'; SCENE='runtime/compatibility-parallel-scene-r57-corrected-visual.mjs'; HOST='runtime/compatibility-parallel-host-r57-corrected-visual.mjs'; BOOT='runtime/boot_verified_parallel_r57_corrected_visual.mjs'; RECEIPT='parallel-corrected-visual-stage-receipt-r57.json'

def mod(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
P=mod('r55_prior',PRIOR_SCRIPT)
require=P.require;claim=P.claim;rec=P.rec;sha_bytes=P.sha_bytes;once=P.once;merge_new=P.merge_new

def lane(root,manifest_sha):
 claim(root/'SHA256SUMS',manifest_sha)
 pins={}
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,n=line.split(maxsplit=1);P.rel(n);pins[n]=claim(root/n,h)
 return pins

def inventory():
 pins=P.exact_inventory(P.BASE,P.BASE_MANIFEST,Path('/tmp'),rehash=False)
 claim(BASE/R55_RECEIPT,R55_SHA);q=json.loads((BASE/R55_RECEIPT).read_text());
 require(q['schema']=='vc-r55-private-parallel-visual-stage/1' and q['route']==R55_ROUTE and q['private'] and not q['public'] and q['native_identity_unchanged'] and q['native_pack']==P.NATIVE_PACK and q['native_manifest_sha256']==P.NATIVE_MANIFEST and q['prior_stage_sha256']==P.R54_SHA,'exact R55 semantic identity')
 merge_new(pins,q['added']);merge_new(pins,{R55_RECEIPT:rec(BASE/R55_RECEIPT)})
 require(len(pins)==q['inherited_file_count']+len(q['added'])+1==1650,'exact R55 file count')
 require({p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file() or p.is_symlink()}==set(pins),'complete exact R55 inventory')
 for n,p in pins.items():claim(BASE/n,p)
 claim(R55_RAW,R55_RAW_SHA);raw=json.loads(R55_RAW.read_text());require(raw.get('native_pass') is True and raw.get('localized_pass') is True and raw.get('whole_scope_qualified') is False,'genuine R55 local evidence, not whole-scene qualified')
 return pins,q

def plan():
 pins,parent=inventory(); w=lane(WOOD,WOOD_SHA);r=lane(ROAD,ROAD_SHA)
 require(json.loads((WOOD/'fixture-result.json').read_text()).get('pass',True),'woodland detached result');require(json.loads((ROAD/'fixture-result.json').read_text()).get('pass',True),'road detached result')
 ws=mod('r56_woodland_apply',WOOD/'apply.py');rs=mod('r57_road_apply',ROAD/'apply.py')
 orig=(BASE/R55_SCENE).read_text(); first=ws.transform_scene(orig);second=rs.transform_scene(first)
 require(first==(WOOD/'detached-scene-r56-corrected.mjs').read_text(),'standalone woodland transform matches frozen lane result')
 require(rs.transform_scene(orig)==(ROAD/'detached-scene-r57-road.mjs').read_text(),'standalone road transform matches frozen lane result')
 require(ws.transform_woodland((BASE/'runtime/compatibility-parallel-woodland-r55.mjs').read_text())==(WOOD/'compatibility-parallel-woodland-corrected-r56.mjs').read_text(),'woodland runtime module exact transform')
 require(rs.transform_ground((BASE/'runtime/parallel-ground-r53.mjs').read_text())==(ROAD/'parallel-ground-r57-photo.mjs').read_text(),'ground module exact transform')
 for marker in ['actualR55WorkerLinen:r55WorkerLinen.read()','actualR55WorkerLinen:workerLinenProof','actualR54HdGround:readHDGround()','actualR54HardwareLighting:r54Quality.readAfterDraw()','actualR56WoodlandCorrection:{profile:','actualR57RoadPhoto:','actualR57RoadFan:']:
  require(second.count(marker)==1,'composed marker '+marker)
 host=once((BASE/R55_HOST).read_text(),"import('./compatibility-parallel-scene-r55-visual.mjs')","import('./compatibility-parallel-scene-r57-corrected-visual.mjs')")
 require(host.count("from './compatibility-parallel-mobile-hud-r55.mjs'")==1,'exact R55 HUD')
 boot=once((BASE/R55_BOOT).read_text(),"from './compatibility-parallel-host-r55-visual.mjs'","from './compatibility-parallel-host-r57-corrected-visual.mjs'")
 html=once((BASE/R55_ROUTE).read_text(),"import('./runtime/boot_verified_parallel_r55_visual.mjs')","import('./runtime/boot_verified_parallel_r57_corrected_visual.mjs')")
 html=once(html,'Parallel Fronts R55 Visual Private Pilot','Parallel Fronts R57 Corrected Visual Private Pilot')
 require(P.NATIVE_PACK['path'] in html,'native pack exact')
 texts={SCENE:second.encode(),HOST:host.encode(),BOOT:boot.encode(),ROUTE:html.encode()}
 copies={}
 for root,p,files in [(WOOD,w,['compatibility-parallel-woodland-corrected-r56.mjs','parallel-woodland-leaf-grade-r56.mjs','leaf-correction-pins-r56.mjs']),(ROAD,r,['parallel-ground-r57-photo.mjs','parallel-road-photo-r57.mjs'])]:
  for n in files:copies['runtime/'+n]=(root/n,p[n])
 for n,b in texts.items():
  if n.endswith('.mjs'):P.check_js_bytes(b)
 for n,(p,x) in copies.items():P.check_js_bytes(p.read_bytes())
 adds={n:sha_bytes(b) for n,b in texts.items()};merge_new(adds,{n:x for n,(_,x) in copies.items()});require(not set(adds)&set(pins) and RECEIPT not in pins and RECEIPT not in adds,'exact inherited route untouched')
 edges=P.verify_relative_imports(texts,copies,set(pins)|set(adds))
 return pins,parent,adds,texts,copies,edges,{'woodland':{'checksum_manifest_sha256':WOOD_SHA,'pins':w},'road':{'checksum_manifest_sha256':ROAD_SHA,'pins':r}}

def main():
 pins,parent,adds,texts,copies,edges,ledger=plan();require(not OUT.exists() and not OUT.is_symlink(),'fresh stage only')
 tmp=Path(tempfile.mkdtemp(prefix=OUT.name+'-incomplete-',dir=OUT.parent))
 try:
  for n in pins:
   p=tmp/n;p.parent.mkdir(parents=True,exist_ok=True);os.link(BASE/n,p)
  for n,b in texts.items():
   p=tmp/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  for n,(src,x) in copies.items():
   p=tmp/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p);claim(p,x)
  allfiles={**pins,**adds}
  for n,x in allfiles.items():
   claim(tmp/n,x)
   if n in pins:require((tmp/n).stat().st_ino==(BASE/n).stat().st_ino and (tmp/n).stat().st_dev==(BASE/n).stat().st_dev,'inherited hardlink '+n)
  require({p.relative_to(tmp).as_posix() for p in tmp.rglob('*') if p.is_file() or p.is_symlink()}==set(allfiles),'closed final paths')
  receipt={'schema':'vc-r57-private-parallel-corrected-visual-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'route':ROUTE,'native_pack':P.NATIVE_PACK,'native_manifest_sha256':P.NATIVE_MANIFEST,'native_identity_unchanged':True,'prior_stage_sha256':R55_SHA,'base_manifest_sha256':P.BASE_MANIFEST_SHA,'actual_prior_r55_receipt_sha256':R55_RAW_SHA,'prior_r55_localized_pass':True,'prior_r55_whole_scope_qualified':False,'inherited_file_count':len(pins),'inherited_hardlink_verified':True,'added':adds,'source_ledger':ledger,'inherited_r54_hd_source_manifest_sha256':parent['inherited_r54_hd_source_manifest_sha256'],'inherited_r54_hd_assets':parent['inherited_r54_hd_assets'],'inherited_r54_hd_transfer_bytes':parent['inherited_r54_hd_transfer_bytes'],'inherited_r55_visual_assets':parent['new_visual_assets'],'inherited_r55_visual_asset_transfer_bytes':parent['new_visual_asset_transfer_bytes'],'new_visual_asset_transfer_bytes':0,'relative_local_import_edges':edges,'source_transforms_match_frozen_standalone':True,'all_new_module_syntax_passed':True,'lanes':['R56 authentic woodland leaf material/alpha correction','R57 exact original 2K grass path photo current-road blend'],'fallback_policy':{'woodland':'strict per-live-row geometry/source-map/leaf correction witness, otherwise original verified green stock; visual improvement unverified','road':'exact full HD photo source and actual constructed nodes required, otherwise explicit inherited R53 meadow-pigment material, no claim corrected visual; GPU compilation untested'},'cache':'Not composed: cache candidate independent to avoid confounding actual art admission. All prior routes untouched.','premise':'Exact private source and byte stage only; no actual browser/gameplay/new screenshot/mobile performance/native export/deployment/public change. Preserve R55 worker linen/HUD, R54 HD assets, original native authority. R56 woodland and R57 path visual improvements require real runtime witness.'}
  with (tmp/RECEIPT).open('x') as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')
  require(not OUT.exists(),'fresh destination');os.rename(tmp,OUT)
  print(json.dumps({'stage':str(OUT),'route':ROUTE,'receipt':RECEIPT,'sha256':rec(OUT/RECEIPT)['sha256'],'inherited':len(pins),'added':len(adds),'edges':len(edges),'scene':adds[SCENE]},indent=2))
 except BaseException:
  shutil.rmtree(tmp,ignore_errors=True);raise
if __name__=='__main__':main()
