from pathlib import Path
import hashlib,json,sys
d=Path(sys.argv[1]);n=int(sys.argv[2]);out=Path(sys.argv[3]);h=lambda b:hashlib.sha256(b).hexdigest();p=d/'actual-native-parity.json';a=json.loads(p.read_bytes())
assert a['count']==n and a['actual_default_optout_exact'] and a['actual_external_native_raw_model_parity'] and a['actual_cold_continue_all_arms'] and not a['actual_rendered_browser_gpu'] and not a['public']
rows={}
for arm in ('official-native','candidate-native','candidate-external'):
 for phase in ('save','continue'):
  p2=d/arm/(phase+'.receipt.json');r=json.loads(p2.read_bytes());log=(p2.parent/(phase+'.log')).read_text()
  assert r['count']==n and not r['failures'] and (p2.parent/(phase+'.exit')).read_text().strip()=='0'
  # Headless backend's rendering counters, if present, are not real GL draws.
  rows[arm+'-'+phase]={'receipt_sha256':h(p2.read_bytes()),'checks':r['checks'],'actual_core_trace_rows':len(r['actual_core_trace']),'actual_saved_transport_sha256':r['actual_saved_transport_sha256']}
o={'scope':'actual headless native model/current fog/projection/commands/save/cold parity; actual mask property and restoration only; no physical render, draw reduction, browser or device claim','map_count':n,'actual_headless':True,'actual_core_model_projection_raw_cold_parity':True,'actual_default_optout_exact':True,'actual_native_camera_mask_property':True,'actual_native_gl_draw_reduction':False,'actual_gpu_browser':False,'public':False,'exact_native_parity_sha256':h(p.read_bytes()),'rows':rows}
out.write_text(json.dumps(o,indent=2)+'\n');print(json.dumps(o,indent=2))
