"""Post-fix new source, prior exact R014e generated donor only if all scene refs unchanged."""
import hashlib,json,struct,sys,zipfile,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent;R=Path(sys.argv[1]);BASE=Path(sys.argv[2]);Z=Path(sys.argv[3])
sys.path.insert(0,str(D))
from notice_container import parse,row,H
from scene_fields import expand,canonical
from first_profile import classify_exact_profile
P=json.load(open(D/'pins.json'));M=json.load(open(BASE/'exact-scene-cache-manifest.json'))
# Prior donor source intentionally differs, not fresh all assets.
donor=P['generated_scene_donor']
assert M['source_commit']==donor['source_commit'] and M['source_tree']==donor['source_tree'] and M['prior_pack']==donor['prior_pack']
assert row((BASE/'exact-scene-cache-manifest.json').read_bytes())['sha256']==donor['manifest_sha256']
assert row(Z.read_bytes())==M['archive']==donor['archive'] and len(M['rows'])==31 and set(M['rows'])==set(P['canonical_scenes'])
project=R/'project'
assert (R/'import.exit').read_text().strip()=='0' and (R/'fresh-export.exit').read_text().strip()=='0'
actual_source={p.relative_to(project).as_posix() for p in project.rglob('*') if p.is_file() and '.godot' not in p.relative_to(project).parts}
assert actual_source==set(P['source']) and len(actual_source)==1030
for k,p in P['source'].items():assert not (project/k).is_symlink() and row((project/k).read_bytes())==p
freshraw=(R/'fresh-official/index.pck').read_bytes();_,_,_,actual=parse(freshraw)
assert len(actual)==1021 and set(actual)==set(P['entries'])
assert all(row(actual[k])==p for k,p in P['entries'].items() if k not in M['rows'])
profile=classify_exact_profile(actual,P)[0]
cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink()
cache_before=row(cache.read_bytes());known=set()
for line in cache.read_text().splitlines():
 src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
 src=src.removeprefix('res://');dest=dest.removeprefix('res://')
 assert src in P['source'] and dest in M['rows'] and dest not in known
 assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp)
 known.add(dest)
assert known=={k for k in M['rows'] if k.startswith('.godot/exported/')}
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None and set(z.namelist())==set(M['rows'])
 for k,p in M['rows'].items():
  f=project/k;assert f.is_file() and not f.is_symlink() and f.read_bytes()==actual[k]
  b=z.read(k);assert row(b)==P['entries'][k]=={q:p[q] for q in ('bytes','sha256')}
  c,fields=canonical(expand(b)[0])[0],canonical(expand(b)[0])[1]
  assert row(c)==P['canonical_scenes'][k]['canonical'] and fields==P['canonical_scenes'][k]['previous_field']
 for k in M['rows']:
  f=project/k
  if f.read_bytes()!=z.read(k):f.write_bytes(z.read(k))
  assert row(f.read_bytes())==P['entries'][k]
assert row(cache.read_bytes())==cache_before
for k,p in P['source'].items():assert row((project/k).read_bytes())==p
receipt={'scope':'actual fresh source first official export, explicit reuse of 31 previously audited generated scenes only; not fresh-all','source_commit':P['source_commit'],'source_tree':P['source_tree'],'source_1030_exact':True,'first_pack':row(freshraw),'first_profile':profile,'applied_generated_rows':{k:P['entries'][k] for k in M['rows']},'exact_cache_archive':M['archive'],'exporter_file_cache_unchanged':cache_before,'publication':False}
(R/'cache-application.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('EXACT_POST_FIX_CACHE_APPLIED',profile,len(M['rows']))
