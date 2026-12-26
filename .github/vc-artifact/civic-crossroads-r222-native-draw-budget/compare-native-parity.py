"""Independent exact actual paired native raw/authority and frame-stat proof, not browser."""
from pathlib import Path
import argparse,json,hashlib
p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('count',type=int);p.add_argument('output');a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();P=Path
root=P(a.root);out={'scope':'actual native original/candidate optout/external raw, exact mask lifecycle separate frame stats, no browser GPU/public claim','count':a.count,'phases':{},'public':False,'actual_rendered_browser_gpu':False};receipt={}
arms=[('official-native','official','native'),('candidate-native','candidate','native'),('candidate-external','candidate','external')]
for name,impl,arm in arms:
 for phase in ('save','continue'):
  path=root/name/(phase+'.receipt.json');raw=path.read_bytes();r=json.loads(raw);receipt[(name,phase)]=r
  assert (root/name/(phase+'.exit')).read_text().strip()=='0'
  assert r['schema']=='vc-r222-actual-native-draw-mask-parity-v1' and r['arm']==arm and r['implementation']==impl and r['phase']==phase and r['count']==a.count and r['lineage']==3 and r['native_only'] and not r['webgpu_rendered'] and not r['public'] and not r['failures']
  assert r['actual_saved_transport_sha256'] and len(r['actual_saved_transport_sha256'])==64 and r['initial_mask']>0 and r['final_mask']==r['initial_mask']
  assert r['checks']>=(73 if phase=='save' else 12)
  if phase=='continue':assert r['actual_cold']['actual_distinct_process'] and r['actual_cold']['actual_resumed'] and r['actual_cold']['actual_saved_bytes_unchanged'] and r['actual_saved_transport_sha256']==receipt[(name,'save')]['actual_saved_transport_sha256']
  out['phases'][name+'-'+phase]={'receipt_sha256':H(raw),'checks':r['checks'],'actual_saved_transport_sha256':r['actual_saved_transport_sha256'],'actual_native_frame_stats':r['actual_native_frame_stats']}
for phase in ('save','continue'):
 x,y,z=[receipt[(n,phase)]for n,_,_ in arms]
 assert x['actual_core_trace']==y['actual_core_trace']==z['actual_core_trace'], 'actual raw/model/current fog/projection parity HOLD '+phase
 assert x['initial_mask']==y['initial_mask']==z['initial_mask']
 assert x['native_draw_mask_trace']==y['native_draw_mask_trace']==[]
 expected=([0,0,z['initial_mask'],0,z['initial_mask'],0,z['initial_mask'],0] if phase=='save' else [0])
 assert [r['actual_camera_mask']for r in z['native_draw_mask_trace']]==expected
 assert all(not r['actual']['model_mutated'] and not r['actual']['native_world_visibility_mutated']for r in z['native_draw_mask_trace'])
 out['actual_core_trace_matches_'+phase]=len(x['actual_core_trace'])
z=receipt[('candidate-external','save')]
stats=z['actual_native_frame_stats'];base=next(r for r in stats if r['label']=='actual original matched native before')
supp=[r for r in stats if r['actual_camera_mask']==0 and r['actual_model_tick']==base['actual_model_tick']]
out['actual_original_frame']=base;out['actual_suppressed_same_tick_frames']=supp
out['actual_native_draw_reduction_observed']=bool(base['actual_frame_draw_calls']>0 and supp and all(r['actual_frame_draw_calls']<base['actual_frame_draw_calls'] for r in supp))
out['actual_default_optout_exact']=True;out['actual_external_native_raw_model_parity']=True;out['actual_cold_continue_all_arms']=True
P(a.output).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items()if k!='phases'},indent=2))
