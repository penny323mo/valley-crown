#!/usr/bin/env python3
"""One bounded real six-player native gameplay slice, R68 combined native-first private route.
Trusted touchscreen only: select one visible own worker, one raw open ground command. No retries."""
import argparse,asyncio,base64,hashlib,json,os,struct,tempfile,threading,time
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import sys
R63_HARNESS=Path("/tmp/vc-r63-prep/six-stage-gameplay")
sys.path.insert(0,str(R63_HARNESS))
sys.path.insert(0,"/tmp/vc-r73-prep/semantic-actual-aim")
from gameplay_gate_r73 import exact_ack,movement
from scope_r88 import visual_current,environment_evidence,bracket_environment,compare_environment,architecture_evidence,bracket_architecture,strict_visual_gate,exact_stage,ROUTE,STAGE_RECEIPT,PROFILE,GEOMETRY,MODEL,MODE,native_gate,frame_gate,bracket,trusted,sha,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops
def main():
 p=argparse.ArgumentParser();p.add_argument('web',type=Path);p.add_argument('output',type=Path);p.add_argument('--stage-receipt',type=Path);p.add_argument('--stage-sha256',required=True);p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--preview-timeout',type=int,choices=range(10,181),default=180);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 t0=time.monotonic()
 r={'schema':'vc-r88-six-native-first-semantic-context-ground-independent-environment-local-browser-smoke/1','scope':'one exact private R88 integrated current landscape depth with immutable qualified R75 native pack, physical same-worker selection/ground and independent actual environment screenshot; physical touch selection and raw native ground action, exact ACK and same selected actor native movement; neither whole game nor phone performance','runner_sha256':sha(Path(__file__)),'pass':False,'native_pass':False,'visual_pass':False,'localized_pass':False,'whole_scope_qualified':False,'polls':[],'console_errors':[],'page_errors':[],'failed_requests':[],'pack_responses':[],'pack_requests':[],'nonlocal_requests':[],'hd_requests':[],'hd_responses':[],'capture_count':0,'r57_requests':[],'r57_responses':[]}
 def persist():
  f=a.output/'receipt.tmp';f.write_text(json.dumps(r,ensure_ascii=False,indent=2));f.replace(a.output/'receipt.json')
 persist()
 try:
  r['stage']=exact_stage(a.web,a.stage_receipt or a.web/STAGE_RECEIPT,a.stage_sha256)
  r['aim_source_sha256']=sha(a.web/'runtime/parallel-current-classifier-aim-r82.mjs');r['r87_witness_sha256']=sha(a.web/'runtime/frame-ready-witness-r87.mjs');r['gate_source_sha256']=sha(Path('/tmp/vc-r73-prep/semantic-actual-aim/gameplay_gate_r73.py'))
 except Exception as exc:r['failure']=repr(exc);r['elapsed_seconds']=round(time.monotonic()-t0,3);persist();return 1
 pack=r['stage']['pack'];packsha=pack['sha256']
 class Handler(SimpleHTTPRequestHandler):
  def do_GET(self):
   # SimpleHTTPRequestHandler translates only URL path, never content-pinned query.
   # Reject an unknown path or a mismatched asset digest; serve exact stage bytes.
   from urllib.parse import unquote,parse_qs
   url=urlsplit(self.path);name=unquote(url.path).lstrip('/')
   pins=parse_qs(url.query).get('vc_asset_sha256')
   if pins:
    f=(a.web/name).resolve()
    if not f.is_relative_to(a.web.resolve()) or not f.is_file() or pins!=[sha(f)]:
     self.send_error(404,'asset path or digest mismatch');return
   super().do_GET()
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
  # Poll only read-only physical DOM state. R57 visual runner's locator
  # visible wait held despite resolving a visible button; avoid that method.
  # A longer bounded readiness wait is not a gesture retry.
  expr="""id=>{const q=document.getElementById(id);if(!q||q.hidden||q.disabled||!q.isConnected)return null;const s=getComputedStyle(q),b=q.getBoundingClientRect(),point=[Math.round(b.x+b.width/2),Math.round(b.y+b.height/2)];if(s.visibility!=='visible'||s.display==='none'||Math.min(b.width,b.height)<44||document.elementFromPoint(...point)!==q)return null;return {point,rect:{x:b.x,y:b.y,width:b.width,height:b.height}}}"""
  # Two successive exact visible physical hit centers, no forced dispatch.
  limit=time.monotonic()+24;prior=None;result=None
  while time.monotonic()<limit:
   q=page.evaluate(expr,id)
   if q and prior==q:
    result=q;break
   prior=q;page.wait_for_timeout(100)
  if not result:raise ValueError('real 44 CSS px control not stably visible/hittable')
  page.touchscreen.tap(*result['point']);return {'id':id,**result}
 def photo(page,name='actual-r88-current-environment.png'):
  if r['capture_count']>=1:raise ValueError('one actual current battlefield capture only')
  r['capture_count']+=1;persist()
  session=page.context.new_cdp_session(page)
  async def command():return await asyncio.wait_for(session._impl_obj.send(method='Page.captureScreenshot',params={'format':'png','fromSurface':True,'captureBeyondViewport':False}),12)
  raw=session._sync(command());png=base64.b64decode(raw['data'],validate=True)
  if png[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',png[16:24])!=EXPECTED_VIEW:raise ValueError('unexpected actual browser PNG; no resampling')
  path=a.output/name;path.write_bytes(png)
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
   if '/character-r55/' in q.url or '/woodland-hd-r55/' in q.url or '/architecture-r66/' in q.url or '/architecture-r67/' in q.url:r['r57_requests'].append({'url':q.url,'method':q.method,'resource_type':q.resource_type})
  def response(s):
   if '.pck' in s.url:r['pack_responses'].append({'url':s.url,'status':s.status,'content_length':s.header_value('content-length')})
   if '/hd-material-r54/' in s.url:r['hd_responses'].append({'url':s.url,'status':s.status,'content_length':s.header_value('content-length')})
   if '/character-r55/' in s.url or '/woodland-hd-r55/' in s.url or '/architecture-r66/' in s.url or '/architecture-r67/' in s.url:r['r57_responses'].append({'url':s.url,'status':s.status,'content_length':s.header_value('content-length')})
  page.on('request',req);page.on('response',response)
  def guard(route):
   if route.request.url.startswith(origin+'/'):route.continue_()
   else:r['nonlocal_requests'].append(route.request.url[:500]);route.abort()
  page.route('http**/*',guard)
  page.add_init_script("""window.__parallelTouches=[];addEventListener('pointerdown',e=>{if(['canvas','vc-r46-parallel-preview','vc-r46-parallel-preview-close','vc-r46-parallel-render'].includes(e.target.id)||e.target.matches('section[aria-label=\"原生資料戰術介面\"] canvas')){window.__parallelTouches.push({id:e.target.id||'hud-map',trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY,at:performance.now()});if(window.__parallelTouches.length>12)window.__parallelTouches.shift()}},true)""")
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
  # Exactly one optional preview open. Wait for current complete frame, not
  # visual art quality qualification. No attempted gesture before readiness.
  r['preview_touch_attempted']=True;persist();r['preview_touch']=tap_html(page,'vc-r46-parallel-preview');persist()
  lim=time.monotonic()+a.preview_timeout;before=None
  while time.monotonic()<lim:
   q=readback(page);r['polls'].append(compact(q));persist()
   h=q.get('presentation') or {}
   if visual_current(q,packsha):before=q;break
   if h.get('packetFault') or h.get('previewFault') and h.get('previewPhase') in ('failed','scene_error'):break
   page.wait_for_timeout(1000)
  if before is None:raise ValueError('no exact current R63 exact current progressive gameplay scope')
  r['preview_before']=before
  r['strict_whole_art_gate_at_start']=strict_visual_gate(before,packsha)
  r['progressive_at_start']=before['presentation']['renderer']['diagnostics']['progressive']
  r['optional_pool_at_start']=before['presentation']['renderer']['diagnostics']['assetPool']
  persist()
  r['actual_direct_preview_open_intent']=(before['presentation'].get('interaction') or {}).get('previewOpenIntent');r['actual_native_semantic_input_profile']=before['presentation'].get('semanticInputProfile');persist()
  # One genuine current environment screenshot independently of action
  # outcome. Capture one current exact art frame BEFORE any actor action; no second screenshot.
  r['environment_capture_qualified']=False
  try:
   stop=time.monotonic()+35;got={};img=None
   while time.monotonic()<stop:
    before=readback(page);visible=environment_evidence(before,packsha)
    if visible or visual_current(before,packsha):
     img=photo(page,'actual-r88-current-environment.png');after=readback(page)
     got=bracket_environment(before,after,packsha)
     r['raw_environment_capture']=img;r['environment_capture_before']=before;r['environment_capture_after']=after;persist();break
    if (before.get('presentation') or {}).get('previewFault'):break
    page.wait_for_timeout(500)
   if got:
    r['environment_capture_qualified']=True;r['actual_environment_screenshot']=img;r['actual_environment_binding']=got
    r['actual_screenshot_scope']='actual current environment art captured before gameplay; separate physical gameplay evidence only'
    
    # Existing hall material witness can share this same exact screenshot;
    # no second browser/capture and never claim unbound candidate.
    art=bracket_architecture(before,after,packsha)
    r['same_capture_actual_architecture_bands']=art
    try:r['localized_actual_environment_comparison']=compare_environment(before,after,a.output/img['path'],a.output)
    except Exception as exc:r['localized_actual_environment_comparison']={'eligible':False,'reason':repr(exc)}
   else:r['environment_hold']='one actual raw frame, if captured, is a diagnostic; changing fog/counts prevented strict bracket; no visual improvement or gameplay screenshot claim'
   persist()
  except Exception as exc:r['environment_hold']='optional actual environment capture failed: '+repr(exc);persist()
  def aim(phase,actorId=None,previous=None,seconds=22):
   # Same-origin pinned stage module, read only, requestAnimationFrame witness.
   # No full scene receipt polling or disk flush after candidate and before tap.
   q=page.evaluate("""async request=>{const m=await import('./runtime/frame-ready-witness-r87.mjs');return m.waitForR87ActualAim(window,request,{timeoutMs:22000,intervalMs:180});}""",{'phase':phase,'actorId':actorId,'previous':previous})
   r['aim_'+phase+'_witness']=q;r['aim_'+phase+'_last']=q.get('result')
   c=(q.get('result') or {}).get('candidate')
   if q.get('readOnly') is True and c and c.get('actualCurrentClassifierApproved') is True and c.get('diagnosticOnly') is True:return c
   persist();raise ValueError('R87 no safe physical aim for '+phase)
  def touch_once(candidate,kind,baseline):
   label='selection' if kind=='select' else 'ground'
   if r.get(label+'_attempted'):raise ValueError('no repeated command')
   r[label+'_attempted']=True;r[label+'_aim']=candidate
   # Coordinate chosen through read-only actual current render + DOM; native
   # classifier independently revalidates exact current context on down/up.
   page.touchscreen.tap(*candidate['point']);persist()
   deadline=time.monotonic()+10
   while time.monotonic()<deadline:
    q=readback(page);h=q.get('presentation') or {};i=h.get('interaction') or {}
    r[label+'_readback']=q;persist()
    if i.get('sent',0)>baseline and not i.get('pending'):
     if not exact_ack(i,candidate,kind,baseline):raise ValueError('native ACK or intent identity held: '+label)
     if not native_gate(q,packsha) or not trusted(q,'vc-r46-parallel-render'):raise ValueError('not actual native/trusted touch')
     # Verify the last captured physical pointerdown specifically belongs to
     # this action, not an older touch on the same canvas.
     touches=[v for v in q.get('touches',[]) if v.get('id')=='vc-r46-parallel-render']
     if len(touches)!=baseline+1 or not touches[-1].get('trusted') or touches[-1].get('type')!='touch' or abs(touches[-1]['x']-candidate['point'][0])>2 or abs(touches[-1]['y']-candidate['point'][1])>2:raise ValueError('physical touchscreen witness mismatch')
     r[label+'_ack']=i['lastReply'];persist();return q
    if i.get('blocked',0)>baseline or i.get('rejected',0)>0 or i.get('unknown',0)>0:raise ValueError('native exact classifier/ACK held once: '+str(i.get('reason')))
    page.wait_for_timeout(200)
   raise ValueError('no exact native ACK; no retry')
  try:
   selected=aim('select');s=touch_once(selected,'select',0);r['selection_pass']=True;persist()
   def pose(q,actor):
    h=q.get('presentation') or {};v=h.get('renderer') or {};row=next((u for u in v.get('rendered',[]) if u.get('id')=='actor:'+str(actor)),None)
    if not frame_gate(q,packsha) or not row or not row.get('actualNativePose'):return None
    return {'session':v['session'],'sequence':v['sequence'],'tick':v['tick'],'camera':v['actualCamera'],'actorId':actor,'world':row['actualWorld'],'actualNativePose':True,'clip':(row.get('actualR55WorkerLinen') or {}).get('actualNativeClip')}
   prior=pose(s,selected['actorId']) or {'world':selected['world'],'tick':selected['tick']}
   ground=aim('ground',selected['actorId'],prior)
   touch_once(ground,'context-ground',1)
   r['ground_ack_pass']=True;r['movement_observations']=[];persist()
   deadline=time.monotonic()+25
   while time.monotonic()<deadline:
    q=readback(page);own=pose(q,selected['actorId'])
    i=(q.get('presentation') or {}).get('interaction') or {}
    if i.get('lastReply')!=r['ground_ack'] or i.get('sent')!=2:raise ValueError('command scope changed')
    if own and not any(v['sequence']==own['sequence'] for v in r['movement_observations']):r['movement_observations'].append(own)
    proof=movement(ground,r['ground_ack'],r['movement_observations']);r['movement_proof']=proof;persist()
    if proof['pass']:
     r['actual_movement_pass']=True;r['movement_final_current_readback']=q;persist();break
    page.wait_for_timeout(250)
   if not r.get('actual_movement_pass'):r['movement_hold']='ACK received, but distinct approach and arrival of same actor not witnessed; do not claim movement'
  except Exception as exc:
   r['gameplay_hold']=repr(exc);persist()
  after=readback(page)
  if not (after['elements'].get('arena') or {}).get('hidden',True):
   r['preview_close']=tap_html(page,'vc-r46-parallel-preview-close')
   page.wait_for_function("()=>{const h=window.ValleyCrownParallelPresentation?.read();return h?.active&&!h.previewOpen&&!h.previewOpening}",timeout=16000,polling=500)
   closed=readback(page);r['after_close']=closed;r['native_fallback_after_close']=bool(native_gate(closed,packsha) and trusted(closed,'vc-r46-parallel-preview-close'))
  r['pack_single_request_final']=len(r['pack_requests'])==1 and r['pack_requests'][0]['url']==expected and len(r['pack_responses'])==1 and not r['nonlocal_requests']
  r['local_smoke_completed']=bool(r['native_pass'] and r.get('selection_pass') and r.get('actual_movement_pass') and r.get('native_fallback_after_close') and r['pack_single_request_final'])
  r['pass']=r['local_smoke_completed'];r['visual_pass']=False;r['whole_scope_qualified']=False
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r88-integrated-gameplay-profile-') as prof:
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
 print(json.dumps({k:r.get(k) for k in ['pass','native_pass','selection_pass','ground_ack_pass','actual_movement_pass','movement_hold','gameplay_hold','actual_game_screenshot','environment_capture_qualified','actual_environment_screenshot','environment_hold','actual_screenshot_scope','native_fallback_after_close','failure','outer_failure','elapsed_seconds']},ensure_ascii=False,indent=2))
 return 0 if r.get('local_smoke_completed') else 1
if __name__=='__main__':raise SystemExit(main())
