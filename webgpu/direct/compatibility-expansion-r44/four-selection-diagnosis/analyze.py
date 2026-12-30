"""Read-only extract from actual frozen R43 failed selection receipt."""
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]); raw=p.read_bytes(); d=json.loads(raw); aim=d['worker_aim']; obs=d['failure_action_observation']; ev=obs['trustedEvents']; tr=d['frame_trace']['tail']
assert len(ev)==2 and ev[0]['event']=='down' and ev[1]['event']=='up' and all(x['trusted'] and x['target']=='battlefield' for x in ev)
a,b=(x['at'] for x in ev)
prev=[r for r in tr if r[1]=='scene-sync-return' and r[0]<a and r[10]=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'][-1]
following=[r for r in tr if r[1]=='scene-sync-return' and r[0]>b and r[10]=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'][0]
native=[r for r in tr if r[1]=='native-snapshot-return' and r[0]<a][-1]
polls=[r for r in tr if r[1]=='gpu-poll-result' and prev[0]<r[0]<a]
before=[r for r in tr if r[1]=='native-snapshot-return' and r[0]<b][-1]
assert d['selection']['request'] is None and d['selection']['reply'] is None and all(x['request_id']<=aim['priorRequest'] for x in obs['requests']+obs['replies'])
assert prev[3]==native[3]==following[3]==aim['session']
def narrow(r): return {'wall_ms':r[0],'stage':r[1],'frame':r[2],'session':r[3],'tick':r[4],'sequence':r[5],'detail':r[10],'value':r[11]}
q=next(x for x in obs['native']['actors'] if x['id']==aim['id'])
print(json.dumps({'schema':'vc-r44-actual-r43-four-selection-diagnosis/1','source_receipt_sha256':hashlib.sha256(raw).hexdigest(),'source_receipt_bytes':len(raw),'failure':d['failure'],'worker_aim':aim,'trusted_pointer_down_up':ev,'pointer_duration_ms':round(b-a,3),'last_admitted_visible_scene_submit':narrow(prev),'native_before_down':narrow(native),'native_before_up':narrow(before),'visible_scene_submit_age_at_down_ms':round(a-prev[0],3),'visible_to_native_sequence_lag_at_down':native[5]-prev[5],'visible_to_native_tick_lag_at_down':native[4]-prev[4],'preceding_gpu_poll_results':[narrow(r) for r in polls],'next_admitted_visible_scene_submit':narrow(following),'up_to_next_scene_submit_ms':round(following[0]-b,3),'native_session_battle_unpaused_at_later_observation':obs['native']['active'] and not obs['native']['paused'],'later_native_worker':{'id':q['id'],'world':q['world'],'tick':obs['native']['tick'],'sequence':obs['native']['sequence']},'native_selection_requests':0,'exact_ui_denial':None,'passive_pointer_anchors_not_retained_in_receipt':True,'scope':'Actual frame trace scene submission and event observations; GPU display/completion, exact branch and edge positions are absent, no causal claim or hardware inference.'},ensure_ascii=False,indent=2))
