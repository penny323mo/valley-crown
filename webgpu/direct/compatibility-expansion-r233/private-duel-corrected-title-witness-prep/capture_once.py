#!/usr/bin/env python3
"""One genuine current 2P private route, physical selection and actual native move; no synthetic state."""
import pathlib as P,hashlib,json,time,base64,math,threading,os,argparse,tempfile
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=P.Path(__file__).resolve().parent;W=D.parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p):return json.loads(p.read_text())
def need(ok,why):
 if not ok:raise ValueError(why)
CAP=[1168,540]
INIT=(D/'webgl-actual-target-witness.js').read_text()+"""
const originalGetContext=HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(originalGetContext,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__r233ActualGL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
window.__r233Physical=[];
for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{const r=window.ValleyCrownR222NativeRoute,d=window.ValleyCrownR87NativeReadback,at=performance.now();window.__r233Physical.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id,actualDomHit:document.elementFromPoint(e.clientX,e.clientY)?.id==='canvas',point:[e.clientX,e.clientY],routeSequence:r?.sequence,routeEpoch:r?.epoch,model:r?.model_instance,routeAge:Number.isFinite(r?.published_browser_ms)?at-r.published_browser_ms:null,duelAge:Number.isFinite(d?.published_browser_ms)?at-d.published_browser_ms:null});},{capture:true,passive:true});
"""
OBS="""()=>{const r=window.ValleyCrownR222NativeRoute,d=window.ValleyCrownR87NativeReadback,b=window.ValleyCrownR233NativeOnlyReadback?.(),c=document.querySelector('#canvas'),x=c?.getBoundingClientRect(),s=c&&getComputedStyle(c),g=window.__r127GLWitness,gl=c&&g?.actualAnyDrawCount>0&&window.__r233ActualGL?.canvas===c?window.__r233ActualGL:null,now=performance.now();return {route:r??null,duel:d??null,boot:b?{schema:b.schema,booted:b.booted,actualPackAdoption:b.actualPackAdoption}:null,routeAge:r?now-r.published_browser_ms:null,duelAge:d?now-d.published_browser_ms:null,canvas:c?{rect:[x.x,x.y,x.width,x.height],backing:[c.width,c.height],opacity:s.opacity,visible:s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)===1,actualGL:gl?{notLost:!gl.isContextLost(),drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight]}:null}:null,draw:g?{count:g.actualAnyDrawCount,age:now-g.actualAnyLastDrawBrowserMs,method:g.actualAnyLastDrawMethod}:null,events:window.__r233Physical??[],sw:!!navigator.serviceWorker?.controller,oldFour:!!window.ValleyCrownSpacingReadback,oldParallel:!!window.ValleyCrownParallelFrontsReadback,oldSix:!!window.ValleyCrownR122SixNativeReadback};}"""
def fresh(n):return isinstance(n,(int,float)) and 0<=n<=1500
def ident(q):
 r=q['route'];return [r['scene_instance'],r['model_instance'],r['epoch']]
def base(q,m):
 r=q.get('route') or {};b=q.get('boot') or {};c=q.get('canvas') or {};ad=b.get('actualPackAdoption') or {}
 return b.get('schema')=='vc-r233-native-only-private-visual-readback/1' and b.get('booted') is True and r.get('schema')=='vc-r222-private-native-duel-route/1' and r.get('private') is True and not r.get('public') and r.get('native_canvas_only') is True and r.get('native_duel_command_host') is False and r.get('web_admission')==[2,4] and fresh(q.get('routeAge')) and not r.get('pending') and c.get('visible') and c.get('backing')==CAP and c.get('rect')==[0,0,*CAP] and not q.get('sw') and ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path']
def hub(q,m,chosen,action=None):
 if not base(q,m):return False
 r=q['route'];d=r.get('title_observation') or {};t=r.get('title_modes') or {};rows=r.get('buttons') or []
 if r.get('state')!='hub' or r.get('current_count')!=4 or d.get('schema')!='vc-r222-live-concrete-native-title/1' or d.get('actual_observed_script')!=d.get('actual_expected_script') or d.get('actual_expected_script')!='res://frontier_r122_cinematic_direct_title.gd' or not all(d.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')):return False
 if t.get('actual_router_admitted_modes')!=[2,4] or t.get('actual_selected_count')!=chosen or t.get('actual_layout_hold') is not False or t.get('actual_default_four')!=(chosen==4):return False
 if len(rows)!=3 or {x.get('action') for x in rows}!={'mode_2','mode_4','start_selected'} or len({x.get('actual_instance') for x in rows})!=3:return False
 if any(x.get('actual_exact_connected_callback') is not True or x.get('pressed_connections')!=1 or not x.get('actual_instance') for x in rows):return False
 selected=[x for x in rows if x.get('actual_selected') is True]
 primary=next(x for x in rows if x['action']=='start_selected')
 if len(selected)!=1 or selected[0]['action']!='mode_'+str(chosen) or primary.get('actual_selected_count')!=chosen or primary.get('name')!=('NewSpacingFour' if chosen==4 else 'R158StartNativeMatch'+str(chosen)):return False
 if action is not None:
  b=next((x for x in rows if x['action']==action),None)
  if b is None:return False
  vp=r['viewport'];scale_x=q['canvas']['rect'][2]/vp[2];scale_y=q['canvas']['rect'][3]/vp[3]
  if b['clip'][2]*scale_x<44 or b['clip'][3]*scale_y<44:return False
 return True
def duel(q,m,same=None):
 if not base(q,m):return False
 r=q['route'];d=q.get('duel') or {};g=q.get('draw') or {};gl=q['canvas'].get('actualGL') or {}
 return r.get('state')=='duel' and r.get('current_count')==2 and r.get('seats')==2 and r.get('bot_count')==1 and r.get('human_seat')==0 and r.get('width')==197 and r.get('hex') is False and r.get('keep_nodes')==2 and r.get('view_script')=='res://frontier_r62_duel_art_view.gd' and r.get('model_script')=='res://frontier_v17_civic_crossroads_timber_match.gd' and r.get('native_identity')=='v17_civic_crossroads_timber_model_2p_v1' and r.get('geometry')=='v15_civic_crossroads_2p_geometry_v1' and r.get('fog_size')==197**2 and 0<r.get('current_fog_nonzero',0)<=r.get('explored_fog_nonzero',0)<197**2 and r.get('input_allowed') is True and r.get('save_mode')=='fresh_only_codec_unqualified' and r.get('actual_no_save_button') is True and r.get('static_resources',{}).get('authored_equal') is True and bool(r.get('model_instance')) and bool(r.get('scene_instance')) and (same is None or ident(q)==same) and fresh(q.get('duelAge')) and d.get('schema')=='vc-r87-duel-native-web-readback/1' and d.get('active') is True and d.get('model_bound') is True and d.get('geometry')==r['geometry'] and d.get('model')==r['native_identity'] and d.get('route_epoch')==r['epoch'] and d.get('width')==197 and d.get('seats')==2 and d.get('fog_size')==197**2 and d.get('native_canvas_only') is True and d.get('renderer_created') is False and d.get('native_draw_lease') is False and d.get('input_allowed') is True and not q.get('oldFour') and not q.get('oldParallel') and not q.get('oldSix') and gl.get('notLost') is True and gl.get('drawingBuffer')==CAP and g.get('count',0)>0 and fresh(g.get('age'))
def clear(d,p):
 vw,vh=d['viewport'];return 16<p[0]<vw-16 and 16<p[1]<vh-16 and not any(x-6<=p[0]<=x+w+6 and y-6<=p[1]<=y+h+6 for x,y,w,h in d['world_input_exclusions'])
def scale(q,p,v):
 x,y,w,h=q['canvas']['rect'];return [x+p[0]*w/v[0],y+p[1]*h/v[1]]
def ground_target(q,actor):
 # From actual current visible mask and real native projection only.
 # This is a candidate point, not a claim of native walkability. Real
 # native goal + cell movement are independently required after the tap.
 d=q['duel'];r=q['route'];g=d['ground'];rad=d['radius'];size=d['width'];mask=base64.b64decode(d['current_b64'],validate=True)
 if len(mask)!=size*size:return None
 old=actor['cell'];goal=actor['visible_goal'];orig=g['origin_cell'];cp=g['origin_point'];xx=g['x_axis'];zz=g['z_axis']
 for dx,dy in [(4,0),(-4,0),(0,4),(0,-4),(4,2),(-4,2),(2,4),(2,-4),(6,0),(-6,0),(0,6),(0,-6)]:
  cell=[old[0]+dx,old[1]+dy]
  if cell==goal or not all(-rad<=a<=rad for a in cell):continue
  if not mask[(cell[1]+rad)*size+cell[0]+rad]:continue
  p=[cp[i]+(cell[0]-orig[0])*xx[i]+(cell[1]-orig[1])*zz[i] for i in (0,1)]
  if not clear(d,p) or any(math.dist(p,w['point'])<24 for w in d['own_current_worker_points']):continue
  return {'cell':cell,'logical':p,'point':scale(q,p,d['viewport']),'source_current_visibility_only':True,'native_walkability_not_assumed':True}
 return None
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=P.Path);ap.add_argument('out',type=P.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args();s=a.stage.resolve();pins=get(D/'frozen-pins.json');st=get(s/'stage-receipt.json');m=get(s/'native-only-manifest.json')
 prior=W/'vc-r216-native-duel-physical-browser-proof/receipt.json';old=get(prior)
 need(sha(prior)=='6d7bc079588290df726ab841aeb21457200685cc00e08965a5c98f8b079aa80d' and old.get('blocked_phase')=='actual_private_hub' and not old.get('actual_native_route_pass') and not old.get('actual_input_receipts') and old['last_observation']['route']['buttons']==[] and 'title_modes' not in old['last_observation']['route'],'exact prior actual HOLD, no physical action')
 route_source=W/pins['source_directory']/'project/frontier_r121_native_match_router.gd'
 need(sha(route_source)=='cb65e4b95f4d6c32bb17767033dd96958e4853bed95138378a53b8195832629e','exact distinct R222 corrected observer source')
 need(sha(s/'stage-receipt.json')==pins['actual_stage_sha256'] and st['schema']=='vc-r233-native-only-stage-receipt/1' and st['actual_export_sha256']==pins['actual_export_sha256'] and st['actual_prior_stage_sha256']==pins['actual_original_stage_sha256'] and st['native_export_reused'] and not st['public'] and st['transport_variant']=='r179-exclusive-verified-mainpack-adoption','exact adopted private stage')
 need(sha(s/'native-only-manifest.json')==st['manifest_sha256'] and m['schema']=='vc-r233-private-native-only-stage/1' and m['private_user_args']==pins['private_user_args'] and '--r210-native-msaa2-private' not in m['private_user_args'] and m['pack']['sha256']==st['pack_sha256']==pins['actual_pack_sha256'] and m['native_art_proof_sha256']==pins['actual_native_art_proof_sha256'],'exact pack/private flags/prior-material-only lineage')
 ex=W/'vc-r231-native-only-export/export-receipt.json';actual=get(ex);need(sha(ex)==pins['actual_export_sha256'] and actual['actual_export'] and actual['source_receipt_sha256']==pins['source_receipt_sha256'] and actual['actual_import_receipt_sha256']==pins['import_receipt_sha256'],'exact current actual export/import/source')
 files=st['files'];need(set(files)=={x.relative_to(s).as_posix() for x in s.rglob('*') if x.is_file() and x.name!='stage-receipt.json'},'closed stage')
 for k,v in files.items():need((s/k).stat().st_size==v['bytes'] and sha(s/k)==v['sha256'],'exact staged '+k)
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+360;result={'schema':'vc-r233-actual-private-two-player-native-touch-play/1','private':True,'public':False,'physical_phone':False,'actual_browser_run':True,'prior_r216_hold_sha256':sha(prior),'actual_new_corrected_router_sha256':sha(route_source),'stage_sha256':pins['actual_stage_sha256'],'pack_sha256':m['pack']['sha256'],'actual_native_route_pass':False,'actual_worker_selection_pass':False,'actual_movement_order_pass':False,'actual_movement_arrival_pass':False,'actual_screenshot_pass':False,'pass':False,'errors':[],'receipts':{},'actual_input_receipts':{},'requests':[],'responses':[]}
 def persist():(a.out/'receipt.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**kw):super().__init__(*x,directory=str(s),**kw)
  def do_GET(self):
   u=urlsplit(self.path)
   if u.query or u.fragment or u.path[1:] not in files:self.send_error(404);return
   super().do_GET()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r233-duel-',dir=str(a.out)) as profile:
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')},args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAP[0],'height':CAP[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(INIT);page.on('pageerror',lambda x:result['errors'].append(str(x)));page.on('console',lambda x:result['errors'].append(x.text[:1500]) if x.type=='error' or any(z in x.text.lower() for z in ('script error','shader error','parse error','shader compilation failed')) else None);page.on('response',lambda x:result['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def wait(label,test,seconds):
    end=min(deadline,time.monotonic()+seconds);last=None
    while time.monotonic()<end:
     need(not result['errors'],'actual source/page error');last=page.evaluate(OBS)
     if test(last):result['receipts'][label]=last;persist();return last
     page.wait_for_timeout(350)
    result['blocked_phase']=label;result['last_observation']=last;persist();raise RuntimeError('HOLD '+label)
   def tap(label,q,point,duel_id=None):
    need(label not in result['actual_input_receipts'] and all(math.isfinite(z) for z in point) and page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",point),'exact current native canvas physical hit')
    before=len(q['events']);result['actual_input_receipts'][label]={'point':point,'before_sequence':q['route']['sequence'],'event':None};persist()
    page.touchscreen.tap(*point)
    post=wait(label+'_events',lambda x:len(x['events'])>=before+2,12);ev=post['events'][before:]
    need(len(ev)==2 and [e['type'] for e in ev]==['pointerdown','pointerup'] and all(e['trusted'] and e['pointerType']=='touch' and e['target']=='canvas' and e['actualDomHit'] for e in ev),'actual trusted canvas touch pair')
    if not duel_id:need(fresh(ev[0]['routeAge']) and ev[0]['routeEpoch']==q['route']['epoch'],'actual fresh native title event')
    if duel_id:need(all(e['model']==duel_id[1] and e['routeEpoch']==duel_id[2] for e in ev) and fresh(ev[0]['routeAge']) and fresh(ev[0]['duelAge']),'same actual native event route and fresh physical down')
    result['actual_input_receipts'][label]['event']=ev;persist()
   def hub_button(action,chosen):
    q=wait(action+'_available',lambda x:hub(x,m,chosen,action),60)
    b=next(b for b in q['route']['buttons'] if b['action']==action);x,y,w,h=b['clip'];v=q['route']['viewport'];tap(action,q,scale(q,[x+w/2-v[0],y+h/2-v[1]],v[2:]));return q
   page.goto(origin+'/'+st['entry'],wait_until='domcontentloaded',timeout=60000)
   initial_hub=wait('actual_private_hub_corrected_real_buttons',lambda q:hub(q,m,4,'mode_2'),100)
   initial_mode=hub_button('mode_2',4);selected_hub=wait('actual_mode_two_selected',lambda q:hub(q,m,2,'start_selected'),25)
   need(initial_mode['route']['scene_instance']==selected_hub['route']['scene_instance'] and initial_mode['route']['epoch']==selected_hub['route']['epoch'] and {x['action']:x['actual_instance'] for x in initial_mode['route']['buttons']}=={x['action']:x['actual_instance'] for x in selected_hub['route']['buttons']},'same actual native mode and primary button objects, no title replacement')
   hub_button('start_selected',2);op=wait('actual_current_duel_opening',lambda q:duel(q,m),140);same=ident(op);result['actual_native_route_pass']=True;persist()
   # Real physical selection and current visible ground move each attempted once.
   try:
    def worker(q):
     if not duel(q,m,same):return None
     d=q['duel']
     if d['picked'] or d['pending']:return None
     candidates=[x for x in d['own_current_worker_points'] if x['native_classifier_direct_id']==x['id'] and x['actual_render_pose_stable_ms']>=250 and x['actual_model_tick']==d['tick'] and clear(d,x['point'])]
     return max(candidates,key=lambda x:x['actual_render_pose_stable_ms'],default=None)
    q=wait('current_direct_owned_worker_candidate',lambda x:worker(x) is not None,60);w=worker(q);wid=w['id'];tap('select_actual_worker',q,scale(q,w['point'],q['duel']['viewport']),same)
    sel=wait('actual_native_worker_selected',lambda x:duel(x,m,same) and x['duel']['picked']==[wid] and len(x['route']['own_selected'])==1 and x['route']['own_selected'][0]['id']==wid and not x['duel']['pending'],30)
    result['actual_worker_selection_pass']=True;persist()
    def target(q):
     return ground_target(q,q['route']['own_selected'][0]) if duel(q,m,same) and q['duel']['picked']==[wid] and len(q['route']['own_selected'])==1 and q['route']['own_selected'][0]['id']==wid and not q['duel']['pending'] else None
    q=wait('actual_current_visible_move_candidate',lambda x:target(x) is not None,20);g=target(q);original=q['route']['own_selected'][0];move_tick=q['route']['tick'];result['actual_move_target']=g;persist();tap('actual_ground_move',q,g['point'],same)
    def moved(q):
     if not duel(q,m,same) or len(q['route']['own_selected'])!=1:return False
     x=q['route']['own_selected'][0]
     return x['id']==wid and x['visible_goal']==g['cell'] and x['cell']!=original['cell'] and q['route']['tick']>move_tick
    mv=wait('actual_native_move_goal_and_changed_cell',moved,30);result['actual_movement_order_pass']=True;result['actual_movement_arrival_pass']=mv['route']['own_selected'][0]['cell']==g['cell'];persist()
   except Exception as exc:
    result['actual_command_hold']=repr(exc);persist()
   # Exactly one real current duel image, even if command failed: unlike
   # product playability, genuine route/raster may be independently valid.
   pre=wait('actual_current_duel_before_single_capture',lambda q:duel(q,m,same),20)
   img=a.out/'actual-r233-native-two-player-play.png';result['actual_capture_attempted']=True;persist();img.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True))
   with Image.open(img) as im:
    need(im.size==tuple(CAP) and im.format=='PNG','actual current native compositor size')
    rgb=im.convert('RGB');samples=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];need(len(set(samples))>=32,'actual nonuniform gameplay raster')
   result['screenshot']={'path':img.name,'sha256':sha(img),'raster':CAP,'actual_browser_pixels':True,'qualified':False};persist()
   post=wait('actual_current_duel_after_single_capture',lambda q:duel(q,m,same) and q['route']['tick']>=pre['route']['tick'] and q['route']['sequence']>=pre['route']['sequence'],20)
   result['screenshot'].update({'qualified':True,'native_tick_bracket':[pre['route']['tick'],post['route']['tick']],'exact_image_tick_not_observed':True});result['actual_screenshot_pass']=True;result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses']);persist();ctx.close()
 except Exception as exc:result['failure']=repr(exc);persist()
 finally:srv.shutdown();srv.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-start;result['pass']=all(result[k] for k in ('actual_native_route_pass','actual_worker_selection_pass','actual_movement_order_pass','actual_screenshot_pass','actual_pack_transfer')) if 'actual_pack_transfer' in result and not result['errors'] and not result.get('failure') else False;persist();print(json.dumps({k:v for k,v in result.items() if k.startswith('actual_') and isinstance(v,bool)}));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
