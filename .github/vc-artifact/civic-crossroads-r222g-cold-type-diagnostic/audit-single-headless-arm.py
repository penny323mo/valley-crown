from pathlib import Path
import hashlib,json,sys
d=Path(sys.argv[1]);n=int(sys.argv[2]);pair=sys.argv[3];out=Path(sys.argv[4]);impl,arm=pair.split('-');h=lambda b:hashlib.sha256(b).hexdigest();receipt={};rows={}
assert pair in ('official-native','candidate-native','candidate-external') and n in (2,4,6)
for phase in ('save','continue'):
 p=d/(phase+'.receipt.json');r=json.loads(p.read_bytes());receipt[phase]=r
 assert (d/(phase+'.exit')).read_text().strip()=='0' and r['schema']=='vc-r222-actual-native-draw-mask-parity-v1' and r['implementation']==impl and r['arm']==arm and r['phase']==phase and r['count']==n and r['lineage']==3 and not r['failures'] and not r['webgpu_rendered'] and not r['public']
 assert r['checks']>=(74 if phase=='save' else 14) and r['initial_mask']>0 and r['final_mask']==r['initial_mask']
 expected=([0,0,r['initial_mask'],0,r['initial_mask'],0,r['initial_mask'],0]if phase=='save'else [0])if arm=='external'else []
 assert [q['actual_camera_mask']for q in r['native_draw_mask_trace']]==expected and all(not q['actual']['model_mutated'] and not q['actual']['native_world_visibility_mutated']for q in r['native_draw_mask_trace'])
 rows[phase]={'actual_receipt_sha256':h(p.read_bytes()),'checks':r['checks'],'actual_core_trace_rows':len(r['actual_core_trace']),'actual_saved_transport_sha256':r['actual_saved_transport_sha256']}
a,b=receipt['save'],receipt['continue'];physical=a['actual_saved_physical'];assert physical==b['actual_saved_physical'] and physical['decoded_sha256']==a['actual_saved_transport_sha256'] and physical['path']==f'user://realm-session-civic-crossroads-timber-v1-{n}.json' and len(physical['raw_sha256'])==64 and physical['files'][physical['path'].split('/')[-1]]==physical['raw_sha256']
assert b['actual_cold']['actual_original_physical_path']==physical['path'] and b['actual_cold']['actual_original_physical_raw_sha256']==b['actual_cold']['actual_physical_raw_sha256_after_resume']==physical['raw_sha256']
assert len(a['actual_saved_transport_sha256'])==64 and b['actual_saved_transport_sha256']==a['actual_saved_transport_sha256'] and b['actual_cold']['actual_distinct_process'] and b['actual_cold']['actual_resumed'] and b['actual_cold']['actual_saved_bytes_unchanged']
q={'scope':'actual isolated headless arm with exact original warm/raw/save/cold QA; separate arm comparison still required; no GL/browser/phone proof','count':n,'pair':pair,'actual_single_arm_headless_raw_cold':True,'actual_cross_arm_parity_pending':True,'actual_warm_and_cold_physical_saved_path_sha256_exact':True,'actual_physical_saved':physical,'actual_gl_draw_claim':False,'actual_browser':False,'public':False,'rows':rows}
out.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q,indent=2))
