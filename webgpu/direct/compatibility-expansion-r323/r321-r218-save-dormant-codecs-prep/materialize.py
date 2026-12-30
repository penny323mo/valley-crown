#!/usr/bin/env python3
"""Future apply/audit helper. Never clones, never launches Godot, never edits R321.
Requires an independently prepared exact base project. Default preflight is read-only.
"""
import argparse,hashlib,json,os,re
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def scan(p):
 out={}
 for q in p.rglob('*'):
  need(not q.is_symlink(),'symlink '+str(q))
  if q.is_file():out[q.relative_to(p).as_posix()]=sha(q)
 return out
def is_mutable(k):return (not k.startswith('.godot/imported/') and (k.startswith('.godot/') or Path(k).suffix in ['.gd','.uid','.tscn','.godot','.cfg','.gdshader','.import']))
parser=argparse.ArgumentParser();parser.add_argument('--target',required=True);parser.add_argument('--expect-receipt',required=True);parser.add_argument('--mode',choices=['preflight','apply','post-import-audit'],default='preflight');args=parser.parse_args()
r=load(D/'source-receipt.json',args.expect_receipt);need(r['schema']=='vc-r321-dormant-r218-four-save-codecs-source-only-overlay/1' and not r['actual_materialization'] and r['existing_source_changes']=={} and sha(Path(__file__).resolve())==r['materializer_recipe_sha256'],'exact dormant recipe')
base=Path(r['base']).resolve();target=Path(args.target).resolve(strict=True)
need(target.is_dir() and target.name=='project' and target!=base and base not in target.parents and target not in base.parents,'separate existing independent target project required')
need(target.is_relative_to(W) or target.is_relative_to(Path('/tmp')),'target must be in isolated workspace or temp')
base_receipt=load(base.parent/'actual-import-receipt.json',r['base_actual_import_receipt_sha256']);base_source=load(base.parent/'source-receipt.json',r['base_source_receipt_sha256']);need(base_receipt['source_receipt_sha256']==sha(base.parent/'source-receipt.json') and base_source['actual_materialization'],'base actual receipt closure')
old=load(base.parent/'actual-full-files.json',r['base_full_files_sha256']);source=load(base.parent/'actual-source-files.json',r['base_source_files_sha256']);imports=load(base.parent/'actual-import-files.json',r['base_import_files_sha256']);expected=load(D/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256']);expected_source=load(D/'expected-source-files.json',r['expected_source_files_sha256']);expected_imports=load(D/'expected-import-files.json',r['expected_import_files_sha256']);need(expected_imports==imports and len(old)==3545 and len(source)==2643 and len(imports)==810,'exact base and import ledgers')
for k,row in r['new_source'].items():
 p=W/row['source'];need(sha(p)==row['sha256'] and p.stat().st_size==row['bytes'] and k not in source and k+'.uid' not in source,'candidate source exact '+k)
current=scan(target)
for k in old:
 if is_mutable(k):
  a=(base/k).stat();b=(target/k).stat();need((a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino),'shared mutable inode with original R321 '+k)
if args.mode=='post-import-audit':
 uid=set(r['new_source_sidecar_paths_expected_on_future_successful_import']);actual_src={k:h for k,h in current.items() if not k.startswith('.godot/')};actual_imports={k:h for k,h in current.items() if k.startswith('.godot/imported/')}
 need(set(current)==set(expected)|uid,'exact post-import file path closure (cache bytes may differ)')
 need({k:h for k,h in actual_src.items() if k not in uid}==expected_source and actual_imports==imports and set(actual_src)-set(expected_source)==uid,'only four expected UID paths; no changed original/new source/import bytes')
 tokens={}
 for k in sorted(uid):
  v=(target/k).read_text().strip();need(re.fullmatch(r'uid://[a-z0-9]+',v) is not None and v not in tokens.values(),'actual valid unique UID '+k);tokens[k]=v
 for k in expected_source:
  if k.endswith('.uid'):need((target/k).read_text().strip() not in tokens.values(),'UID collision '+k)
 print(json.dumps({'post_import_audit_pass':True,'source_count':len(actual_src),'import_count':len(actual_imports),'full_count':len(current),'actual_new_uid_hashes':{k:actual_src[k] for k in sorted(uid)},'actual_uid_values':tokens,'parser_or_runtime_pass':False,'durable_save_qualified':False},sort_keys=True))
else:
 need(current==old,'target must equal exact actual R321 full ledger before apply')
 if args.mode=='preflight':
  print(json.dumps({'preflight_pass':True,'actual_materialization':False,'target_source_count':len(source),'target_import_count':len(imports),'expected_new_sources':sorted(r['new_source'])},sort_keys=True));raise SystemExit(0)
 created=[]
 try:
  for k,row in r['new_source'].items():
   dest=target/k;need(not dest.exists() and not dest.is_symlink(),'existing target path '+k)
   with dest.open('xb') as f:
    created.append(dest)
    f.write((W/row['source']).read_bytes());f.flush();os.fsync(f.fileno())
   need(sha(dest)==row['sha256'],'copied source bytes '+k)
  need(scan(target)==expected,'exact pre-import ledger after four dormant files')
 except Exception:
  # Roll back only newly created candidate files, never existing source.
  for dest in created:dest.unlink(missing_ok=True)
  raise
 print(json.dumps({'actual_materialization':True,'actual_import':False,'actual_parser':False,'new_sources':sorted(r['new_source']),'expected_uid_paths':r['new_source_sidecar_paths_expected_on_future_successful_import'],'actual_preimport_full_count':len(expected),'durable_save_qualified':False},sort_keys=True))
