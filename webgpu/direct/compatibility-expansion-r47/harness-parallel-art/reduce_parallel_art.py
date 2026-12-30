#!/usr/bin/env python3
"""Retain actual qualification and historical baseline proof, omit repeated polls."""
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);dst=Path(sys.argv[2]);raw=p.read_bytes();r=json.loads(raw)
o={k:v for k,v in r.items() if k!='polls'}
for key in ('actual_native_opening','native_later','last_preview_readback','budget_end_readback','preview_before','preview_after','after_close','final_pre_cleanup_readback'):
 d=o.get(key)
 if isinstance(d,dict) and isinstance(d.get('presentation'),dict):
  h=d['presentation'];h.pop('previewAttemptHistory',None)
  for k in ('previewAttempt','lastPreviewAttempt'):
   if isinstance(h.get(k),dict):
    q=h[k];q.pop('renderer',None);q.pop('events',None);q.pop('phaseEvents',None)
o['poll_count']=len(r.get('polls',[]));o['phase_transitions']=[];last=None
for q in r.get('polls',[]):
 state=(q.get('phase'),q.get('packet_fault'),q.get('preview_fault'),q.get('actual_frame'))
 if state!=last:o['phase_transitions'].append(q);last=state
o['raw_receipt']={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()};dst.write_text(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({'pass':o.get('pass'),'native_pass':o.get('native_pass'),'visual_pass':o.get('visual_pass'),'poll_count':o['poll_count'],'raw_receipt':o['raw_receipt'],'bytes_reduced':dst.stat().st_size}))
