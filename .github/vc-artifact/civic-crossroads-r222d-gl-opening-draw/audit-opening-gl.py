from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);n=int(sys.argv[2]);out=Path(sys.argv[3]);h=lambda b:hashlib.sha256(b).hexdigest();r=json.loads(p.read_bytes())
assert r['schema']=='vc-r222d-actual-native-gl-opening-draw-v1' and r['implementation']=='candidate' and r['arm']=='external' and r['count']==n and r['lineage']==3 and r['actual_gl_opening_scope_only'] and not r['actual_raw_cold_claim'] and not r['public'] and not r['webgpu_rendered'] and not r['failures']
assert r['actual_display_server']!='headless' and r['actual_video_adapter']
assert r['initial_mask']>0 and r['final_mask']==r['initial_mask'] and [x['actual_camera_mask']for x in r['native_draw_mask_trace']]==[0,0,r['initial_mask']]
assert all(not x['actual']['model_mutated'] and not x['actual']['native_world_visibility_mutated']for x in r['native_draw_mask_trace'])
rows=r['actual_core_trace'];assert len(rows)==3 and [x['label']for x in rows]==['actual-gl-opening-before','actual-gl-opening-mask-zero','actual-gl-opening-restored']
assert rows[0]['actual_core']==rows[1]['actual_core']==rows[2]['actual_core'] and rows[0]['actual_actor_projection']==rows[1]['actual_actor_projection']==rows[2]['actual_actor_projection'] and rows[0]['actual_core']['tick']==1
s=r['actual_native_frame_stats'];assert len(s)==4 and all(x['actual_model_tick']==1 for x in s);assert [x['actual_camera_mask']for x in s]==[r['initial_mask'],0,0,r['initial_mask']]
for k in ('actual_frame_draw_calls','actual_frame_primitives'):
 assert s[0][k]>0 and s[1][k]<s[0][k] and s[2][k]<s[0][k] and s[3][k]>s[2][k]
o={'scope':'actual native graphical GL opening, real same tick model/projection/fog unchanged, physical draw stats; no raw/cold/phone/browser qualification','count':n,'actual_gl_draw_reduction':True,'actual_display_server':r['actual_display_server'],'actual_video_adapter':r['actual_video_adapter'],'actual_frames':s,'actual_original_mask':r['initial_mask'],'actual_core_sha256':h(json.dumps(rows[0]['actual_core'],sort_keys=True,separators=(',',':')).encode()),'actual_projection_sha256':h(json.dumps(rows[0]['actual_actor_projection'],sort_keys=True,separators=(',',':')).encode()),'actual_receipt_sha256':h(p.read_bytes()),'actual_raw_cold':False,'actual_browser_gpu':False,'public':False}
out.write_text(json.dumps(o,indent=2)+'\n');print(json.dumps(o,indent=2))
