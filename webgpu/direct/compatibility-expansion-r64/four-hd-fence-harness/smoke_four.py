#!/usr/bin/env python3
"""ONE future actual R64 4P native + optional Three overlay. No retries."""
import argparse,io,json,os,struct,tempfile,threading,time
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from scope_gate import *
READ_JS="""()=>{const rb=window.ValleyCrownR56PrivateReadback?.()??null,h=window.ValleyCrownSpacingThreeBridge;function elem(el){if(!el)return null;const s=getComputedStyle(el),r=el.getBoundingClientRect();return {connected:el.isConnected,hidden:el.hidden,display:s.display,visibility:s.visibility,pointerEvents:s.pointerEvents,opacity:s.opacity,rect:[r.x,r.y,r.width,r.height],backing:[el.width??0,el.height??0],disabled:el.disabled??false,hitCenter:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===el};}const overlay=document.querySelector('main[data-actual-r53-spacing-three]'),native=document.getElementById('canvas'),engine=document.getElementById('r56-native-engine'),boot=document.querySelector('script[src*="boot-verified-r56-four"]'),status=document.getElementById('status'),hostModule=document.getElementById('r56-host-module');let cfg=null;try{cfg=JSON.parse(document.getElementById('r56-native-config')?.textContent)}catch{}return {readback:rb,native:window.ValleyCrownSpacingReadback??null,host:h?{protocol:h.protocol,profile:h.profile,geometry:h.geometry,model:h.model,enabled:h.enabled,nativeCanvasRequired:h.nativeCanvasRequired}:null,old_host:!!(window.ValleyCrownRenderBridge||window.ValleyCrownSpacingRenderBridge),secure:isSecureContext,service_worker:!!navigator.serviceWorker?.controller,status_visible:!!status&&getComputedStyle(status).visibility==='visible',nativeCanvas:elem(native),threeCanvas:elem(overlay?.querySelector('canvas.vc-world')),overlay:elem(overlay),toggle:elem(document.getElementById('r56-three-toggle')),fullText:document.getElementById('r56-three-toggle')?.textContent,balancedText:document.getElementById('r59-balanced-toggle')?.textContent,overlayMode:overlay?.dataset.actualR58FourHDMode,note:document.getElementById('r56-three-note')?.textContent??'',cfg,engine:engine?{src:engine.src,sri:engine.integrity}:null,boot:boot?{src:boot.src,sri:boot.integrity}:null,hostModule:hostModule?{href:hostModule.href,sri:hostModule.integrity}:null,events:window.__r56ObservedTouches??[],at:performance.now()};}"""
PASSIVE_JS="""window.__r56ObservedTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const target=e.target?.id==='canvas'?'native':e.target?.id==='r56-three-toggle'?'toggle':e.target?.matches('main[data-actual-r53-spacing-three] canvas.vc-world')?'three':null;if(!target)return;const r=window.ValleyCrownR56PrivateReadback?.(),p=r?.native,v=p?.view;window.__r56ObservedTouches.push({type,target,trusted:e.isTrusted,pointerType:e.pointerType,xy:[e.clientX,e.clientY],at:performance.now(),session:p?.session??0,sequence:p?.sequence??0,tick:p?.tick??-1,camera:v?[v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]:null,actors:p?.actors?.map(a=>({id:a.id,seat:a.seat,mode:a.mode,cell:a.cell,world:a.world,has_cargo:a.has_cargo}))??[],stocks:p?.stocks?.map(a=>({id:a.id,kind:a.kind,owner:a.owner,left:a.left,cell:a.cell,world:a.world}))??[]});},true);"""
def trusted_pair(rows,point,target):
 return len(rows)==2 and [r.get('type') for r in rows]==['pointerdown','pointerup'] and all(r.get('target')==target and r.get('trusted') is True and r.get('pointerType')=='touch' and close(r.get('xy'),point,1.5) for r in rows)
def initial_title(q,c,origin):
 if not base(q):return None
 n=q['native'];r=q['readback'];m=c['manifest'];cfg=q.get('cfg') or {};cv=q['nativeCanvas']
 if r['state']!='native-ready' or n.get('title') is not True or n.get('active') is not False or n.get('transition') or n.get('buttons') is None or len(n['buttons'])!=1 or not close(n.get('viewport'),VIEW,.1):return None
 if q.get('engine')!={'src':origin+'/'+m['engineJS']['path'],'sri':sri(m['engineJS']['sha256'])} or q.get('boot')!={'src':origin+'/'+BOOT,'sri':sri(c['files'][BOOT]['sha256'])} or q.get('hostModule')!={'href':origin+'/runtime/r53-spacing-render-admission.mjs','sri':m['hostModuleSRI']}:return None
 if cfg.get('mainPack')!=m['pack']['path'] or cfg.get('fileSizes',{}).get(m['pack']['path'])!=m['pack']['bytes'] or cfg.get('fileSizes',{}).get(m['wasm']['path'])!=m['wasm']['bytes'] or cfg.get('persistentPaths')!=[] or cfg.get('experimentalVK') is not False or cfg.get('serviceWorker') or cfg.get('ensureCrossOriginIsolationHeaders') is not False:return None
 b=n['buttons'][0]
 if b.get('name')!='NewSpacingFour' or b.get('enabled') is not True or not vec(b.get('rect'),4) or not close(b['rect'],b.get('clip'),.05):return None
 x,y,w,h=b['rect'];cx,cy,cw,ch=cv['rect'];vw,vh=n['viewport']
 size=[w*cw/vw,h*ch/vh]
 if min(size)<44:return None
 return {'point':[cx+(x+w/2)*cw/vw,cy+(y+h/2)*ch/vh],'size':size,'actual_native_button':b}
def exact_transfers(r,c,origin):
 m=c['manifest']
 for n in [m['pack']['path'],m['wasm']['path'],m['engineJS']['path'],BOOT,MANIFEST]:
  u=origin+'/'+n;req=[x for x in r['requests'] if x['url']==u];res=[x for x in r['responses'] if x['url']==u]
  if len(req)!=1 or req[0]['method']!='GET' or len(res)!=1 or res[0]['status']!=200 or res[0]['content_length']!=str(c['files'][n]['bytes']):return False
 return [x['url'] for x in r['requests'] if '.pck' in x['url']]==[origin+'/'+m['pack']['path']] and not r['nonlocal_requests']
def exact_hd_transfers(r,c,origin):
 full=set(c['manifest']['hdModes']['full-2k']['rows'])
 balanced=set(c['manifest']['hdModes']['mobile-balanced-2k-diffuse']['rows'])
 for path in full:
  url=origin+'/'+path;req=[x for x in r['requests'] if x['url']==url];res=[x for x in r['responses'] if x['url']==url]
  if len(req)!=1 or len(res)!=1 or req[0]['method']!='GET' or res[0]['status']!=200 or res[0]['content_length']!=str(c['files'][path]['bytes']):return False
 return not any(x['url'] in {origin+'/'+n for n in balanced-full} for x in r['requests'])
def stage_handler(root,rows):
 class Handler(SimpleHTTPRequestHandler):
  def _allowed(self):
   # SimpleHTTPRequestHandler may normalize initial // before self.path.
   # Use the original request target and reject that alias too.
   raw=self.requestline.split()
   if len(raw)!=3 or raw[1]!=self.path:return False
   k=manifest_url(raw[1],rows)
   if k is None:return False
   self.path='/'+k
   return True
  def do_GET(self):
   if not self._allowed():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self._allowed():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 return partial(Handler,directory=root)
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('result',type=Path);p.add_argument('--stage-sha256',required=True);p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--preview-timeout',type=int,choices=range(30,241),default=180);a=p.parse_args()
 a.result.mkdir(exist_ok=False,parents=True);root=a.stage.resolve();t0=time.monotonic()
 r={'schema':'vc-r64-four-hd-fence-browser-smoke/1','scope':'one real fresh private 4P R50 corrected native route and optional R53 Three/HUD; Chromium SwiftShader, no iPhone/performance/release claim','runner_sha256':sha(__file__),'pass':False,'native_pass':False,'renderer_pass':False,'visual_pass':False,'selection_pass':False,'raw_stock_order_pass':False,'requests':[],'responses':[],'nonlocal_requests':[],'console_errors':[],'page_errors':[],'failed_requests':[],'capture_count':0,'overlap_samples':[],'selection':{'attempted':False},'stock':{'attempted':False}}
 def persist():
  tmp=a.result/'receipt.tmp';tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2));tmp.replace(a.result/'receipt.json')
 try:c=exact_stage(root,a.stage_sha256);r['stage']={k:c[k] for k in ('receipt_sha256','manifest_sha256')};r['stage'].update(pack=c['manifest']['pack'],native_proof=PROOF,admission=ADMISSION,source=SOURCE_SHA,file_count=len(c['files']))
 except Exception as exc:r['failure']=repr(exc);persist();return 1
 persist()
 server=ThreadingHTTPServer(('127.0.0.1',0),stage_handler(root,c['files']));threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
 def read(page):return page.evaluate(READ_JS)
 def snap(q):return q.get('readback') or {}
 def short(q):
  # Actual observed readback; keep current scopes and full action snapshots only when relevant.
  b={k:v for k,v in q.items() if k!='readback'};rb=snap(q);b['readback']={k:v for k,v in rb.items() if k!='renderEvidence'}
  e=rb.get('renderEvidence') or {};b['renderEvidence']={k:e.get(k) for k in ('status','actual_backend','session','sequence','tick','missing','draws','actualR32RasterBudget','actualR28bGraphicsQuality','actualR29SoftwareGpuQueue','actors','staticRows','tevy','currentTerrainArt','actualProgressivePaidSources')};return b
 def screenshot(page):
  if r['capture_count']:raise ValueError('one screenshot already attempted')
  r['capture_count']+=1;before=read(page);r['screenshot_before']=short(before)
  if not native_gate(before):r['visual_hold']='native current game not available at capture';return
  data=page.screenshot(type='png',full_page=False,timeout=16000);need(data[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',data[16:24]))==VIEW,'actual screenshot dimensions')
  from PIL import Image
  im=Image.open(io.BytesIO(data)).convert('RGB');diverse=len(im.resize((100,50)).getcolors(5000) or []);need(diverse>32,'scene pixel diversity')
  out=a.result/'actual-four-candidate.png';out.write_bytes(data);raw={'path':out.name,'bytes':len(data),'sha256':sha(out),'size':VIEW,'sample_unique_colors':diverse};after=read(page);r['screenshot_after']=short(after);r['visual_bracket']=bracket(before,after)
  if r['visual_bracket']:
   e=snap(before)['renderEvidence'];raw.update(actual_framebuffer=e['actualR28bGraphicsQuality']['actualFramebuffer'],actual_software=e['actualR28bGraphicsQuality']['softwareConfirmed'],actual_effective_ratio=e['actualR28bGraphicsQuality']['effectivePixelRatio'],scope='actual full original 2K ground + Warden stone source binding, software raster reported separately; other art not claimed HD; no full-world same-scope comparison')
   r['actual_game_screenshot']=raw;r['visual_pass']=True
  else:r['diagnostic_unqualified_screenshot']=raw
  persist()
 def tap(page,point,target):
  sel={'native':'#canvas','toggle':'#r56-three-toggle','three':'main[data-actual-r53-spacing-three] canvas.vc-world'}[target]
  if not page.evaluate("([p,s])=>document.elementFromPoint(...p)===document.querySelector(s)",[point,sel]):return False
  page.touchscreen.tap(*point);return True
 def request_serial(q):return max([0]+[x.get('request_id',0) for x in snap(q).get('replies',[]) if isinstance(x.get('request_id'),int)])
 def run(page):
  page.on('pageerror',lambda e:r['page_errors'].append(str(e)[:800]));page.on('console',lambda e:r['console_errors'].append(e.text[:1000]) if e.type=='error' and len(r['console_errors'])<40 else None)
  page.on('requestfailed',lambda q:r['failed_requests'].append({'url':q.url,'failure':q.failure}))
  page.on('request',lambda q:r['requests'].append({'url':q.url,'method':q.method,'resource_type':q.resource_type}));page.on('response',lambda q:r['responses'].append({'url':q.url,'status':q.status,'content_length':q.header_value('content-length')}))
  def guard(route):
   if route.request.url.startswith(origin+'/'):route.continue_()
   else:r['nonlocal_requests'].append(route.request.url);route.abort()
  page.route('http**/*',guard);page.add_init_script(PASSIVE_JS)
  page.goto(origin+'/'+ROUTE,wait_until='domcontentloaded',timeout=60000)
  page.wait_for_function("()=>{const r=window.ValleyCrownR56PrivateReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&n.buttons?.length===1&&!n.transition}",timeout=100000,polling=400)
  title=read(page);r['title']=short(title);aim=initial_title(title,c,origin);need(aim is not None and exact_transfers(r,c,origin),'exact title and pack transfer not established');r['title_aim']=aim;r['title_touch_attempted']=True;persist()
  floor=len(title['events']);t=time.monotonic();need(tap(page,aim['point'],'native'),'native Start occluded')
  page.wait_for_function("()=>{const r=window.ValleyCrownR56PrivateReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.actualFrameAdmitted&&r?.nativeFresh&&r.native?.active&&n?.active&&n.model_bound&&n.seats===4&&n.tick>=1&&!n.transition}",timeout=100000,polling=400)
  first=read(page);r['actual_opening']=short(first);r['opening_seconds']=round(time.monotonic()-t,2);need(native_gate(first) and trusted_pair(first['events'][floor:],aim['point'],'native'),'exact real new 4P native opening HOLD')
  latest=first;seen=set();deadline=time.monotonic()+25
  while time.monotonic()<deadline:
   q=read(page)
   if native_gate(q) and snap(q)['native']['session']==snap(first)['native']['session']:
    latest=q;b=snap(q)['native'];k=(b['sequence'],b['tick'])
    if k not in seen:seen.add(k);r['overlap_samples'].append(overlap_sample(b))
    if len(r['overlap_samples'])>=4 and b['tick']>=snap(first)['native']['tick']+10:break
   page.wait_for_timeout(400)
  need(len({i['tick'] for i in r['overlap_samples']})>=4 and not any(i['same_seat_overlaps'] for i in r['overlap_samples']),'native visible overlap or too few observations')
  r['native_pass']=True;r['actual_native_before_three']=short(latest);persist()
  q=read(page);tg=q.get('toggle') or {};need(native_gate(q) and '完整 2K' in (q.get('fullText') or '') and '1K 細節' in (q.get('balancedText') or '') and tg.get('disabled') is False and tg.get('hidden') is False and tg.get('hitCenter') is True and min(tg['rect'][2:])>=44,'actual 3D opt-in unavailable')
  rr=tg['rect'];point=[rr[0]+rr[2]/2,rr[1]+rr[3]/2];floor=len(q['events']);r['three_touch_attempted']=True;persist();need(tap(page,point,'toggle'),'3D toggle obscured')
  t=time.monotonic();prev=None;latest=None;polls=[]
  while time.monotonic()-t<a.preview_timeout:
   q=read(page);s=snap(q);polls.append({'elapsed':round(time.monotonic()-t,2),'state':s.get('state'),'reason':s.get('reason'),'native_tick':(s.get('native') or {}).get('tick'),'displayed_tick':(s.get('displayed') or {}).get('tick'),'actual_render':render_gate(q)})
   r['three_polls']=polls
   if s.get('state') in ('native-three-hold','native-return','native-boot-hold'):r['renderer_hold']=s.get('reason');break
   if render_gate(q) and trusted_pair(q['events'][floor:floor+2],point,'toggle'):
    if latest and snap(latest)['native']['tick']<s['native']['tick']:prev=latest;latest=q;break
    latest=q
   page.wait_for_timeout(600)
  if prev is None or latest is None:
   r['renderer_hold']=r.get('renderer_hold') or 'no two distinct current real 3D overlay readbacks before limit';r['native_fallback_readback']=short(read(page));persist();return
  need(exact_hd_transfers(r,c,origin),'full HD exact transfer closure not established');r['renderer_pass']=True;r['hd_full_sources_bound']=True;r['fresh_native_handoff']=next(e['actualFreshNativeHandoff'] for e in snap(latest)['events'] if e.get('kind')=='actual-r58-four-hd-three-first-frame' and handoff_ok(e) and fence_ok(e));r['actual_first_render']=short(prev);r['actual_later_render']=short(latest);r['three_opening_seconds']=round(time.monotonic()-t,2);persist()
  # Optional one uniquely isolated actual owned idle unit. No aim means skip, no retry.
  cur=read(page);aim=actor_aim(prev,cur)
  if aim:
   floor=len(cur['events']);prior=request_serial(cur);r['selection'].update(attempted=True,aim=aim);persist()
   if tap(page,aim['point'],'three'):
    deadline=time.monotonic()+7
    while time.monotonic()<deadline:
     q=read(page);ev=q['events'][floor:];ok=accepted_action(q,aim,prior,ev) if trusted_pair(ev,aim['point'],'three') else None
     if ok:r['selection_pass']=True;r['selection']['actual']=ok;break
     if snap(q).get('state')!='overlay-visible':break
     page.wait_for_timeout(300)
    r['selection']['after']=short(read(page))
   else:r['selection']['hold']='obscured before actual touch'
   if not r['selection_pass']:r['selection']['hold']=r['selection'].get('hold') or 'no exact native accepted selection; no second action'
  else:r['selection']['skipped']='no fresh stable isolated owned idle candidate'
  if r['selection_pass']:
   cur=read(page);target=stock_aim(cur,aim)
   if target:
    floor=len(cur['events']);prior=request_serial(cur);r['stock'].update(attempted=True,aim=target);persist()
    if tap(page,target['point'],'three'):
     deadline=time.monotonic()+7
     while time.monotonic()<deadline:
      q=read(page);ev=q['events'][floor:];ok=accepted_action(q,target,prior,ev,stock=True) if trusted_pair(ev,target['point'],'three') else None
      if ok:r['raw_stock_order_pass']=True;r['stock']['actual']=ok;break
      if snap(q).get('state')!='overlay-visible':break
      page.wait_for_timeout(300)
    r['stock']['after']=short(read(page))
    if not r['raw_stock_order_pass']:r['stock']['hold']='no exact native gather mode/status and accepted request; no retry'
   else:r['stock']['skipped']='no safe admitted raw owned food/wood centre and selected idle worker; no terrain readback, so no guessed ground tap'
  else:r['stock']['skipped']='selection not qualified; no action'
  persist()
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r64-four-private-') as prof:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')};ctx=pw.chromium.launch_persistent_context(prof,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':VIEW[0],'height':VIEW[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   try:run(page)
   except Exception as exc:r['failure']=repr(exc)
   finally:
    try:
     if r['native_pass']:screenshot(page)
     r['final_readback']=short(read(page))
    except Exception as exc:r['capture_or_readback_hold']=repr(exc)
    persist();ctx.close()
 except Exception as exc:r['outer_failure']=repr(exc)
 finally:
  r['exact_transfers_final']=exact_transfers(r,c,origin)
  r['pass']=bool(r['native_pass'] and r['renderer_pass'] and r['visual_pass'] and r['selection_pass'] and r['raw_stock_order_pass'] and r['exact_transfers_final'] and not r['page_errors'] and not r['failure'])
  r['elapsed_seconds']=round(time.monotonic()-t0,3);persist();server.shutdown()
 print(json.dumps({k:r.get(k) for k in ('pass','native_pass','renderer_pass','selection_pass','raw_stock_order_pass','visual_pass','actual_game_screenshot','diagnostic_unqualified_screenshot','hd_full_sources_bound','renderer_hold','failure','elapsed_seconds')},ensure_ascii=False,indent=2))
 return 0 if r['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
