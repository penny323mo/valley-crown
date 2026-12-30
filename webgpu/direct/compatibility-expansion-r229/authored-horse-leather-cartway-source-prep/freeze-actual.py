#!/usr/bin/env python3
"""Only admit exact later ACTUAL clean successor. No project clone or Godot."""
from pathlib import Path
import hashlib,json,re,sys,shutil
D=Path(__file__).resolve().parent;W=D.parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h is not None:assert sha(p)==h,(p,sha(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert len(sys.argv) in (5,7),'usage freeze-actual.py <actual-base-root> <actual-import-receipt SHA> <new-direct-child-recipe> <provisional receipt SHA> [<exact-correction-manifest> <its SHA>]'
B=Path(sys.argv[1]).resolve();P=B/'project';target=Path(sys.argv[3]).resolve()
assert B.parent==W and target.parent==W and not target.exists() and B!=target
r=read(D/'source-receipt.json',sys.argv[4]);a=read(B/'actual-import-receipt.json',sys.argv[2])
assert a['actual_import_exit']==0 and a['godot_version']=='4.6.3.stable.official.7d41c59c4'
assert (B/'actual-import.exit').read_text().strip()=='0' and sha(B/'actual-import.log')==a['actual_import_log_sha256'] and re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',(B/'actual-import.log').read_text()) is None
assert sha(B/'source-receipt.json')==a['source_receipt_sha256']
old=read(B/'actual-full-files.json',a['full_files_sha256']);os=read(B/'actual-source-files.json',a['source_files_sha256']);oi=read(B/'actual-import-files.json',a['import_files_sha256'])
assert os=={k:v for k,v in old.items() if not k.startswith('.godot/')} and oi=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
src228=W/'vc-r228-minimap-indent-corrected-integrated-prep';prior=read(src228/'expected-source-files.json',r['base_expected_preimport_source_files_sha256']);imp=read(src228/'expected-import-files.json',r['base_expected_preimport_import_files_sha256']);assert oi==imp
expected_uid=set(r['base_expected_predicted_uid_sidecars'])
assert all(x in os and re.fullmatch(r'uid://[a-z0-9]+\s*',(P/x).read_text()) for x in expected_uid)
assert set(os)-set(prior)==expected_uid
changed={k:{'before':h,'after':os.get(k)} for k,h in prior.items() if os.get(k)!=h}
correction=None
if changed:
 assert len(sys.argv)==7,'explicit exact successor correction manifest required'
 correction=read(Path(sys.argv[5]),sys.argv[6])
 assert correction['base_expected_recipe_sha256']==r['base_expected_recipe_sha256'] and correction['actual_successor_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and correction['corrections']==changed
 assert not set(changed)&(set(r['guard_pins'])|set(r['changed_source'])),'correction overlaps R229 guard/source; compose distinct review'
 for k,x in changed.items():assert x['after'] is not None and sha(P/k)==x['after']
else:assert len(sys.argv)==5,'no correction drift'
for k,h in r['guard_pins'].items():assert os[k]==h==sha(P/k),k
for k,x in r['changed_source'].items():
 assert old.get(k)==x['before'] and sha(W/x['from'])==x['after']
 if x['before'] is not None:assert sha(P/k)==x['before'],k
# Preserve exact actual successor, including changed parser correction and actual UID values.
new=old|{k:x['after'] for k,x in r['changed_source'].items()};ns={k:v for k,v in new.items() if not k.startswith('.godot/')}
assert oi=={k:v for k,v in new.items() if k.startswith('.godot/imported/')}
target.mkdir()
for name,x in [('expected-pre-import-full-files',new),('expected-source-files',ns),('expected-import-files',oi)]:dump(target/(name+'.json'),x)
meta=dict(r)
meta.update({'schema':'vc-r229-exact-actual-successor-base-admission/1','actual_base_import':True,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':a['source_receipt_sha256'],'base_full_files_sha256':a['full_files_sha256'],'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'explicit_successor_correction_source_manifest_sha256':sys.argv[6] if correction else None,'expected_pre_import_full_files_sha256':sha(target/'expected-pre-import-full-files.json'),'expected_source_files_sha256':sha(target/'expected-source-files.json'),'expected_import_files_sha256':sha(target/'expected-import-files.json'),'predicted_new_source_sidecars':r['anticipated_new_uids']+r['anticipated_new_source_extraction'],'predicted_new_import_cache':r['anticipated_new_import_cache'],'predicted_postimport_source_count':len(ns)+len(r['anticipated_new_uids'])+len(r['anticipated_new_source_extraction']),'predicted_postimport_import_count':len(oi)+len(r['anticipated_new_import_cache']),'actual_new_import':False,'actual_new_raster':False})
dump(target/'source-receipt.json',meta);shutil.copy2(D/'materialize.py',target/'materialize.py')
print('R229_ACTUAL_BASE_ADMITTED_ONLY',sha(target/'source-receipt.json'))
