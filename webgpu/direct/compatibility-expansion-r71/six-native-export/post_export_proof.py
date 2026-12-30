#!/usr/bin/env python3
"""One-shot exact source replay bound to actual new private PCK export."""
import argparse,os,time,re,subprocess,shutil,json
from export_once import *
POST=ROOT/'vc-r71-six-semantic-post-export-proof'
def audit_export():
 r,s,i=audit()
 rp=RUN/'export-receipt.json';er=json.loads(rp.read_text())
 assert er['schema']=='vc-r71-private-parallel-native-export/1' and er['actual_export'] and er['export_runs']==1 and er['private'] and not er['public']
 assert er['semanticInputProfile']==SEMANTIC and er['target_native_proof_sha256']==PROOF_SHA and er['prior_native_proof_sha256']==PRIOR_SHA and er['source_audit_sha256']==PREP_SHA
 assert er['content_dir']=='content-'+er['pack_sha256'] and er['pack_sha256']!=OLD_PACK_SHA
 path=RUN/er['content_dir']
 assert path.is_dir() and path.parent==RUN and set(er['outputs'])=={x.name for x in path.iterdir() if x.is_file()}
 for n,v in er['outputs'].items():assert (path/n).stat().st_size==v['bytes'] and sha(path/n)==v['sha256']
 assert sha(path/(STEM+'.pck'))==er['pack_sha256'] and sha(RUN/'packed-resource-proof.json')==er['packed_resource_proof_sha256']
 assert inspect_output(path)==json.loads((RUN/'packed-resource-proof.json').read_text())
 candidate=rows(RUN/'project');imports=rows(RUN/'project','imports')
 assert er['source_after_export']==manifest(candidate) and er['imports']==manifest(imports) and all(candidate.get(k)==v for k,v in s.items()) and er['added_uid_pins']=={k:candidate[k] for k in set(candidate)-set(s)}
 return er,rp,candidate,imports,path
def execute(er,rp,candidate,imports,content):
 assert not POST.exists(),'One post-export proof only; no auto retry.'
 frozen=rows(RUN/'project','all');source_before=rows(DEST/'project','all');old_before=rows(PROOF/'project','all');base_before=rows(FROZEN,'all')
 original_export_receipt=sha(rp);actual_prior=sha(SOURCE_PROOF);actual_pack=sha(content/(STEM+'.pck'))
 POST.mkdir();project=POST/'project';shutil.copytree(RUN/'project',project,copy_function=shutil.copy2)
 assert rows(project,'all')==frozen
 for k in frozen:
  a,b=(RUN/'project'/k).stat(),(project/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
 # Exact same real native selection+ground+arrival fixture added to proof
 # copy only. It was explicitly absent from actual production PCK.
 assert FIXTURE not in candidate and sha(PROOF/'project'/FIXTURE)==FIXTURE_SHA
 shutil.copy2(PROOF/'project'/FIXTURE,project/FIXTURE)
 before=rows(project);assert before=={**candidate,FIXTURE:FIXTURE_SHA}
 for n in ('config','cache','data'):(POST/n).mkdir()
 env=dict(os.environ,XDG_CONFIG_HOME=str(POST/'config'),XDG_DATA_HOME=str(POST/'data'),XDG_CACHE_HOME=str(POST/'cache'))
 log=POST/'native.log';start=time.monotonic();status=-1
 with log.open('x') as fh:
  try:status=subprocess.run([str(ENGINE),'--headless','--path',str(project),'-s','res://'+FIXTURE],stdout=fh,stderr=subprocess.STDOUT,env=env,timeout=180).returncode
  except subprocess.TimeoutExpired:status=124
 (POST/'native.exit').write_text(str(status)+'\n')
 text=log.read_text(errors='replace');lines=[x for x in text.splitlines() if x.startswith('R71_SIX_SEMANTIC_INPUT_PROOF ')]
 result=json.loads(lines[0].split(' ',1)[1]) if len(lines)==1 else {}
 errors=[x for x in text.splitlines() if re.search(r'^(SCRIPT ERROR|ERROR):|ObjectDB instances leaked|resources still in use',x,re.I)]
 post_unchanged=rows(project)==before and rows(project,'imports')==imports
 frozen_unchanged=rows(RUN/'project','all')==frozen and rows(DEST/'project','all')==source_before and rows(PROOF/'project','all')==old_before and rows(FROZEN,'all')==base_before and sha(rp)==original_export_receipt and sha(SOURCE_PROOF)==actual_prior
 pack_unchanged=sha(content/(STEM+'.pck'))==actual_pack and all(sha(content/n)==v['sha256'] for n,v in er['outputs'].items())
 sm=result.get('selected_reply_source',{});gm=result.get('move_reply_source',{})
 semantics=result.get('pass')==True and result.get('arrived')==True and result.get('actual_selected')==[1] and result.get('actual_ordered')==[1] and result.get('ground')==[47,-129] and result.get('arrival_tick')==20 and sm.get('schema')==SEMANTIC and sm.get('type')=='select_actor' and sm.get('actual_selected')==[1] and gm.get('schema')==SEMANTIC and gm.get('type')=='ground_move' and gm.get('actual_ordered')==[1] and gm.get('cell')==[47,-129]
 output={'schema':'vc-r71-six-post-export-native-qualification/1','actual_native_run':True,'actual_packed_runtime':False,'source_replay_bound_to_exact_actual_pack_and_export':True,'semanticInputProfile':SEMANTIC,'pack_sha256':actual_pack,'export_receipt_sha256':original_export_receipt,'prior_native_proof_sha256':PROOF_SHA,'source_audit_sha256':PREP_SHA,'source':manifest(candidate),'proof_source':manifest(before),'imports':manifest(imports),'fixture_sha256':FIXTURE_SHA,'engine_sha':ENGINE_SHA,'exit':status,'wall_seconds':round(time.monotonic()-start,3),'native_log_sha256':sha(log),'native_log_bytes':log.stat().st_size,'source_unchanged':post_unchanged,'ancestors_unchanged':frozen_unchanged,'pack_and_outputs_unchanged':pack_unchanged,'errors':errors,'actual':result,'pass':status==0 and semantics and not errors and post_unchanged and frozen_unchanged and pack_unchanged,'browser':False,'physical_touch':False,'public':False,'deployment':False,'push':False}
 (POST/'post-export-native-receipt.json').write_text(json.dumps(output,sort_keys=True,indent=2)+'\n')
 print(text[-20000:]);print(json.dumps(output,indent=2));print('POST_EXPORT_NATIVE_RECEIPT_SHA',sha(POST/'post-export-native-receipt.json'))
 if not output['pass']:raise SystemExit(1)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');args=ap.parse_args()
 a=audit_export()
 if args.execute:execute(*a)
 else:print(json.dumps({'audit':'PASS','pack':a[0]['pack_sha256'],'actual_post_export_native_run':False},indent=2))
