#!/usr/bin/env python3
"""One future private actual 2P native Web smoke; no retries, no alternative input."""
import argparse,hashlib,json,os,time,tempfile,threading,asyncio,base64,struct
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from playwright.sync_api import sync_playwright
STAGE='33c88b2106995e39a706d53ccd73fcd7b8060155e3ecadb5013f6c08ac254f05'
MANIFEST='f3b6f63bfd1fb8aeb87321df2e6ad7848df57b41713734c99646935825a9cf1d'
PACK='7ff3dd7c7700c6b46437df9caa151c28500b78f11cf2275f8e502278a2eb4c93'
BYTES=58267224
ROUTE='frontier-two-r48-duel-pilot.html'
PROFILE='vc-r47-crossroads-duel-two/1'
GEOMETRY='v15_civic_crossroads_2p_geometry_v1'
MODEL='v17_civic_crossroads_timber_model_2p_v1'
MODE='fresh_only_codec_unqualified'
SCHEMA='vc-r47-crossroads-duel-two-readback/1'
W,H=844,390
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def req(v,why):
 if not v:raise ValueError(why)
def exact(root):
 r=root/'duel-stage-receipt-r48.json'
 req(not r.is_symlink() and sha(r)==STAGE,'wrong exact stage receipt')
 s=json.loads(r.read_text());p=s['pack']
 req(s['schema']=='vc-r48-duel-native-canvas-stage/1' and s['actual_export'] is True and s['private'] is True and s['public'] is False and s['browser'] is False and s['route']==ROUTE and s['manifest_sha256']==MANIFEST and p=={'bytes':BYTES,'sha256':PACK,'path':f'frontier-duel-r48-{PACK}.pck'},'wrong private scope')
 req(set(s['files'])|{r.name}=={x.relative_to(root).as_posix() for x in root.rglob('*') if x.is_file()},'stage closure')
 for rel,v in s['files'].items():
  f=root/rel;req(not f.is_symlink() and f.stat().st_size==v['bytes'] and sha(f)==v['sha256'],'exact file '+rel)
 m=root/'duel-pilot-manifest-r48.json';req(sha(m)==MANIFEST,'manifest')
 return s
def native(q):
 n=q.get('native') or {};h=q.get('host') or {};v=h.get('latest') or {};c=q.get('canvas') or {}
 return (n.get('schema')==SCHEMA and n.get('save_mode')==MODE and n.get('active') is True and n.get('model_bound') is True and n.get('title') is False and n.get('transition') is False and n.get('paused') is False and n.get('seats')==2 and n.get('keep_nodes')==2 and n.get('fog_size')==38809 and isinstance(n.get('tick'),int) and n['tick']>=1 and all(n.get('mount',{}).get(k) is True for k in ['entry','controller','precinct','grand_controls','storehouse','rebuild','pause_mount','bound_controller','view_scope','no_legacy_save_button']) and h.get('attached') is True and h.get('accepted',0)>0 and h.get('fault') is None and h.get('rejected')==0 and h.get('mode')=='native_only' and h.get('canvasOwner')=='Godot' and h.get('nativeDrawLease') is False and h.get('rendererCreated') is False and h.get('commandsForwarded')==0 and h.get('saveTransport') is False and h.get('packSha256')==PACK and h.get('manifestSha256')==MANIFEST and v.get('active') is True and v.get('profile')==PROFILE and v.get('geometry')==GEOMETRY and v.get('model')==MODEL and v.get('saveMode')==MODE and v.get('actualMapCount')==2 and v.get('width')==197 and v.get('radius')==98 and v.get('hex') is False and v.get('exactFogBytes')==38809 and 0<v.get('currentCells',0)<=v.get('knownCells',0)<=38809 and v.get('actors',0)>0 and v.get('keeps',0)>0 and v.get('settlementRows',0)>0 and v.get('nativeDrawLease') is False and v.get('terrainPbrAdmitted') is False and v.get('rendererCreated') is False and v.get('nativeMutation') is False and v.get('public') is False and v.get('paused') is False and v.get('inputAllowed') is True and isinstance(v.get('tick'),int) and v['tick']>=0 and c.get('visible') is True and c.get('native_surface') is True and c.get('width',0)>0 and c.get('height',0)>0 and q.get('canvas_count')==1 and q.get('statusHidden') is True)
def trusted(q,x,y):
 t=q.get('touches',[])
 return len(t)==1 and t[0].get('trusted') is True and t[0].get('type')=='touch' and t[0].get('id')=='canvas' and abs(t[0].get('x',999)-x)<=1 and abs(t[0].get('y',999)-y)<=1
READ="""()=>{const n=window.ValleyCrownDuelReadback??null,h=window.ValleyCrownRenderBridge?.read()??null,c=document.querySelector('#canvas'),r=c?.getBoundingClientRect(),s=c?getComputedStyle(c):null;
return {native:n,host:h,touches:window.__duelAuditTouches??[],canvas_count:document.querySelectorAll('canvas').length,statusHidden:!document.querySelector('#status')||getComputedStyle(document.querySelector('#status')).display==='none',canvas:c?{visible:!c.hidden&&s.display!=='none'&&s.visibility==='visible'&&r.width>0&&r.height>0,native_surface:c instanceof HTMLCanvasElement&&c.isConnected,width:c.width,height:c.height,rect:[r.x,r.y,r.width,r.height]}:null,at:performance.now()}}"""
TITLE="""()=>{const n=window.ValleyCrownDuelReadback,c=document.querySelector('#canvas'),r=c.getBoundingClientRect();const buttons=n.buttons.map(b=>{const [x,y,w,h]=b.rect,k=[r.width/n.viewport[0],r.height/n.viewport[1]],p=[r.x+(x+w/2)*k[0],r.y+(y+h/2)*k[1]];return {...b,point:p,touch_css:[w*k[0],h*k[1]],unclipped:b.rect.every((v,i)=>v===b.clip[i]),hit:document.elementFromPoint(...p)===c}});return {native:n,buttons}}"""
def main():
 a=argparse.ArgumentParser();a.add_argument('stage',type=Path);a.add_argument('output',type=Path);a.add_argument('--chromium',default='/tmp/chromium');a=a.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 t0=time.monotonic();r={'schema':'vc-r48-private-duel-browser-smoke/1','scope':'one cloud desktop Chromium SwiftShader native canvas fresh-only 1v1 opening and ticks; no gameplay gesture, art/PBR, saves or hardware phone proof','pass':False,'native_pass':False,'visual_pass':False,'pack_requests':[],'pack_responses':[],'manifest_requests':[],'nonlocal_requests':[],'page_errors':[],'console_errors':[],'failed_requests':[],'runner_sha':sha(__file__)}
 def persist():
  f=a.output/'receipt.tmp';f.write_text(json.dumps(r,indent=2,ensure_ascii=False));f.replace(a.output/'receipt.json')
 persist()
 try:s=exact(a.stage);r['stage_sha']=STAGE
 except Exception as e:r['failure']=repr(e);persist();return 1
 class Handler(SimpleHTTPRequestHandler):
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=a.stage));threading.Thread(target=server.serve_forever,daemon=True).start()
 origin=f'http://127.0.0.1:{server.server_port}';r['origin']=origin
 pack_url=origin+'/'+s['pack']['path'];manifest_url=origin+'/duel-pilot-manifest-r48.json'
 def transfer():
  return r['pack_requests']==[[pack_url,'GET']] and r['pack_responses']==[[pack_url,200,str(BYTES)]] and len(r['manifest_requests'])==1 and r['manifest_requests'][0][:2]==[manifest_url,'GET'] and not r['nonlocal_requests']
 def run(page):
  page.on('pageerror',lambda e:r['page_errors'].append(str(e)[:500]))
  page.on('console',lambda e:r['console_errors'].append(e.text[:500]) if e.type=='error' and len(r['console_errors'])<40 else None)
  page.on('requestfailed',lambda q:r['failed_requests'].append([q.url,q.failure]))
  def request(q):
   if '.pck' in q.url:r['pack_requests'].append([q.url,q.method])
   if q.url==manifest_url:r['manifest_requests'].append([q.url,q.method,q.headers.get('cache-control')])
  def response(x):
   if '.pck' in x.url:r['pack_responses'].append([x.url,x.status,x.header_value('content-length')])
  page.on('request',request);page.on('response',response)
  def guard(x):
   if x.request.url.startswith(origin+'/'):x.continue_()
   else:r['nonlocal_requests'].append(x.request.url);x.abort()
  page.route('http**/*',guard)
  page.add_init_script("""window.__duelAuditTouches=[];addEventListener('pointerdown',e=>{window.__duelAuditTouches.push({id:e.target.id,trusted:e.isTrusted,type:e.pointerType,x:e.clientX,y:e.clientY,at:performance.now()});},true)""")
  page.goto(origin+'/'+ROUTE,wait_until='domcontentloaded',timeout=60000)
  page.wait_for_function("()=>{const n=window.ValleyCrownDuelReadback;return n?.title&&n.buttons?.length===1&&!n.transition}",timeout=90000,polling=500)
  title=page.evaluate(TITLE);r['title']=title;persist();n=title['native'];b=title['buttons'][0]
  req(n.get('schema')==SCHEMA and n.get('save_mode')==MODE and n.get('active') is False and b.get('name')=='NewCrossroadsDuelTwo' and b.get('enabled') is True and b['unclipped'] and b['hit'] and min(b['touch_css'])>=44,'wrong or obscured native 1v1 button')
  x,y=b['point'];r['one_new_touch_attempted']=True;persist();page.touchscreen.tap(x,y)
  page.wait_for_function("()=>{const n=window.ValleyCrownDuelReadback;return n?.active&&n.model_bound&&n.seats===2&&n.keep_nodes===2&&n.fog_size===38809&&n.tick>=1&&!n.transition}",timeout=120000,polling=500)
  page.wait_for_function("()=>{const h=window.ValleyCrownRenderBridge?.read();return h?.latest?.active&&h.latest.exactFogBytes===38809&&!h.fault}",timeout=25000,polling=500)
  q=page.evaluate(READ);r['first']=q;persist()
  req(native(q) and trusted(q,x,y) and transfer(),'native identity, trusted actual touch or exact transfer HOLD')
  start=q['native']['tick'];seq=q['host']['latest']['sequence'];session=q['host']['latest']['session']
  page.wait_for_function("([tick,seq])=>window.ValleyCrownDuelReadback?.tick>=tick+2&&window.ValleyCrownRenderBridge?.read()?.latest?.sequence>seq",arg=[start,seq],timeout=25000,polling=500)
  before=page.evaluate(READ);r['before']=before;persist()
  req(native(before) and trusted(before,x,y) and before['host']['latest']['session']==session and before['host']['latest']['tick']>=q['host']['latest']['tick'] and before['native']['tick']>=start+2,'same actual progressing battle')
  r['native_pass']=True;persist()
  # Exactly one real browser framebuffer PNG; no generated/patched pixels.
  ss=page.context.new_cdp_session(page)
  async def cap():return await asyncio.wait_for(ss._impl_obj.send(method='Page.captureScreenshot',params={'format':'png','fromSurface':True,'captureBeyondViewport':False}),15)
  png=base64.b64decode(ss._sync(cap())['data'],validate=True)
  req(png[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',png[16:24])==(W,H),'actual PNG dimensions')
  raw=a.output/'actual-unqualified.png';raw.write_bytes(png)
  after=page.evaluate(READ);r['after']=after;r['raw_capture']={'path':raw.name,'sha256':sha(raw),'bytes':len(png),'size':[W,H]};persist()
  v0=before['host']['latest'];v1=(after.get('host') or {}).get('latest') or {}
  req(native(after) and trusted(after,x,y) and transfer() and v1.get('session')==session and v1.get('sequence',-1)>=v0['sequence'] and v1.get('tick',-1)>=v0['tick'] and after['native']['tick']>=before['native']['tick'] and after['canvas']['rect']==before['canvas']['rect'],'screenshot bracket not exact live native battle')
  from PIL import Image
  with Image.open(raw) as im:
   sample=im.convert('RGB').resize((64,32));req(len(set(sample.getdata()))>128,'blank/uniform native screenshot')
  final=a.output/'actual-r48-duel.png';raw.replace(final);r['actual_game_screenshot']={**r['raw_capture'],'path':final.name};r['visual_pass']=True;r['pass']=True;persist()
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r48-duel-browser-') as prof:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(prof,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':W,'height':H},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   try:run(page)
   except Exception as e:r['failure']=repr(e)
   finally:
    try:r['final_readback']=page.evaluate(READ)
    except Exception as e:r['final_readback_failed']=repr(e)
    persist();ctx.close()
 except Exception as e:r['outer_failure']=repr(e)
 finally:r['elapsed_seconds']=round(time.monotonic()-t0,3);persist();server.shutdown()
 print(json.dumps({k:r.get(k) for k in ['pass','native_pass','visual_pass','actual_game_screenshot','failure','outer_failure','elapsed_seconds']},ensure_ascii=False));return 0 if r['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
