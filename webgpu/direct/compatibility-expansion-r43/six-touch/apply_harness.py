#!/usr/bin/env python3
"""Adjust the existing smoke one_interaction lane to one browser-native CDP pinch
rather than three serialized transport round trips. Preserve all other gates.
Apply before or after R42→R43 version/path rewrite; use distinct output.
"""
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('dest',type=Path);a=p.parse_args()
assert a.source.resolve()!=a.dest.resolve()
s=a.source.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,f'exact anchor: {old[:160]}'
 s=s.replace(old,new)
start=s.index("    # Two actual touch points in unobstructed central canvas")
end=s.index("    end=time.monotonic()+8;out=None",start)
s=s[:start]+"""    # One Chromium-native CDP pinch over time; unlike three synchronous
    # start/move/end calls this does not insert transport response delays
    # between event phases. This is browser automation, not physical touch.
    # The source trusted event trace and real native camera ACK still decide.
    # No forced timestamps, synthetic DOM events, callback injection or retry.
    point=page.evaluate(\"\"\"()=>{const c=document.querySelector('#vc-r39-six-render'),b=c?.getBoundingClientRect();if(!b)return null;const p=[b.x+b.width*.43,b.y+b.height*.48],d=Math.min(90,b.height*.22,b.width*.16);const probe=[p,[p[0]+d,p[1]],[p[0]-d,p[1]],[p[0],p[1]+d],[p[0],p[1]-d]];return probe.every(([x,y])=>document.elementFromPoint(x,y)===c)?p:null;}\"\"\")
    if not point:res['interaction_not_attempted']='actual canvas pinch target obstructed';persist();return False
    params={'x':point[0],'y':point[1],'scaleFactor':1.35,'relativeSpeed':350,'gestureSourceType':'touch'}
    res['interaction_gesture']={'method':'Input.synthesizePinchGesture','params':params,'actual_touch_attempted':True,'client_clock':'Python monotonic milliseconds since smoke start; not browser clock'};persist()
    session=page.context.new_cdp_session(page)
    t=time.monotonic();res['interaction_gesture']['cdp_call_started_ms']=(t-started)*1000
    try:
        session.send('Input.synthesizePinchGesture',params)
        res['interaction_gesture']['actual_touch_sent']=True
    except Exception as exc:
        res['interaction_gesture']['cdp_error']=repr(exc)
        # Collect actual browser input witness even if CDP reports an error;
        # never claim completion or attempt an alternate gesture.
        try:res['interaction_cdp_error_readback']=readback(page)
        except Exception as read_error:res['interaction_cdp_error_readback_failure']=repr(read_error)
        raise
    finally:
        now=time.monotonic();res['interaction_gesture']['cdp_call_returned_ms']=(now-started)*1000;res['interaction_gesture']['cdp_call_elapsed_ms']=(now-t)*1000;persist()
""" + s[end:]
# Exact native semantic result changed only from pan to pinch zoom: the request
# must have a nonunit zoom and the acknowledged camera size must change in the
# expected direction. Merely observing a changed camera is not sufficient.
rep("    native_changed=bool(oldcamera and camera and oldcamera.get('position')!=camera.get('position') and oldcamera.get('focus')!=camera.get('focus'))",
"""    oldsize=oldcamera.get('orthographic_size');newsize=camera.get('orthographic_size');zoom=req.get('zoom')
    native_changed=bool(isinstance(oldsize,(int,float)) and isinstance(newsize,(int,float)) and isinstance(zoom,(int,float)) and oldsize>0 and newsize>0 and .5<=zoom<=2 and abs(zoom-1)>1e-6 and (newsize-oldsize)*(zoom-1)>0)""")
rep("'pointer_trace':tr,'harness_pre_gesture_debug_poll':False","'pointer_trace':tr,'motion_timing':j.get('motionTiming'),'gesture_timing_limits':j.get('gestureTimingLimits'),'host_timing_witness':(p.get('previewAttempt') or {}).get('timingWitness'),'gesture_semantics':'native zoom input, size changes in reported zoom direction','harness_pre_gesture_debug_poll':False")
a.dest.parent.mkdir(parents=True,exist_ok=True);a.dest.write_text(s)
