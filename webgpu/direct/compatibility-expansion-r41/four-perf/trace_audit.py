"""Read-only R40 browser receipt forensic summary, no runtime test."""
import hashlib,json,sys,statistics
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vc-r40-smoke/receipt.json')
b=p.read_bytes();trace=json.loads(b)['frame_trace'];rows=trace['tail']
def get(stage, frame=None, sequence=None):
 r=[r for r in rows if r[1]==stage and (frame is None or r[2]==frame) and (sequence is None or r[5]==sequence)]
 if len(r)!=1: raise RuntimeError((stage,frame,sequence,len(r)))
 return r[0]
def delta(a,b):
 return round(b[0]-a[0],3)
render=get('scene-sync-enter',54);end=get('scene-sync-return',54);submit=get('fence-submit-return',54);lease=get('visible-lease-return',54)
schedule=get('frame-schedule',sequence=213);timer=get('schedule-timer-fired',sequence=220);nextframe=get('frame-entry',55);pending=get('gpu-poll-result',55);held=get('actual-native-hold',sequence=223);ready=get('held-gpu-poll-result',56)
selection=get('native-json-parsed',sequence=216);selection_end=get('native-snapshot-return',sequence=216)
ordinary_selected=[r for r in rows if r[1]=='scene-sync-enter' and selection[0]<r[0]<held[0]]
assert not ordinary_selected
assert submit[11]==8 and pending[10]=='pending' and pending[11]==7 and ready[10]=='ready' and ready[11]==8
print(json.dumps({'receipt_sha256':hashlib.sha256(b).hexdigest(),'scope':'Actual R40 retained trace, no new run','frame54_ordinary_scene_sync_ms':delta(render,end),'frame54_post_scene_to_visible_lease_ms':delta(end,lease),'last_visible_lease_to_hold_ms':delta(lease,held),'scheduled_delay_ms':schedule[11],'actual_timer_delay_ms':delta(schedule,timer),'timer_overdue_ms':round(delta(schedule,timer)-schedule[11],3),'timer_to_next_frame_ms':delta(timer,nextframe),'submit8_to_observed_pending_ms':delta(submit,pending),'submit8_to_observed_ready_ms':delta(submit,ready),'selection_snapshot_return_after_parse_ms':delta(selection,selection_end),'no_ordinary_scene_sync_between_selection_and_hold':True,'actual_hold_reason':held[10],'causal_limit':'The observed scheduling and fence completion gap precedes the hold. No new selected-worker preview ran in this interval, so R40 preview cannot be attributed as the cause. Native snapshot work and GPU/host scheduling contributions not separately profiled. No watchdog changes.'},indent=2))
