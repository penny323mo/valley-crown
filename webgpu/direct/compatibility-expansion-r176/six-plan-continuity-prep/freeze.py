from pathlib import Path
import hashlib,json
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent;A=W/'vc-r165-six-native-economy-diagnosis';B=W/'vc-r165-six-ordinary-paid-growth-actual';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
r=read(A/'source-receipt.json','94a53ceffcf98eafe4e22b4b31a7b749b8dde57452d59542a20753e4114a5eb5')
a=read(B/'actual-native-receipt.json','fde8759e5f4d9c85e8ee250fa681de7a5e5958a72ecb4123df750b12f520eee3')
assert a['verdict']=='PASS' and not a['source_errors'] and not a['source_diff'] and not a['import_diff']
assert sha(B/'native.log')=='47a5e1c9d0ef613951d0edfebbd7f1ef815add97e975391254988f9c6ab4888b'
n='frontier_r46_parallel_fronts_ai.gd';old=r['overlay'][n]['sha256'];assert sha(P/n)==old
base_pins={**r['base_pins'],n:old}
for p,z in base_pins.items():assert sha(P/p)==z,p
actual=a['actual'];assert actual['ticks']==2810 and actual['actual_spawned_paid_workers']==[{'observed':2617,'paid_tick':2497,'planned':True,'ready':2617,'seat':4,'worker':117}]
events=actual['actual_planned_civilian_events'];e2=[x for x in events if x['action']=='plan_end' and x['seat']==2];e3=[x for x in events if x['action']=='plan_end' and x['seat']==3]
assert len(e2)==len(e3)==1 and e2[0]['reason']=='existing_idle_home_worker_priority' and e3[0]['reason']=='ordinary_not_reached'
prior=(A/n).read_text();new=(D/n).read_text();k='func _r165_context(';end='func _r165_prepare_decision('
assert prior[prior.index(k):prior.index(end)]==new[new.index(k):new.index(end)]
assert prior.count('g.hire_worker(seat)')==new.count('g.hire_worker(seat)')==1
assert new.count('"until":g.ticks+R165_WINDOW_TICKS')==1 and 'const R165_WINDOW_TICKS:=130' in new and 'const R165_COOLDOWN_TICKS:=260' in new
newsha=sha(D/n)
fixture=D/'proof_r176_parallel_sustainable_plan.gd'
variants={}
def variant(label,source,sh,full=None,fh=None):
 b=read(source,sh)
 for p,z in base_pins.items():assert b.get(p)==z,(label,p,b.get(p),z)
 out=D/(label+'-R176-source-files.json');save(out,{**b,n:newsha})
 row={'prior_source_sha256':sh,'source_count':len(b),'source_sha256':sha(out)}
 if full:
  f=read(full,fh);assert f[n]==old
  o=D/(label+'-R176-pre-import-full-files.json');save(o,{**f,n:newsha});row.update({'prior_full_sha256':fh,'full_count':len(f),'full_sha256':sha(o)})
 variants[label]=row
v=r['variants']['r157_r164'];variant('r165_actual',A/'r157_r164-R165-source-files.json',v['source_sha256'])
J=W/'vc-r169-integrated-production-ridge-ai-private-source';j=read(J/'actual-import-receipt.json','80a23e733543f54f9e9563a75d9bab42a40cfd2ac48f190d31b871280e979686')
variant('r169_actual',J/'actual-source-files.json',j['source_files_sha256'],J/'actual-full-files.json',j['full_files_sha256'])
T=W/'vc-r175-helmet-berry-integrated-source-prep';t=read(T/'receipt.json','896b008f83dc725f508de57b92a89ae1063649f15ff5598c07b4ade05af80869')
variant('r175_preimport',T/'expected-source-files.json',t['expected_source_files_sha256'],T/'expected-pre-import-full-files.json',t['expected_pre_import_full_files_sha256'])
save(D/'source-receipt.json',{'schema':'vc-r176-six-ordinary-plan-continuity-source-only/1','prior_R165_source_receipt_sha256':sha(A/'source-receipt.json'),'prior_actual_R165_native_pass_sha256':sha(B/'actual-native-receipt.json'),'prior_actual_R165_native_log_sha256':sha(B/'native.log'),'prior_actual_scope':{'tick':2810,'actual_paid_seat':4,'actual_paid_fee':[35,15,0],'actual_spawned_worker':117,'actual_spawn_tick':2617,'actual_deposit_wood':8,'actual_deposit_tick':2810,'other_four_bots_still_eight':True,'actual_first_gate_counts':actual['actual_first_ordinary_gate_counts_by_seat'],'interrupted_seat2':e2[0],'interrupted_seat3':e3[0]},'base_pins':base_pins,'overlay':{n:{'before_sha256':old,'sha256':newsha,'bytes':(D/n).stat().st_size}},'variants':variants,'original_current_authority_context_byte_identical':True,'original_native_fee_and_claim_unchanged':True,'original_plan_deadline_ticks':130,'original_plan_cooldown_ticks':260,'actual_authority_hard_gates_unchanged':True,'fixture_sha256':sha(fixture),'future_fixture_max_ticks':4200,'future_fixture_requires_actual_two_planned_deposit_seats_and_actual_resumed_deposit':True,'actual_runtime':False,'actual_import':False,'actual_raster':False,'public':False})
print('R176',sha(D/'source-receipt.json'),newsha,sha(fixture),variants)
