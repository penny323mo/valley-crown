#!/usr/bin/env python3
"""Reduced receipt from one real R39 smoke, preserves exact raw file pins; do not infer a pass."""
import hashlib,json,sys
from pathlib import Path
d=Path(sys.argv[1]);out=Path(sys.argv[2]);r=json.loads((d/'receipt.json').read_text())
keys=('scope','private','host','quick_start','tap_to_battle','opening_pass','opening_keep_gate','actual_capture_checkpoints','baseline_comparison','pinch_plan','pinch_trusted_cdp_attempted','pinch_trusted_cdp_sent','actual_pinch','pass','failure','errors','art_gate_failure','failure_art_observation')
a={k:r[k] for k in keys if k in r}
f=r.get('final_runtime') or r.get('runtime_stop') or {};a['final_runtime']={k:({q:f[k].get(q) for q in ('session','tick','sequence','active','paused','input_allowed','recovery')} if isinstance(f[k],dict) else f[k]) for k in ('native','displayed','fatal','actualNativeFallback') if k in f}
# Keep actual identity/geometry/camera brackets, but compact original full native/art rows into the exact gate and key values. Raw receipt is pinned below.
def narrow(q):
    if not isinstance(q,dict):return q
    n={k:q.get(k) for k in ('native','displayed','render','fatal','nativeFallback','viewport','canvas','visible_site_pin_count') if k in q}
    for k in ('native','displayed'):
        if isinstance(n.get(k),dict):
            x=n[k].copy();r=x.get('authority') or {};x['authority']={j:r.get(j) for j in ('key','id','kind','team','complete','cell','pose','cells') if j in r};n[k]=x
    if isinstance(n.get('render'),dict):
        x=n['render'].copy();r=x.get('row') or {};x['row']={j:r.get(j) for j in ('id','kind','triangles','actual_current_occupied_cells','actual_full_triangle_sat','world','yaw') if j in r};c=r.get('actual_keep_court') or {};x['row']['actual_keep_court']={j:c.get(j) for j in ('actualR39HallGallery','actualR39QualifiedTotalTriangles') if j in c};n['render']=x
    return n
for q in (a.get('actual_capture_checkpoints') or {}).values():
    for k in ('before','after'):
        if k in q:q[k]=narrow(q[k])
if isinstance(a.get('actual_pinch'),dict):
    for k in ('before','after'):
        if k in a['actual_pinch']:a['actual_pinch'][k]=narrow(a['actual_pinch'][k])
a['raw_pins']={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in d.iterdir() if p.is_file() and p.suffix in ('.json','.png','.log')}
out.write_text(json.dumps(a,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print(json.dumps({'pass':a.get('pass'),'opening_pass':a.get('opening_pass'),'capture_names':list((a.get('actual_capture_checkpoints') or {}).keys()),'raw_receipt':a['raw_pins']['receipt.json']}))
