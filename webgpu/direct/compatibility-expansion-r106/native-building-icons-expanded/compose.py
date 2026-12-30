"""Exact R105 independent source composition and post-import validation; no copy of project."""
from pathlib import Path
import hashlib,json,sys,re,shutil
D=Path(__file__).resolve().parent;B=D.parent/'vc-r105-four-civic-gameplay-private-source';O=D/'overlay'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'overlay-receipt.json')=='7f02363628febb26385443374252b6463ab89d3f88d7ff2707199d43b981f856'
R=json.loads((D/'overlay-receipt.json').read_text())
assert sha(B/'source-receipt.json')==R['base_r105_receipt_sha256']
assert sha(B/'actual-source-files.json')==R['base_source_inventory_sha256']
assert sha(B/'actual-import-files.json')==R['base_import_inventory_sha256']
base=json.loads((B/'actual-source-files.json').read_text());imports=json.loads((B/'actual-import-files.json').read_text())
roles=['barracks','stable','house','farm','storehouse']
def inv(P,scope):
 if scope=='source':return {p.relative_to(P).as_posix():sha(p) for p in P.rglob('*') if p.is_file() and '.godot' not in p.relative_to(P).parts}
 return {p.relative_to(P).as_posix():sha(p) for p in (P/'.godot/imported').rglob('*') if p.is_file()}
def verify(P,expected):
 for p,h in expected.items():
  f=P/p;assert f.is_file() and not f.is_symlink() and sha(f)==h,('exact frozen file mismatch',p)
def save(P,name,obj):
 out=P.parent/name;out.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');print(out,sha(out))
expected=base.copy()
for p,row in R['files_changed'].items():assert expected[p]==row['before'];expected[p]=row['after']
for p,h in R['new_files'].items():assert p not in expected;expected[p]=h
mode=sys.argv[1] if len(sys.argv)>1 else 'audit'
if mode=='audit':
 verify(B/'project',base);verify(B/'project',imports);print('R105 EXACT BASE AUDIT',len(base),len(imports));raise SystemExit
assert len(sys.argv)==3 and mode in ['apply','seal']
P=Path(sys.argv[2]).resolve();assert P.is_dir() and P!=(B/'project').resolve()
if mode=='apply':
 assert inv(P,'source')==base and inv(P,'imports')==imports
 for p,row in R['files_changed'].items():
  f=P/p;assert f.stat().st_nlink==1 and sha(O/p)==row['after'];f.write_bytes((O/p).read_bytes())
 for p,h in R['new_files'].items():
  assert sha(O/p)==h;f=P/p;assert not f.exists();f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(O/p,f)
 assert inv(P,'source')==expected and inv(P,'imports')==imports
 save(P,'r106-icon-pre-import-receipt.json',{'schema':'vc-r106-icons-pre-import/1','overlay_sha256':sha(D/'overlay-receipt.json'),'source_rows':len(expected),'inherited_import_rows':len(imports),'actual_import':False})
else:
 # Native import log/exit are actual engine output, not fabricated.
 log=P.parent/'r106-icon-import.log';exit=P.parent/'r106-icon-import.exit';assert exit.read_text().strip()=='0'
 raw=log.read_text();assert 'Godot Engine v4.6.3' in raw and 'SCRIPT ERROR:' not in raw and 'ERROR:' not in raw and 'Parse Error:' not in raw
 verify(P,expected);verify(P,imports)
 actual=inv(P,'source');new_source=set(actual)-set(expected)
 assert new_source=={f'ui/portraits/r104/{k}.png.import' for k in roles},new_source
 now=inv(P,'imports');extra=set(now)-set(imports);required=set();binding={}
 for k in roles:
  path=f'ui/portraits/r104/{k}.png';text=(P/(path+'.import')).read_text()
  m=re.search(r'^path="res://(.godot/imported/[^"]+\.ctex)"',text,re.M);assert m
  ctex=m.group(1);md5=ctex.removesuffix('.ctex')+'.md5'
  assert ctex not in imports and md5 not in imports and f'source_file="res://{path}"' in text
  required.update([ctex,md5]);binding[k]={'actual_source_sha256':actual[path],'actual_import_remap':ctex,'actual_import_sha256':now[ctex],'actual_import_md5file_sha256':now[md5]}
 assert extra==required,(extra,required)
 save(P,'r106-icon-post-import-receipt.json',{'schema':'vc-r106-icons-actual-post-import/1','overlay_sha256':sha(D/'overlay-receipt.json'),'actual_import_log_sha256':sha(log),'actual_import_exit':0,'old_exact_import_rows':len(imports),'new_import_rows':len(extra),'actual_import_rows':len(now),'actual_source_rows':len(actual),'actual_binding_remaps':binding,'actual_native_runtime':False,'actual_gameplay_raster':False})
