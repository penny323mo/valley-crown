#!/usr/bin/env python3
"""R58 distinct physical activation runner, exact unchanged R57 art source; one bounded preview.
No gameplay gestures/pan, no retries, no fake render or screenshot. Source prep only."""
import argparse,asyncio,base64,hashlib,json,os,struct,tempfile,threading,time
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
from scope_gate import exact_stage,ROUTE,STAGE_RECEIPT,PROFILE,GEOMETRY,MODEL,MODE,native_gate,frame_gate,bracket,trusted,sha,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops
def main():
 p=argparse.ArgumentParser();p.add_argument('web',type=Path);p.add_argument('output',type=Path);p.add_argument('--stage-receipt',type=Path);p.add_argument('--stage-sha256',required=True);p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--preview-timeout',type=int,choices=range(10,181),default=180);p.add_argument('--baseline',type=Path,required=True);p.add_argument('--baseline-sha256',required=True);p.add_argument('--prior-activation',type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 t0=time.monotonic()
 r={'schema':'vc-r58-parallel-activation-local-browser-smoke/1','scope':'one private local unchanged R46 parallel native title and current R57 local native target/asset identity; retained R54 HD, moving native fog elsewhere allowed, no whole-map equivalence; actual 1168×540 SwiftShader screenshot only; no gameplay or phone FPS','runner_sha256':sha(__file__),'unchanged_r57_stage':True,'pass':False,'native_pass':False,'visual_pass':False,'localized_pass':False,'whole_scope_qualified':False,'polls':[],'console_errors':[],'page_errors':[],'failed_requests':[],'pack_responses':[],'pack_requests':[],'nonlocal_requests':[],'hd_requests':[],'hd_responses':[],'capture_count':0,'activation_witness':{},'actual_preview_contact_sent':False,'r57_requests':[],'r57_responses':[]}
 def persist():
  f=a.output/'receipt.tmp';f.write_text(json.dumps(r,ensure_ascii=False,indent=2));f.replace(a.output/'receipt.json')
 persist()
 try:
  r['stage']=exact_stage(a.web,a.stage_receipt or a.web/STAGE_RECEIPT,a.stage_sha256)
  r['actual_prior_parallel_baseline']=baseline_load(a.baseline,a.baseline_sha256)
  old=a.prior_activation;old_sha='e81a95e71dbbc6f8e132177bc0063d6bc9d8f64023b344c11b8dfebea0d13be6'
  if sha(old)!=old_sha:raise ValueError('exact prior activation fault receipt')
  hist=json.loads(old.read_text());latest=hist['final_pre_cleanup_readback'];button=latest['elements']['preview']
  if not(hist.get('native_pass') is True and hist.get('capture_count')==0 and hist.get('preview_touch_attempted') is True and not hist.get('preview_touch') and 'Locator.wait_for' in hist.get('failure','') and not any(e.get('id')=='vc-r46-parallel-preview' for e in latest['touches']) and button['connected'] and button['rect'][2]>=44 and button['rect'][3]>=44):raise ValueError('prior receipt not observed pre-contact automation fault')
  r['prior_activation_diagnostic']={'sha256':old_sha,'failure':hist['failure'],'native_pass':True,'preview_contact_observed':False,'actual_prior_button_rect':button['rect'],'capture_count':0}
 except Exception as exc:r['failure']=repr(exc);r['elapsed_seconds']=round(time.monotonic()-t0,3);persist();return 1
 pack=r['stage']['pack'];packsha=pack['sha256']
 class Handler(SimpleHTTPRequestHandler):
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=a.web))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 origin=f'http://127.0.0.1:{server.server_port}';r['origin']=origin
 def readback(page):
  return page.evaluate("""()=>{
   const h=window.ValleyCrownParallelPresentation?.read()??null,n=window.ValleyCrownParallelFrontsReadback??null;
   function element(id){const q=document.getElementById(id);if(!q)return null;const s=getComputedStyle(q),b=q.getBoundingClientRect();return {id,hidden:q.hidden,visibility:s.visibility,display:s.display,connected:q.isConnected,rect:[b.x,b.y,b.width,b.height],width:q instanceof HTMLCanvasElement?q.width:null,height:q instanceof HTMLCanvasElement?q.height:null};}
   const shell=document.querySelector('section[aria-label="原生資料戰術介面"]'),map=shell?.querySelector('canvas'),box=map?.getBoundingClientRect();
   const visible=q=>!!q&&!q.hidden&&q.isConnected&&getComputedStyle(q).display!=='none'&&getComputedStyle(q).visibility!=='hidden'&&q.getBoundingClientRect().width>0;
   const counts={},candidates=[];if(visible(shell)&&visible(map)){const p=map.getContext('2d').getImageData(0,0,map.width,map.height).data;for(let y=0;y<map.height;y++)for(let x=0;x<map.width;x++){const i=4*(y*map.width+x),k=Array.from(p.subarray(i,i+4)).join(',');counts[k]=(counts[k]??0)+1;if(k==='102,127,70,255'&&x%3===0&&y%3===0)candidates.push({point:[box.x+(x+.5)*box.width/map.width,box.y+(y+.5)*box.height/map.height],pixel:[x,y],centerDist:Math.hypot(x-map.width/2,y-map.height/2)})}}
   candidates.sort((a,b)=>a.centerDist-b.centerDist);
   const hud={visible:visible(shell),bank:['糧食','木材','鐵礦'].map(l=>shell?.querySelector('[aria-label="'+l+'"]')?.textContent??null),selected:shell?.firstElementChild?.lastElementChild?.textContent??null,cards:Array.from(shell?.querySelectorAll('button[data-native-token]')??[]).map(q=>({token:q.dataset.nativeToken,label:q.children[1]?.textContent??null,cost:q.children[2]?.textContent??null,disabled:q.disabled,height:q.getBoundingClientRect().height})),map:{visible:visible(map),size:map?[map.width,map.height]:null,rect:box?[box.x,box.y,box.width,box.height]:null,colorCounts:counts,disabled:map?.getAttribute('aria-disabled'),centerCandidate:candidates.find(q=>document.elementFromPoint(...q.point)===map)??null}};
   return {hud,presentation:h,native:n,touches:window.__parallelTouches??[],elements:{preview:element('vc-r46-parallel-preview'),canvas:element('vc-r46-parallel-render'),arena:element('vc-r46-parallel-readonly'),close:element('vc-r46-parallel-preview-close'),nativeCanvas:element('canvas')},at:performance.now()};
  }""")
 def title_layout(page):
  return page.evaluate("""()=>{const s=window.ValleyCrownParallelFrontsReadback,c=document.querySelector('#canvas'),r=c.getBoundingClientRect();const buttons=s.buttons.map(b=>{const [x,y,w,h]=b.rect,scale=[r.width/s.viewport[0],r.height/s.viewport[1]],point=[r.x+(x+w/2)*scale[0],r.y+(y+h/2)*scale[1]];return {...b,touch_css:[w*scale[0],h*scale[1]],point,unclipped:b.rect.every((q,i)=>q===b.clip[i]),hit:document.elementFromPoint(...point)===c}});return {viewport:[innerWidth,innerHeight],native:s.viewport,canvas:[r.x,r.y,r.width,r.height],buttons,state:s}}""")
 def tap_html(page,id):
  if id in r['activation_witness']:raise ValueError('one physical touch sequence per control')
  # No locator wait, click, synthetic event, page evaluate input or retry.
  # Two immediate actual DOM observations must show identical exact visible
  # enabled button CSS geometry and unobstructed actual centre hit.
  observe="""id=>{const q=document.getElementById(id),h=window.ValleyCrownParallelPresentation?.read(),n=window.ValleyCrownParallelFrontsReadback;if(!q||!h||!n)return null;const b=q.getBoundingClientRect(),s=getComputedStyle(q),x=b.x+b.width/2,y=b.y+b.height/2,hit=document.elementFromPoint(x,y);return {id,tag:q.tagName,disabled:q.disabled,hidden:q.hidden,connected:q.isConnected,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,rect:[b.x,b.y,b.width,b.height],point:[x,y],hit:hit?.id,viewport:[innerWidth,innerHeight],native:{active:n.active,transition:n.transition,tick:n.tick,model_bound:n.model_bound,seats:n.seats},host:{active:h.active,packetFault:h.packetFault,previewOpen:h.previewOpen,previewOpening:h.previewOpening,session:h.session,sequence:h.sequence,tick:h.tick},at:performance.now(),touches:window.__parallelTouches??[]}}"""
  witness={'start':time.monotonic(),'contact_sent':False,'DOM_observations':[]};r['activation_witness'][id]=witness;persist()
  def acceptable(v):
   if not v:return False
   x,y,w,h=v['rect'];n=v['native'];s=v['host'];opening=id=='vc-r46-parallel-preview'
   return bool(v['tag']=='BUTTON' and not v['disabled'] and not v['hidden'] and v['connected'] and v['visibility']=='visible' and v['display']!='none' and v['pointerEvents']!='none' and v['hit']==id and v['viewport']==list(EXPECTED_VIEW) and x>=0 and y>=0 and w>=44 and h>=44 and x+w<=EXPECTED_VIEW[0] and y+h<=EXPECTED_VIEW[1] and n['active'] and not n['transition'] and n['model_bound'] and n['seats']==6 and s['active'] and not s['packetFault'] and (not s['previewOpen'] and not s['previewOpening'] if opening else s['previewOpen']))
  deadline=time.monotonic()+18;prev=None;ready=None
  while time.monotonic()<deadline:
   v=page.evaluate(observe,id);witness['DOM_observations'].append(v);persist()
   if acceptable(v):
    if prev and v['rect']==prev['rect'] and v['point']==prev['point'] and v['host']['session']==prev['host']['session'] and v['host']['sequence']>=prev['host']['sequence'] and v['at']>=prev['at']:
     ready=v;break
    prev=v
   else:prev=None
   page.wait_for_timeout(80)
  if not ready:raise ValueError('exact stable current native/DOM touch target unqualified; no contact sent')
  point=ready['point'];witness['target']=ready;witness['contact_sent']=True
  if id=='vc-r46-parallel-preview':r['actual_preview_contact_sent']=True
  persist()
  # Physical CDP touchStart/touchEnd, not DOM dispatchEvent or repeated tap.
  cd=page.context.new_cdp_session(page)
  async def contact():
   await asyncio.wait_for(cd._impl_obj.send(method='Input.dispatchTouchEvent',params={'type':'touchStart','touchPoints':[{'x':point[0],'y':point[1],'radiusX':1,'radiusY':1,'id':1}]}),12)
   await asyncio.wait_for(cd._impl_obj.send(method='Input.dispatchTouchEvent',params={'type':'touchEnd','touchPoints':[]}),12)
  cd._sync(contact());witness['cdp_touch_sequence_complete']=True;persist()
  deadline=time.monotonic()+12;match=None
  while time.monotonic()<deadline:
   v=page.evaluate(observe,id)
   touches=(v or {}).get('touches',[])
   match=[e for e in touches if e.get('id')==id and e.get('trusted') is True and e.get('type')=='touch' and e.get('at',0)>=ready['at'] and abs(e.get('x',-100)-point[0])<=1 and abs(e.get('y',-100)-point[1])<=1]
   if len(match)==1:break
   if len(match)>1:raise ValueError('unexpected multiple physical pointer contacts')
   page.wait_for_timeout(50)
  if not match:raise ValueError('one physical touch sent but no matching trusted pointer event; no retry')
  witness['actual_matching_pointerdown']=match[0];persist()
  return {'id':id,'point':point,'rect':ready['rect'],'physical_cdp':True,'actual_matching_pointerdown':match[0]}
 def photo(page):
  if r['capture_count']!=0:raise ValueError('one actual capture only')
  r['capture_count']+=1;persist()
  session=page.context.new_cdp_session(page)
  async def command():return await asyncio.wait_for(session._impl_obj.send(method='Page.captureScreenshot',params={'format':'png','fromSurface':True,'captureBeyondViewport':False}),12)
  raw=session._sync(command());png=base64.b64decode(raw['data'],validate=True)
  if png[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',png[16:24])!=EXPECTED_VIEW:raise ValueError('unexpected actual browser PNG; no resampling')
  path=a.output/'actual-r57-parallel-visual-candidate.png';path.write_bytes(png)
  return {'path':path.name,'bytes':len(png),'sha256':sha(path),'size':list(EXPECTED_VIEW)}
 def compact(q):
  h=q.get('presentation') or {};v=h.get('renderer') or {};n=q.get('native') or {}
  return {'elapsed_seconds':round(time.monotonic()-t0,3),'native_tick':n.get('tick'),'native_active':n.get('active'),'profile':h.get('profile'),'geometry':h.get('geometry'),'model':h.get('model'),'session':h.get('session'),'sequence':h.get('sequence'),'tick':h.get('tick'),'renderer_sequence':v.get('sequence'),'renderer_tick':v.get('tick'),'actual_frame':v.get('actualFrame'),'preview_open':h.get('previewOpen'),'phase':h.get('previewPhase'),'packet_fault':h.get('packetFault'),'preview_fault':h.get('previewFault'),'rows':h.get('nativeRows'),'rendered_count':len(v.get('rendered',[])),'missing_count':len(v.get('missing',[])),'hall_ids':(v.get('actualR53ExistingWardenHall') or {}).get('actualAdmittedKeepIds'),'hd_ground':(v.get('actualR54HdGround') or {}).get('actualRuntimeDecoded'),'framebuffer':(v.get('actualR54HardwareLighting') or {}).get('framebuffer'),'linen_ids':[x['id'] for x in v.get('rendered',[]) if x.get('actualR55WorkerLinen')],'woodland_ids':(v.get('actualR55Woodland') or {}).get('actualAdmittedStockIds'),'static_shadow_ids':((v.get('actualR42SixContact') or {}).get('actualR55StaticDirectionalShade') or {}).get('actualAdmittedCasterIds'),'hud_mounted':h.get('hudMounted'),'pending_pool':(v.get('diagnostics') or {}).get('assetPool')}
 def run(page):
  page.on('pageerror',lambda e:r['page_errors'].append(str(e)[:1000]))
  page.on('console',lambda e:r['console_errors'].append(e.text[:1000]) if e.type=='error' and len(r['console_errors'])<40 else None)
  page.on('requestfailed',lambda q:r['failed_requests'].append({'url':q.url,'failure':q.failure}) if len(r['failed_requests'])<30 else None)
  def req(q):
   if '.pck' in q.url:r['pack_requests'].append({'url':q.url,'method':q.method,'resource_type':q.resource_type})
   if '/hd-material-r54/' in q.url:r['hd_requests'].append({'url':q.url,'method':q.method,'resource_type':q.resource_type})
   if '/character-r55/' in q.url or '/woodland-hd-r55/' in q.url:r['r57_requests'].append({'url':q.url,'method':q.method,'resource_type':q.resource_type})
  def response(s):
   if '.pck' in s.url:r['pack_responses'].append({'url':s.url,'status':s.status,'content_length':s.header_value('content-length')})
   if '/hd-material-r54/' in s.url:r['hd_responses'].append({'url':s.url,'status':s.status,'content_length':s.header_value('content-length')})
   if '/character-r55/' in s.url or '/woodland-hd-r55/' in s.url:r['r57_responses'].append({'url':s.url,'status':s.status,'content_length':s.header_value('content-length')})
  page.on('request',req);page.on('response',response)
  def guard(route):
   if route.request.url.startswith(origin+'/'):route.continue_()
   else:r['nonlocal_requests'].append(route.request.url[:500]);route.abort()
  page.route('http**/*',guard)
  page.add_init_script("""window.__parallelTouches=[];addEventListener('pointerdown',e=>{if(['canvas','vc-r46-parallel-preview','vc-r46-parallel-preview-close','vc-r46-parallel-render','vc-r46-parallel-input-mode'].includes(e.target.id)||e.target.matches('section[aria-label=\"原生資料戰術介面\"] canvas')){window.__parallelTouches.push({id:e.target.id||'hud-map',trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY,at:performance.now()});if(window.__parallelTouches.length>12)window.__parallelTouches.shift()}},true)""")
  page.goto(origin+'/'+ROUTE,wait_until='domcontentloaded',timeout=60000)
  page.wait_for_function("()=>{const n=window.ValleyCrownParallelFrontsReadback;return n?.title&&n.buttons?.length===1&&!n.transition}",timeout=90000,polling=500)
  l=title_layout(page);r['title']=l;persist()
  if l['state'].get('schema')!='vc-r46-parallel-fronts-six-readback/1' or l['state'].get('save_mode')!=MODE or l['state'].get('active') or len(l['buttons'])!=1:raise ValueError('wrong fresh-only native title')
  b=l['buttons'][0]
  if b.get('name')!='NewParallelFrontsSix' or b.get('enabled') is not True or not b.get('unclipped') or not b.get('hit') or min(b.get('touch_css',[0]))<44:raise ValueError('native New not fully visible and touchable')
  # No injected native callback, no synthetic DOM event. Exactly one
  # trusted Chromium touchscreen tap at the actual native button center.
  r['new_touch_attempted']=True;persist();started=time.monotonic();page.touchscreen.tap(*b['point'])
  page.wait_for_function("()=>{const n=window.ValleyCrownParallelFrontsReadback;return n?.active&&n.model_bound&&n.seats===6&&n.keep_nodes===6&&n.fog_size===113569&&n.tick>=1&&!n.transition}",timeout=120000,polling=500)
  r['opening_seconds']=time.monotonic()-started
  page.wait_for_function("()=>{const h=window.ValleyCrownParallelPresentation?.read();return h?.active&&h.nativeAttached&&h.acceptedPackets>0&&!h.hostFault&&h.authority?.exactFogBytes===113569}",timeout=20000,polling=500)
  first=readback(page);r['actual_native_opening']=first;persist()
  expected=origin+'/'+pack['path']
  if not native_gate(first,packsha):raise ValueError('actual new native+host map admission missing')
  if len(r['pack_requests'])!=1 or r['pack_requests'][0]['url']!=expected or r['pack_requests'][0]['method']!='GET' or r['pack_responses']!=[{'url':expected,'status':200,'content_length':str(pack['bytes'])}] or r['nonlocal_requests']:raise ValueError('not exact one new pack HTTP transfer')
  r['pack_single_request_exact']=True
  tick=first['native']['tick']
  page.wait_for_function("tick=>window.ValleyCrownParallelFrontsReadback?.tick>=tick+2",arg=tick,timeout=20000,polling=500)
  later=readback(page);r['native_later']=later
  if not native_gate(later,packsha):raise ValueError('native route no longer admitted')
  r['native_pass']=True;persist()
  # One trusted optional preview open. No gameplay gestures, no save/housing.
  r['preview_touch_attempted']=True;persist();r['preview_touch']=tap_html(page,'vc-r46-parallel-preview');persist()
  lim=time.monotonic()+a.preview_timeout;before=None
  while time.monotonic()<lim:
   q=readback(page);r['last_preview_readback']=q;r['polls'].append(compact(q));persist()
   if frame_gate(q,packsha) and complete_scope(q):before=q;break
   h=q.get('presentation') or {}
   if h.get('packetFault') or h.get('previewFault') and h.get('previewPhase') in ('failed','scene_error'):break
   page.wait_for_timeout(1300)
  if before is None:
   # One actual current preview frame at deadline; missing new content is
   # explicitly diagnostic only, never an old-stage upgrade.
   q=readback(page);r['budget_end_readback']=q
   scope=art_signature(q);r['budget_end_art_scope']=scope
   if frame_gate(q,packsha):before=q
   else:
    r['visual_hold']='No exact current actual preview frame; no genuine screenshot to preserve';persist()
  if before is not None:
   r['preview_before']=before;persist()
   raw=photo(page);r['raw_actual_capture']=dict(raw);persist();after=readback(page);r['preview_after']=after
   proof=bracket(before,after,packsha);r['visual_bracket']=proof
   r['historical_parallel_comparison']=compare_baseline(r['actual_prior_parallel_baseline'],before,after,proof)
   if proof['partial']:
    name='actual-r57-localized-diagnostic.png'
    (a.output/raw['path']).replace(a.output/name);raw['path']=name
    r['actual_localized_diagnostic_screenshot']=raw;r['localized_pass']=True
    if r['historical_parallel_comparison']['eligible']:
     r['localized_actual_crops']=localized_crops(r['actual_prior_parallel_baseline'],r['historical_parallel_comparison'],a.output/name,a.output,proof)
   else:r['diagnostic_unqualified_screenshot']=raw
   persist()
  after=readback(page)
  if not (after['elements'].get('arena') or {}).get('hidden',True):
   r['preview_close']=tap_html(page,'vc-r46-parallel-preview-close')
   page.wait_for_function("()=>{const h=window.ValleyCrownParallelPresentation?.read();return h?.active&&!h.previewOpen&&!h.previewOpening}",timeout=16000,polling=500)
   closed=readback(page);r['after_close']=closed;r['native_fallback_after_close']=bool(native_gate(closed,packsha) and trusted(closed,'vc-r46-parallel-preview-close'))
  r['pack_single_request_final']=len(r['pack_requests'])==1 and r['pack_requests'][0]['url']==expected and len(r['pack_responses'])==1 and not r['nonlocal_requests']
  r['local_smoke_completed']=bool(r['native_pass'] and r['localized_pass'] and r.get('native_fallback_after_close') and r['pack_single_request_final']);r['pass']=False;r['visual_pass']=False
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r58-parallel-activation-browser-profile-') as prof:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(prof,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':EXPECTED_VIEW[0],'height':EXPECTED_VIEW[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   try:run(page)
   except Exception as exc:r['failure']=repr(exc)
   finally:
    try:r['final_pre_cleanup_readback']=readback(page)
    except Exception as exc:r['final_readback_failed']=repr(exc)
    persist();ctx.close()
 except Exception as exc:r['outer_failure']=repr(exc)
 finally:r['elapsed_seconds']=round(time.monotonic()-t0,3);persist();server.shutdown()
 print(json.dumps({k:r.get(k) for k in ['pass','native_pass','visual_pass','local_smoke_completed','localized_pass','whole_scope_qualified','actual_localized_diagnostic_screenshot','opening_seconds','pack_single_request_exact','actual_game_screenshot','actual_partial_game_screenshot','visual_bracket','historical_parallel_comparison','localized_actual_crops','native_fallback_after_close','visual_hold','failure','outer_failure','elapsed_seconds']},ensure_ascii=False,indent=2))
 return 0 if r.get('local_smoke_completed') else 1
if __name__=='__main__':raise SystemExit(main())
