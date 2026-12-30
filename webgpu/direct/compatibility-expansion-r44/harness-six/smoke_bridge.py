#!/usr/bin/env python3
"""One changed R44 browser run: native New + read-only preview, diagnostic receipts, trusted Close.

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
p.add_argument("--baseline",type=Path,default=Path("/tmp/vc-r43-six-smoke/receipt.json"))
a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
assert (a.web_dir/'frontier-six-r44.html').is_file()
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control","no-store");super().end_headers()
    def log_message(self,*_):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=a.web_dir))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}"
res={"schema":"vc-r44-native-six-three-browser-preview/1","scope":"private local Godot native 6P canvas plus independent live Three.js WebGL2 preview + one opt-in touch attempt; desktop Chromium SwiftShader; not full playable renderer or phone performance","origin":origin,"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"pass":False,"errors":[],"console_error":[],"requests_failed":[],"legacy_keys":["valley-crown.realm.session.forestry.v1","valley-crown.three.v1.realm.session.forestry.v1"],"storage_key":"valley-crown.realm.session.food-access-6p-private.v1","polls":[]}
started=time.monotonic()
def persist():
    f=a.output/'receipt.json';tmp=a.output/'receipt.tmp'
    tmp.write_text(json.dumps(res,ensure_ascii=False,indent=2));tmp.replace(f)
def snap(page):return page.evaluate("()=>window.ValleyCrownSixPrivateReadback??null")
def readback(page):
    return page.evaluate("""()=>{
      const s=window.ValleyCrownSixPresentation?.read()??null,n=window.ValleyCrownSixPrivateReadback??null;
      function element(id){const q=document.getElementById(id);if(!q)return null;const c=getComputedStyle(q),b=q.getBoundingClientRect();return {id,hidden:q.hidden,visibility:c.visibility,display:c.display,connected:q.isConnected,rect:[b.x,b.y,b.width,b.height],text:id.includes('render')?null:q.textContent?.slice(0,300),width:q instanceof HTMLCanvasElement?q.width:null,height:q instanceof HTMLCanvasElement?q.height:null};}
      return {presentation:s,native:n,touches:window.__stageTouch??[],cueEvents:window.__stageCue??[],elements:{cue:element('vc-r44-six-gesture-feedback'),preview:element('vc-r39-six-preview'),close:element('vc-r39-six-preview-close'),arena:element('vc-r39-six-readonly'),canvas:element('vc-r39-six-render'),nativeCanvas:element('canvas')},at:performance.now()};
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
        maps_retained=all(set(x.get('retainedMaps') or [])=={'map','normalMap','roughnessMap','metalnessMap'} for x in (stone,dressed,lead))
        contrast=stone['footingGreenGain']<stone['upperGreenGain'] and dressed['gradedMean'][0]>dressed['sourceMean'][0] and lead['gradedMaterialLinear'][0]<lead['previousMaterialLinear'][0] and lead['gradedMaterialLinear'][2]>lead['previousMaterialLinear'][2]
        actual_groups=len(grades)==len(by_mesh)==3 and all(x.get('vertices')==x.get('changedVertices')==n and x.get('material')==name for x,n,name in ((stone,7472,'stone_l1'),(dressed,12548,'dressed_l1'),(lead,94,'lead_l1')))
    except (TypeError,KeyError,IndexError,ValueError):return False
    return bool(keep.get('assetSha')==KEEP_SHA and keep.get('triangles')==15600 and keep.get('fullStaticBounds') is True and q.get('profile')==KEEP_FINISH_PROFILE and q.get('applied') is True and q.get('sourceSha')==KEEP_SHA and q.get('actualSourceTriangles')==15600 and q.get('actualGradedVertexCount')==q.get('actualChangedVertices')==20114 and 'keep:0' in (q.get('actualAdmittedKeepIds') or []) and all(q.get(k) is True for k in ('nativeScaleUnchanged','originalPositionNormalUvIndexUntouched','originalPbrMapsRetained','sourceAoRetainedMultiplicative')) and all(q.get(k)==0 for k in ('addedTriangles','addedDrawCalls','addedSamplers','addedVertexAttributes')) and maps_retained and contrast and actual_groups)
# Exact R43 Tevy source has four PBR textures, not an aoMap texture.
# AO is preserved multiplicatively through source color (explicit marker).
RESOURCE_PROFILE='r44-native-stock-mask-biome-pigment'
RESOURCE_SHA={'stock:0':'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767','stock:1':WOOD_SHA,'stock:2':'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db'}
BASELINE_RECEIPT_SHA='f8d63340ade98cc1c79e9f0ef81cb57c4c9af15147f90f3939221fe97106422e'
BASELINE_PNG_SHA='e00b34d4d32ce0c59e023671a9e0404d81f8a873277b96f2ad576eb7bdf6d167'
def keep_source_contract(path):
    data=path.read_bytes();sha=hashlib.sha256(data).hexdigest()
    if sha!=KEEP_SHA or data[:4]!=b'glTF':raise ValueError('wrong pinned Tevy keep GLB')
    size,kind=struct.unpack('<II',data[12:20])
    if kind!=0x4e4f534a:raise ValueError('GLB missing JSON')
    g=json.loads(data[20:20+size]);expected={'body_stone':'stone_l1','body_dressed':'dressed_l1','body_lead':'lead_l1'};rows={}
    for mesh in g['meshes']:
        name=mesh.get('name')
        if name not in expected:continue
        primitive=mesh['primitives'][0]
        if len(mesh['primitives'])!=1:raise ValueError('changed keep mesh primitive count')
        material=g['materials'][primitive['material']];pbr=material.get('pbrMetallicRoughness') or {};attrs=primitive['attributes']
        if material.get('name')!=expected[name] or 'normalTexture' not in material or 'baseColorTexture' not in pbr or 'metallicRoughnessTexture' not in pbr or 'occlusionTexture' in material or 'COLOR_0' not in attrs:raise ValueError('changed exact source PBR/color contract')
        rows[name]={'material':material['name'],'retainedThreeMaps':['map','normalMap','roughnessMap','metalnessMap'],'sourceColorAttribute':attrs['COLOR_0'],'sourceOcclusionTexture':False}
    if set(rows)!=set(expected):raise ValueError('missing pinned keep mesh')
    return {'sha256':sha,'bytes':len(data),'sourceMeshContract':rows,'ambientOcclusionScope':'source COLOR_0 is present; runtime marker separately asserts multiplicative AO preservation; no occlusionTexture in the exact three source materials'}
def resource_marker(d):
    if not valid_preview(d):return {}
    p=d['presentation'];r=p['renderer'];q=r.get('actualR44SixResourceGround') or {}
    contact=(r.get('actualR42SixContact') or {}).get('actualResourceGround')
    if q.get('profile')!=RESOURCE_PROFILE or contact!=q:return {}
    if not all(q.get(k) is True for k in ('onlyCurrentKnownMeadow','onlyNativeCurrentStockMaskAndOneCellFeather','otherNativeOccupancyExcluded','terrainTypeUnchanged','sourceGeometryUnchanged')):return {}
    if not all(q.get(k)==0 for k in ('addedTriangles','addedDrawCalls','addedSamplers')):return {}
    unique=q.get('actualUniqueVerticesByStockType') or {};candidate=q.get('actualCandidateVerticesByType') or {}
    count=q.get('actualDressedVertices');evaluations=q.get('actualLocalEvaluations')
    if (set(unique)!=set(RESOURCE_SHA) or set(candidate)!=set(RESOURCE_SHA) or not all(type(v) is int and v>0 for v in unique.values()) or not all(type(candidate[k]) is int and candidate[k]>=unique[k] for k in RESOURCE_SHA)
       or type(count) is not int or count!=sum(unique.values()) or type(evaluations) is not int or evaluations<count):return {}
    ids=q.get('actualAdmittedStockIds')
    if not isinstance(ids,list) or not ids or len(ids)!=len(set(ids)):return {}
    rows={row.get('id'):row for row in r.get('rendered',[]) if row.get('id') in ids}
    if set(rows)!=set(ids):return {}
    for id,row in rows.items():
        k=row.get('key');fit=row.get('stockFit') or {}
        if (k not in RESOURCE_SHA or row.get('assetSha')!=RESOURCE_SHA[k] or fit.get('sourceSha')!=RESOURCE_SHA[k] or fit.get('id')!=id or fit.get('session')!=p.get('session') or fit.get('ok') is not True or fit.get('failedPieceCount')!=0
            or fit.get('pose')!={'world':row.get('actualWorld'),'yaw':row.get('actualYaw')} or not fit.get('maskSignature') or type(fit.get('maskCells')) is not int or fit['maskCells']<=0
            or not any(row.get(v) is True for v in ('fullStaticBounds','fullRigidPieceBounds','fullPaddedTriangleSupport'))):return {}
    visible={id:row for id,row in actual_static_rows(d).items() if id in rows}
    if {row.get('key') for row in visible.values()}!=set(RESOURCE_SHA):return {}
    return {'admitted_ids':sorted(ids),'visible_ids':sorted(visible),'unique_vertices_by_type':unique,'candidate_vertices_by_type':candidate,'dressed_vertices':count,'local_evaluations':evaluations,
            'scope':'aggregate unique existing vertices by stock type; exact admitted native mask IDs, no per-stock changed-vertex count claimed'}
def stock_same(a,b):
    return same_static(a,b) and (a.get('stockFit') or {}).get('maskSignature')==(b.get('stockFit') or {}).get('maskSignature') and bool((a.get('stockFit') or {}).get('maskSignature'))
def named_scope(d):
    rows=actual_static_rows(d)
    return {'keep':'keep:0' in rows,'stocks':sorted(i for i in rows if i.startswith('stock:')),'retained_fit_woodlands':fixed_stock_ids(d),'exact_keep_finish':art_marker(d),'resource_ground':resource_marker(d)}
def complete_scope(d):
    q=named_scope(d)
    return q['keep'] and bool(q['retained_fit_woodlands']) and q['exact_keep_finish'] and bool(q['resource_ground'])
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
    ga=resource_marker(before);gb=resource_marker(after)
    resource_ids=[i for i in sorted(set(ga.get('visible_ids',[]))&set(gb.get('visible_ids',[]))) if i in matched and stock_same(a[i],b[i])]
    resource_types=sorted({a[i].get('key') for i in resource_ids})
    resource_pass=bool(ga and gb and set(resource_types)==set(RESOURCE_SHA))
    return {'pass':bool(partial and fixed and finish_same and resource_pass),'partial':partial,'live':live,'same_camera':camera,'keep_matched':keep,'stock_ids_matched':stocks,'retained_r42_woodland_ids':fixed,'actual_r43_keep_finish_both':art,'same_material_grades_both':finish_same,
        'resource_ground_pass':resource_pass,'actual_resource_ground_before':ga,'actual_resource_ground_after':gb,'same_visible_resource_ids':resource_ids,'same_visible_resource_types':resource_types,'before_scope':named_scope(before),'after_scope':named_scope(after)}
def baseline_compare(path,before,after):
    # Genuine R43 partial capture: the original qualification falsely required
    # an AO *texture*. Re-evaluate the exact same saved brackets against the
    # corrected exact source maps/AO-color gates, without relabeling that run.
    try:
        blob=path.read_bytes();old=json.loads(blob);oa=old['preview_before'];ob=old['preview_after'];img=old['actual_partial_preview_screenshot'];png=path.parent/img['path'];bits=png.read_bytes()
        digest=hashlib.sha256(bits).hexdigest();receipt_sha=hashlib.sha256(blob).hexdigest()
        old_bracket=old.get('actual_visual_bracket') or {}
        old_pass=bool(receipt_sha==BASELINE_RECEIPT_SHA and digest==BASELINE_PNG_SHA and old.get('visual_pass') is False and old_bracket.get('partial') is True and old_bracket.get('live') is True and old_bracket.get('same_camera') is True and old_bracket.get('keep_matched') is True and len(bits)==img['bytes'] and digest==img['sha256'] and bits[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bits[16:24])==(844,390)
            and all(valid_preview(q) and art_marker(q) and not ((q['presentation']['renderer']).get('actualR44SixResourceGround')) for q in (oa,ob)))
        views=[q['presentation']['renderer']['actualCamera'] for q in (oa,ob,before,after)]
        rows=[actual_static_rows(q) for q in (oa,ob,before,after)]
        keep=all('keep:0' in r for r in rows) and all(same_static(r['keep:0'],rows[0]['keep:0']) for r in rows)
        camera=all(v==views[0] for v in views)
        new_proof=visual_bracket(before,after)
        ids=sorted(set(new_proof['same_visible_resource_ids'])&set.intersection(*[set(r) for r in rows]))
        ids=[i for i in ids if all(stock_same(r[i],rows[0][i]) for r in rows)]
        types=sorted({rows[0][i]['key'] for i in ids})
        return {'eligible':bool(old_pass and camera and keep and new_proof['pass'] and set(types)==set(RESOURCE_SHA)),'baseline_png_sha256':digest,'baseline_receipt_sha256':receipt_sha,
                'same_native_camera_keep_pose_and_geometry':bool(camera and keep),'baseline_actual_partial_capture':old_pass,'baseline_original_visual_pass':old.get('visual_pass'),'baseline_corrected_exact_keep_finish':art_marker(oa) and art_marker(ob),
                'exact_r44_bracket':new_proof['pass'],'same_visible_resource_ids':ids,'same_visible_resource_types':types,'scope':'same camera, exact posed native stock masks/source and keep geometry, different game ticks, actual R43 partial PNG; no per-stock pixel/delta or phone claim'}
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
    end=time.monotonic()+12;out=None
    while time.monotonic()<end:
        out=readback(page);p=out.get('presentation') or {};j=p.get('interaction') or {}
        timing=(j.get('cameraTiming') or [{}])[-1]
        if timing.get('status')=='matching-visible-render-committed' and valid_preview(out):break
        if str(timing.get('status','')).startswith('unmeasured:') or not j.get('enabled'):break
        if j.get('lastReply') and not j.get('cameraTiming'):break
        page.wait_for_timeout(600)
    res['interaction_observation']=out
    result=interaction_proof(out)
    res['interaction_result']=result;res['interaction_pass']=bool(result['exact_native_camera_ack'] and result['exact_visible_frame_timing']);persist();return res['interaction_pass']
def camera_key(v):
    return [v[k] for k in ('logical_rect','position','basis','orthographic_size','keep_aspect','near','far')]
def exact_timing(out,req,ack,trace):
    h=(out or {}).get('presentation') or {};j=h.get('interaction') or {};r=h.get('renderer') or {}
    timings=[t for t in (j.get('cameraTiming') or []) if t.get('request_id')==req.get('id') and t.get('session')==req.get('session')]
    if len(timings)!=1:return False,None
    t=timings[0];frame=t.get('frame') or {};a=t.get('ack') or {}
    releases=[x for x in trace if x.get('event')=='pointerup' and x.get('predicate')=='exact-current' and isinstance(x.get('at'),(int,float))]
    if not releases:return False,t
    last=max(releases,key=lambda x:x['at'])
    try:
        source_stamp={k:req[k] for k in ('session','sequence','tick')}
        timestamps=[t['releasedAt'],t['sentAt'],a['at'],frame['drawCommittedAt'],frame['observedAt']]
        ordered=all(type(x) in (int,float) for x in timestamps) and all(x<=y for x,y in zip(timestamps,timestamps[1:]))
        def match_delta(got,want):return type(got) in (int,float) and abs(got-want)<1e-6
        event=t.get('releaseEvent') or {};event_at=event.get('eventTimestampMs')
        event_valid=type(event_at) in (int,float) and 0<=event_at<=t['releasedAt']
        optional_event=match_delta(frame.get('eventReleaseToFrameCommitMs'),frame['drawCommittedAt']-event_at) if event_valid else frame.get('eventReleaseToFrameCommitMs') is None
        timing_ok=(t.get('status')=='matching-visible-render-committed' and t.get('epoch')==req.get('epoch') and t.get('source')==source_stamp
                and t.get('releasedAt')==last['at'] and t.get('sentAt')==req.get('sentAt') and event_at==last.get('eventTimestampMs') and ordered and optional_event
                and json.loads(t['sourceCameraKey'])==camera_key(req['camera']) and json.loads(a['cameraKey'])==camera_key(ack['camera'])
                and a.get('request_id')==ack.get('request_id')==req.get('id') and a.get('sequence')==ack.get('sequence') and a.get('tick')==ack.get('tick')
                and frame.get('session')==ack.get('session') and type(frame.get('sequence')) is int and frame['sequence']>=ack['sequence']
                and type(frame.get('tick')) is int and frame['tick']>=ack['tick'] and t.get('endedAt')==frame['observedAt']
                and match_delta(frame.get('releaseToFrameCommitMs'),frame['drawCommittedAt']-t['releasedAt']) and match_delta(frame.get('releaseToObservationMs'),frame['observedAt']-t['releasedAt'])
                and match_delta(frame.get('ackToFrameCommitMs'),frame['drawCommittedAt']-a['at']))
        current_render_ok=valid_preview(out) and r.get('session')==frame['session'] and r.get('sequence',-1)>=frame['sequence'] and r.get('tick',-1)>=frame['tick'] and r.get('actualCamera')==ack['camera']
        return bool(timing_ok and current_render_ok),t
    except (KeyError,TypeError,ValueError):return False,t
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
    timing,measure=exact_timing(out,req,ack,goodtrace) if exact else (False,None)
    cues=(out or {}).get('cueEvents') or []
    motion=j.get('motionTiming') or []
    cue_during=bool(any(c.get('hidden') is False and c.get('connected') is True and c.get('pointerEvents')=='none' and '放手生效' in str(c.get('text','')) and isinstance(c.get('at'),(int,float)) and any(isinstance(m.get('first',{}).get('at'),(int,float)) and isinstance(m.get('last',{}).get('at'),(int,float)) and m['first']['at']<=c['at']<=max([x.get('at',-1) for x in goodtrace if x.get('event')=='pointerup'] or [-1]) for m in motion) for c in cues))
    result={'exact_visible_frame_timing':bool(timing),'camera_timing':measure,'cue_dom_observed_during_motion':cue_during,'cue_dom_events':cues,'cue_scope':'actual DOM hidden flag/label only, not in-gesture screenshot or physical compositor evidence','exact_native_camera_ack':exact,'event_projection_gate':pointer_gate,'camera_changed':native_changed,'newer_scene':(p.get('renderer') or {}).get('sequence',-1)>req.get('sequence',0),'request':req,'reply':ack,'pointer_trace':tr,'motion_timing':j.get('motionTiming'),'gesture_timing_limits':j.get('gestureTimingLimits'),'host_timing_witness':(p.get('previewAttempt') or {}).get('timingWitness'),'gesture_semantics':'native zoom on release only; exact visible current render commit timing, not physical display/pan/live camera motion','harness_pre_gesture_debug_poll':False};return result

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
    res['keep_source_contract']=keep_source_contract(a.web_dir/'assets/tevy/castle-keep-lod1.glb');persist()
    page.on("pageerror",lambda e:res["errors"].append(str(e)))
    page.on("console",lambda e:res["console_error"].append(e.text[:500]) if e.type=="error" and len(res["console_error"])<40 else None)
    page.on("requestfailed",lambda req:res["requests_failed"].append({"url":req.url,"failure":req.failure}) if len(res["requests_failed"])<30 else None)
    page.add_init_script("""window.__stageTouch=[];window.__stageCue=[];const cueMount=new MutationObserver(()=>{const e=document.getElementById('vc-r44-six-gesture-feedback');if(!e)return;cueMount.disconnect();const witness=()=>{window.__stageCue.push({at:performance.now(),hidden:e.hidden,connected:e.isConnected,pointerEvents:e.style.pointerEvents,text:e.textContent?.slice(0,150)});if(window.__stageCue.length>24)window.__stageCue.shift();};const cueObserver=new MutationObserver(witness);cueObserver.observe(e,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden']});witness();});cueMount.observe(document,{subtree:true,childList:true});addEventListener('pointerdown',e=>{if(['canvas','vc-r39-six-preview','vc-r39-six-preview-close','vc-r41-six-input-mode','vc-r39-six-render'].includes(e.target.id))window.__stageTouch.push({id:e.target.id,trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY})},true);""")
    page.goto(f"{origin}/frontier-six-r44.html",wait_until="domcontentloaded",timeout=60000)
    page.wait_for_function("()=>{const s=window.ValleyCrownSixPrivateReadback;return s?.title&&s.buttons.length===2}",timeout=90000,polling=500)
    page.evaluate("(keys)=>keys.forEach((k,i)=>localStorage.setItem(k,'legacy-r44-disposable-sentinel-'+i))",res["legacy_keys"])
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
    try:raw=screenshot(page,"actual-r44-six-preview-candidate.png")
    except Exception:
        res['capture_failed_live_readback']=readback(page);persist()
        try:close_if_open(page)
        except Exception as exc:res['close_failure']=repr(exc);persist()
        raise
    after=readback(page);res["preview_after"]=after;persist()
    proof=visual_bracket(frame,after);res['actual_visual_bracket']=proof;res['r43_baseline_comparison']=baseline_compare(a.baseline,frame,after)
    good=proof['pass']
    if good or proof['partial']:
        name='actual-r44-six-resource-ground.png' if good else 'actual-r44-six-partial.png'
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
    with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix="r44-six-browser-profile-") as profile:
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
