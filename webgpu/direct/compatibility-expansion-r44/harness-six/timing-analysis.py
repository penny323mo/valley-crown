#!/usr/bin/env python3
"""Receipt-only join of exact same-page monotonic clocks; never runs game."""
import argparse, hashlib, json, math
from pathlib import Path
def num(x): return type(x) in (int,float) and math.isfinite(x)
def delta(a,b):
    return round(b-a,3) if num(a) and num(b) and 0<=a<=b else None
def stamp(x): return tuple(x.get(k) for k in ('session','sequence','tick'))
def goodstamp(x): return all(type(v) is int for v in stamp(x))
def unique_stamp(rows,x):
    hits=[z for z in rows if goodstamp(x) and stamp(z)==stamp(x)]
    return hits[0] if len(hits)==1 else None
def overlaps(tasks,a,b):
    if not (num(a) and num(b) and b>=a):return []
    return [dict(start_ms=t['startTime'],duration_ms=t['duration'],end_ms=t['startTime']+t['duration'],covers_window=t['startTime']<=a and t['startTime']+t['duration']>=b)
            for t in tasks if num(t.get('startTime')) and num(t.get('duration')) and t['startTime']<b and t['startTime']+t['duration']>a]
def analyze(path):
    data=Path(path).read_bytes(); x=json.loads(data)
    result=x.get('interaction_result') or {}
    out={'schema':'vc-receipt-clock-join/1','source_receipt_sha256':hashlib.sha256(data).hexdigest(),
         'source_schema':x.get('schema'),'exact_native_ack':result.get('exact_native_camera_ack') is True,
         'exact_visible_frame_gate':result.get('exact_visible_frame_timing') is True,
         'actual_touch_sent':(x.get('interaction_gesture') or {}).get('actual_touch_sent') is True,
         'cdp_call_elapsed_ms_separate_clock':(x.get('interaction_gesture') or {}).get('cdp_call_elapsed_ms'),
         'caveats':['Browser clocks only; CDP call elapsed uses separate Python monotonic clock and must not be subtracted.',
                    'Host return to draw start includes uninstrumented work; not established GPU or main-thread queue time.',
                    'Draw commit is logical projection, not physical display, GPU completion, or phone latency.',
                    'Long-task overlaps are correlation, not attribution; bounded observer buffer may omit earlier tasks.',
                    'Gesture release zoom only, never evidence of pan/live motion.']}
    if not result: out['status']='no_interaction_result';return out
    req=result.get('request') or {}; ack=result.get('reply') or {};w=result.get('host_timing_witness') or {}; sync=w.get('syncTiming') or [];tasks=w.get('longTasks') or []
    trace=result.get('pointer_trace') or []; exact=[e for e in trace if e.get('predicate')=='exact-current' and e.get('projection')==e.get('native') and goodstamp(e.get('native') or {})]
    pointers=[]
    for z in trace:
        event=z.get('eventTimestampMs'); handler=z.get('at')
        d=delta(event,handler);claimed=z.get('eventDispatchLagMs')
        pointers.append({'event':z.get('event'),'pointer_id':z.get('pointerId'),'predicate':z.get('predicate'),'native':z.get('native'),
                         'event_ms':event,'handler_ms':handler,'event_to_handler_ms':d,
                         'reported_lag_consistent':d is not None and num(claimed) and abs(d-claimed)<0.001,
                         'overlapping_long_tasks':overlaps(tasks,event,handler)})
    out['pointer_events']=pointers
    sr=unique_stamp(sync,req);a=unique_stamp(sync,ack)
    out['source_stamp']={k:req.get(k) for k in ('session','sequence','tick')}
    out['ack_stamp']={k:ack.get(k) for k in ('session','sequence','tick')}
    if sr and req.get('projection')==out['source_stamp'] and req.get('packetReceivedAt')==sr.get('packetReceivedAt'):
        rb=req.get('drawBeganAt');rc=req.get('drawCommittedAt');done=sr.get('done');recv=sr.get('packetReceivedAt')
        out['source_frame']={'received_ms':recv,'host_return_ms':done,'draw_start_ms':rb,'draw_commit_ms':rc,
                             'packet_to_host_return_ms':delta(recv,done),'host_return_to_draw_ms':delta(done,rb),
                             'draw_to_logical_commit_ms':delta(rb,rc),'packet_to_commit_ms':delta(recv,rc),
                             'pre_draw_long_tasks':overlaps(tasks,done,rb)}
    releases=[e for e in exact if e.get('event')=='pointerup' and e.get('projection')==req.get('projection') and num(e.get('at'))]
    if not (out['exact_native_ack'] and releases and a and ack.get('accepted') is True and ack.get('request_id')==req.get('id')):
        out['status']='no_exact_joined_ack';return out
    release=max(releases,key=lambda e:e['at']);t0=release['at'];ack_at=a.get('packetReceivedAt'); sent=req.get('sentAt')
    out['release_ack']={'release_ms':t0,'send_ms':sent,'validated_ack_packet_ms':ack_at,'release_to_send_ms':delta(t0,sent),
                        'send_to_ack_packet_ms':delta(sent,ack_at),'release_to_ack_packet_ms':delta(t0,ack_at),
                        'event_timestamp_to_ack_packet_ms':delta(release.get('eventTimestampMs'),ack_at)}
    timing=result.get('camera_timing') or {};frame=timing.get('frame') or {};ta=timing.get('ack') or {}
    if out['exact_visible_frame_gate'] and timing.get('status')=='matching-visible-render-committed' and ta.get('request_id')==ack.get('request_id') and stamp(frame)[0]==stamp(ack)[0] and frame.get('sequence',-1)>=ack.get('sequence',0) and timing.get('releasedAt')==t0 and timing.get('sentAt')==sent:
        draw=frame.get('drawCommittedAt');obs=frame.get('observedAt');ta_at=ta.get('at')
        out['matching_frame']={'kind':'instrumented logical commit, not physical display','stamp':{k:frame.get(k) for k in ('session','sequence','tick')},
                              'ack_timer_ms':ta_at,'draw_commit_ms':draw,'observed_ms':obs,
                              'release_to_commit_ms':delta(t0,draw),'release_to_observation_ms':delta(t0,obs),
                              'ack_timer_to_commit_ms':delta(ta_at,draw),'validated_packet_to_timer_ms':delta(ack_at,ta_at),
                              'event_release_to_commit_ms':delta(release.get('eventTimestampMs'),draw),
                              'between_ack_and_commit_long_tasks':overlaps(tasks,ack_at,draw)}
        out['status']='exact_frame_timer'
    else:
        obs=x.get('interaction_observation') or {};r=(obs.get('presentation') or {}).get('renderer') or {};when=obs.get('at')
        if goodstamp(r) and r.get('session')==ack.get('session') and r.get('sequence',-1)>=ack.get('sequence',0) and r.get('tick',-1)>=ack.get('tick',0) and r.get('actualCamera')==ack.get('camera') and delta(ack_at,when) is not None:
            out['matching_frame']={'kind':'matching camera observed by timestamp; upper bound, exact first commit unknown',
                                  'stamp':{k:r.get(k) for k in ('session','sequence','tick')},'observed_ms':when,
                                  'release_to_observation_ms':delta(t0,when),'ack_packet_to_observation_ms':delta(ack_at,when),
                                  'between_ack_and_observation_long_tasks':overlaps(tasks,ack_at,when)}
            out['status']='matching_camera_observation_only'
        else:out['status']='no_exact_matching_camera_frame'
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('receipt');p.add_argument('--output');a=p.parse_args();out=json.dumps(analyze(a.receipt),indent=2,ensure_ascii=False)+'\n'
    if a.output: Path(a.output).write_text(out)
    else:print(out,end='')
