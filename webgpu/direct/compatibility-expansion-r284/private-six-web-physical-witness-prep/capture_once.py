#!/usr/bin/env python3
"""One exact private six-player Web session. Actual native physical input, no retry."""
import argparse,base64,hashlib,json,math,os,pathlib,shutil,tempfile,threading,time,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
CAP=[1280,720]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def fresh(x):return isinstance(x,(float,int)) and 0<=x<=1500
def ident(q):r=q['r'];return [r.get('scene_instance'),r.get('model_instance'),r.get('epoch')]
def base(q,m,route_fresh=True):
 r=q.get('r') or {};b=q.get('boot') or {};c=q.get('canvas') or {};ad=b.get('actualPackAdoption') or {}
 return b.get('booted') is True and r.get('schema')=='vc-r222-private-native-duel-route/1' and r.get('private') is True and r.get('public') is False and r.get('native_canvas_only') is True and r.get('native_duel_command_host') is False and r.get('web_admission')==[2,4,6] and (not route_fresh or fresh(q.get('routeAge'))) and not r.get('pending') and c.get('visible') and c.get('backing')==CAP and c.get('rect')==[0,0,*CAP] and not q.get('sw') and ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path']
def point(q,p):
 v=q['r']['viewport'];c=q['canvas']['rect'];return [c[0]+(p[0]-v[0])*c[2]/v[2],c[1]+(p[1]-v[1])*c[3]/v[3]]
def button(q,action):
 b=next((x for x in q['r']['buttons'] if x['action']==action),None)
 if not b:return None
 x,y,w,h=b['clip'];v=q['r']['viewport']
 if not all(math.isfinite(k) for k in (x,y,w,h)) or x<v[0] or y<v[1] or x+w>v[0]+v[2]+.01 or y+h>v[1]+v[3]+.01 or w*CAP[0]/v[2]<44 or h*CAP[1]/v[3]<44:return None
 return point(q,[x+w/2,y+h/2])
def hub(q,m,chosen,action=None):
 if not base(q,m):return False
 r=q['r'];t=r.get('title_modes') or {};o=r.get('title_observation') or {};rows=r.get('buttons') or []
 return r.get('state')=='hub' and r.get('current_count')==4 and o.get('schema')=='vc-r222-live-concrete-native-title/1' and o.get('actual_observed_script')==o.get('actual_expected_script')=='res://frontier_r122_cinematic_direct_title.gd' and all(o.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')) and t.get('actual_router_admitted_modes')==[2,4,6] and t.get('actual_selected_count')==chosen and t.get('actual_layout_hold') is False and len(rows)==4 and {x.get('action') for x in rows}=={'mode_2','mode_4','mode_6','start_selected'} and all(x.get('actual_exact_connected_callback') is True and x.get('pressed_connections')==1 for x in rows) and sum(x.get('actual_selected') is True for x in rows)==1 and next(x for x in rows if x.get('actual_selected'))['action']=='mode_'+str(chosen) and next(x for x in rows if x['action']=='start_selected').get('actual_selected_count')==chosen and (action is None or button(q,action) is not None)
def active(q,m,same=None):
 c=q.get('canvas') or {};g=q.get('draw') or {};gl=c.get('gl') or {}
 return base(q,m) and q.get('active') is True and (same is None or ident(q)==same) and gl.get('notLost') and gl.get('buffer')==CAP and g.get('count',0)>0 and fresh(g.get('age')) and not q.get('oldFour') and not q.get('oldDuel')
def worker_selected(q,m,same,actor):
 return active(q,m,same) and q['r'].get('input_allowed') is True and q['n'].get('input_allowed') is True and q['n'].get('picked')==[actor] and len(q['r'].get('own_selected',[]))==1 and q['r']['own_selected'][0].get('id')==actor and q['r']['own_selected'][0].get('own') is True
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args(); st=a.stage.resolve()
 pins=read(D/'frozen-pins.json');rp=st/'stage-receipt.json';r=read(rp);mp=st/'native-only-manifest.json';m=read(mp)
 need(sha(rp)==pins['stage_sha256'] and sha(mp)==r['manifest_sha256']==pins['manifest_sha256'],'exact sealed adopted stage')
 need(r.get('actual_current_source_receipt_sha256')==pins['source_sha256'] and r.get('actual_current_import_receipt_sha256')==pins['import_sha256'] and r.get('actual_export_sha256')==pins['export_sha256'] and r.get('transport_variant')=='r179-exclusive-verified-mainpack-adoption' and r.get('native_only_private') and not r.get('public'),'exact source/import/export/adoption')
 flags=m['private_user_args'];need(flags==pins['flags'] and flags[-1]=='--r272-private-six-balanced-web' and len(flags)==16 and not any('ibl' in x or 'msaa' in x for x in flags),'exact six private flags only')
 files=r['files'];need(set(files)=={p.relative_to(st).as_posix() for p in st.rglob('*') if p.is_file() and p!=rp},'exact closed stage files')
 for k,v in files.items():
  p=st/k;need(not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'stage exact '+k)
 need(m['pack']['sha256']==r['pack_sha256']==pins['pack_sha256'] and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256'],'actual pack and adoption glue')
 need(shutil.disk_usage(a.out.parent).free>=100*1024**2 and shutil.disk_usage('/tmp').free>=128*1024**2,'safe disk headroom')
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+480
 out={'schema':'vc-r284-actual-private-six-web-physical-match/1','private':True,'public':False,'phone_verified':False,'stage_sha256':sha(rp),'source_sha256':pins['source_sha256'],'import_sha256':pins['import_sha256'],'export_sha256':pins['export_sha256'],'pack_sha256':m['pack']['sha256'],'actual_route_pass':False,'actual_selection_pass':False,'actual_move_pass':False,'actual_arrival_pass':False,'actual_pause_return_pass':False,'actual_screenshot_pass':False,'actual_browser_run':True,'pass':False,'failure':None,'blocked_phase':None,'errors':[],'receipts':{},'touches':{},'responses':[]}
 def persist():(a.out/'receipt.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**kw):super().__init__(*x,directory=str(st),**kw)
  def do_GET(self):
   u=urlsplit(self.path)
   if u.query or u.fragment or u.path[1:] not in files:self.send_error(404);return
   super().do_GET()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
 ver=pins['readback_version']
 init=(D/'webgl-actual-target-witness.js').read_text()+"""
 const orig=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__vcR284GL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
 window.__vcR284Readback=()=>window.ValleyCrownVERSIONNativeOnlyReadback?.();
 window.__vcR284Touches=[];for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{const r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,at=performance.now();window.__vcR284Touches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id,domHit:document.elementFromPoint(e.clientX,e.clientY)?.id==='canvas',point:[e.clientX,e.clientY],at,routeEpoch:r?.epoch,model:r?.model_instance,routeAge:r?at-r.published_browser_ms:null,sixAge:n?at-n.published_browser_ms:null,sixModel:n?.actual_model_instance,sixTick:n?.tick,picked:n?.picked});},{capture:true,passive:true});
 """.replace('VERSION',ver)
 gates=(D/'proof-gates.mjs').read_text().replace('export function','function')
 # null guard for first initial frame: fresh(r,now) short-circuits.
 obs='()=>{'+gates+(D/'observe.js').read_text()+';return observeSix();}'
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r284-six-',dir=str(a.out)) as profile:
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')},args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAP[0],'height':CAP[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort());page.add_init_script(init)
   page.on('pageerror',lambda x:out['errors'].append(str(x)));page.on('console',lambda x:out['errors'].append(x.text[:1500]) if any(z in x.text.lower() for z in ('script error','shader error','parse error','shader compilation failed','invalid call. nonexistent')) else None);page.on('response',lambda x:out['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def wait(label,test,sec):
    end=min(deadline,time.monotonic()+sec);q=None
    while time.monotonic()<end:
     need(not out['errors'],'source/page error');q=page.evaluate(obs)
     if test(q):out['receipts'][label]=q;persist();return q
     page.wait_for_timeout(250)
    out['blocked_phase']=label;out['last_observation']=q;persist();raise RuntimeError('HOLD '+label)
   def tap(label,q,p,match=None,require_six_fresh=True):
    need(label not in out['touches'] and all(math.isfinite(x) for x in p) and page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",p),'exact actual DOM canvas hit')
    before=len(q['events']);out['touches'][label]={'point':p,'before_route_sequence':q['r']['sequence'],'screenshot_not_input':True};persist()
    page.touchscreen.tap(*p)
    after=wait(label+'_events',lambda z:len(z['events'])>=before+2,15);events=after['events'][before:]
    out['touches'][label]['events']=events;persist();need(len(events)==2 and [x['type'] for x in events]==['pointerdown','pointerup'] and all(x['trusted'] and x['pointerType']=='touch' and x['target']=='canvas' and x['domHit'] for x in events),'one trusted actual canvas touch pair')
    down=events[0];need(fresh(down['routeAge']) and down['routeEpoch']==q['r']['epoch'],'actual fresh native route touch event')
    if match:need(down['model']==match[1] and down['sixModel']==match[1] and (not require_six_fresh or fresh(down['sixAge'])),'same current six native model and event')
   def snap(name,q):
    p=a.out/name;need(not p.exists(),'no capture overwrite');p.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True))
    with Image.open(p) as im:
     need(im.size==tuple(CAP) and im.format=='PNG','actual screenshot dimensions')
     im.verify()
    with Image.open(p) as im:
     rgb=im.convert('RGB');samples=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];luma=[(77*r+150*g+29*b)/256 for r,g,b in samples]
     need(len(set(samples))>=32 and max(luma)-min(luma)>=16,'actual nonuniform compositor frame')
    return p
   page.goto(origin+'/'+r['entry'],wait_until='domcontentloaded',timeout=60000)
   q=wait('actual_native_hub_default_four',lambda q:hub(q,m,4,'mode_6'),100)
   tap('choose_six',q,button(q,'mode_6'));q2=wait('actual_native_hub_selected_six',lambda q:hub(q,m,6,'start_selected'),25)
   need(q['r']['scene_instance']==q2['r']['scene_instance'] and q['r']['epoch']==q2['r']['epoch'],'same real title instance')
   tap('start_six',q2,button(q2,'start_selected'))
   op=wait('actual_six_native_active',lambda q:active(q,m),180);same=ident(op);out['actual_route_pass']=True;persist()
   # Actual opening screenshot is deliverable if later mechanics HOLD.
   img=snap('actual-r284-six-opening-1280x720.png',op)
   after=wait('actual_six_opening_raster_bracket',lambda q:active(q,m,same) and q['draw']['count']>op['draw']['count'],35)
   out['actual_screenshot_pass']=True;out['screenshot']={'path':img.name,'sha256':sha(img),'actual_native_tick_bracket':[op['r']['tick'],after['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True,'scope':'opening real current 6P native frame; not play command proof'};persist()
   sel=wait('actual_visible_own_current_worker',lambda q:active(q,m,same) and q.get('worker') is not None,45);actor=sel['worker']['id'];p=point(sel,sel['worker']['point']);tap('worker_select',sel,p,same)
   selected=wait('actual_native_worker_selected',lambda q:worker_selected(q,m,same,actor),30);out['actual_selection_pass']=True;persist()
   # Actual screenshot only to choose visually empty grass on real map;
   # no hidden authoritative data or synthetic state. Native goal corroboration mandatory.
   current=snap('actual-r284-six-selected-current-ground-reference.png',selected)
   opt=wait('actual_fog_visible_projected_candidate',lambda q:worker_selected(q,m,same,actor) and len(q.get('groundCandidates',[]))>0,25)
   candidates=[]
   with Image.open(current) as im:
    rgb=im.convert('RGB')
    for x in opt['groundCandidates']:
     px,py=[int(round(v)) for v in x['css']];samples=[rgb.getpixel((px+dx,py+dy)) for dx,dy in ((0,0),(-4,0),(4,0),(0,-4),(0,4))]
     # Conservative grass/ground pixel filter; no assertion of native empty
     # until actual exact native goal + mode are observed.
     if all(g>=r*.9 and g>b*1.10 and 35<g<220 for r,g,b in samples):
      candidates.append(x)
   need(candidates,'no current visually ground-like visible candidate; no move attempted')
   goal=candidates[0];origin_cell=opt['r']['own_selected'][0]['cell'];out['actual_move_candidate']={'candidate':goal,'origin':origin_cell,'actual_current_ground_reference_sha256':sha(current),'native_empty_prevalidated':False};persist()
   tap('direct_ground_move',opt,goal['css'],same)
   moved=wait('actual_native_ground_move',lambda q:worker_selected(q,m,same,actor) and q['r']['own_selected'][0]['cell']!=origin_cell and q['r']['own_selected'][0]['visible_goal']==goal['cell'] and (q['r']['own_selected'][0]['mode']=='move' or q['r']['own_selected'][0]['cell']==goal['cell']),50)
   out['actual_move_pass']=True;out['actual_arrival_pass']=moved['r']['own_selected'][0]['cell']==goal['cell'];persist()
   final=snap('actual-r284-six-worker-movement-1280x720.png',moved)
   end=wait('actual_six_move_raster_bracket',lambda q:active(q,m,same) and q['draw']['count']>moved['draw']['count'],30)
   out['movement_screenshot']={'path':final.name,'sha256':sha(final),'actual_native_tick_bracket':[moved['r']['tick'],end['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True};persist()
   # Optional pause and actual native return, no safety mutation, no retry.
   if deadline-time.monotonic()>35:
    try:
     z=wait('actual_pause_available',lambda q:active(q,m,same) and button(q,'pause') is not None,10);tap('pause',z,button(z,'pause'),same)
     z=wait('actual_paused_return_available',lambda q:base(q,m) and ident(q)==same and q['r'].get('paused') is True and button(q,'return_title') is not None,12);tap('return_title',z,button(z,'return_title'),same,False)
     z=wait('actual_return_confirmation',lambda q:base(q,m) and ident(q)==same and q['r'].get('paused') is True and button(q,'confirm_return') is not None,12);tap('confirm_return',z,button(z,'confirm_return'),same,False)
     z=wait('actual_shared_hub_return',lambda q:hub(q,m,4) and q['r']['scene_instance']!=same[0],30);out['actual_pause_return_pass']=True;persist()
    except Exception as e:out['optional_pause_return_hold']=repr(e);persist()
   ctx.close()
 except Exception as e:out['failure']=repr(e);persist()
 finally:srv.shutdown();srv.server_close()
 out['pass']=bool(out['actual_route_pass'] and out['actual_selection_pass'] and out['actual_move_pass'] and out['actual_screenshot_pass'] and 'movement_screenshot' in out and not out['failure'] and not out['errors']);out['elapsed_seconds']=time.monotonic()-start;persist();print(json.dumps({k:out.get(k) for k in ('pass','actual_route_pass','actual_selection_pass','actual_move_pass','actual_screenshot_pass','actual_pause_return_pass','blocked_phase','failure')}));return 0 if out['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
