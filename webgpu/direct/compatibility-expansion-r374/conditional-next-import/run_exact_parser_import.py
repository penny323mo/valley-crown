#!/usr/bin/env python3
"""One future exact source parser/import attempt. No implicit retries."""
from materialize import *
import subprocess
def main():
 need(len(sys.argv)==2,'usage run_exact_parser_import.py <exact seal SHA>')
 S=sys.argv[1];s,r,old,target,ts,ti,uidmap=sealed(S);R=s['compose_receipt_sha256'];p=DEST/'project'
 sr=read(DEST/'source-receipt.json')
 need(sr['schema']=='vc-r374-integrated-private-source/1' and sr['candidate_overlay_receipt_sha256']==R and sr['conditional_import_seal_sha256']==S and sr['actual_materialization'] and not sr['actual_import'] and sr['source_files_sha256']==r['expected_source_files_sha256'] and sr['import_files_sha256']==r['expected_import_files_sha256'] and sr['full_files_sha256']==r['expected_pre_import_full_files_sha256'],'exact materialization')
 for n,h in [('source',sr['source_files_sha256']),('import',sr['import_files_sha256']),('full',sr['full_files_sha256'])]:read(DEST/f'pre-import-{n}-files.json',h)
 need(not (DEST/'actual-preimport-check-receipt.json').exists() and not (DEST/'actual-import.log').exists() and not list(DEST.glob('check-*')),'one fresh attempt only')
 # Previous Godot cache remains independently copied. Preserve a bounded
 # headroom before future direct checks/editor metadata writes as well.
 need(shutil.disk_usage(W).free>64*1024*1024,'fresh parser/import workspace headroom')
 for n in ('cache','config','data','home'):(DEST/n).mkdir(exist_ok=False)
 env=os.environ.copy();env.update({'HOME':str(DEST/'home'),'XDG_CACHE_HOME':str(DEST/'cache'),'XDG_CONFIG_HOME':str(DEST/'config'),'XDG_DATA_HOME':str(DEST/'data'),'GODOT_SILENCE_ROOT_WARNING':'1'})
 engine=Path('/tmp/vc-r32-work/pack/godot')
 version='4.6.3.stable.official.7d41c59c4'
 need(subprocess.check_output([str(engine),'--version'],env=env,text=True).strip()==version,'exact official Godot version')
 errors=re.compile(rb'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):')
 checks={};all_pass=True
 for name in s['required_direct_parser_checks']:
  log=DEST/f'check-{name}.log';status=DEST/f'check-{name}.exit'
  cmd=[str(engine),'--headless','--path',str(p),'--script','res://'+name,'--check-only']
  with log.open('xb') as f:rc=subprocess.run(cmd,env=env,cwd=p,stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode
  status.write_text(str(rc)+'\n');good=rc==0 and not errors.search(log.read_bytes()) and ('Godot Engine v'+version).encode() in log.read_bytes()
  checks[name]={'exit':rc,'log':log.name,'sha256':sha(log),'actual_error_free':good};print('CHECK',name,rc,good,flush=True)
  if not good:all_pass=False;break
 proof={'schema':'vc-r374-distinct-exact-direct-check/1','candidate_overlay_receipt_sha256':R,'conditional_import_seal_sha256':S,'actual_source_sha256':r['expected_source_files_sha256'],'actual_all_pass':all_pass and len(checks)==len(s['required_direct_parser_checks']),'checks':checks,'same_error_rerun':False}
 dump(DEST/'actual-preimport-check-receipt.json',proof)
 print('actual parser receipt',sha(DEST/'actual-preimport-check-receipt.json'),flush=True)
 need(proof['actual_all_pass'],'actual parser check failed; no import/no retry')
 log=DEST/'actual-import.log';status=DEST/'actual-import.exit'
 with log.open('xb') as f:rc=subprocess.run([str(engine),'--headless','--editor','--path',str(p),'--import','--quit'],env=env,cwd=p,stdout=f,stderr=subprocess.STDOUT,timeout=120).returncode
 status.write_text(str(rc)+'\n');print('actual import',rc,sha(log),flush=True)
 need(rc==0 and not errors.search(log.read_bytes()),'actual clean import failed; no retry')
 subprocess.run([sys.executable,str(D/'materialize.py'),'post-import',S],check=True,env=env)
if __name__=='__main__':main()
