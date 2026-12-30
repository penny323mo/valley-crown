from pathlib import Path
import hashlib,json,re
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent
H=W/'vc-r176-six-sustainable-ordinary-plan-actual';R=W/'vc-r176-six-plan-continuity-prep'
B=W/'vc-r185-rally-meadow-parallel-six-plan-prep';P=W/'vc-r185-integrated-rally-meadow-parallel-ai-private-source/project'
A=W/'vc-r187-integrated-rally-meadow-parallel-ai-private-source';Q=A/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
h=read(H/'actual-native-receipt.json','ebe22610081c2fe3aa96673abec16c90e7bd19f5a61895a5905781de44fe291c')
assert h['verdict']=='HOLD' and not h['source_errors'] and h['actual']['ticks']==4200 and h['actual']['actual_resume_count']==0 and h['actual']['actual_planned_deposit_seats']==[4]
assert sha(H/'native.log')=='b1b01da96a8ef02e725a16cfcfbce9e3664e584e1d19fc384072ec3cef06fa15'
actual=h['actual']
assert all(x['bank']==[115,110,24] and x['totals']==[660,840,240] for x in actual['opening_homes'])
assert len(actual['actual_new_worker_deposits'])==6 and all(x['seat']==4 and x['worker']==117 and x['material']==1 and x['amount']==8 for x in actual['actual_new_worker_deposits'])
events=actual['actual_planned_civilian_events']
end2=next(x for x in events if x['action']=='plan_end' and x['seat']==2)
end3=next(x for x in events if x['action']=='plan_end' and x['seat']==3)
assert end2['reason']=='visible_counter_or_pressure' and end2['tick']==2315 and end2['started']==2237 and end2['deadline']==2367
assert end3['reason']=='mandatory_civic_or_siege_budget' and end3['tick']==2562 and end3['started']==2549 and end3['deadline']==2679
latest=actual['actual_first_ordinary_gate_latest_by_seat']
assert all(latest[str(i)]['material_slots']==[0,0,0] and latest[str(i)]['spare_visible_nodes']==0 for i in (4,5))
r=read(R/'source-receipt.json','2edfc86250bd02b87d3df18641da5abd59facc464c7e25ed38a3f902b6517076')
b=read(B/'receipt.json','9f7a48f360d4c79f009ecc3d76e31dd50c4e5f872e7608d1592342a5e6d1eac3')
a=read(A/'actual-import-receipt.json','e54e2057623c5020233baf025a29bcd291d40f49462572f95966db330d74e200')
assert a['actual_import_exit']==0
base=read(B/'expected-source-files.json',b['expected_source_files_sha256']);asrc=read(A/'actual-source-files.json','c8958a42050e3fabb528077487019aa420e84999b9f447bda448d7a39b7ad9ba')
n='frontier_r46_parallel_fronts_ai.gd';old=r['overlay'][n]['sha256']
assert sha(P/n)==old and sha(Q/n)==old and asrc[n]==base[n]==old
pins={**r['base_pins'],n:old}
for p in ['frontier_team_role_occupancy.gd','frontier_map_layout.gd','candidate-layout-balanced-r102.json']:
 pins[p]=base[p]
for p,z in pins.items():assert asrc[p]==base[p]==z and sha(P/p)==sha(Q/p)==z,p
new=(D/n).read_text();prior=(P/n).read_text()
old_anchor='func _economy(seat:int,p:Dictionary)->void:';new_anchor='func _r186_previous_economy(seat:int,p:Dictionary)->void:'
assert new==prior.replace(old_anchor,new_anchor,1)+(D/'addition.gd.txt').read_text() and prior.count(old_anchor)==1
assert new.count('g.hire_worker(seat)')==prior.count('g.hire_worker(seat)')==1
assert new.count('g.build_open(seat,id,"woodlot",q)')==1 and new.count('g.replant_woodlot(seat,id,existing)')==1
newsha=sha(D/n);variants={}
for label,source,sh,full,fh in [
 ('r185_preimport',B/'expected-source-files.json',b['expected_source_files_sha256'],B/'expected-pre-import-full-files.json',b['expected_pre_import_full_files_sha256']),
 ('r187_actual',A/'actual-source-files.json','c8958a42050e3fabb528077487019aa420e84999b9f447bda448d7a39b7ad9ba',A/'actual-full-files.json','190cf45ee525645d6b31824b68b1353a554e300acebb70a59855178a38965381')]:
 s=read(source,sh);f=read(full,fh);assert s[n]==f[n]==old
 x=D/(label+'-R186-source-files.json');save(x,{**s,n:newsha})
 y=D/(label+'-R186-full-files.json');save(y,{**f,n:newsha})
 variants[label]={'prior_source_sha256':sh,'source_count':len(s),'source_sha256':sha(x),'prior_full_sha256':fh,'full_count':len(f),'full_sha256':sha(y)}
fixture=D/'proof_r186_parallel_paid_forestry.gd'
save(D/'source-receipt.json',{'schema':'vc-r186-six-paid-forestry-transition-source-only/1','prior_actual_R176_hold_sha256':sha(H/'actual-native-receipt.json'),'prior_actual_R176_raw_sha256':sha(H/'native.log'),'prior_R176_source_receipt_sha256':sha(R/'source-receipt.json'),'prior_R185_source_receipt_sha256':sha(B/'receipt.json'),'prior_R187_actual_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'actual_lifecycle_diagnosis':{'seat2_hard_end':end2,'seat3_hard_end':end3,'actual_first_gate_counts':actual['actual_first_ordinary_gate_counts_by_seat'],'actual_no_spare_home_work_latest_seats':[4,5],'actual_paid_growth_seats':[4],'actual_opening_bank_equal':[115,110,24]},'base_pins':pins,'overlay':{n:{'before_sha256':old,'sha256':newsha,'bytes':(D/n).stat().st_size}},'variants':variants,'exact_prior_R176_economy_body_unchanged_except_internal_name':True,'native_woodlot_fee':[45,0,8],'native_reseed_fee':[20,0,4],'native_fees_unchanged':True,'native_claim_and_ordinary_budget_preserved':True,'actual_growth_claim':False,'fixture_sha256':sha(fixture),'future_fixture_max_ticks':5600,'actual_runtime':False,'actual_import':False,'actual_raster':False,'public':False})
print('R186',sha(D/'source-receipt.json'),newsha,sha(fixture),variants)
