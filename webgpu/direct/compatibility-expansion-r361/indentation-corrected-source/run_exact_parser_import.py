#!/usr/bin/env python3
"""Single authorized distinct R359 parser+import run after sealed materialization. No retry."""
from pathlib import Path
import os,subprocess,json,hashlib,re
D=Path(__file__).resolve().parent; dest=D.parent/'vc-r361-integrated-private-source'; p=dest/'project'
r=D/'source-receipt.json'; rec=json.loads(r.read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,why):
 if not v:raise RuntimeError('R359 HOLD '+why)
R='24df70654fbd553092aa01df5cf89fc2b0b52d5a86634f8e696addb7f9e532f8'
need(sha(r)==R and sha(D/'materialize.py')=='cf1b982c8109731e8474b1d692fe91d0e3d68184bcbf286f2ad3538fb43537ee','exact sealed recipe')
sr=json.loads((dest/'source-receipt.json').read_text());need(sr['schema']=='vc-r359-integrated-private-source/1' and sr['candidate_overlay_receipt_sha256']==R and sr['actual_materialization'] and not sr['actual_import'] and sr['source_files_sha256']==rec['expected_source_files_sha256'] and sr['import_files_sha256']==rec['expected_import_files_sha256'] and sr['full_files_sha256']==rec['expected_pre_import_full_files_sha256'],'exact actual materialization receipt')
need(sha(dest/'pre-import-source-files.json')==sr['source_files_sha256'] and sha(dest/'pre-import-import-files.json')==sr['import_files_sha256'] and sha(dest/'pre-import-full-files.json')==sr['full_files_sha256'],'exact materialized source/import/full ledgers')
need(not (dest/'actual-preimport-check-receipt.json').exists() and not (dest/'actual-import.log').exists() and not list(dest.glob('check-*')),'one fresh attempt only')
for n in ('cache','config','data','home'):(dest/n).mkdir(exist_ok=False)
env=os.environ.copy();env.update({'HOME':str(dest/'home'),'XDG_CACHE_HOME':str(dest/'cache'),'XDG_CONFIG_HOME':str(dest/'config'),'XDG_DATA_HOME':str(dest/'data'),'GODOT_SILENCE_ROOT_WARNING':'1'})
engine=Path('/tmp/vc-r32-work/pack/godot')
need(subprocess.check_output([str(engine),'--version'],env=env,text=True).strip()=='4.6.3.stable.official.7d41c59c4','exact actual Godot 4.6.3 executable')
errors=re.compile(rb'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):')
checks={};all_pass=True
for name in rec['required_direct_parser_checks']:
 log=dest/f'check-{name}.log';status=dest/f'check-{name}.exit'
 cmd=[str(engine),'--headless','--path',str(p),'--script','res://'+name,'--check-only']
 with log.open('xb') as f:s=subprocess.run(cmd,env=env,cwd=p,stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode
 status.write_text(str(s)+'\n');good=s==0 and not errors.search(log.read_bytes()) and b'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_bytes()
 checks[name]={'exit':s,'log':log.name,'sha256':sha(log),'actual_error_free':good};print('CHECK',name,s,good,flush=True)
 if not good:all_pass=False;break
proof={'schema':'vc-r359-distinct-exact-direct-check/1','candidate_overlay_receipt_sha256':R,'actual_source_sha256':rec['expected_source_files_sha256'],'actual_all_pass':all_pass and len(checks)==len(rec['required_direct_parser_checks']),'checks':checks,'same_error_rerun':False}
(dest/'actual-preimport-check-receipt.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print('actual parser receipt',sha(dest/'actual-preimport-check-receipt.json'),flush=True)
need(proof['actual_all_pass'],'actual parser check failed; not importing')
log=dest/'actual-import.log';status=dest/'actual-import.exit'
with log.open('xb') as f:s=subprocess.run([str(engine),'--headless','--editor','--path',str(p),'--import','--quit'],env=env,cwd=p,stdout=f,stderr=subprocess.STDOUT,timeout=120).returncode
status.write_text(str(s)+'\n');print('actual import',s,sha(log),flush=True)
need(s==0 and not errors.search(log.read_bytes()),'actual clean import failed; no retry')
subprocess.run(['python',str(D/'materialize.py'),'post-import',str(dest),R],check=True,env=env)
