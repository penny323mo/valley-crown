#!/usr/bin/env python3
"""One changed R43 browser run: native New + read-only preview, diagnostic receipts, trusted Close.

Never inject game commands, never retry. No public deploy or iPhone claims.
Writes phase-specific readbacks while browser remains open, even on failure.
"""
import argparse, asyncio, base64, hashlib, json, os, struct, tempfile, threading, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument("web_dir",type=Path);p.add_argument("output",type=Path)
p.add_argument("--chromium",default="/tmp/chromium")
p.add_argument("--preview-timeout",type=int,default=120,choices=range(10,151),metavar="10-150")
p.add_argument("--baseline",type=Path,default=Path("/tmp/vc-r42-six-smoke/receipt.json"))
a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
assert (a.web_dir/'frontier-six-r43.html').is_file()
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control","no-store");super().end_headers()
    def log_message(self,*_):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=a.web_dir))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}"
res={"schema":"vc-r43-native-six-three-browser-preview/1","scope":"private local Godot native 6P canvas plus independent live Three.js WebGL2 preview + one opt-in touch attempt; desktop Chromium SwiftShader; not full playable renderer or phone performance","origin":origin,"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"pass":False,"errors":[],"console_error":[],"requests_failed":[],"legacy_keys":["valley-crown.realm.session.forestry.v1","valley-crown.three.v1.realm.session.forestry.v1"],"storage_key":"valley-crown.realm.session.food-access-6p-private.v1","polls":[]}
started=time.monotonic()
def persist():
    f=a.output/'receipt.json';tmp=a.output/'receipt.tmp'
    tmp.write_text(json.dumps(res,ensure_ascii=False,indent=2));tmp.replace(f)
def snap(page):return page.evaluate("()=>window.ValleyCrownSixPrivateReadback??null")
def readback(page):
    return page.evaluate("""()=>{
      const s=window.ValleyCrownSixPresentation?.read()??null,n=window.ValleyCrownSixPrivateReadback??null;
      function element(id){const q=document.getElementById(id);if(!q)return null;const c=getComputedStyle(q),b=q.getBoundingClientRect();return {id,hidden:q.hidden,visibility:c.visibility,display:c.display,connected:q.isConnected,rect:[b.x,b.y,b.width,b.height],text:id.includes('render')?null:q.textContent?.slice(0,300),width:q instanceof HTMLCanvasElement?q.width:null,height:q instanceof HTMLCanvasElement?q.height:null};}
      return {presentation:s,native:n,touches:window.__stageTouch??[],elements:{preview:element('vc-r39-six-preview'),close:element('vc-r39-six-preview-close'),arena:element('vc-r39-six-readonly'),canvas:element('vc-r39-six-render'),nativeCanvas:element('canvas')},at:performance.now()};
    }""")
def normalized(d):
    h=d.get("presentation") or {};r=h.get("renderer") or {};at=h.get("previewAttempt") or {};diag=r.get("diagnostics") or {}
    return {"elapsed_s":round(time.monotonic()-started,3),"phase":h.get("previewPhase"),"fault":h.get("previewFault"),"packet_fault":h.get("packetFault",h.get("hostFault")),"active":h.get("active"),"preview_open":h.get("previewOpen"),"preview_opening":h.get("previewOpening"),"epoch":at.get("epoch"),"attempt_phase":at.get("phase"),"attempt_scene_phase":at.get("scenePhase"),"attempt_elapsed_ms":at.get("elapsedMs"),"latest_native":at.get("latestNative"),"starting_native":at.get("startingNative"),"attempted_scene_syncs":at.get("attemptedSceneSyncs"),"attempted_sequence":diag.get("attempted"),"newest_sequence":diag.get("newest"),"rendered_sequence":diag.get("rendered"),"scene_stage":diag.get("stage"),"scene_diagnostics":diag,"scene_status":r.get("status"),"scene_error":r.get("error"),"native_sequence":h.get("sequence"),"native_tick":h.get("tick"),"actual_frame":r.get("actualFrame"),"accepted_packets":h.get("acceptedPackets"),"rejected_packets":h.get("rejectedPackets"),"renderer_sequence":r.get("sequence"),"renderer_tick":r.get("tick"),"trusted_touches":d.get("touches")}
def layout(page):
    return page.evaluate("""()=>{const s=window.ValleyCrownSixPrivateReadback,c=document.querySelector('#canvas'),r=c.getBoundingClientRect();const buttons=s.buttons.map(b=>{const [x,y,w,h]=b.rect,[cx,cy,cw,ch]=b.clip,scale=[r.width/s.viewport[0],r.height/s.viewport[1]],point=[r.x+(x+w/2)*scale[0],r.y+(y+h/2)*scale[1]];return {...b,touch_css:[w*scale[0],h*scale[1]],point,unclipped:[x,y,w,h].every((q,i)=>q===[cx,cy,cw,ch][i]),hit:document.elementFromPoint(...point)===c}});return {viewport:[innerWidth,innerHeight],native:s.viewport,canvas:[r.x,r.y,r.width,r.height],buttons,state:s}}""")
def validate_title(d):
    assert d["state"]["title"] and not d["state"]["active"] and not d["state"]["transition"],d
    b=d["buttons"];assert len(b)==2 and {q["name"] for q in b}=={"NewFoodAccessSix","ContinueFoodAccessSix"},d
    assert all(q["unclipped"] and q["hit"] and min(q["touch_css"])>=44 for q in b),d
    assert next(q for q in b if q["name"]=="NewFoodAccessSix")["enabled"],d
    assert not next(q for q in b if q["name"]=="ContinueFoodAccessSix")["enabled"],d
def screenshot(page,name):
    session=page.context.new_cdp_session(page)
    async def command():
        return await asyncio.wait_for(session._impl_obj.send(method='Page.captureScreenshot',params={'format':'png','fromSurface':True,'captureBeyondViewport':False}),12)
    raw=session._sync(command())
    png=base64.b64decode(raw["data"],validate=True)
    assert png[:8]==b"\x89PNG\r\n\x1a\n"
    width,height=struct.unpack(">II",png[16:24]);assert (width,height)==(844,390)
    path=a.output/name;path.write_bytes(png)
    return {"path":name,"sha256":hashlib.sha256(png).hexdigest(),"bytes":len(png),"size":[width,height]}
def trusted(d,id):
    return any(q["id"]==id and q["trusted"] is True and q["type"]=="touch" for q in d.get("touches",[]))
def valid_preview(d):
    h=d.get("presentation") or {};rr=h.get("renderer") or {};el=d.get("elements",{}).get("canvas") or {}
    authority=h.get("authority") or {}
    return bool(h.get("active") and h.get("previewOpen") and not h.get("hostFault") and not h.get("packetFault") and not h.get("previewFault")
        and authority.get("actualMapCount")==6 and authority.get("exactFogBytes")==113569 and authority.get("currentOnlyEntities") is True
        and rr.get("status") in ("R40_ACTUAL_SIX_READ_ONLY_PROJECTION","R41_ACTUAL_SIX_READ_ONLY_PROJECTION","R42_ACTUAL_SIX_READ_ONLY_PROJECTION","R43_ACTUAL_SIX_READ_ONLY_PROJECTION") and rr.get("actualFrame") is True and rr.get("actualMapCount")==6 and rr.get("backend")=="webgl2" and rr.get("actualTerrainTriangles",0)>0 and rr.get("unknownGeometry") is False and rr.get("readOnly") is True and rr.get("playable") is False
        and rr.get("session")==h.get("session") and isinstance(rr.get("sequence"),int) and isinstance(h.get("sequence"),int) and rr["sequence"]==h["sequence"] and rr.get("tick")==h.get("tick")
        and isinstance(rr.get("rendered"),list) and len(rr["rendered"])>0 and el.get("connected") and not el.get("hidden") and el.get("visibility")=="visible" and el.get("display")!="none" and min(el.get("rect",[0,0,0,0])[2:])>0 and el.get("width",0)>0 and el.get("height",0)>0 and trusted(d,"vc-r39-six-preview"))

FIXED_STOCK_IDS={f'stock:{i}' for i in (1,4,6,7,8,9)}
WOOD_SHA='67cca69dc00f907cf54f9866d60b4aec68b58fc5f0fc52837ba4e2ca71285ea0'
WOOD_FIT_REV='r42-rigid-component-padded-triangles-wood-art-yaw/1'
WOOD_YAW=-20*3.141592653589793/180
def on_screen(view,world):
    if not isinstance(view,dict) or not isinstance(world,list) or len(world)!=3:return False
    try:
        _,_,w,h=view['logical_rect'];ratio=w/h;hh=view['orthographic_size'] if view['keep_aspect']==1 else view['orthographic_size']/ratio
        d=[world[i]-view['position'][i] for i in range(3)]
        x=sum(d[i]*view['basis'][0][i] for i in range(3));y=sum(d[i]*view['basis'][1][i] for i in range(3))
        # Center of exact native static pose in actual viewport, not fringe margin.
        return abs(x)<hh*ratio/2 and abs(y)<hh/2
    except (KeyError,IndexError,TypeError,ValueError,ZeroDivisionError):return False
def actual_static_rows(d):
    h=d.get('presentation') or {};r=h.get('renderer') or {};v=r.get('actualCamera') or {}
    if not valid_preview(d):return {}
    rows={}
    for a in r.get('rendered') or []:
        i=a.get('id','')
        if not (i=='keep:0' or i.startswith('stock:')):continue
        sha=a.get('assetSha','');n=a.get('triangles')
        if not ((a.get('fullStaticBounds') is True or (i.startswith('stock:') and (a.get('fullRigidPieceBounds') is True or a.get('fullPaddedTriangleSupport') is True))) and a.get('centerOnScreen') is True and isinstance(sha,str) and len(sha)==64 and isinstance(n,int) and n>0 and on_screen(v,a.get('actualWorld')) and isinstance(a.get('actualYaw'),(int,float))):continue
        rows[i]=a
    return rows
def fixed_stock_ids(d):
    rows=actual_static_rows(d);out=[]
    for i in sorted(FIXED_STOCK_IDS&set(rows)):
        a=rows[i];f=a.get('stockFit') or {};p=a.get('actualStockPlacement') or {}
        if (a.get('key')=='stock:1' and a.get('assetSha')==WOOD_SHA and a.get('triangles')==2562
            and a.get('fullPaddedTriangleSupport') is True and f.get('ok') is True
            and f.get('revision')==WOOD_FIT_REV and f.get('classification')=='PADDED_TRIANGLES_FIT_WITH_COMPONENT_GAPS'
            and f.get('failedPieceCount')==0 and f.get('pieceCount')==f.get('pieceChecks')==504
            and isinstance(f.get('componentBoundsRejectedCount'),int) and f['componentBoundsRejectedCount']>0
            and f.get('triangleFallbackFailed')==0 and f.get('triangleFallbackRescuedPieces')==f.get('componentBoundsRejectedCount')
            and isinstance(f.get('triangleFallbackChecks'),int) and f['triangleFallbackChecks']>0
            and f.get('sourceSha')==WOOD_SHA and f.get('id')==i and f.get('session')==(d.get('presentation') or {}).get('session')
            and isinstance(f.get('maskCells'),int) and f['maskCells']>0 and bool(f.get('maskSignature'))
            and f.get('pose')=={'world':a.get('actualWorld'),'yaw':a.get('actualYaw')}
            and f.get('placement')==p and p.get('nativeYawAbsent') is True and p.get('nativeYaw') is None
            and a.get('actualYaw')==0 and p.get('placementRevision')=='r42-pinned-wood-fixed-minus20/1'
            and p.get('artLocalYaw')==p.get('renderedYaw')==WOOD_YAW):out.append(i)
    return out
KEEP_SHA='8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f'
KEEP_FINISH_PROFILE='r43-exact-tevy-lod1-mineral-slate-finish'
def art_marker(d):
    r=(d.get('presentation') or {}).get('renderer') or {}
    q=r.get('actualR43SixKeepFinish') or {};keep=actual_static_rows(d).get('keep:0') or {}
    grades=q.get('materialGrades') or [];by_mesh={v.get('mesh'):v for v in grades}
    stone=by_mesh.get('body_stone') or {};dressed=by_mesh.get('body_dressed') or {};lead=by_mesh.get('body_lead') or {}
    try:
        maps_retained=all(set(x.get('retainedMaps') or [])>={'map','normalMap','roughnessMap','metalnessMap','aoMap'} for x in (stone,dressed,lead))
        contrast=stone['footingGreenGain']<stone['upperGreenGain'] and dressed['gradedMean'][0]>dressed['sourceMean'][0] and lead['gradedMaterialLinear'][0]<lead['previousMaterialLinear'][0] and lead['gradedMaterialLinear'][2]>lead['previousMaterialLinear'][2]
        actual_groups=len(grades)==len(by_mesh)==3 and all(x.get('vertices')==x.get('changedVertices')==n and x.get('material')==name for x,n,name in ((stone,7472,'stone_l1'),(dressed,12548,'dressed_l1'),(lead,94,'lead_l1')))
    except (TypeError,KeyError,IndexError,ValueError):return False
    return bool(keep.get('assetSha')==KEEP_SHA and keep.get('triangles')==15600 and keep.get('fullStaticBounds') is True and q.get('profile')==KEEP_FINISH_PROFILE and q.get('applied') is True and q.get('sourceSha')==KEEP_SHA and q.get('actualSourceTriangles')==15600 and q.get('actualGradedVertexCount')==q.get('actualChangedVertices')==20114 and 'keep:0' in (q.get('actualAdmittedKeepIds') or []) and all(q.get(k) is True for k in ('nativeScaleUnchanged','originalPositionNormalUvIndexUntouched','originalPbrMapsRetained','sourceAoRetainedMultiplicative')) and all(q.get(k)==0 for k in ('addedTriangles','addedDrawCalls','addedSamplers','addedVertexAttributes')) and maps_retained and contrast and actual_groups)
def named_scope(d):
    rows=actual_static_rows(d)
    return {'keep':'keep:0' in rows,'stocks':sorted(i for i in rows if i.startswith('stock:')),'retained_fit_woodlands':fixed_stock_ids(d),'exact_keep_finish':art_marker(d)}
def complete_scope(d):
    q=named_scope(d)
    return q['keep'] and bool(q['retained_fit_woodlands']) and q['exact_keep_finish']
def same_static(a,b):
    return all(a.get(k)==b.get(k) for k in ('key','assetSha','triangles','actualWorld','actualYaw','fullStaticBounds','fullRigidPieceBounds','fullPaddedTriangleSupport','actualStockPlacement'))
def visual_bracket(before,after):
    q1=before.get('presentation') or {};q2=after.get('presentation') or {};r1=q1.get('renderer') or {};r2=q2.get('renderer') or {}
    a,b=actual_static_rows(before),actual_static_rows(after)
    matched=sorted(i for i in set(a)&set(b) if same_static(a[i],b[i]))
    stocks=[i for i in matched if i.startswith('stock:')]
    fixed=[i for i in sorted(set(fixed_stock_ids(before))&set(fixed_stock_ids(after))) if i in matched and (a[i].get('stockFit') or {}).get('maskSignature')==(b[i].get('stockFit') or {}).get('maskSignature')]
    camera=r1.get('actualCamera')==r2.get('actualCamera') and bool(r1.get('actualCamera'))
    live=bool(valid_preview(before) and valid_preview(after) and q1.get('session')==q2.get('session') and r1.get('sequence',0)<=r2.get('sequence',-1))
    keep='keep:0' in matched;art=art_marker(before) and art_marker(after)
    finish_same=bool(art and (r1.get('actualR43SixKeepFinish') or {}).get('materialGrades')==(r2.get('actualR43SixKeepFinish') or {}).get('materialGrades'))
    partial=bool(live and camera and keep and stocks)
    return {'pass':bool(partial and fixed and finish_same),'partial':partial,'live':live,'same_camera':camera,'keep_matched':keep,'stock_ids_matched':stocks,'retained_r42_woodland_ids':fixed,'actual_r43_keep_finish_both':art,'same_material_grades_both':finish_same,'before_scope':named_scope(before),'after_scope':named_scope(after)}
def baseline_compare(path,before,after):
    # Genuine R42 archived capture, no comparison with a later better-populated receipt.
    try:
        old=json.loads(path.read_text());oa=old['preview_before'];ob=old['preview_after'];img=old['actual_preview_screenshot'];png=path.parent/img['path'];bits=png.read_bytes()
        digest=hashlib.sha256(bits).hexdigest()
        old_pass=bool(old.get('visual_pass') is True and (old.get('actual_visual_bracket') or {}).get('pass') is True and len(bits)==img['bytes'] and digest==img['sha256'] and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390))
        and_source=all(valid_preview(q) and (actual_static_rows(q).get('keep:0') or {}).get('assetSha')==KEEP_SHA for q in (oa,ob,before,after))
        keep=[actual_static_rows(q).get('keep:0') or {} for q in (oa,ob,before,after)]
        views=[q['presentation']['renderer']['actualCamera'] for q in (oa,ob,before,after)]
        matched=all(v==views[0] for v in views) and all(same_static(v,keep[0]) for v in keep)
        new_pass=visual_bracket(before,after)['pass']
        return {'eligible':bool(old_pass and and_source and matched and new_pass),'baseline_png_sha256':digest,'baseline_receipt_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'same_native_camera_keep_pose_and_geometry':matched,'baseline_actual_capture':old_pass,'exact_r43_bracket':new_pass,'scope':'same camera/keep pose/source triangular geometry; actual different game ticks; no claimed rendered pixel delta or phone performance'}
    except (OSError,ValueError,KeyError,TypeError,IndexError,struct.error) as exc:return {'eligible':False,'failure':repr(exc)}
def tap_button(page,selector):
    q=page.locator(selector);q.wait_for(state="visible",timeout=8000);b=q.bounding_box();assert b and min(b["width"],b["height"])>=44,b
    point=[b["x"]+b["width"]/2,b["y"]+b["height"]/2]
    hit=page.evaluate("p=>document.elementFromPoint(...p)?.id",point)
    assert hit==selector[1:],hit
    page.touchscreen.tap(*point)
    return {"point":point,"hit":hit,"rect":b}

def one_interaction(page):
    # Opt-in is a real ordinary touch on the actual app surface; never call
    # native callback directly, dispatch synthetic DOM events, or force enable.
    # Do not call debug read()/readback() after arming before pointer input.
    # Observe only DOM hit/enabled state, like a player, then gesture exactly once.
    # The source-owned pointer traces will independently prove the gate used.
    toggle=page.locator('#vc-r41-six-input-mode')
    if not (toggle.count()==1 and toggle.is_visible() and toggle.is_enabled()):
        res['interaction_not_attempted']='visible enabled input opt-in unavailable';persist();return False
    try:res['interaction_toggle_touch']=tap_button(page,'#vc-r41-six-input-mode')
    except Exception as e:res['interaction_not_attempted']=repr(e);persist();return False
    # One Chromium-native CDP pinch over time; unlike three synchronous
    # start/move/end calls this does not insert transport response delays
    # between event phases. This is browser automation, not physical touch.
    # The source trusted event trace and real native camera ACK still decide.
    # No forced timestamps, synthetic DOM events, callback injection or retry.
    point=page.evaluate("""()=>{const c=document.querySelector('#vc-r39-six-render'),b=c?.getBoundingClientRect();if(!b)return null;const p=[b.x+b.width*.43,b.y+b.height*.48],d=Math.min(90,b.height*.22,b.width*.16);const probe=[p,[p[0]+d,p[1]],[p[0]-d,p[1]],[p[0],p[1]+d],[p[0],p[1]-d]];return probe.every(([x,y])=>document.elementFromPoint(x,y)===c)?p:null;}""")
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
    end=time.monotonic()+8;out=None
    while time.monotonic()<end:
        out=readback(page);p=out.get('presentation') or {};j=p.get('interaction') or {}
        if j.get('lastReply') or not j.get('enabled'):break
        page.wait_for_timeout(500)
    res['interaction_observation']=out
    result=interaction_proof(out)
    res['interaction_result']=result;res['interaction_pass']=result['exact_native_camera_ack'];persist();return res['interaction_pass']
def interaction_proof(out):
    p=(out or {}).get('presentation') or {};j=p.get('interaction') or {};req=j.get('lastRequest') or {};ack=j.get('lastReply') or {}
    oldcamera=req.get('camera') or {};camera=ack.get('camera') or {};proj=req.get('projection') or {}
    oldsize=oldcamera.get('orthographic_size');newsize=camera.get('orthographic_size');zoom=req.get('zoom')
    native_changed=bool(isinstance(oldsize,(int,float)) and isinstance(newsize,(int,float)) and isinstance(zoom,(int,float)) and oldsize>0 and newsize>0 and .5<=zoom<=2 and abs(zoom-1)>1e-6 and (newsize-oldsize)*(zoom-1)>0)
    tr=j.get('pointerTrace') or []
    goodtrace=[x for x in tr if x.get('predicate')=='exact-current' and x.get('enabled') is True and x.get('pending') is False and x.get('cameraMatches') is True and x.get('inputAllowed') is True and isinstance(x.get('packetAgeMs'),(int,float)) and 0<=x['packetAgeMs']<=700 and (x.get('native') or {}).get('session')==req.get('session') and x.get('projection')==x.get('native')]
    down_ids={x.get('pointerId') for x in goodtrace if x.get('event')=='pointerdown'}
    final_up=any(x.get('event')=='pointerup' and x.get('pointerId') in down_ids and x.get('projection')==proj for x in goodtrace)
    pointer_gate=bool(len(down_ids)>=2 and final_up and isinstance(req.get('packetAgeMs'),(int,float)) and 0<=req['packetAgeMs']<=700 and proj=={k:req.get(k) for k in ('session','sequence','tick')} and isinstance(req.get('drawCommittedAt'),(int,float)) and isinstance(req.get('drawBeganAt'),(int,float)) and isinstance(req.get('packetReceivedAt'),(int,float)) and req['drawCommittedAt']>=req['drawBeganAt']>=req['packetReceivedAt'])
    exact=bool(pointer_gate and j.get('sent')==1 and j.get('accepted')==1 and req.get('type')=='camera' and req.get('id')==ack.get('request_id') and req.get('session')==ack.get('session') and ack.get('accepted') is True and ack.get('sequence',-1)>req.get('sequence',0) and native_changed and j.get('nativeDrawLease') is False and trusted(out,'vc-r41-six-input-mode') and len([q for q in out.get('touches',[]) if q.get('id')=='vc-r39-six-render' and q.get('trusted') is True and q.get('type')=='touch'])>=2)
    result={'exact_native_camera_ack':exact,'event_projection_gate':pointer_gate,'camera_changed':native_changed,'newer_scene':(p.get('renderer') or {}).get('sequence',-1)>req.get('sequence',0),'request':req,'reply':ack,'pointer_trace':tr,'motion_timing':j.get('motionTiming'),'gesture_timing_limits':j.get('gestureTimingLimits'),'host_timing_witness':(p.get('previewAttempt') or {}).get('timingWitness'),'gesture_semantics':'native zoom input, size changes in reported zoom direction','harness_pre_gesture_debug_poll':False};return result

def close_if_open(page):
    # One actual trusted Close after the one Open. No forced JS dismiss.
    d=readback(page);res["before_close"]=d;persist()
    if not (d.get("elements",{}).get("arena") or {}).get("hidden",True):
        n=d.get("native") or {};tick=n.get("tick")
        res["close_touch"]=tap_button(page,"#vc-r39-six-preview-close");persist()
        page.wait_for_function("""tick=>{const h=window.ValleyCrownSixPresentation?.read(),n=window.ValleyCrownSixPrivateReadback;return !h?.previewOpen&&!h?.previewOpening&&n?.active&&n.tick>=tick+2}""",arg=tick,timeout=20000,polling=500)
        after=readback(page);res["after_close"]=after
        res["native_continued_after_close"]=trusted(after,"vc-r39-six-preview-close") and (after.get("native") or {}).get("tick",-1)>=tick+2 and (after.get("native") or {}).get("active") is True and not (after.get("presentation") or {}).get("previewOpen") and not ((after.get("presentation") or {}).get("interaction") or {}).get("enabled")
        persist();return res["native_continued_after_close"]
    res["close_not_available"]=True;persist();return False
def run(page):
    page.on("pageerror",lambda e:res["errors"].append(str(e)))
    page.on("console",lambda e:res["console_error"].append(e.text[:500]) if e.type=="error" and len(res["console_error"])<40 else None)
    page.on("requestfailed",lambda req:res["requests_failed"].append({"url":req.url,"failure":req.failure}) if len(res["requests_failed"])<30 else None)
    page.add_init_script("""window.__stageTouch=[];addEventListener('pointerdown',e=>{if(['canvas','vc-r39-six-preview','vc-r39-six-preview-close','vc-r41-six-input-mode','vc-r39-six-render'].includes(e.target.id))window.__stageTouch.push({id:e.target.id,trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY})},true);""")
    page.goto(f"{origin}/frontier-six-r43.html",wait_until="domcontentloaded",timeout=60000)
    page.wait_for_function("()=>{const s=window.ValleyCrownSixPrivateReadback;return s?.title&&s.buttons.length===2}",timeout=90000,polling=500)
    page.evaluate("(keys)=>keys.forEach((k,i)=>localStorage.setItem(k,'legacy-r43-disposable-sentinel-'+i))",res["legacy_keys"])
    res["legacy_before"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_before"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    res["landscape"]=layout(page);validate_title(res["landscape"]);persist()
    button=next(q for q in res["landscape"]["buttons"] if q["name"]=="NewFoodAccessSix");t=time.monotonic()
    page.touchscreen.tap(*button["point"]);res["touch_sent"]=True;persist()
    page.wait_for_function("()=>{const s=window.ValleyCrownSixPrivateReadback;return s?.active&&s.model_bound&&s.seats===6&&s.keep_nodes===6&&s.fog_size===337*337&&s.tick>=4}",timeout=120000,polling=500)
    res["opening_seconds"]=time.monotonic()-t;res["opening"]=snap(page)
    before=readback(page)
    assert trusted(before,"canvas"),before
    res["trusted_canvas_touches"]=before["touches"]
    assert res["opening"]["mount"]["rebuild"] and res["opening"]["mount"]["pause_mount"],res["opening"]
    tick=res["opening"]["tick"]
    page.wait_for_function("(tick)=>window.ValleyCrownSixPrivateReadback?.tick>=tick+2",arg=tick,timeout=15000,polling=500)
    res["later"]=snap(page)
    res["legacy_after"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_after"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    assert res["legacy_before"]==res["legacy_after"] and res["storage_before"]==res["storage_after"]==None
    page.wait_for_function("""()=>{const h=window.ValleyCrownSixPresentation?.read();return h?.nativeAttached&&h.active&&h.authority?.actualMapCount===6&&h.authority?.exactFogBytes===113569&&h.authority?.currentOnlyEntities===true&&!h.hostFault&&h.acceptedPackets>0}""",timeout=20000,polling=500)
    res["bridge_before"]=readback(page);persist()
    res["preview_touch"]=tap_button(page,"#vc-r39-six-preview");res["preview_touch_sent"]=True;persist()
    res["post_press"]=readback(page);persist()
    lim=time.monotonic()+a.preview_timeout;frame=None
    while time.monotonic()<lim:
        q=readback(page)
        res["last_preview_readback"]=q
        res["polls"].append(normalized(q));persist()
        if complete_scope(q):frame=q;break
        h=q.get("presentation") or {}
        if h.get("previewFault") and (h.get("previewPhase") in ("failed","scene_error") or not h.get("previewOpen") and not h.get("previewOpening")):break
        page.wait_for_timeout(1600)
    if frame is None:
        # At budget end, allow only a new current readback for bounded partial
        # capture; no old snapshot may qualify a later compositor image.
        q=readback(page)
        res['budget_end_scope']=named_scope(q)
        if valid_preview(q):frame=q
    if frame is None:
        res["preview_failure"]="No matching visible six-player Three.js render within bounded wait or durable preview fault"
        # This is the critical R42 failure receipt: collect while context is
        # live and before even attempting Close/cleanup.
        res["preview_failure_live_readback"]=readback(page);persist()
        try:close_if_open(page)
        except Exception as exc:res["close_failure"]=repr(exc);persist()
        raise RuntimeError(res["preview_failure"])
    res["preview_before"]=frame;persist()
    try:raw=screenshot(page,"actual-r43-six-preview-candidate.png")
    except Exception:
        res['capture_failed_live_readback']=readback(page);persist()
        try:close_if_open(page)
        except Exception as exc:res['close_failure']=repr(exc);persist()
        raise
    after=readback(page);res["preview_after"]=after;persist()
    proof=visual_bracket(frame,after);res['actual_visual_bracket']=proof;res['r42_baseline_comparison']=baseline_compare(a.baseline,frame,after)
    good=proof['pass']
    if good or proof['partial']:
        name='actual-r43-six-keep-finish.png' if good else 'actual-r43-six-partial.png'
        final=a.output/name;(a.output/raw['path']).replace(final);raw['path']=final.name
        key='actual_preview_screenshot' if good else 'actual_partial_preview_screenshot'
        res[key]=raw
    else:
        # Only narrower genuine diagnostic, not a qualified visual comparison.
        res["diagnostic_unqualified_screenshot"]=raw
    persist()
    try:one_interaction(page)
    except Exception as exc:res['interaction_failure']=repr(exc);persist()
    closepass=close_if_open(page)
    res["legacy_after_preview"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_after_preview"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    storage_ok=res["legacy_after_preview"]==res["legacy_before"] and res["storage_after_preview"] is None
    res["visual_pass"]=bool(good and closepass and storage_ok)
    res["pass"]=bool(res["visual_pass"] and res.get("interaction_pass"))
    persist()
persist()
try:
    with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix="r43-six-browser-profile-") as profile:
        env={k:v for k,v in os.environ.items() if k.lower() not in ("http_proxy","https_proxy","all_proxy","no_proxy")}
        ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=["--no-sandbox","--ignore-gpu-blocklist","--enable-unsafe-swiftshader","--use-angle=swiftshader","--use-gl=angle","--disable-dev-shm-usage","--no-proxy-server"],viewport={"width":844,"height":390},device_scale_factor=1,has_touch=True,is_mobile=True)
        page=ctx.pages[0] if ctx.pages else ctx.new_page()
        try:run(page)
        except Exception as exc:
            res["failure"]=repr(exc)
            # Collect the final actual phase/fault/tick and real touch trace
            # INSIDE the live browser context, before close.
            try:res["final_pre_cleanup_readback"]=readback(page)
            except Exception as err:res["final_readback_failed"]=repr(err)
            persist()
        finally:
            if "final_pre_cleanup_readback" not in res:
                try:res["final_pre_cleanup_readback"]=readback(page)
                except Exception as err:res["final_readback_failed"]=repr(err)
            persist();ctx.close()
except Exception as exc:
    res["outer_failure"]=repr(exc);persist()
finally:
    res["elapsed_seconds"]=time.monotonic()-started;persist();server.shutdown()
print(json.dumps({k:res.get(k) for k in ("pass","opening_seconds","actual_preview_screenshot","actual_partial_preview_screenshot","actual_visual_bracket","interaction_pass","interaction_result","native_continued_after_close","preview_failure","failure","outer_failure","elapsed_seconds")},ensure_ascii=False,indent=2))
raise SystemExit(0 if res["pass"] else 1)
