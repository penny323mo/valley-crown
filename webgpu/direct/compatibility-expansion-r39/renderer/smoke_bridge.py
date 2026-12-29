#!/usr/bin/env python3
"""One actual R39 native 6P opening and explicit read-only Three.js preview capture; no repeat or hosted traffic."""
import argparse, base64, hashlib, json, os, ssl, struct, subprocess, tempfile, threading, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument("web_dir",type=Path)
p.add_argument("output",type=Path)
p.add_argument("--chromium",default="/tmp/chromium")
a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        super().end_headers()
    def log_message(self,*_):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=a.web_dir))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}"
res={"schema":"vc-r39-native-six-three-browser-preview/1","scope":"private local Godot native 6P canvas plus independent live read-only Three.js WebGL2 preview; desktop Chromium SwiftShader; not playable renderer or phone performance","origin":origin,"pass":False,"errors":[],"console_error":[],"legacy_keys":["valley-crown.realm.session.forestry.v1","valley-crown.three.v1.realm.session.forestry.v1"],"storage_key":"valley-crown.realm.session.food-access-6p-private.v1"}
started=time.monotonic()
def persist():a.output.joinpath("receipt.json").write_text(json.dumps(res,ensure_ascii=False,indent=2))
def snap(page):return page.evaluate("()=>window.ValleyCrownSixPrivateReadback")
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
    raw=session.send("Page.captureScreenshot",{"format":"png","fromSurface":True,"captureBeyondViewport":False})
    png=base64.b64decode(raw["data"],validate=True)
    assert png[:8]==b"\x89PNG\r\n\x1a\n"
    width,height=struct.unpack(">II",png[16:24]);assert (width,height)==(844,390)
    path=a.output/name;path.write_bytes(png)
    return {"path":name,"sha256":hashlib.sha256(png).hexdigest(),"bytes":len(png),"size":[width,height]}
try:
  with sync_playwright() as pw, tempfile.TemporaryDirectory(prefix="r39-six-browser-profile-") as profile:
    env={k:v for k,v in os.environ.items() if k.lower() not in ("http_proxy","https_proxy","all_proxy","no_proxy")}
    ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=["--no-sandbox","--ignore-gpu-blocklist","--enable-unsafe-swiftshader","--use-angle=swiftshader","--use-gl=angle","--disable-dev-shm-usage","--no-proxy-server"],viewport={"width":844,"height":390},device_scale_factor=1,has_touch=True,is_mobile=True)
    page=ctx.pages[0] if ctx.pages else ctx.new_page()
    page.on("pageerror",lambda e:res["errors"].append(str(e)))
    page.on("console",lambda e:res["console_error"].append(e.text[:500]) if e.type=="error" and len(res["console_error"])<40 else None)
    page.add_init_script("""window.__stageTouch=[];addEventListener('pointerdown',e=>{if(['canvas','vc-r39-six-preview','vc-r39-six-preview-close'].includes(e.target.id))window.__stageTouch.push({id:e.target.id,trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY})},true);""")
    page.goto(f"{origin}/frontier-six-r39.html",wait_until="domcontentloaded",timeout=60000)
    page.wait_for_function("()=>{const s=window.ValleyCrownSixPrivateReadback;return s?.title&&s.buttons.length===2}",timeout=90000,polling=500)
    # Actual storage backend is explicit localStorage in Godot native slot.
    # Disposable profile: seed only exact known legacy keys to verify no
    # collision through New. No pre-existing user data is touched.
    page.evaluate("(keys)=>keys.forEach((k,i)=>localStorage.setItem(k,'legacy-r39-disposable-sentinel-'+i))",res["legacy_keys"])
    res["legacy_before"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_before"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    res["landscape"]=layout(page);validate_title(res["landscape"]);persist()
    button=next(q for q in res["landscape"]["buttons"] if q["name"]=="NewFoodAccessSix")
    t=time.monotonic()
    page.touchscreen.tap(*button["point"])
    res["touch_sent"]=True;persist()
    page.wait_for_function("()=>{const s=window.ValleyCrownSixPrivateReadback;return s?.active&&s.model_bound&&s.seats===6&&s.keep_nodes===6&&s.fog_size===337*337&&s.tick>=4}",timeout=120000,polling=500)
    res["opening_seconds"]=time.monotonic()-t
    res["opening"]=snap(page)
    res["trusted_canvas_touches"]=page.evaluate("()=>window.__stageTouch")
    assert any(q["id"]=="canvas" and q["trusted"] and q["type"]=="touch" for q in res["trusted_canvas_touches"])
    assert res["opening"]["mount"]["rebuild"] and res["opening"]["mount"]["pause_mount"],res["opening"]
    tick=res["opening"]["tick"]
    page.wait_for_function("(tick)=>window.ValleyCrownSixPrivateReadback?.tick>=tick+2",arg=tick,timeout=15000,polling=500)
    res["later"]=snap(page)
    res["legacy_after"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_after"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    assert res["legacy_before"]==res["legacy_after"] and res["storage_before"]==res["storage_after"]==None
    # Exact current-only packet admission before a real trusted preview click.
    page.wait_for_function("""()=>{const h=window.ValleyCrownSixPresentation?.read();return h?.nativeAttached&&h.active&&h.authority?.actualMapCount===6&&h.authority?.exactFogBytes===113569&&h.authority?.currentOnlyEntities===true&&!h.hostFault&&h.acceptedPackets>0}""",timeout=20000,polling=500)
    read=lambda:page.evaluate("()=>window.ValleyCrownSixPresentation.read()")
    res["bridge_before"]=read();persist()
    preview=page.locator("#vc-r39-six-preview")
    preview.wait_for(state="visible",timeout=8000)
    box=preview.bounding_box();assert box and min(box["width"],box["height"])>=44,box
    point=[box["x"]+box["width"]/2,box["y"]+box["height"]/2]
    assert page.evaluate("p=>document.elementFromPoint(...p)?.id==='vc-r39-six-preview'",point)
    page.touchscreen.tap(*point)
    res["preview_touch_sent"]=True;persist()
    page.wait_for_function("""()=>{const h=window.ValleyCrownSixPresentation?.read(),r=h?.renderer;return h?.active&&h.previewOpen&&!h.hostFault&&r?.status==='R39_ACTUAL_SIX_READ_ONLY_PROJECTION'&&r.actualFrame===true&&r.actualMapCount===6&&r.backend==='webgl2'&&r.actualTerrainTriangles>0&&r.unknownGeometry===false&&r.readOnly===true&&r.playable===false&&r.session===h.session&&r.sequence<=h.sequence&&r.tick<=h.tick&&Array.isArray(r.rendered)&&r.rendered.length>0}""",timeout=45000,polling=500)
    res["preview_before"]=read();persist()
    n0=snap(page)["tick"]
    assert page.locator("#vc-r39-six-render").is_visible()
    res["actual_preview_screenshot"]=screenshot(page,"actual-r39-six-readonly-three-preview.png")
    res["preview_after"]=read();persist()
    x=res["preview_before"];y=res["preview_after"]
    for h in (x,y):
        rr=h["renderer"]
        assert h["active"] and h["previewOpen"] and not h["hostFault"] and rr["actualFrame"] and rr["session"]==h["session"] and rr["actualMapCount"]==6 and rr["backend"]=="webgl2" and not rr["unknownGeometry"] and rr["readOnly"] and not rr["playable"] and rr["sequence"]<=h["sequence"] and rr["rendered"],h
    assert x["session"]==y["session"] and x["renderer"]["sequence"]<=y["renderer"]["sequence"]
    close=page.locator("#vc-r39-six-preview-close");b=close.bounding_box();assert b and min(b["width"],b["height"])>=44
    page.touchscreen.tap(b["x"]+b["width"]/2,b["y"]+b["height"]/2)
    page.wait_for_function("(tick)=>!window.ValleyCrownSixPresentation?.read().previewOpen&&window.ValleyCrownSixPrivateReadback?.tick>=tick+2",arg=n0,timeout=20000,polling=500)
    res["native_after_close"]=snap(page)
    res["trusted_touches_final"]=page.evaluate("()=>window.__stageTouch")
    for key in ("canvas","vc-r39-six-preview","vc-r39-six-preview-close"):
        assert any(q["id"]==key and q["trusted"] and q["type"]=="touch" for q in res["trusted_touches_final"])
    res["legacy_after_preview"]=page.evaluate("(keys)=>keys.map(k=>localStorage.getItem(k))",res["legacy_keys"])
    res["storage_after_preview"]=page.evaluate("(k)=>localStorage.getItem(k)",res["storage_key"])
    assert res["legacy_after_preview"]==res["legacy_before"] and res["storage_after_preview"] is None
    res["pass"]=True;persist()
    ctx.close()
except Exception as exc:
    res["failure"]=repr(exc)
finally:
    res["elapsed_seconds"]=time.monotonic()-started;persist()
    server.shutdown()
print(json.dumps(res,ensure_ascii=False,indent=2))
raise SystemExit(0 if res["pass"] else 1)
