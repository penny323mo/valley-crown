"""Bounded factual R37 receipt projection. Preserve exact raw SHA for full evidence."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2]);d=json.load((root/'receipt.json').open())
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def pick(o,keys):return {k:o[k] for k in keys if isinstance(o,dict) and k in o}
o=d.get('opening') or {};r=d.get('recovery_observation') or {};sc=d.get('scout_observation') or {};s=d.get('result') or {}
def clip(v,depth=0):
 if depth>8:return None
 if isinstance(v,dict):return {k:clip(x,depth+1) for k,x in v.items() if k not in ('current_b64','explored_b64','known_b64','known_terrain_b64','base64','encoded','terrain_height_b64')}
 if isinstance(v,list):return [clip(x,depth+1) for x in (v if len(v)<=20 else v[:12]+v[-8:])]
 if isinstance(v,str) and len(v)>1800:return {'original_utf8_bytes':len(v.encode()),'sha256':hashlib.sha256(v.encode()).hexdigest(),'preview':v[:160]}
 return v
def find37(v,prefix='',depth=0):
 q={}
 if depth>8:return q
 if isinstance(v,dict):
  for k,x in v.items():
   path=f'{prefix}.{k}' if prefix else k
   if 'r37' in k.lower():q[path]=clip(x)
   elif isinstance(x,(dict,list)):q.update(find37(x,path,depth+1))
 elif isinstance(v,list):
  for i,x in enumerate(v[:128]):q.update(find37(x,f'{prefix}.{i}',depth+1))
 return q
caps={}
for name,v in d.get('actual_capture_checkpoints',{}).items():
 caps[name]={'before':{k:pick(v.get('before',{}).get(k,{}),['session','tick','sequence','camera','selection','facility','backend','missing']) for k in ['native','displayed','render']},'after':{k:pick(v.get('after',{}).get(k,{}),['session','tick','sequence','camera','selection','facility']) for k in ['native','displayed']},'active_after':v.get('active_after'),'actual_screenshot':v.get('actual_screenshot')}
# No fabricated pass: report only actual observed keys; failures survive.
proof={'scope':d.get('scope'),'private':d.get('private'),'host':d.get('host'),'quick_start':d.get('quick_start'),
 'title_entry_before':d.get('title_entry_before'),'title_entry_trusted_tap_sent':d.get('title_entry_trusted_tap_sent'),
 'startup':{'initial_held':r.get('hold_identity'),'real_trusted_tap':r.get('trusted_resume_tap_sent'),'native_request':r.get('native_resume_request'),'native_reply':r.get('native_resume_reply'),'resumed':pick(r.get('resumed',{}),['native','displayed','resume','started','actualNativeFallback','fatal']),'complete':r.get('complete'),'stage_timings':[pick(x,['stage','duration_ms','ok']) for x in s.get('actualStartupStages',[])]},
 'opening':pick(o,['tick','camera','bank','backend','missing','draws']),'r37_scene_receipts':find37(o),
 'group_observation':clip(d.get('group_observation') or d.get('gather_observation') or d.get('group_gather_observation') or {}), 'action_details':clip({k:v for k,v in d.items() if ('group' in k or 'cargo' in k or 'gather' in k) and k not in ('opening',)}),'failure_live_atlas':d.get('failure_live_atlas'),'failure_action_observation':d.get('failure_action_observation'),'runtime_capture_error':d.get('runtime_capture_error'),'capture_checkpoints':caps,
 'pass':pick(d,['opening_pass','complete_slice_pass','same_session_recovery_pass','pass','failure','errors','opening_capture_error']),
 'runtime_stop':clip(pick(d.get('runtime_stop') or d.get('final_runtime') or {},['started','fatal','native','displayed','safeRecoveryEvidence','actualR28RenderDiagnostics'])),
 'raw_receipt':pin(root/'receipt.json'),'image_pins':{p.name:pin(p) for p in root.glob('*.png')},'public_release':False}
out.write_text(json.dumps(proof,ensure_ascii=False,separators=(',',':'))+'\n')
print('receipt',pin(out))
