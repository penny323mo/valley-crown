#!/usr/bin/env python3
"""One future root-only post-export exact native source replay. No browser/deploy."""
from native_export import *
POST=ROOT/'vc-r88-six-integrated-native-post-export-proof'
FIXTURE='proof_r88_six_camera_production.gd'
def audit_export():
 r,source,imports=audit();er=json.loads((RUN/'export-receipt.json').read_text());content=RUN/er['content_dir']
 assert er['schema']=='vc-r88-private-parallel-integrated-export/1' and er['actual_export'] and er['export_runs']==1 and er['target_native_proof_sha256']==PROOF_SHA and er['source_audit_sha256']==sha(DEST/'source-receipt.json') and er['pack_sha256']!=OLD_PACK
 assert set(er['outputs'])=={f.name for f in content.iterdir() if f.is_file()} and all((content/n).stat().st_size==v['bytes'] and sha(content/n)==v['sha256'] for n,v in er['outputs'].items())
 assert sha(RUN/'packed-resource-proof.json')==er['packed_resource_proof_sha256'] and inspect_output(content)==json.loads((RUN/'packed-resource-proof.json').read_text())
 cand=rows(RUN/'project');assert manifest(cand)==er['source_after_export'] and all(cand.get(k)==v for k,v in source.items()) and rows(RUN/'project','imports')==imports
 return er,content,cand,imports
def valid(a):
 return bool(a.get('pass') and a.get('actual_both_paid_completed') and a.get('no_bank_or_age_mutation_fixture') and a.get('actual_native_camera') and not a.get('failures') and all(a.get(k,{}).get('cost')==fee and len(a[k]['mask'])==n and a[k]['authority']['production_profile']=='vc-r84-six-paid-production-art/1' and a[k]['authority']['actual_native_authentic_paid_factory'] and a[k]['authority']['cells']==a[k]['raw']['footprint']==a[k]['mask'] and a[k]['raw']['done'] for k,fee,n in [('barracks',[0,70,0],19),('stable',[0,84,0],31)]))
def execute():
 er,content,cand,imports=audit_export();assert not POST.exists()
 frozen=rows(RUN/'project','all');source=rows(DEST/'project','all');POST.mkdir();p=POST/'project';shutil.copytree(RUN/'project',p,copy_function=shutil.copy2);assert rows(p,'all')==frozen
 shutil.copy2(HERE/'native'/FIXTURE,p/FIXTURE);before=rows(p);assert before=={**cand,FIXTURE:sha(p/FIXTURE)}
 for n in ('config','cache','data'):(POST/n).mkdir()
 env=dict(os.environ,XDG_CONFIG_HOME=str(POST/'config'),XDG_DATA_HOME=str(POST/'data'),XDG_CACHE_HOME=str(POST/'cache'))
 with (POST/'native.log').open('x') as f:
  done=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--script','res://'+FIXTURE],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=300)
 (POST/'native.exit').write_text(str(done.returncode)+'\n');text=(POST/'native.log').read_text(errors='replace');m=re.findall(r'^R88_SIX_INTEGRATED_CAMERA_PRODUCTION_PROOF (\{.*\})$',text,re.M);a=json.loads(m[0]) if len(m)==1 else {};errors=re.findall(r'(?im)^(SCRIPT ERROR|ERROR):.*$',text)
 after=rows(p);same=all(after.get(k)==v for k,v in before.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in before for k in set(after)-set(before)) and rows(p,'imports')==imports and rows(RUN/'project','all')==frozen and rows(DEST/'project','all')==source
 unchanged=all(sha(content/n)==v['sha256'] for n,v in er['outputs'].items())
 rec={'schema':'vc-r88-six-integrated-post-export-native-qualification/1','pass':done.returncode==0 and not errors and same and unchanged and valid(a),'actual_native_run':True,'actual_packed_runtime':False,'source_replay_bound_to_exact_actual_pack_and_export':True,'pack_sha256':er['pack_sha256'],'export_receipt_sha256':sha(RUN/'export-receipt.json'),'prior_native_proof_sha256':PROOF_SHA,'source_audit_sha256':sha(DEST/'source-receipt.json'),'semanticInputProfile':SEMANTIC,'source_unchanged':same,'pack_and_outputs_unchanged':unchanged,'errors':errors,'actual':a,'native_log_sha256':sha(POST/'native.log'),'exit':done.returncode,'browser':False,'public':False}
 write(POST/'post-export-native-receipt.json',rec);print('POSTEXPORT',sha(POST/'post-export-native-receipt.json'),'PASS',rec['pass'],'camera',a.get('actual_native_camera'))
 if not rec['pass']:raise SystemExit(1)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');a=p.parse_args()
 if a.execute:execute()
 else:print('AUDIT',audit_export()[0]['pack_sha256'])
