from pathlib import Path
import subprocess,zipfile,io,json,hashlib,re,sys
O=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
def gh(n):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+n])
def actual(tag,aid,jid,run,commit,asize,ah,rsize,rh,lh,conclusion,exitcode):
 a=json.loads(gh(f'actions/artifacts/{aid}'));j=json.loads(gh(f'actions/jobs/{jid}'));assert not a['expired'] and a['id']==aid and a['workflow_run']['head_sha']==commit and a['workflow_run']['id']==j['run_id']==run and j['id']==jid and j['conclusion']==conclusion
 b=gh(f'actions/artifacts/{aid}/zip');assert len(b)==asize and H(b)==ah and a['digest']=='sha256:'+ah
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  assert z.testzip() is None and z.read('pack.exit').strip()==b'0' and z.read('actual.exit').strip()==str(exitcode).encode()
  r=z.read('receipt.json');log=z.read('actual.log');assert len(r)==rsize and H(r)==rh and H(log)==lh and b'llvmpipe' in log and not any(re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',l) for l in log.decode().splitlines())
 for n,v in [(tag+'-meta.json',a),(tag+'-job.json',j)]:(O/n).write_bytes((json.dumps(v,sort_keys=True)+'\n').encode())
 return json.loads(r)
a=actual('actual-paid',17944294002,160884378094,52033211985,'20d2d1d7f9fb80b032d25dcd78927276bfb734f3',26625,'df82a8ae3af5e02ae32e032ac707e211f90b4a946265e21def80a526215775b4',10408,'245aa0c36e7b04ab69b3531fa38611cba71b5a4e6125a162366958e2fae23d01','2594c48abd976a83a9c7723c2a615d63fc15f5aca30903f2e822eae712655c84','failure',1)
b=actual('actual-scout',17945038733,160889356282,52034741293,'c01833c959aafaba8bb39cdbc905db4df2899ffd',8501,'93d742ed898e5b711ddea034954f31a2b2688c1c656ba6308a7dbd47f259ce82',14884,'e82661546f58b201bab47ffa8a5df97d2169214efc4e01a77da84dc6de24a6ab','8c392042ac6c62826e880eacdee08a0cd086f6757c096343c1372b2cd7f7319b','success',0)
assert a['checks']==46 and a['failures']==['actual apron revision changed at one measured current crop'] and a['actual_paid'] and a['result']['actual_completed_paid_tick']==200
assert b['checks']==30 and not b['failures'] and not b['actual_paid'] and b['result']['actual_scout_changed_apron']['revealed_revision']==2 and b['result']['actual_scout_changed_apron']['new_current_gate_cell']==[-1,-70]
for x in [a,b]:
 for q in x['result']['actual_cpu_comparisons']:
  assert q['all_eight_exact'] and q['current_crop_exact'] and q['actual_model_unchanged'] and q['gpu_crop_sha256']==q['cpu_crop_sha256'] and len(q['arrays'])==8 and all(v['exact'] and v['gpu_sha256']==v['cpu_sha256'] for v in q['arrays'])
