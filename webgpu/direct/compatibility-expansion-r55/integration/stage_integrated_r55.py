#!/usr/bin/env python3
"""Prepare one additive R55 private candidate from the exact frozen R54 tree.

No browser, native export, network, publishing, or remote repository operation.
Default only validates pinned inputs and composes in memory. To stage, parent
must supply --stage and a finalized recipe containing the exact desired lanes.
"""
from __future__ import annotations
from pathlib import Path, PurePosixPath
import argparse, hashlib, importlib.util, json, os, posixpath, re, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
BASE = Path('/tmp/vc-r54-parallel-private')
BASE_MANIFEST = Path('/tmp/vc-r38-exact-stage/manifest.json')
BASE_MANIFEST_SHA = '93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e'
R54_RECEIPT = 'parallel-hq-stage-receipt-r54.json'
R54_SHA = 'e363a809d6cdd3de946a56c4abd798c94cb8f07a9a4a7f2962258a26341a8121'
R54_PRIOR = '204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5'
R54_ROUTE = 'frontier-six-r54-parallel-hq-pilot.html'
R54_SCENE = 'runtime/compatibility-parallel-scene-r54-hq.mjs'
R54_HOST = 'runtime/compatibility-parallel-host-r54-hq.mjs'
R54_BOOT = 'runtime/boot_verified_parallel_r54_hq.mjs'
ROUTE = 'frontier-six-r55-parallel-visual-pilot.html'
SCENE = 'runtime/compatibility-parallel-scene-r55-visual.mjs'
HOST = 'runtime/compatibility-parallel-host-r55-visual.mjs'
BOOT = 'runtime/boot_verified_parallel_r55_visual.mjs'
RECEIPT = 'parallel-visual-stage-receipt-r55.json'
NATIVE_MANIFEST_PATH = 'parallel-pilot-manifest-r46.json'
NATIVE_MANIFEST = '2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3'
NATIVE_PACK = {'bytes':58390640,'path':'frontier-six-r46-parallel-76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b.pck','sha256':'76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'}
PRIOR_RECEIPTS = [
 ('r39-six-stage-vc-r39-six-preview.json','0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90',False),
 ('r40-six-stage-vc-r40-six-preview.json','1156d5e83bfb3c04b22c7e3394844855e7a848c4ad2a1f5a1e17418ecec0d679',False),
 ('r41-six-stage-vc-r41-six-preview.json','d790865fbb542a6f5ef6f5f0b2ae74e008843d6fd3927f18891c40c104aba19a',False),
 ('r42-six-stage-vc-r42-six-preview.json','821d4ed9e7669712e878cdcaf66aa6cc9cb7770708e14df9b4679d47ca9fe06f',False),
 ('r43-six-stage-vc-r43-six-preview.json','33a17be73a4b3f3b2d4065d6d97fb7de2321b96d8db287d296d6172899e97986',False),
 ('r44-six-stage-vc-r44-six-preview.json','955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09',False),
 ('r45-six-stage-vc-r45-six-preview.json','7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935',False),
 ('parallel-pilot-stage-receipt.json','5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b',True),
 ('parallel-art-stage-receipt-r47.json','511499e2ca2de2eb30d677e19ac1ab152e503f29b40c3e0b98572f9b929fe92f',True),
 ('parallel-full-stage-receipt-r48.json',R54_PRIOR,True),
 (R54_RECEIPT,R54_SHA,True),
]
TARGETS={'scene':(R54_SCENE,SCENE),'host':(R54_HOST,HOST),'boot':(R54_BOOT,BOOT),'route':(R54_ROUTE,ROUTE)}
KNOWN_LANES={'character-art','woodland-hd','contact-lighting','building-family','mobile-hud'}

def require(ok, reason):
 if not ok: raise ValueError(reason)

def rel(name):
 p=PurePosixPath(name)
 require(name and not p.is_absolute() and '\\' not in name and p.as_posix()==name and all(x not in ('.','..') for x in p.parts), 'unsafe relative path '+str(name))
 return name

def rec(path):
 path=Path(path); require(path.is_file() and not path.is_symlink(),'expected regular source '+str(path))
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return {'bytes':path.stat().st_size,'sha256':h.hexdigest()}

def sha_bytes(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def claim(path, expected):
 actual=rec(path)
 require(actual['sha256']==expected if isinstance(expected,str) else actual==expected,'pinned byte identity '+str(path))
 return actual

def merge_new(dst,new):
 for n,r in new.items():rel(n);require(n not in dst,'overlap in prior complete inventory '+n)
 dst.update(new)

def exact_inventory(base,manifest,receipt_dir,rehash=True):
 claim(manifest,BASE_MANIFEST_SHA)
 pins=json.loads(manifest.read_text())['files']
 for name,sha,inside in PRIOR_RECEIPTS:
  p=(base if inside else receipt_dir)/name;claim(p,sha)
  receipt=json.loads(p.read_text());merge_new(pins,receipt['added'])
  if inside:merge_new(pins,{name:rec(p)})
 last=json.loads((base/R54_RECEIPT).read_text())
 require(last['schema']=='vc-r54-private-parallel-integrated-hd-stage/1' and last['route']==R54_ROUTE and last['private'] is True and last['public'] is False and last['native_identity_unchanged'] is True and last['native_pack']==NATIVE_PACK and last['native_manifest_sha256']==NATIVE_MANIFEST and last['prior_stage_sha256']==R54_PRIOR and last['base_manifest_sha256']==BASE_MANIFEST_SHA,'exact R54 stage semantic identity')
 require(len(pins)==last['inherited_file_count']+len(last['added'])+1==1628,'exact R54 file count')
 files={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file() or p.is_symlink()}
 require(files==set(pins),'exact closed inherited R54 paths')
 claim(base/NATIVE_MANIFEST_PATH,NATIVE_MANIFEST)
 claim(base/NATIVE_PACK['path'],{'bytes':NATIVE_PACK['bytes'],'sha256':NATIVE_PACK['sha256']})
 if rehash:
  for n,r in pins.items():claim(base/n,r)
 return pins

def once(s,a,b):
 require(s.count(a)==1,'exact single new-route anchor '+a[:150])
 return s.replace(a,b,1)

def lane_source(lane,name):
 root=Path('/tmp/vc-r55-prep')/lane
 p=root/rel(name)
 require(p.resolve().is_relative_to(root.resolve()),'lane path escape '+str(p))
 return p

def open_recipe(p,stage=False):
 d=json.loads(p.read_text())
 require(d.get('schema')=='vc-r55-visual-composition-recipe/1' and d.get('base_stage_sha256')==R54_SHA and isinstance(d.get('lanes'),list),'recipe schema/base')
 if stage:require(d.get('finalized') is True,'stage requires explicit finalized root-selected lane recipe')
 names=[l['name'] for l in d['lanes']]
 require(len(names)==len(set(names)) and set(names)<=KNOWN_LANES and 'character-art' in names,'unique known visual lanes, character required')
 return d

def setup_recipe_sources(recipe):
 ledger={};copies={}
 for l in recipe['lanes']:
  name=l['name'];pins=l['pins'];require(isinstance(pins,dict) and len(pins)>0,'lane pins '+name)
  ledger[name]={'pins':{n:claim(lane_source(name,n),h) for n,h in pins.items()},'transforms':l.get('transforms',[]),'aux_transforms':l.get('aux_transforms',[]),'add_files':l.get('add_files',{}),'visual_assets':l.get('visual_assets',[])}
  for dst,src in l.get('add_files',{}).items():
   rel(dst);rel(src)
   require(dst.startswith(('runtime/','assets/')) and dst not in (SCENE,HOST,BOOT,ROUTE,RECEIPT) and src in pins and dst not in copies,'lane destination collision/unpinned source '+dst)
   copies[dst]=(lane_source(name,src),ledger[name]['pins'][src])
  for v in l.get('visual_assets',[]):
   dst=v['destination'];require(dst in l.get('add_files',{}) and dst.startswith('assets/'),'visual receipt must bind exact addition '+dst)
   src=l['add_files'][dst];require(v.get('sha256')==ledger[name]['pins'][src]['sha256'] and v.get('bytes')==ledger[name]['pins'][src]['bytes'],'visual source digest/byte receipt '+dst)
   if 'dimensions' in v:
    from PIL import Image
    with Image.open(lane_source(name,src)) as im:require(list(im.size)==v['dimensions'],'actual decoded dimensions '+dst)
  for t in l.get('transforms',[]):
   require(t['file'] in pins and t.get('target') in TARGETS and t['function'].isidentifier(),'unqualified source transform '+name)
  for t in l.get('aux_transforms',[]):
   require(t['file'] in pins and t['destination'].startswith('runtime/') and t['destination'].endswith('.mjs') and t['function'].isidentifier(),'unqualified auxiliary module transform '+name)
 return ledger,copies

def run_transform(name,t,i,text):
 source=lane_source(name,t['file'])
 spec=importlib.util.spec_from_file_location('r55_'+name.replace('-','_')+'_'+str(i),source)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 changed=getattr(m,t['function'])(text)
 require(isinstance(changed,str) and changed!=text,'transform must change exact target '+name+':'+str(t))
 return changed

def compose(base,recipe,copies):
 texts={k:(base/old).read_text() for k,(old,new) in TARGETS.items()}
 for lane in recipe['lanes']:
  for i,t in enumerate(lane.get('transforms',[])):
   texts[t['target']]=run_transform(lane['name'],t,i,texts[t['target']])
 # New route names are applied after transforms against the frozen R54 anchors.
 texts['host']=once(texts['host'],"import('./compatibility-parallel-scene-r54-hq.mjs')","import('./compatibility-parallel-scene-r55-visual.mjs')")
 texts['boot']=once(texts['boot'],"from './compatibility-parallel-host-r54-hq.mjs'","from './compatibility-parallel-host-r55-visual.mjs'")
 texts['route']=once(texts['route'],"import('./runtime/boot_verified_parallel_r54_hq.mjs')","import('./runtime/boot_verified_parallel_r55_visual.mjs')")
 texts['route']=once(texts['route'],'Parallel Fronts R54 High Fidelity Private Pilot','Parallel Fronts R55 Visual Private Pilot')
 require(texts['scene'].count('actualR55WorkerLinen:r55WorkerLinen.read()')==1 and texts['scene'].count('actualR55WorkerLinen:workerLinenProof')==1 and texts['scene'].count('actualR54HdGround:readHDGround()')==1 and texts['scene'].count('actualR54HardwareLighting:r54Quality.readAfterDraw()')==1,'retain exact R54 HD and new worker witness anchors')
 require(NATIVE_PACK['path'] in texts['route'],'new HTML native pack identity retained')
 out={TARGETS[k][1]:s.encode('utf-8') for k,s in texts.items()}
 # Auxiliary modules from one new lane may be composably wired to another
 # new lane only (e.g. contact -> exact woodland litter pigment). The exact
 # original source pins remain in the ledger; no inherited modules can be
 # transformed or replaced by this mechanism.
 copies=dict(copies)
 for lane in recipe['lanes']:
  for i,t in enumerate(lane.get('aux_transforms',[])):
   n=t['destination']
   require(n in copies or n in out and n not in {TARGETS[k][1] for k in TARGETS},'aux transform target must be a new pinned lane module '+n)
   old=out[n] if n in out else copies.pop(n)[0].read_bytes()
   out[n]=run_transform(lane['name'],t,'aux'+str(i),old.decode('utf-8')).encode('utf-8')
 return out,copies

def check_js_bytes(b):
 p=subprocess.run(['node','--input-type=module','--check'],input=b,capture_output=True)
 require(p.returncode==0,'source syntax '+p.stderr.decode('utf-8','replace')[:800])

def verify_relative_imports(texts,copies,all_paths):
 # Covers static and literal dynamic local relative JS imports in new modules
 # and route. Exact inherited bytes already verified; no transitive rewrite.
 rx=re.compile(r"""(?:\bfrom\s+|\bimport\s*\(\s*|\bimport\s+)["'](\.{1,2}/[^"']+)["']""")
 edges=[]
 for name,body in list(texts.items())+[(n,p.read_bytes()) for n,(p,r) in copies.items() if n.endswith('.mjs')]:
  if not name.endswith(('.mjs','.html')):continue
  for ref in rx.findall(body.decode('utf-8')):
   require(not any(x in ref for x in ('?','#','\\')),'unexpected relative import URL syntax '+ref)
   resolved=posixpath.normpath(posixpath.join(posixpath.dirname(name),ref))
   require(resolved in all_paths,'missing exact local import '+name+' -> '+resolved)
   edges.append([name,resolved])
 return sorted(set(tuple(e) for e in edges))

def build_plan(base,recipe,manifest,receipt_dir):
 pins=exact_inventory(base,manifest,receipt_dir)
 ledger,copies=setup_recipe_sources(recipe)
 texts,copies=compose(base,recipe,copies)
 for n,b in texts.items():
  if n.endswith('.mjs'):check_js_bytes(b)
 for n,(p,r) in copies.items():
  if n.endswith('.mjs'):check_js_bytes(p.read_bytes())
 adds={n:sha_bytes(b) for n,b in texts.items()};merge_new(adds,{n:r for n,(_,r) in copies.items()})
 require(not set(adds)&set(pins) and RECEIPT not in adds and RECEIPT not in pins,'old stage paths must remain exact')
 edges=verify_relative_imports(texts,copies,set(pins)|set(adds))
 return pins,ledger,copies,texts,adds,edges

def stage(base,out,pins,ledger,copies,texts,adds,recipe,pin,edges):
 require(not out.exists() and not out.is_symlink() and not out.resolve().is_relative_to(base.resolve()) and not base.resolve().is_relative_to(out.resolve()),'fresh independent new candidate only')
 require(recipe.get('finalized') is True,'explicit finalized source lanes required')
 out.parent.mkdir(parents=True,exist_ok=True)
 tmp=Path(tempfile.mkdtemp(prefix=out.name+'-incomplete-',dir=out.parent))
 try:
  for n in pins:
   p=tmp/n;p.parent.mkdir(parents=True,exist_ok=True);os.link(base/n,p)
  for n,b in texts.items():
   p=tmp/n;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:f.write(b)
  for n,(src,r) in copies.items():
   p=tmp/n;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as o,src.open('rb') as i:shutil.copyfileobj(i,o)
   claim(p,r)
  allfiles={**pins,**adds}
  for n,r in allfiles.items():
   claim(tmp/n,r)
   if n in pins:require((tmp/n).stat().st_ino==(base/n).stat().st_ino and (tmp/n).stat().st_dev==(base/n).stat().st_dev,'exact inherited hardlink '+n)
  require({p.relative_to(tmp).as_posix() for p in tmp.rglob('*') if p.is_file() or p.is_symlink()}==set(allfiles),'closed final stage inventory')
  parent=json.loads((base/R54_RECEIPT).read_text())
  visual_assets=[v for l in ledger.values() for v in l['visual_assets']]
  receipt={'schema':'vc-r55-private-parallel-visual-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'route':ROUTE,'native_pack':NATIVE_PACK,'native_manifest_sha256':NATIVE_MANIFEST,'native_identity_unchanged':True,'prior_stage_sha256':R54_SHA,'base_manifest_sha256':BASE_MANIFEST_SHA,'inherited_file_count':len(pins),'inherited_hardlink_verified':True,'added':adds,'source_ledger':ledger,'inherited_r54_hd_source_manifest_sha256':parent['hd_source_manifest_sha256'],'inherited_r54_hd_assets':parent['hd_assets'],'inherited_r54_hd_transfer_bytes':parent['hd_transfer_bytes'],'new_visual_assets':visual_assets,'new_visual_asset_transfer_bytes':sum(v['bytes'] for v in visual_assets),'composition_recipe_sha256':pin,'relative_local_import_edges':edges,'lanes':[l['name'] for l in recipe['lanes']],'premise':'Exact additive source bytes and source-verified private stage only. No actual browser, gameplay, screenshot, mobile performance, native export, deployment or public change. Existing R54 HD and actual native map authority unchanged; all new visual features require actual current frame witnesses.'}
  with (tmp/RECEIPT).open('x',encoding='utf-8') as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')
  require(not out.exists() and not out.is_symlink(),'stage destination appeared during preparation')
  os.rename(tmp,out)
  return receipt
 except BaseException:
  shutil.rmtree(tmp,ignore_errors=True) # only our own private temporary tree
  raise

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--base',type=Path,default=BASE);p.add_argument('--out',type=Path,default=Path('/tmp/vc-r55-parallel-private'))
 p.add_argument('--manifest',type=Path,default=BASE_MANIFEST);p.add_argument('--receipt-dir',type=Path,default=Path('/tmp'))
 p.add_argument('--recipe',type=Path,default=HERE/'draft-character-recipe.json')
 p.add_argument('--stage',action='store_true',help='requires finalized root-selected recipe; omitted means in-memory dry source plan only')
 a=p.parse_args();recipe=open_recipe(a.recipe,a.stage);pin=rec(a.recipe)['sha256'];pins,ledger,copies,texts,adds,edges=build_plan(a.base,recipe,a.manifest,a.receipt_dir)
 result=stage(a.base,a.out,pins,ledger,copies,texts,adds,recipe,pin,edges) if a.stage else {'schema':'vc-r55-private-stage-dry-plan/1','base_stage_sha256':R54_SHA,'recipe_sha256':pin,'inherited_file_count':len(pins),'base_rehash':True,'new_route':ROUTE,'added':adds,'source_ledger':ledger,'all_new_module_syntax_passed':True,'relative_local_import_edges':edges,'stage_created':False,'browser':False,'public':False}
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
