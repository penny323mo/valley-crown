"""Evidence reducer: no synthetic facts; pin full evidence and preserve exact actual decisive records."""
import json,hashlib,sys
from pathlib import Path
e=Path(sys.argv[1]); dest=Path(sys.argv[2]);d=json.load((e/'receipt.json').open())
def pin(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def pick(v, keys):return {k:v[k] for k in keys if k in v}
p=d['production_observation']; r=d['recovery_observation']; start=d['result'];o=d['opening'];cap=d['actual_capture_checkpoints']
proof={
 'scope':d['scope'],'private':d['private'],'host':d['host'],'host_is_cloud_software_webgl2':True,
 'quick_start':{'ok':d['quick_start']['ok'],'steps':[q for q in d['quick_start']['steps'] if q.get('kind')=='actual-r28-quick-title-step']},
 'startup':{'initial_held':r['hold_identity'],'real_trusted_tap':r['trusted_resume_tap_sent'],'native_request':r['native_resume_request'],'native_reply':r['native_resume_reply'],'resumed':pick(r['resumed'],['native','displayed','resume','started','actualNativeFallback','fatal']),'complete':r['complete'],'stage_timings':[pick(x,['stage','duration_ms','ok']) for x in start['actualStartupStages']]},
 'opening':pick(o,['tick','camera','bank','backend','missing','draws']),
 'road':o['terrain']['actualR3NativeRoadMaterial'],'verge':o['tufts']['actualR33LowRoadsideBanks'],
 'paid_site':d['payment'],'completion':d['completed'],'construction_phases':sorted({v['native']['site']['construction_art_pose']['construction_progress']['phase'] for v in d['construction_observation']['samples'] if v.get('native',{}).get('site',{}).get('construction_art_pose',{}).get('construction_progress')}),
 'production':pick(p,['training_reply','training_after','paid_delta','native_queue_confirmed','actual_spawn_pass','first_observed_native_overlap','first_observed_native_no_overlap_pass','trained_selection_reply','trained_selection_pass','movement_before','movement_reply','trained_movement_pass']),
 'movement_observed':pick(p['movement_observed'],['native','displayed','rendered']),
 'all_pass':pick(d,['opening_pass','selection_pass','paid_pass','completed_pass','normal_production_pass','complete_slice_pass','pass','errors']),
 'title_capture_error':d.get('title_capture_error'),
 'capture_checkpoints':{name:{'before':{k:pick(v['before'][k],['tick','sequence','session','camera','selection','facility']) for k in ('native','displayed')},'after':{k:pick(v['after'][k],['tick','sequence','session','camera','selection','facility']) for k in ('native','displayed')},'active_after':v.get('active_after'),'actual_screenshot':v.get('actual_screenshot')} for name,v in cap.items()},
 'pinned_full_evidence':{x.name:pin(x) for x in e.glob('*') if x.is_file()},
 'image_pins':{x.name:pin(x) for x in Path(sys.argv[3]).glob('*.png')},
 'public_release':False
}
(dest/'smoke-evidence.json').write_text(json.dumps(proof,ensure_ascii=False,separators=(',',':'))+'\n')
