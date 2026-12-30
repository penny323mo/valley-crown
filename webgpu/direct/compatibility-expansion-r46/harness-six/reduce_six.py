#!/usr/bin/env python3
"""Retain actual scoped preview receipt and durable final state without repeating every 1s poll."""
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);r=json.loads(p.read_text())
keys=('schema','scope','origin','pass','visual_pass','runner_sha256','ore_source_contract','opening_seconds','opening','later','trusted_canvas_touches','legacy_before','legacy_after','storage_before','storage_after','bridge_before','preview_touch','preview_touch_sent','post_press','preview_before','preview_after','actual_preview_screenshot','actual_partial_preview_screenshot','actual_visual_bracket','historical_baseline_comparison','budget_end_scope','diagnostic_unqualified_screenshot','interaction_toggle_touch','interaction_gesture','interaction_result','interaction_cdp_error_readback','interaction_observation','interaction_not_attempted','interaction_pass','capture_failed_live_readback','preview_failure','preview_failure_live_readback','last_preview_readback','before_close','close_touch','after_close','native_continued_after_close','native_after_close','legacy_after_preview','storage_after_preview','final_pre_cleanup_readback','failure','outer_failure','errors','console_error','requests_failed','elapsed_seconds')
d={k:r[k] for k in keys if k in r}
q=r.get('polls') or [];d['poll_count']=len(q)
d['phase_transitions']=[]
last=None
for x in q:
 k=(x.get('phase'),x.get('attempt_phase'),x.get('scene_stage'),x.get('fault'),x.get('scene_error'))
 if k!=last:
  d['phase_transitions'].append({y:x.get(y) for y in ('elapsed_s','phase','attempt_phase','attempt_scene_phase','scene_stage','fault','scene_error','native_sequence','renderer_sequence','actual_frame','accepted_packets','rejected_packets')});last=k
# Repeated final and after-close host attempt snapshots may include complete
# histories of renderer receipts. Keep full before/after proof, full final
# latest attempt, and compact other samples; raw archive preserves all bytes.
def compress_readback(v):
    if not isinstance(v,dict):return v
    o=v.copy();h=o.get('presentation')
    if isinstance(h,dict):
        h=h.copy();h.pop('previewAttemptHistory',None)
        for k in ('previewAttempt','lastPreviewAttempt'):
            if isinstance(h.get(k),dict):
                a=h[k].copy();a.pop('renderer',None);a.pop('phaseEvents',None);a.pop('events',None);h[k]=a
        o['presentation']=h
    return o
for key in ('bridge_before','post_press','last_preview_readback','preview_before','preview_after','before_close','after_close','preview_failure_live_readback'):
    if key in d:d[key]=compress_readback(d[key])
if isinstance(d.get('final_pre_cleanup_readback'),dict):
    h=d['final_pre_cleanup_readback'].get('presentation') or {};h.pop('previewAttemptHistory',None)
d['raw_receipt']={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
out.write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({'pass':d.get('pass'),'preview_failure':d.get('preview_failure'),'failure':d.get('failure'),'poll_count':d['poll_count'],'raw_receipt':d['raw_receipt'],'bytes_reduced':out.stat().st_size}))
