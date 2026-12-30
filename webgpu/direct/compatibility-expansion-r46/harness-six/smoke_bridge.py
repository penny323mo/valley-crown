#!/usr/bin/env python3
"""One R46 browser run: native New + focused genuine iron outcrop preview, diagnostic receipts, trusted Close.

Never inject game commands, never retry. No public deploy or iPhone claims.
Writes phase-specific readbacks while browser remains open, even on failure.
"""
import argparse, asyncio, base64, hashlib, json, os, struct, tempfile, threading, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
from ore_gate import source_contract, complete_scope, named_scope, visual_bracket, baseline_compare

p=argparse.ArgumentParser()
p.add_argument("web_dir",type=Path);p.add_argument("output",type=Path)
p.add_argument("--chromium",default="/tmp/chromium")
p.add_argument("--preview-timeout",type=int,default=120,choices=range(10,151),metavar="10-150")
p.add_argument("--baseline",type=Path,help="Optional root-supplied finalized actual R45 raw receipt")
p.add_argument("--baseline-sha256",help="Exact digest of the supplied R45 completed receipt")
p.add_argument("--r44-fallback",type=Path,default=Path("/tmp/vc-r44-six-smoke/receipt.json"))
p.add_argument("--stage-receipt",type=Path,default=Path("/tmp/r46-six-stage-vc-r46-six-preview.json"))
a=p.parse_args()
if bool(a.baseline)!=bool(a.baseline_sha256):p.error("--baseline and --baseline-sha256 must be supplied together")
a.output.mkdir(parents=True,exist_ok=False)
assert (a.web_dir/'frontier-six-r46.html').is_file()
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control","no-store");super().end_headers()
    def log_message(self,*_):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=a.web_dir))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}"
res={"schema":"vc-r46-native-six-ore-browser-preview/1","scope":"private local Godot native 6P canvas plus independent live Three.js WebGL2 preview; genuine licensed ore outcroppings on exact 19- and 7-cell current native iron masks; desktop Chromium SwiftShader; not full playable renderer or phone performance","origin":origin,"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"pass":False,"errors":[],"console_error":[],"requests_failed":[],"legacy_keys":["valley-crown.realm.session.forestry.v1","valley-crown.three.v1.realm.session.forestry.v1"],"storage_key":"valley-crown.realm.session.food-access-6p-private.v1","polls":[]}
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
        and rr.get("status") in ("R40_ACTUAL_SIX_READ_ONLY_PROJECTION","R41_ACTUAL_SIX_READ_ONLY_PROJECTION","R42_ACTUAL_SIX_READ_ONLY_PROJECTION","R43_ACTUAL_SIX_READ_ONLY_PROJECTION","R44_ACTUAL_SIX_READ_ONLY_PROJECTION") and rr.get("actualFrame") is True and rr.get("actualMapCount")==6 and rr.get("backend")=="webgl2" and rr.get("actualTerrainTriangles",0)>0 and rr.get("unknownGeometry") is False and rr.get("readOnly") is True and rr.get("playable") is False
        and rr.get("session")==h.get("session") and isinstance(rr.get("sequence"),int) and isinstance(h.get("sequence"),int) and rr["sequence"]==h["sequence"] and rr.get("tick")==h.get("tick")
        and isinstance(rr.get("rendered"),list) and len(rr["rendered"])>0 and el.get("connected") and not el.get("hidden") and el.get("visibility")=="visible" and el.get("display")!="none" and min(el.get("rect",[0,0,0,0])[2:])>0 and el.get("width",0)>0 and el.get("height",0)>0 and trusted(d,"vc-r39-six-preview"))

def tap_button(page,selector):
    q=page.locator(selector);q.wait_for(state="visible",timeout=8000);b=q.bounding_box();assert b and min(b["width"],b["height"])>=44,b
    point=[b["x"]+b["width"]/2,b["y"]+b["height"]/2]
    hit=page.evaluate("p=>document.elementFromPoint(...p)?.id",point)
    assert hit==selector[1:],hit
    page.touchscreen.tap(*point)
    return {"point":point,"hit":hit,"rect":b}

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
    contract=res["ore_source_contract"]
    page.on("pageerror",lambda e:res["errors"].append(str(e)))
    page.on("console",lambda e:res["console_error"].append(e.text[:500]) if e.type=="error" and len(res["console_error"])<40 else None)
    page.on("requestfailed",lambda req:res["requests_failed"].append({"url":req.url,"failure":req.failure}) if len(res["requests_failed"])<30 else None)
    page.add_init_script("""window.__stageTouch=[];addEventListener('pointerdown',e=>{if(['canvas','vc-r39-six-preview','vc-r39-six-preview-close'].includes(e.target.id))window.__stageTouch.push({id:e.target.id,trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY})},true);""")
    page.goto(f"{origin}/frontier-six-r46.html",wait_until="domcontentloaded",timeout=60000)
    page.wait_for_function("()=>{const s=window.ValleyCrownSixPrivateReadback;return s?.title&&s.buttons.length===2}",timeout=90000,polling=500)
    page.evaluate("(keys)=>keys.forEach((k,i)=>localStorage.setItem(k,'legacy-r46-disposable-sentinel-'+i))",res["legacy_keys"])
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
        if valid_preview(q) and complete_scope(q,contract):frame=q;break
        h=q.get("presentation") or {}
        if h.get("previewFault") and (h.get("previewPhase") in ("failed","scene_error") or not h.get("previewOpen") and not h.get("previewOpening")):break
        page.wait_for_timeout(1600)
    if frame is None:
        # At budget end, allow only a new current readback for bounded partial
        # capture; no old snapshot may qualify a later compositor image.
        q=readback(page)
        res['budget_end_scope']={'valid_current_preview':valid_preview(q),**named_scope(q,contract)}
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
    try:raw=screenshot(page,"actual-r46-six-preview-candidate.png")
    except Exception:
        res['capture_failed_live_readback']=readback(page);persist()
        try:close_if_open(page)
        except Exception as exc:res['close_failure']=repr(exc);persist()
        raise
    after=readback(page);res["preview_after"]=after;persist()
    proof=visual_bracket(frame,after,contract,valid_preview);res['actual_visual_bracket']=proof;res['historical_baseline_comparison']=baseline_compare(a.baseline,a.baseline_sha256,a.r44_fallback,frame,after,contract,valid_preview)
    good=proof['pass']
    if good or proof['partial']:
        name='actual-r46-six-ore-outcrop.png' if good else ('actual-r46-six-partial-ore.png' if proof['actual_candidate_ids'] else 'actual-r46-six-fallback-ore.png')
        final=a.output/name;(a.output/raw['path']).replace(final);raw['path']=final.name
        key='actual_preview_screenshot' if good else 'actual_partial_preview_screenshot'
        res[key]=raw
    else:
        # Only narrower genuine diagnostic, not a qualified visual comparison.
        res["diagnostic_unqualified_screenshot"]=raw
    persist()
    res['interaction_not_attempted']='Focused model comparison only; no camera gesture/live-mode opt-in'
    persist()
    closepass=close_if_open(page)
    res["legacy_after_preview"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_after_preview"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    storage_ok=res["legacy_after_preview"]==res["legacy_before"] and res["storage_after_preview"] is None
    res["visual_pass"]=bool(good and closepass and storage_ok)
    res["pass"]=res["visual_pass"]
    persist()
persist()
try:
    res["ore_source_contract"]=source_contract(a.web_dir,a.stage_receipt);persist()
    with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix="r46-six-browser-profile-") as profile:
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
print(json.dumps({k:res.get(k) for k in ("pass","opening_seconds","actual_preview_screenshot","actual_partial_preview_screenshot","actual_visual_bracket","historical_baseline_comparison","interaction_not_attempted","native_continued_after_close","preview_failure","failure","outer_failure","elapsed_seconds")},ensure_ascii=False,indent=2))
raise SystemExit(0 if res["pass"] else 1)
