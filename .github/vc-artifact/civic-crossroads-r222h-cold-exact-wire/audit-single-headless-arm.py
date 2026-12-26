from pathlib import Path
import hashlib,json,sys,math
d=Path(sys.argv[1]);n=int(sys.argv[2]);pair=sys.argv[3];out=Path(sys.argv[4]);impl,arm=pair.split('-');h=lambda b:hashlib.sha256(b).hexdigest();receipt={};rows={}
assert pair in ('official-native','candidate-native','candidate-external') and n in (2,4,6)
for phase in ('save','continue'):
 p=d/(phase+'.receipt.json');r=json.loads(p.read_bytes());receipt[phase]=r
 assert (d/(phase+'.exit')).read_text().strip()=='0' and r['schema']=='vc-r222-actual-native-draw-mask-parity-v1' and r['implementation']==impl and r['arm']==arm and r['phase']==phase and r['count']==n and r['lineage']==3 and not r['failures'] and not r['webgpu_rendered'] and not r['public']
 assert r['checks']>=(74 if phase=='save' else 16) and r['initial_mask']>0 and r['final_mask']==r['initial_mask']
 expected=([0,0,r['initial_mask'],0,r['initial_mask'],0,r['initial_mask'],0]if phase=='save'else [0])if arm=='external'else []
 assert [q['actual_camera_mask']for q in r['native_draw_mask_trace']]==expected and all(not q['actual']['model_mutated'] and not q['actual']['native_world_visibility_mutated']for q in r['native_draw_mask_trace'])
 rows[phase]={'actual_receipt_sha256':h(p.read_bytes()),'checks':r['checks'],'actual_core_trace_rows':len(r['actual_core_trace']),'actual_saved_transport_sha256':r['actual_saved_transport_sha256']}
a,b=receipt['save'],receipt['continue'];physical=a['actual_saved_physical'];assert physical==b['actual_saved_physical'] and physical['decoded_sha256']==a['actual_saved_transport_sha256'] and physical['path']==f'user://realm-session-civic-crossroads-timber-v1-{n}.json' and len(physical['raw_sha256'])==64 and physical['files'][physical['path'].split('/')[-1]]==physical['raw_sha256']
assert b['actual_cold']['actual_original_physical_path']==physical['path'] and b['actual_cold']['actual_original_physical_raw_sha256']==b['actual_cold']['actual_physical_raw_sha256_after_resume']==physical['raw_sha256']
assert len(a['actual_saved_transport_sha256'])==64 and b['actual_saved_transport_sha256']==a['actual_saved_transport_sha256'] and b['actual_cold']['actual_distinct_process'] and b['actual_cold']['actual_resumed'] and b['actual_cold']['actual_saved_bytes_unchanged']
d=b['actual_cold_wire_exact'];assert d['actual_paused'] and d['actual_process_disabled'] and d['actual_physical_raw_sha256']==physical['raw_sha256'] and d['actual_model_tick']==d['actual_pre_resume_stable']['tick']==d['actual_saved_stable']['tick']==d['actual_post_resume_pre_camera_stable']['tick']
def exact_wire(live,prior):
 if type(live) is dict:
  assert type(prior) is dict and live.keys()==prior.keys()
  for k in live:assert type(k)is str;exact_wire(live[k],prior[k])
 elif type(live)is list:
  assert type(prior)is list and len(live)==len(prior)
  for a,b in zip(live,prior):exact_wire(a,b)
 elif type(live)is int:
  assert type(prior)in (int,float)and math.isfinite(prior)and abs(prior)<=9007199254740991 and abs(live)<=9007199254740991 and int(prior)==prior==live
 elif type(live)is float:
  assert type(prior)is float and math.isfinite(live)and math.isfinite(prior)and live==prior
 else:assert type(live)is type(prior)and live==prior and type(live)in (bool,str,type(None))
exact_wire(d['actual_pre_resume_stable'],d['actual_saved_stable']);exact_wire(d['actual_post_resume_pre_camera_stable'],d['actual_saved_stable']);exact_wire(d['actual_pre_resume_stable'],d['actual_post_resume_pre_camera_stable']);assert d['actual_pre_resume_to_post_resume_exact_live_wire']
assert len(d['isolated_negative_comparator_probes'])==7 and all(d['isolated_negative_comparator_probes'].values())
for t in ('actual_pre_resume_exact','actual_post_resume_pre_camera_exact'):
 x=d[t];assert x['exact_wire_equal'] and not x['actual_type_audit']['errors'] and x['actual_live_stable_sha256']==x['actual_normalized_prior_stable_sha256'] and x['actual_type_audit']['exact_integer']>0 and x['actual_type_audit']['exact_wire_float']>0
q={'scope':'actual isolated headless arm with exact original warm/raw/save/cold QA; separate arm comparison still required; no GL/browser/phone proof','count':n,'pair':pair,'actual_single_arm_headless_raw_cold':True,'actual_cross_arm_parity_pending':True,'actual_pre_and_post_resume_declared_wire_exact':True,'actual_wire_type_audits':{k:d[k]for k in ('actual_pre_resume_exact','actual_post_resume_pre_camera_exact')},'actual_warm_and_cold_physical_saved_path_sha256_exact':True,'actual_physical_saved':physical,'actual_gl_draw_claim':False,'actual_browser':False,'public':False,'rows':rows}
out.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q,indent=2))
