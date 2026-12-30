#!/usr/bin/env python3
"""Future ONE focused R52 private native canvas browser smoke.
Source-only preparation; no browser or Godot run during construction."""
import argparse,base64,hashlib,io,json,os,struct,tempfile,threading,time
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from scope_gate import exact_stage,ROUTE,READBACK,WIRE,PROFILE,GEOMETRY,MODEL,MODE,HOST,PACK,current_gate,canvas_ok,host_ok,overlap_sample,aim_candidate,bracket,close,camera_key,sha,hit_point,css_point,distance
WIDTH=844;HEIGHT=390
READ_JS="""()=>{const n=window.ValleyCrownSpacingReadback??null,h=window.ValleyCrownSpacingRenderBridge,c=document.getElementById('canvas'),status=document.getElementById('status');function elem(el){if(!el)return null;const s=getComputedStyle(el),r=el.getBoundingClientRect();return {connected:el.isConnected,hidden:el.hidden,display:s.display,visibility:s.visibility,rect:[r.x,r.y,r.width,r.height],width:el.width??null,height:el.height??null,hit_center:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===el};}const engine=document.getElementById('spacing-native-engine'),boot=document.querySelector('script[type="module"][src*="boot-host-verified-spacing-r52"]');let cfg=null;try{cfg=JSON.parse(document.getElementById('spacing-native-config').textContent)}catch{}return {native:n,packet:h?.read?.()??null,host:h?{enabled:h.enabled,protocol:h.protocol,profile:h.profile,geometry:h.geometry,model:h.model,nativeCanvasRequired:h.nativeCanvasRequired}:null,old_host:!!window.ValleyCrownRenderBridge,secure:isSecureContext,service_worker:!!navigator.serviceWorker?.controller,status_visible:!!status&&getComputedStyle(status).visibility==='visible',status_notice:document.getElementById('status-notice')?.textContent??'',canvas:elem(c),visible_canvases:[...document.querySelectorAll('canvas')].filter(x=>{const r=x.getBoundingClientRect(),s=getComputedStyle(x);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility==='visible'}).length,engine_script:engine?{src:engine.src,integrity:engine.integrity}:null,boot_script:boot?{src:boot.src,integrity:boot.integrity}:null,config:cfg,touches:window.__spacingTouches??[],at:performance.now()};}"""
PASSIVE_JS="""window.__spacingTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{if(e.target?.id!=='canvas')return;const p=window.ValleyCrownSpacingRenderBridge?.read?.();const v=p?.view;window.__spacingTouches.push({event:type,target:e.target.id,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,at:performance.now(),session:p?.session??0,sequence:p?.sequence??0,tick:p?.tick??-1,camera:v?[v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]:null,actors:p?.actors?.map(a=>({id:a.id,seat:a.seat,kind:a.kind,cell:a.cell,cell_world:a.cell_world,world:a.world,mode:a.mode,has_cargo:a.has_cargo}))??[],selected:p?.hud?.selected??[]});if(window.__spacingTouches.length>8)window.__spacingTouches.shift();},true);"""
def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode()
def expected_transfers(r,contract,origin):
 targets=[contract['pack']['path'],contract['wasm']['path'],contract['engine_js']['path'],'boot-host-verified-spacing-r52.mjs','spacing-r52-manifest.json']
 for n in targets:
  path=origin+'/'+n
  req=[q for q in r['requests'] if q['url']==path]
  res=[q for q in r['responses'] if q['url']==path]
  if len(req)!=1 or req[0]['method']!='GET' or len(res)!=1 or res[0]['status']!=200 or res[0]['content_length']!=str(contract['verified_at_stage'][n]['bytes']):return False
 if [x['url'] for x in r['requests'] if '.pck' in x['url']]!=[origin+'/'+contract['pack']['path']]:return False
 return not r['nonlocal_requests']
def initial_title(q,contract,origin):
 n=q.get('native') or {};h=q.get('host');c=q.get('canvas') or {};cfg=q.get('config') or {};engine=q.get('engine_script') or {};boot=q.get('boot_script') or {}
 if not canvas_ok(c) or q.get('visible_canvases')!=1 or not host_ok(h) or q.get('old_host') or not q.get('secure') or q.get('service_worker') or q.get('status_visible'):return None
 if n.get('schema')!=READBACK or not n.get('title') or n.get('active') or n.get('transition') or n.get('save_mode')!=MODE or not isinstance(n.get('buttons'),list) or len(n['buttons'])!=1:return None
 if engine.get('src')!=origin+'/'+contract['engine_js']['path'] or engine.get('integrity')!=contract['engine_js']['sri'] or boot.get('src')!=origin+'/boot-host-verified-spacing-r52.mjs' or boot.get('integrity')!=sri(contract['verified_at_stage']['boot-host-verified-spacing-r52.mjs']['sha256']):return None
 if cfg.get('mainPack')!=contract['pack']['path'] or cfg.get('fileSizes',{}).get(contract['pack']['path'])!=contract['pack']['bytes'] or cfg.get('fileSizes',{}).get(contract['wasm']['path'])!=contract['wasm']['bytes'] or cfg.get('persistentPaths')!=[] or cfg.get('serviceWorker') or cfg.get('experimentalVK') is not False:return None
 button=n['buttons'][0]
 if button.get('name')!='NewSpacingFour' or button.get('enabled') is not True or not close(button.get('rect'),button.get('clip'),.02) or not isinstance(n.get('viewport'),list) or len(n['viewport'])!=2:return None
 x,y,w,h=button['rect'];cx,cy,cw,ch=c['rect'];vw,vh=n['viewport']
 if min(vw,vh,w,h)<=0 or abs((cw/ch)/(vw/vh)-1)>.02:return None
 point=[cx+(x+w/2)*cw/vw,cy+(y+h/2)*ch/vh]
 css=[w*cw/vw,h*ch/vh]
 if min(css)<44:return None
 return {'point':point,'native_rect':button['rect'],'css_size':css,'canvas':c['rect'],'viewport':n['viewport']}
def trusted_pair(touches,start,point):
 rows=touches[start:]
 return len(rows)==2 and [e.get('event') for e in rows]==['pointerdown','pointerup'] and all(e.get('trusted') is True and e.get('pointerType')=='touch' and e.get('target')=='canvas' and abs(e.get('x',-999)-point[0])<=1.5 and abs(e.get('y',-999)-point[1])<=1.5 for e in rows)
def passive_aim_exact(touches,aim):
 if len(touches)!=2:return False
 for e in touches:
  if e.get('session')!=aim['session'] or e.get('sequence',-1)<aim['sequence'] or e.get('tick',-1)<aim['tick'] or e['tick']-aim['tick']>5 or not close(e.get('camera'),aim['camera'],.001):return False
  rows=[a for a in e.get('actors',[]) if a['id']==aim['id']]
  if len(rows)!=1:return False
  a=rows[0]
  if a.get('kind')!='worker' or a.get('seat')!=0 or a.get('mode')!='idle' or a.get('has_cargo') is not False or a.get('cell')!=aim['cell'] or not close(a.get('cell_world'),aim['cell_world'],1e-4) or not close(a.get('world'),aim['world'],.05):return False
  if any(b['id']!=aim['id'] and b.get('cell')==aim['cell'] for b in e.get('actors',[])):return False
  # Independently reproject ACTUAL read-only event-time published rows;
  # this is not a synchronous hidden native tick probe.
  v=dict(zip(('logical_rect','position','basis','orthographic_size','keep_aspect','near','far'),e['camera']))
  target=hit_point(v,a)
  if target is None:return False
  point=css_point(v,{'rect':aim['canvas_rect']},target)
  if distance(point,[e['x'],e['y']])>2.0:return False
  for other in e['actors']:
   if other['id']==aim['id']:continue
   q=hit_point(v,other)
   if q is None or distance(target,q)<40:return False
 return True

def main():
 # Import browser only at explicit future run, not source checks.
 from playwright.sync_api import sync_playwright
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('stage',type=Path);parser.add_argument('result',type=Path);parser.add_argument('--chromium',type=Path,required=True)
 parser.add_argument('--optional-worker',action='store_true',help='Only if strictly stationary unique idle native worker with fresh independent evidence; otherwise skip')
 a=parser.parse_args();a.result.mkdir(parents=True,exist_ok=False)
 root=a.stage.resolve();t0=time.monotonic()
 r={'schema':'vc-r52-native-spacing-private-web-smoke/1','scope':'one private actual R52 native canvas Start and real current packets; cloud desktop Chromium SwiftShader/mobile viewport emulation, no phone/save/published/external renderer proof','runner_sha256':sha(__file__),'pass':False,'native_pass':False,'visual_pass':False,'requests':[],'responses':[],'nonlocal_requests':[],'console_errors':[],'page_errors':[],'failed_requests':[],'samples':[],'optional_worker':{'requested':a.optional_worker,'attempted':False}}
 def persist():
  tmp=a.result/'receipt.tmp';tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2));tmp.replace(a.result/'receipt.json')
 try:contract=exact_stage(root);r['stage_contract']=contract
 except Exception as exc:r['failure']=repr(exc);persist();return 1
 persist()
 allowed=set(contract['verified_at_stage'])
 class Handler(SimpleHTTPRequestHandler):
  def _allowed(self):return self.path.startswith('/') and self.path[1:] in allowed
  def do_GET(self):
   if not self._allowed():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self._allowed():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root));threading.Thread(target=server.serve_forever,daemon=True).start()
 origin=f'http://127.0.0.1:{server.server_port}';r['origin']=origin
 def read(page):return page.evaluate(READ_JS)
 def short(q):
  out={k:v for k,v in q.items() if k!='packet'}
  p=q.get('packet')
  if isinstance(p,dict):
   out['packet_scope']={k:p.get(k) for k in ['schema','active','session','sequence','tick','view','spacing_authority','paused','input_allowed']}
   out['packet_scope']['native_counts']={k:len(p.get(k,[])) for k in ['actors','sites','stocks','keeps','flags']}
   out['packet_scope']['selected']=(p.get('hud') or {}).get('selected')
  return out
 def photo(page):
  # One real actual page PNG, not cropped/composed/injected.
  data=page.screenshot(type='png',full_page=False,timeout=12000)
  if data[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',data[16:24])!=(WIDTH,HEIGHT):raise ValueError('unexpected actual PNG dimensions')
  from PIL import Image
  im=Image.open(io.BytesIO(data)).convert('RGB');pixels=im.resize((84,39)).getcolors(84*39)
  diverse=len(pixels or [])
  if diverse<32:raise ValueError('actual screenshot lacks scene pixel diversity')
  path=a.result/'actual-spacing-candidate.png';path.write_bytes(data)
  return {'path':path.name,'bytes':len(data),'sha256':sha(path),'size':[WIDTH,HEIGHT],'sample_unique_colors':diverse}
 def run(page):
  page.on('pageerror',lambda e:r['page_errors'].append(str(e)[:800]))
  page.on('console',lambda e:r['console_errors'].append(e.text[:800]) if e.type=='error' and len(r['console_errors'])<40 else None)
  page.on('requestfailed',lambda q:r['failed_requests'].append({'url':q.url,'failure':q.failure}) if len(r['failed_requests'])<40 else None)
  def on_request(q):r['requests'].append({'url':q.url,'method':q.method,'resource_type':q.resource_type})
  def on_response(q):r['responses'].append({'url':q.url,'status':q.status,'content_length':q.header_value('content-length')})
  page.on('request',on_request);page.on('response',on_response)
  def guard(route):
   if route.request.url.startswith(origin+'/'):route.continue_()
   else:r['nonlocal_requests'].append(route.request.url[:500]);route.abort()
  page.route('http**/*',guard)
  page.add_init_script(PASSIVE_JS)
  page.goto(origin+'/'+ROUTE,wait_until='domcontentloaded',timeout=60000)
  page.wait_for_function("()=>{const n=window.ValleyCrownSpacingReadback;return n?.title&&n.buttons?.length===1&&!n.transition}",timeout=90000,polling=500)
  title=read(page);r['actual_title']=short(title)
  aim=initial_title(title,contract,origin)
  if not aim or not page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",aim['point']):raise ValueError('exact native Start not visible and safely touchable')
  if not expected_transfers(r,contract,origin):raise ValueError('exact verified pack/WASM/JS/boot transfer not established')
  r['exact_transfers']=True;r['title_touch_attempted']=True;r['title_aim']=aim;persist()
  t=time.monotonic()
  # Exactly one trusted native button touch; never host callback or JS click.
  page.touchscreen.tap(*aim['point'])
  page.wait_for_function("()=>{const n=window.ValleyCrownSpacingReadback;return n?.active&&n.model_bound&&n.seats===4&&n.keep_nodes===4&&n.fog_size===66049&&n.tick>=1&&!n.transition}",timeout=100000,polling=500)
  page.wait_for_function("()=>{const p=window.ValleyCrownSpacingRenderBridge?.read?.();return p?.active&&p.spacing_authority?.native_canvas_required&&p.tick>=1}",timeout=25000,polling=500)
  first=read(page);r['actual_opening']=first;r['opening_seconds']=round(time.monotonic()-t,2);persist()
  if not current_gate(first) or not trusted_pair(first['touches'],0,aim['point']):raise ValueError('new game/native trusted Start not established')
  start=first['packet']['tick'];session=first['packet']['session'];last=None;prev=None;latest=first;seen=set()
  until=time.monotonic()+25
  # Bounded observation only. Distinct published current native cells,
  # not presumed continuous every simulation tick or hidden participants.
  while time.monotonic()<until:
   q=read(page)
   if current_gate(q) and q['packet']['session']==session:
    packet=q['packet'];key=(packet['sequence'],packet['tick'])
    if key not in seen:
     seen.add(key)
     sample=overlap_sample(packet);r['samples'].append(sample)
     if sample['same_seat_overlaps']:r['actual_visible_overlap_detected']=True
     if prev is None or packet['tick']>prev['packet']['tick']:last=prev;prev=q
     latest=q
    if len({s['tick'] for s in r['samples']})>=4 and packet['tick']>=start+12:break
   page.wait_for_timeout(400)
  samples=r['samples']
  ticks=sorted({s['tick'] for s in samples})
  r['overlap_scope']={'sampled_current_native_visible_only':True,'sample_count':len(samples),'sample_ticks':ticks,'range':[ticks[0],ticks[-1]] if ticks else None,'all_owned_visible_zero_sampled_overlap':bool(samples) and not any(s['same_seat_overlaps'] for s in samples),'not_continuous_tick_or_hidden_proof':True}
  if len(ticks)<4 or ticks[-1]-ticks[0]<10 or any(s['same_seat_overlaps'] for s in samples):raise ValueError('current visible native overlap observation HOLD')
  r['native_pass']=True;persist()
  # Optional worker action is deliberately off by default. If enabled,
  # still requires stationary idle own actor, unique projection/current
  # cell separation and actual delivered pointer evidence. No retries.
  if a.optional_worker and last is not None:
   fresh=read(page);opt=aim_candidate(last,fresh)
   if opt and page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",opt['point']):
    r['optional_worker'].update(attempted=True,aim=opt);persist()
    floor=len(fresh['touches'])
    page.touchscreen.tap(*opt['point'])
    try:
     page.wait_for_function("id=>{const p=window.ValleyCrownSpacingRenderBridge?.read?.();return p?.hud?.selected?.length>0}",arg=opt['id'],timeout=5000,polling=250)
    except Exception:pass
    after=read(page);events=after['touches'][floor:];selected=(after.get('packet') or {}).get('hud',{}).get('selected',[])
    exact=bool(current_gate(after) and trusted_pair(after['touches'],floor,opt['point']) and passive_aim_exact(events,opt) and selected==[opt['id']] and after['packet']['session']==opt['session'] and after['packet']['sequence']>opt['sequence'])
    r['optional_worker'].update(native_selected_ack=selected,trusted_events=events,exact=exact)
    if not exact:r['optional_worker']['hold']='Unique native selection not established; no second action'
   else:r['optional_worker']['skipped']='No safely isolated stationary idle worker in fresh current native projection'
  elif a.optional_worker:r['optional_worker']['skipped']='Insufficient independent samples'
  else:r['optional_worker']['skipped']='Not requested; native title only'
  persist()
  before=read(page);r['screenshot_before']=short(before)
  if current_gate(before) and not before['packet'].get('paused'):
   raw=photo(page);r['raw_actual_capture']=dict(raw);after=read(page);r['screenshot_after']=short(after)
   r['visual_bracket']=bracket(before,after)
   if r['visual_bracket']:
    r['capture_native_cell_samples']=[overlap_sample(before['packet']),overlap_sample(after['packet'])]
    if any(x['same_seat_overlaps'] for x in r['capture_native_cell_samples']):
     r['actual_visible_overlap_detected']=True;r['native_pass']=False
    name='actual-r52-native-spacing-battle.png';(a.result/raw['path']).replace(a.result/name);raw['path']=name
    r['actual_game_screenshot']=raw;r['visual_pass']=True
   else:r['diagnostic_unqualified_screenshot']=raw
  else:r['visual_hold']='No current visible exact native canvas bracket; no screenshot'
  r['exact_transfers_final']=expected_transfers(r,contract,origin)
  r['pass']=bool(r['native_pass'] and r['visual_pass'] and r['exact_transfers_final'] and not r['page_errors'] and (not r['optional_worker']['attempted'] or r['optional_worker'].get('exact') is True))
  persist()
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r52-spacing-browser-profile-') as prof:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(prof,executable_path=str(a.chromium),headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':WIDTH,'height':HEIGHT},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   try:run(page)
   except Exception as exc:r['failure']=repr(exc)
   finally:
    try:r['final_readback']=short(read(page))
    except Exception as exc:r['final_readback_failed']=repr(exc)
    persist();ctx.close()
 except Exception as exc:r['outer_failure']=repr(exc)
 finally:r['elapsed_seconds']=round(time.monotonic()-t0,3);persist();server.shutdown()
 print(json.dumps({k:r.get(k) for k in ['pass','native_pass','visual_pass','actual_game_screenshot','overlap_scope','optional_worker','exact_transfers_final','failure','outer_failure','elapsed_seconds']},ensure_ascii=False,indent=2))
 return 0 if r['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
