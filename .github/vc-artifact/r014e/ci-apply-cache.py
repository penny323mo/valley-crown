#!/usr/bin/env python3
"""Apply only prior exact generated scenes after pristine import+first official export."""
import sys,hashlib,json,zipfile,stat,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
V=Path(sys.argv[1]).resolve();R=Path(sys.argv[2]).resolve()
sys.path.insert(0,str(V));spec=importlib.util.spec_from_file_location('v',V/'verify-build.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
from first_profile import classify_exact_profile
p=v.P;row=v.row
M=D/'exact-scene-cache-manifest.json';Z=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else D/'exact-31-generated-scenes.zip'
assert v.H(M.read_bytes())=='e0be3f8ca92db7f42cb07642d860f159878cdff03822cea21567af92dd601f9f'
m=json.loads(M.read_text());assert row(Z.read_bytes())==m['archive'] and m['source_commit']==p['source_commit'] and m['source_tree']==p['source_tree'] and m['prior_pack']==p['prior_pack']
assert len(m['rows'])==31 and set(m['rows'])==set(p['canonical_scenes'])
project=R/'project';assert (R/'fresh-export.exit').read_text().strip()=='0' and (R/'import.exit').read_text().strip()=='0'
v.verify_source(project)
b,actual=v.read(R/'fresh-official/index.pck');assert len(actual)==1021 and set(actual)==set(p['entries'])
assert all(row(actual[k])==pin for k,pin in p['entries'].items() if k not in m['rows'])
profile=classify_exact_profile(actual,p)[0]
# Each current generated file must already be the first actual official
# exported bytes; no speculative replacement if import/export diverged.
cache=project/'.godot/exported/133200997/file_cache'
assert cache.is_file() and not cache.is_symlink()
cache_before=row(cache.read_bytes());current={}
cache_targets=set()
for line in cache.read_text().splitlines():
 src,md5,stamp,dest=line.split('::')
 assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
 src=src.removeprefix('res://');dest=dest.removeprefix('res://')
 assert src in p['source'] and dest in m['rows'] and dest not in cache_targets
 assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5
 assert str(int((project/src).stat().st_mtime))==stamp
 cache_targets.add(dest)
assert cache_targets=={k for k in m['rows'] if k.startswith('.godot/exported/')}
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None and set(z.namelist())==set(m['rows'])
 for k,r in m['rows'].items():
  f=project/k; assert f.is_file() and not f.is_symlink() and f.read_bytes()==actual[k],k
  b0=z.read(k);assert row(b0)==p['entries'][k]=={key:r[key] for key in ('bytes','sha256')}
  current[k]=row(actual[k])
 # All checks before any write. Generated files only. No source modification.
 for k,r in m['rows'].items():
  f=project/k
  if current[k]!=p['entries'][k]:
   f.write_bytes(z.read(k))
  assert row(f.read_bytes())==p['entries'][k]
assert row(cache.read_bytes())==cache_before
v.verify_source(project)
receipt={'scope':'actual pristine first import/export followed by explicit verified prior generated scene reuse; not fresh-all','first_pack':row(b),'first_profile':profile,'exact_cache_archive':m['archive'],'original_fresh_generated':current,'applied_generated_rows':{k:p['entries'][k] for k in current},'exporter_file_cache_unchanged':cache_before,'source_1030_exact':True,'publication':False}
(R/'cache-application.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('EXACT_CACHE_APPLIED',len(current),profile)
