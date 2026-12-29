#!/usr/bin/env python3
"""Preserve relevant observed real native/game/actual PNG evidence without megabytes of polling."""
import hashlib,json,sys
from pathlib import Path
d=Path(sys.argv[1]);out=Path(sys.argv[2]);r=json.loads((d/'receipt.json').read_text())
def pin(p):
    return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
keys=('scope','private','host','quick_start','tap_to_battle','opening_pass','selection_pass','preview_pass','construction_site_pass','exact_debit_pass','paid_pass','payment','native_completed_pass','displayed_completed_pass','completed_mesh_pass','completed_pass','completed','completed_render_evidence','completed_same_site_mesh','actual_capture_checkpoints','baseline_comparison','actual_completed_art_capture_pass','pass','error','errors')
a={k:r[k] for k in keys if k in r}
o=r.get('opening',{})
a['actual_opening']={k:o[k] for k in ('tick','camera','backend','missing','draws') if k in o}
a['actual_opening']['actualR38GroundViewSubset']=o.get('actualR28Evidence',{}).get('actualR38GroundViewSubset')
a['actual_opening']['actualR38ProjectedGroveContact']=(o.get('woodland') or {}).get('actualR38ProjectedGroveContact')
a['actual_opening']['actualR38LayeredMeadowDrifts']=(o.get('tufts') or {}).get('actualR38LayeredMeadowDrifts')
if (d/'construction-observation.json').is_file():
    p=json.loads((d/'construction-observation.json').read_text());samples=p.get('samples') or []
    a['construction_observation_summary']={k:v for k,v in p.items() if k!='samples'}
    a['construction_observation_summary']['samples_count']=len(samples)
    a['construction_observation_summary']['first_sample']=samples[0] if samples else None
    a['construction_observation_summary']['last_sample']=samples[-1] if samples else None
f=r.get('final_runtime') or {};a['final_runtime']={k:f[k] for k in ('native','displayed','evidence') if k in f}
a['raw_pins']={p.name:pin(p) for p in d.iterdir() if p.is_file() and (p.suffix in ('.json','.png','.log'))}
out.write_text(json.dumps(a,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print('reduced bytes',out.stat().st_size,'pass',a.get('pass'),'raw receipt',a['raw_pins']['receipt.json'])
