#!/usr/bin/env python3
"""Single authorized distinct R346 parser+import run after sealed materialization. No retry."""
from pathlib import Path
import os,subprocess,json,hashlib,re
D=Path(__file__).resolve().parent; dest=D.parent/'vc-r346-integrated-private-source'; p=dest/'project'
r=D/'source-receipt.json'; rec=json.loads(r.read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,why):
 if not v:raise RuntimeError('R346 HOLD '+why)
R='1d918520d8a95d8d9b8a76520e054104a01ef0f28d80e403c976822cc7a7942d'
need(sha(r)==R and sha(D/'materialize.py')=='df6064faf85be9e6eb3b492b9b120c394288c096e1f9c22cfb6bd2a3f44b5225','exact sealed recipe')
need(sha(dest/'source-receipt.json')=='3f94475c5d98a7d53ae136e52a9d9b8873ba6421e492c52779f9334a1b9b54c2','exact actual materialization')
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
proof={'schema':'vc-r346-distinct-exact-direct-check/1','candidate_overlay_receipt_sha256':R,'actual_source_sha256':rec['expected_source_files_sha256'],'actual_all_pass':all_pass and len(checks)==len(rec['required_direct_parser_checks']),'checks':checks,'same_error_rerun':False}
(dest/'actual-preimport-check-receipt.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print('actual parser receipt',sha(dest/'actual-preimport-check-receipt.json'),flush=True)
need(proof['actual_all_pass'],'actual parser check failed; not importing')
log=dest/'actual-import.log';status=dest/'actual-import.exit'
with log.open('xb') as f:s=subprocess.run([str(engine),'--headless','--editor','--path',str(p),'--import','--quit'],env=env,cwd=p,stdout=f,stderr=subprocess.STDOUT,timeout=120).returncode
status.write_text(str(s)+'\n');print('actual import',s,sha(log),flush=True)
need(s==0 and not errors.search(log.read_bytes()),'actual clean import failed; no retry')
subprocess.run(['python',str(D/'materialize.py'),'post-import',str(dest),R],check=True,env=env)
