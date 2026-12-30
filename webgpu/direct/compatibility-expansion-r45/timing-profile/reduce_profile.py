#!/usr/bin/env python3
"""Read-only interval join; never launch game/browser. Source-only, not tested."""
import argparse, json, hashlib, math
from pathlib import Path
def number(x):return type(x) in (int,float) and math.isfinite(x)
def stamp(x):return tuple(x.get(k) for k in ('session','sequence','tick')) if isinstance(x,dict) else (None,None,None)
def validstamp(x):return all(type(a) is int and a>=0 for a in stamp(x))
def inside(r,a,b):return number(a) and number(b) and r['startMs']<=a<=b<=r['endMs']
def ms(t0,t1):return round(t1-t0,3) if number(t0) and number(t1) and t1>=t0 else None
def unique(xs):return xs[0] if len(xs)==1 else None
def digest(b):return hashlib.sha256(b).hexdigest()
def reduce(data):
 # The planned harness embeds source-only profile result in its *same* receipt,
 # not an independently paired JSON file; page monotonic values cannot be
 # compared across different navigations/rooms. Require explicit page witness.
 p=data.get('timing_profile') or {};r=data.get('interaction_result') or {};q=r.get('request') or {}
 res={'schema':'vc-r46-one-gesture-profile-reduction/1','status':'inconclusive','scope':'same-page monotonic timing only; no physical pixels, iPhone, or causal attribution'}
 if p.get('schema')!='vc-r46-timing-profile/1' or not p.get('used') or not r.get('exact_native_camera_ack') or not validstamp(q) or p.get('clockTimeOriginMs')!=data.get('timing_profile_same_page_time_origin_ms') or not number(p.get('clockTimeOriginMs')):
  res['missing']='embedded same-page profile and exact admitted request';return res
 rows=[a for a in p.get('rows',[]) if number(a.get('startMs')) and number(a.get('endMs')) and a['startMs']<=a['endMs']]
 res['profile_capture']={k:p.get(k) for k in ('armedAt','deadline','stoppedAt','readAt','maxSpans','dropped','incomplete','markFailures','reason')}
 source=stamp(q);recv=q.get('packetReceivedAt');draw=q.get('drawBeganAt');commit=q.get('drawCommittedAt')
 if not all(number(v) for v in (recv,draw,commit)) or not recv<=draw<=commit:
  res['missing']='exact source packet/draw/commit clock';return res
 def of(label):return [x for x in rows if x['label']==label]
 def match(label,stampvalue):return [x for x in of(label) if stamp(x.get('stamp'))==stampvalue]
 host=unique([x for x in match('host.receive',source) if inside(x,recv,recv)])
 run=unique([x for x in match('pump.run',source) if inside(x,draw,commit)])
 phase=unique([x for x in match('pump.phase-draw',source) if inside(x,draw,draw)])
 if not host or not run or not phase:
  res['missing']='unique time-and-stamp matching host receive, pump run and draw phase';return res
 # Queue closure and callback begin consecutive instrumentation marks:
 # enforce ordering and no intervening pump.run start; if coalesced, stamp
 # explicitly identifies the originally scheduled and consumed packet.
 queueCandidates=[x for x in of('pump.queued') if stamp(x.get('consumedStamp'))==source and x['endMs']<=run['startMs'] and not any(x['endMs']<=z['startMs']<run['startMs'] for z in of('pump.run'))]
 queued=unique(queueCandidates)
 if not queued:
  res['missing']='unique queued span consumed by identified run';return res
 native=unique([x for x in of('native.wasm-callback') if inside(x,host['startMs'],host['endMs'])])
 nit=unique([x for x in of('native.iter') if native and inside(x,native['startMs'],native['endMs'])])
 res.update(status='joined-native-envelope' if native and nit else 'joined-host-pump-native-envelope-absent-or-ambiguous',
  source_stamp=dict(zip(('session','sequence','tick'),source)),
  queue_scheduled_stamp=queued.get('stamp'),queue_consumed_stamp=queued.get('consumedStamp'),coalesced=stamp(queued.get('stamp'))!=source,
  source_clocks_ms={'validated_packet':recv,'draw_start':draw,'logical_commit':commit},
  core_spans={k:v for k,v in [('host',host),('queued',queued),('run',run),('phase',phase),('native_callback',native),('native_iteration',nit)]},
  intervals_ms={'host_receive_wall':ms(host['startMs'],host['endMs']),'host_return_to_run_start':ms(host['endMs'],run['startMs']),'host_return_to_draw_start':ms(host['endMs'],draw),'queue_wait':ms(queued['startMs'],queued['endMs']),'run_start_to_draw_phase_stamp':ms(run['startMs'],draw),'draw_stamp_to_logical_commit':ms(draw,commit)})
 if native and nit:
  res['intervals_ms'].update(native_callback_before_host_receive=ms(native['startMs'],host['startMs']),native_callback_after_host_return=ms(host['endMs'],native['endMs']),native_callback_return_to_iter_end=ms(native['endMs'],nit['endMs']),native_iter_end_to_run_start=ms(nit['endMs'],run['startMs']))
 # Only spans fully inside this exact frame, and same stamp.
 res['exact_nested_scene_intervals_ms']={label:[ms(x['startMs'],x['endMs']) for x in match(label,source) if inside(run,x['startMs'],x['endMs'])] for label in ('pump.draw','scene.geometry','scene.actors-and-fit','scene.contact','scene.render-submit','scene.receipt','pump.phase-presented')}
 res['limits']=['Intervals may nest; never sum nested spans.','Native callback includes embedded JS and can include engine render/other work, not just simulation.','No exact physical compositor/GPU latency.','If a required interval or matching span is absent, do not retry.']
 return res
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('receipt',type=Path);a.add_argument('--output',type=Path);opt=a.parse_args();raw=opt.receipt.read_bytes();result=reduce(json.loads(raw));result['receipt_sha256']=digest(raw);msg=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
 if opt.output:opt.output.write_text(msg)
 else:print(msg,end='')
