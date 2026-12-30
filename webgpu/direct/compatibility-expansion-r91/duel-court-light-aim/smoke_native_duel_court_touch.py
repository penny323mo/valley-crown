#!/usr/bin/env python3
"""One future actual browser native 1v1: opening visual evidence independent of touch; no retries."""
import argparse,hashlib,json,os,time,tempfile,threading,base64,struct
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image
W,H=844,390
ROUTE='frontier-two-r91-native-duel-private.html'
SCHEMA='vc-r87-duel-native-web-readback/1'
NATIVE_ACTUAL='2eab5d0f18052579368e6b3355619ea222a184ba5564a6ddccd0b5679baad902'
SOURCE='ff7cebc46857cce5a328f39e2f765067d8761e244ea028f5e5838bf73aa6ad04'
OBSERVER='69ccc2f5daf10211738ce753492f91eb93318313575e797bb0690ef83a468814'
HELPER='3cd7834697d02d2370505a9a94b0ae3e1b71334f65a0cf3daf100e70dc7b5c11'
COURTYARD='3fd213535cd6958f90d82f7907db9e8107495cba69bd19aaee203f2aca0c8572'
OLD_PACKS={'4a08279dc0a2051a859141077a578505224eaf167f177f9a927810f22f415ba1','f20ac353146d8f78b60405ffbb41bb72f79d07343db1d8d51e93b70ab2b3961e','0ae93c8ac2d73dea12bac9a7986593f371673dd1e1150ffe167c1e11b593f864','3e3f8e64542c3a5d43277bfe6019a94c515b7c2c3a4f3eb1b8fb1f0efded5cd4'}
GROUND_SHA=['8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79']
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def req(v,why):
 if not v:raise ValueError(why)
READ="""()=>{const n=window.ValleyCrownR87NativeReadback??null,b=window.ValleyCrownR87BootProof??null,c=document.querySelector('#canvas'),r=c?.getBoundingClientRect(),s=c?getComputedStyle(c):null;return {native:n,boot:b,touches:window.__r87Touches??[],canvas:c?{rect:[r.x,r.y,r.width,r.height],visible:!c.hidden&&s.display!=='none'&&s.visibility!=='hidden'&&r.width>0&&r.height>0}:null,canvasCount:document.querySelectorAll('canvas').length,statusHidden:!document.querySelector('#status')||getComputedStyle(document.querySelector('#status')).display==='none',serviceWorker:!!navigator.serviceWorker?.controller,alternateHost:!!(window.ValleyCrownRenderBridge||window.ValleyCrownSpacingRenderBridge),at:performance.now()}}"""
def exact(stage,digest):
 receipt=stage/'stage-receipt.json';req(len(digest)==64 and sha(receipt)==digest,'exact actual stage receipt')
 s=json.loads(receipt.read_text());req(s['schema']=='vc-r91-native-duel-web-stage/1' and s['actual_export'] and s['private'] and not s['public'] and not s['browser'] and s['route']==ROUTE and s['actual_native_proof_sha256']==NATIVE_ACTUAL and s['web_source_receipt_sha256']==SOURCE and s['native_readback_schema']==SCHEMA and s['pack']['sha256'] not in OLD_PACKS,'exact private source scope')
 req(set(s['files'])|{receipt.name}=={p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file()},'exact stage closure')
 for k,v in s['files'].items():
  f=stage/k;req(not f.is_symlink() and f.stat().st_size==v['bytes'] and sha(f)==v['sha256'],'staged exact file '+k)
 req(sha(stage/'duel-r91-manifest.json')==s['manifest_sha256'],'manifest pin')
 req(s['native_courtyard_receipt_sha256']==COURTYARD and s['observer_schema']=='vc-r89-duel-light-current-aim/1' and s['observer_source_receipt_sha256']==OBSERVER and s['observer_helper_sha256']==HELPER and sha(stage/'runtime/wait-current-duel-aim-r89.mjs')==HELPER,'exact R89 compact read-only observer helper')
 m=json.loads((stage/'duel-r91-manifest.json').read_text())
 req(m['nativeOnly'] and m['mapWidth']==197 and m['mapRadius']==98 and not m['mapHex'] and m['quality']=='native-2k-diffuse-1k-material-data-keep-tactical' and m['nativeReadbackSchema']==SCHEMA and m['actualNativeProofSha256']==NATIVE_ACTUAL and m['webSourceReceiptSha256']==SOURCE and m['pack']==s['pack'],'exact actual declared scope')
 req(m['nativeCourtyardReceiptSha256']==COURTYARD and m['observerSchema']==s['observer_schema'] and m['observerSourceReceiptSha256']==OBSERVER and m['observerHelper']=={'path':'runtime/wait-current-duel-aim-r89.mjs',**s['files']['runtime/wait-current-duel-aim-r89.mjs']},'exact private helper manifest binding')
 return s,m
def native(r,s,active,require_input=True):
 n=r['native'];c=r['canvas'];b=r['boot']
 req(n and b and c and c['visible'] and r['canvasCount']==1 and r['statusHidden'] and not r['serviceWorker'] and not r['alternateHost'],'actual native surface only')
 req(b['packSha256']==s['pack']['sha256'] and b['manifestSha256']==s['manifest_sha256'] and b['nativeOnly'] and not b['public'] and not b['rendererCreated'] and not b['saveTransport'] and b['nativeReadbackSchema']==SCHEMA,'exact actual boot')
 req(n['schema']==SCHEMA and n['native_canvas_only'] and not n['renderer_created'] and not n['native_draw_lease'] and n['save_mode']=='fresh_only_codec_unqualified' and n['profile']=='vc-r62-crossroads-duel-native-art/1' and n['geometry']=='v15_civic_crossroads_2p_geometry_v1' and n['model']=='v17_civic_crossroads_timber_model_2p_v1' and not n['transition'],'exact 2P readback')
 if active:
  req(n['active'] and n['model_bound'] and not n['title'] and (not require_input or n['input_allowed']) and n['seats']==2 and n['width']==197 and n['radius']==98 and not n['hex'] and n['keep_nodes']==2 and n['fog_size']==38809 and n['tick']>=0 and n['material_bindings']['actual_ground_bound'],'actual 197-square current 2P')
  mask=base64.b64decode(n['current_b64'],validate=True)
  req(len(mask)==38809 and any(mask),'actual native current fog size and nonempty visibility')
  mb=n['material_bindings'];req(mb['schema']=='vc-r67-duel-native-material-binding/1' and mb['ground_sizes']==[2048,2048] and mb['ground_source_shas']==GROUND_SHA and not mb['ground_error'],'actual exact 2K native ground material binding')
 else:req(n['title'] and not n['active'],'actual new title')
 return n
def point(r,xy):
 c=r['canvas']['rect'];v=r['native']['viewport'];return [c[0]+xy[0]*c[2]/v[0],c[1]+xy[1]*c[3]/v[1]]
def inside(r,xy):return 0<=xy[0]<r['native']['viewport'][0] and 0<=xy[1]<r['native']['viewport'][1]
def world_hit(r,xy):
 req(inside(r,xy) and not any(a[0]<=xy[0]<a[0]+a[2] and a[1]<=xy[1]<a[1]+a[3] for a in r['native']['world_input_exclusions']),'actual native world point unobscured')
 return point(r,xy)
def btn(r,action):
 matches=[b for b in r['native']['buttons'] if b['action']==action]
 req(len(matches)==1,'one actual native '+action+' button')
 b=matches[0];x,y,w,h=b['rect'];cv=r['canvas']['rect'];v=r['native']['viewport']
 req(b['rect']==b['clip'] and min(w*cv[2]/v[0],h*cv[3]/v[1])>=44,'real unclipped usable native hitbox '+action)
 return point(r,[x+w/2,y+h/2])
def actual_tap(page,pt,before,receipt,action):
 req(page.evaluate('p=>document.elementFromPoint(...p)?.id==="canvas"',pt),'actual canvas hit '+action)
 receipt['attempts'].append({'action':action,'point':pt})
 page.touchscreen.tap(*pt)
 q=page.evaluate(READ);t=q['touches']
 req(len(t)==before+1 and t[-1]['trusted'] and t[-1]['id']=='canvas' and t[-1]['type']=='touch' and abs(t[-1]['x']-pt[0])<=1 and abs(t[-1]['y']-pt[1])<=1,'one genuine trusted native touch '+action)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=Path);ap.add_argument('stage_sha');ap.add_argument('output',type=Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args()
 s,m=exact(a.stage,a.stage_sha);a.output.mkdir(parents=True);started=time.monotonic()
 r={'schema':'vc-r91-native-duel-courtyard-trusted-touch/1','pass':False,'actual_browser_run':False,'actual_native_title_start':False,'actual_paid_gameplay':False,'native_paid_house':False,'paid_house_completed':False,'touch_gameplay_verified':False,'native_worker_selected':False,'native_deck_opened':False,'native_touch_trace_verified':False,'camera_projection_verified':False,'keep_detail_verified':False,'courtyard_binding_verified':False,'physical_phone_touch_verified':False,'visual_capture':False,'physical_phone_performance':False,'public':False,'stage_sha256':a.stage_sha,'attempts':[],'failed_requests':[],'requests':[],'responses':[],'page_errors':[],'console_errors':[],'nonlocal_requests':[]}
 def persist():(a.output/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=a.stage));threading.Thread(target=server.serve_forever,daemon=True).start()
 origin=f'http://127.0.0.1:{server.server_port}';pack=origin+'/'+s['pack']['path'];manifest=origin+'/duel-r91-manifest.json'
 def transfer():
  return r['requests'].count([pack,'GET'])==1 and r['requests'].count([manifest,'GET'])==1 and [pack,200,str(s['pack']['bytes'])] in r['responses'] and not r['failed_requests'] and not r['nonlocal_requests'] and not r['page_errors'] and not r['console_errors']
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r91-duel-web-') as prof:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(prof,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':W,'height':H},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page();r['actual_browser_run']=True
   try:
    page.on('request',lambda q:r['requests'].append([q.url,q.method]))
    page.on('response',lambda q:r['responses'].append([q.url,q.status,q.header_value('content-length')]))
    page.on('requestfailed',lambda q:r['failed_requests'].append([q.url,q.failure]))
    page.on('pageerror',lambda e:r['page_errors'].append(str(e)[:500]))
    page.on('console',lambda e:r['console_errors'].append(e.text[:500]) if e.type=='error' and len(r['console_errors'])<40 else None)
    def guard(q):
     if q.request.url.startswith(origin+'/'):q.continue_()
     else:r['nonlocal_requests'].append(q.request.url);q.abort()
    page.route('http**/*',guard)
    page.add_init_script("""window.__r87Touches=[];addEventListener('pointerdown',e=>{const p=window.ValleyCrownR89DuelAimReadback,t=performance.now();window.__r87Touches.push({id:e.target.id,trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY,at:t,aim:p?{sequence:p.sequence,model_instance:p.model_instance,tick:p.tick,ready:p.ready,active:p.active,picked:p.picked,ageMs:t-p.published_browser_ms,workers:p.workers?.map(w=>({id:w.id,point:w.point,actual_native_direct_id:w.actual_native_direct_id,cargo:w.cargo,mode:w.mode,stable_ms:w.stable_ms,actual_tick:w.actual_tick}))??[]}:null});},true);""")
    page.goto(origin+'/'+ROUTE,wait_until='domcontentloaded',timeout=60000)
    page.wait_for_function("()=>window.ValleyCrownR87BootProof&&window.ValleyCrownR87NativeReadback?.title&&!window.ValleyCrownR87NativeReadback.transition",timeout=120000,polling=500)
    q=page.evaluate(READ);native(q,s,False);req(transfer(),'exact pack/manifest network transfer');r['title']=q
    actual_tap(page,btn(q,'new_duel'),0,r,'new_duel');persist()
    # Screenshot first: neither a selectable worker nor a paid site is a
    # prerequisite. Keep the one visual attempt separate from gameplay.
    page.wait_for_function("()=>{const n=window.ValleyCrownR87NativeReadback;return n?.active&&n.model_bound&&!n.title&&!n.transition&&n.material_bindings?.actual_ground_bound}",timeout=120000,polling=500)
    before=page.evaluate(READ);n=native(before,s,True,require_input=False);r['before_capture']=before;r['actual_native_title_start']=True;persist()
    req(transfer(),'exact opening pack/manifest network transfer')
    raw=a.output/'actual-unqualified.png';page.screenshot(path=str(raw),type='png',timeout=15000)
    page.wait_for_function('seq=>window.ValleyCrownR87NativeReadback?.sequence>seq',arg=n['sequence'],timeout=5000,polling=100)
    after=page.evaluate(READ);n2=native(after,s,True,require_input=False);r['after_capture']=after;persist()
    req(transfer() and n2['sequence']>n['sequence'] and n2['tick']>=n['tick'] and n2['mount']==n['mount'] and n2['ground']==n['ground'] and before['canvas']['rect']==after['canvas']['rect'] and after['at']>=before['at'],'genuine current native opening screenshot brackets')
    # Independent actual visual classifications: only if exact live art
    # and native camera evidence are present. No claim of phone/raster FPS.
    detail=n2.get('native_detailed_keep',{});cam=n2.get('native_tactical_camera',{})
    r['keep_detail_verified']=bool(detail.get('actual_visible_detail') and detail.get('original_query_retained') and detail.get('source_triangles')==15600 and len(detail.get('actual_materials',[]))==4 and all(x['diffuse_pixels']==2048 and x['normal_pixels']==1024 and x['arm_pixels']==1024 for x in detail['actual_materials']))
    r['camera_projection_verified']=bool(cam.get('applied') and cam.get('actual_visual_is_donor') and cam.get('basis_unchanged') and cam.get('new_size',31)<cam.get('old_size',31) and cam['new_castle_body'][2]>cam['old_castle_body'][2]*1.05)
    court=n2.get('native_organic_courtyard',{})
    rows=court.get('actual_current_retired_paving',[])
    r['courtyard_binding_verified']=bool(court.get('schema')=='vc-r89-native-organic-courtyard/1' and not court.get('native_model_changed') and any(x.get('seat')==0 and x.get('actual_legacy_square_hidden') and x.get('actual_original_query_body_retained') and x.get('actual_original_paving_mesh_retained') and x.get('actual_occupied_cells')==81 and x.get('actual_ground_source_pixels')==[2048,2048] and x.get('actual_earth_atlas_samples',0)>0 and x.get('actual_stone_atlas_samples',0)>0 for x in rows))
    r['opening_courtyard']=court;r['opening_camera']=cam;r['opening_keep']=detail;persist()
    # Direct native draw only; no software frame reconstruction. Pixel
    # spread is a sanity check, not visual-quality or device proof.
    with Image.open(raw) as im:
     req(im.size==(W,H) and len(set(im.convert('RGB').resize((64,32)).getdata()))>128,'nonblank actual framebuffer PNG')
    final=a.output/'actual-r91-native-duel-opening.png';raw.rename(final)
    r['actual_game_screenshot']={'path':final.name,'sha256':sha(final),'bytes':final.stat().st_size,'size':[W,H],'scope':'actual native opening, exact current HD ground, keep/camera recorded separately; not paid-house screenshot','before_sequence':n['sequence'],'after_sequence':n2['sequence'],'before_tick':n['tick'],'after_tick':n2['tick']};r['visual_capture']=True;persist()
    # R90 actual observer found an eligible worker at age 0, but a
    # second browser evaluation returned the SAME packet at age382ms,
    # so no physical input occurred. Here the original native classifier,
    # actual DOWN/UP intent capture and actual exact selection are authority.
    # Compact candidate is current at observation (<=120ms, stable>=250ms).
    # Do not add another browser/renderer roundtrip before one real tap.
    witness=page.evaluate("""async()=>{const m=await import('./runtime/wait-current-duel-aim-r89.mjs');return await m.waitCurrentDuelAim(window,{timeoutMs:25000,maxAgeMs:120,minStableMs:250})}""")
    worker=witness.get('candidate');r['compact_aim_witness']=witness
    req(witness.get('readOnly') and worker and worker.get('readOnly') and worker.get('actualNativeDirectCandidate'),'bounded actual compact aim witness found no eligible point')
    req(0<=worker['observedBrowserMs']-worker['publishedBrowserMs']<=120 and worker['stableMs']>=250,'actual compact initial age/stability')
    # The event helper already verified current actual canvas DOM hit.
    # Immediate once-only physical dispatch, NO second page.evaluate,
    # screenshot, full evidence poll or disk write before the real tap.
    pt=worker['point'];r['attempts'].append({'action':'select_worker','point':pt})
    page.touchscreen.tap(*pt)
    t=page.evaluate('()=>window.__r87Touches??[]')
    req(len(t)==2 and t[-1]['trusted'] and t[-1]['id']=='canvas' and t[-1]['type']=='touch' and abs(t[-1]['x']-pt[0])<=1 and abs(t[-1]['y']-pt[1])<=1,'one genuine trusted canvas worker tap')
    helper_url=origin+'/runtime/wait-current-duel-aim-r89.mjs'
    req(r['requests'].count([helper_url,'GET'])==1 and [helper_url,200,str(s['files']['runtime/wait-current-duel-aim-r89.mjs']['bytes'])] in r['responses'],'exact actual same-origin read-only helper transfer')
    at=t[-1].get('aim');r['actual_pointerdown_compact_aim']=at
    # At-event compact publication age is evidence, not a substituted native
    # input gate. If packet changed or age>150ms, record it truthfully; the
    # existing native DOWN/UP classifier must independently confirm actual
    # intended same actor/model, exact coordinate, capture, tick/time budget.
    age=at.get('ageMs') if at else None
    same=bool(at and at.get('sequence')==worker['sequence'] and at.get('model_instance')==worker['model_instance'] and at.get('tick')==worker['tick'])
    fresh=bool(same and isinstance(age,(int,float)) and 0<=age<=150)
    r['compact_fresh_at_pointerdown']={'same_observed_packet':same,'actual_age_ms':age,'same_packet_age_le150':fresh,'not_native_input_gate':True,'at_event_packet_available':bool(at)}
    r['selected_target']={'worker':worker,'compact_sequence':worker['sequence'],'full_readback_sequence':worker['full_readback_sequence'],'published_browser_ms':worker['publishedBrowserMs'],'pointerdown_age_ms':age};r['opening']=after;persist()
    # A genuine newer selected readback is independent of deck success.
    # Gathering workers are allowed exactly when currently classified as
    # visible and empty handed, not by injecting actor or bank state.
    page.wait_for_function("x=>{const n=window.ValleyCrownR87NativeReadback;return n?.sequence>x.seq&&n.input_allowed&&n.picked?.length===1&&n.picked[0]===x.id}",arg={'seq':worker['full_readback_sequence'],'id':worker['id']},timeout=15000,polling=300)
    selected=page.evaluate(READ);nsel=native(selected,s,True);r['selected']=selected;r['native_worker_selected']=True;persist()
    trace=nsel.get('actual_native_world_touch_trace',[])
    r['actual_native_touch_trace']=trace;persist()
    req(len(trace)>=2,'actual native down/up trace from genuine browser tap')
    down,up=trace[-2:];req(down['down'] and not up['down'] and not down['canceled'] and not up['canceled'] and down['first_pick_eligible'] and down['clear_ground'] and down['actual_model']==worker['model_instance'] and up['actual_model']==worker['model_instance'] and down['native_tick_before']>=worker['tick'] and down['readback_sequence']>=worker['full_readback_sequence'] and down['index']==up['index'] and 0<=up['native_ms']-down['native_ms']<=450 and 0<=up['native_tick_before']-down['native_tick_before']<=4 and down['own_direct_candidate'].get('actor')==worker['id'] and down['owned_intent_after']==worker['id'] and up['owned_intent_before']==worker['id'] and up['picked_after']==[worker['id']],'exact actual native direct candidate intent and selection')
    req(max(abs(down['screen'][i]-worker['logical'][i]) for i in range(2))<=2.5 and down['own_direct_candidate']['offset_px']<=8,'actual native coordinate/hit alignment')
    r['native_touch_trace_verified']=True;r['actual_native_down_up_ms']=up['native_ms']-down['native_ms'];r['actual_native_down_up_ticks']=up['native_tick_before']-down['native_tick_before'];persist()
    # R87 exact product expectation: one worker tap opens the real build
    # tray. Do not manually open, force model state, or fallback on failure.
    page.wait_for_function("x=>{const n=window.ValleyCrownR87NativeReadback,d=n?.native_deck;return n?.sequence>=x.seq&&n.input_allowed&&n.picked?.length===1&&n.picked[0]===x.id&&d?.category==='build'&&d.want_open&&d.actual_grid_visible&&d.current_worker===x.id&&d.house?.visible_in_tree&&!d.house.disabled&&d.house.callback_count>0&&n.buttons?.filter(b=>b.action==='grand_house').length===1}",arg={'seq':nsel['sequence'],'id':worker['id']},timeout=15000,polling=300)
    q=page.evaluate(READ);n=native(q,s,True);r['deck_open']=q
    req(n['native_deck']['category']=='build' and n['native_deck']['actual_grid_visible'] and n['native_deck']['current_worker']==worker['id'] and n['picked']==[worker['id']] and n['pending']=='' and not n['paid_event'],'actual native worker and open unarmed context')
    req(n['native_deck']['house']['name']==next(x['name'] for x in n['buttons'] if x['action']=='grand_house'),'actual house observation matches button identity')
    r['native_deck_opened']=True;persist()
    actual_tap(page,btn(q,'grand_house'),len(r['attempts']),r,'arm_house');persist()
    page.wait_for_function("()=>window.ValleyCrownR87NativeReadback?.pending==='housing'",timeout=15000,polling=300)
    q=page.evaluate(READ);n=native(q,s,True);r['armed']=q
    req(n['native_deck']['actual_target_row_visible'] and n['picked']==[worker['id']] and not n['paid_event'],'actual armed native cancel/target UI, no paid house yet');persist()
    # Previously actually paid exact native R87 off-yard coordinate. No
    # search or native action injected; one trusted touch only, HOLD if
    # the live camera/current-visible geometry is no longer suitable.
    cell=[53,-6];mask=base64.b64decode(n['current_b64'],validate=True)
    req(all(mask[(y+98)*197+x+98] for y in range(cell[1]-1,cell[1]+2) for x in range(cell[0]-1,cell[0]+2)),'actual full current-visible 9-cell plot')
    g=n['ground'];dx=cell[0]-g['origin_cell'][0];dz=cell[1]-g['origin_cell'][1];xy=[g['origin_point'][i]+dx*g['x_axis'][i]+dz*g['z_axis'][i] for i in range(2)]
    actual_tap(page,world_hit(q,xy),len(r['attempts']),r,'paid_house_ground');persist()
    page.wait_for_function("()=>window.ValleyCrownR87NativeReadback?.paid_event?.native_paid===true",timeout=20000,polling=300)
    q=page.evaluate(READ);n=native(q,s,True);event=n['paid_event'];r['paid']=q
    bb=event['bank_before'];ba=event['bank_after'];req(event['cell']==cell and event['worker']==worker['id'] and event['footprint']==9 and bb[0]==ba[0] and bb[1]-ba[1]==45 and bb[2]==ba[2],'actual inline native paid 45 wood event')
    r['native_paid_house']=True;persist()
    page.wait_for_function("id=>window.ValleyCrownR87NativeReadback?.sites?.some(s=>s.id===id&&s.done&&s.footprint===9)&&window.ValleyCrownR87NativeReadback?.material_bindings?.paid_houses?.some(s=>s.site===id&&s.actual_query_body_swapped&&s.roles?.length===3)",arg=event['site'],timeout=90000,polling=500)
    q=page.evaluate(READ);n=native(q,s,True);r['completed']=q
    rows=[x for x in n['material_bindings']['paid_houses'] if x['site']==event['site']]
    req(len(rows)==1 and rows[0]['actual_query_body_swapped'] and all(x['diff_size']==2048 and x['normal_size']==1024 and x['arm_size']==1024 for x in rows[0]['roles']) and transfer(),'actual completed paid native HD binding')
    r['paid_house_completed']=True;r['touch_gameplay_verified']=True;r['actual_paid_gameplay']=True;r['pass']=bool(r['camera_projection_verified'] and r['keep_detail_verified'] and r['courtyard_binding_verified'] and r['native_touch_trace_verified'])
    # Single capture budget: the opening screenshot cannot depict the
    # later house; never crop it or label it as paid-house visual proof.
   finally:
    try:r['final_readback']=page.evaluate(READ)
    except Exception:pass
    ctx.close()
 except Exception as e:r['failure']=repr(e)
 finally:
  r['gameplay_status']='verified trusted Web canvas touch, native context and paid house completion' if r['touch_gameplay_verified'] else 'HOLD / gameplay unverified; visual evidence independent'
  r['elapsed_seconds']=round(time.monotonic()-started,3);persist();server.shutdown()
 print(json.dumps({k:r.get(k) for k in ['pass','camera_projection_verified','keep_detail_verified','courtyard_binding_verified','native_touch_trace_verified','native_worker_selected','native_deck_opened','native_paid_house','paid_house_completed','touch_gameplay_verified','gameplay_status','visual_capture','actual_game_screenshot','failure','elapsed_seconds']},indent=2));return 0 if r['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
