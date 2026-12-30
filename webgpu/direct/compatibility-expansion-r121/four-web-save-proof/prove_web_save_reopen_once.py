#!/usr/bin/env python3
"""Future private native-only Web same-origin manual save/reopen proof. No browser actions executed by author."""
import argparse,base64,hashlib,json,os,pathlib,re,threading,time,zlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit

PREFIX='valley-crown.realm.session.four-r118-private.v1.'
SIZE=(960,540)
MAX_RAW=8*1024*1024
MAX_TIME=600
def digest(b): return hashlib.sha256(b).hexdigest()
def sha_text(s): return digest(s.encode())
def sha(p): 
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
READ="""name=>{const n=window.ValleyCrownSpacingReadback,c=document.getElementById('canvas'),b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {native:n,host:window[name]?.(),canvas:c?{rect:[b.x,b.y,b.width,b.height],backing:[c.width,c.height],opacity:s.opacity,visibility:s.visibility,display:s.display,pointer:s.pointerEvents,connected:c.isConnected,dpr:devicePixelRatio}:null,ageMs:n?performance.now()-n.actual_art_browser_published_ms:null,events:window.__r121VerifiedTouches??[],overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller};}"""
PASSIVE="""{window.__r121VerifiedTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const c=document.getElementById('canvas');window.__r121VerifiedTouches.push({type,isTrusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id||'',x:e.clientX,y:e.clientY,hit:document.elementFromPoint(e.clientX,e.clientY)===c,ms:performance.now()});},{capture:true,passive:true});}"""
STORAGE="""p=>{const entries={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k?.startsWith(p))entries[k.slice(p.length)]=localStorage.getItem(k);}return entries;}"""
def independently_check(stored):
 need(isinstance(stored,str) and 0<len(stored)<=MAX_RAW*2,'bounded actual stored bytes')
 m=json.loads(stored);need(set(m)=={'format','bytes','sha256','packed_sha256','z'} and m['format']=='valley-crown-slot-zlib-v1','exact storage transport')
 n=m['bytes'];need(type(n) is int and 0<n<=MAX_RAW,'bounded declared raw size')
 zipbytes=base64.b64decode(m['z'],validate=True)
 need(0<len(zipbytes)<=MAX_RAW and base64.b64encode(zipbytes).decode()==m['z'] and sha_text(zipbytes.hex())==m['packed_sha256'],'actual packed checksum and canonical base64')
 dec=zlib.decompressobj();raw=dec.decompress(zipbytes,MAX_RAW+1)
 need(dec.eof and not dec.unconsumed_tail and not dec.unused_data and len(raw)==n and digest(raw)==m['sha256'],'actual bounded decompressed view checksum')
 view=json.loads(raw);need(view['format']=='valley-crown-four-r118-view-v1' and sha_text(view['body'])==view['sha256'],'exact R118 view checksum')
 body=json.loads(view['body']);need(set(body)=={'session','explored','current','memory'},'exact full view body')
 sess=json.loads(body['session']);need(sess['format']=='valley-crown-four-r110-native-session-v1' and sha_text(sess['body'])==sess['sha256'],'actual model and AI envelope')
 s=json.loads(sess['body']);need(s['seed']=='1' and s['kind']=='r51_four_timber_native_session_r110_v1','exact native session kind and seed')
 model=json.loads(s['model']);need(model['format']=='valley-crown-four-r106-model-checkpoint-v1' and sha_text(model['payload'])==model['sha256'],'exact native model envelope')
 typed=json.loads(model['payload']);need(typed[0]=='d','actual canonical typed map')
 ticks=[row[1] for row in typed[1:] if row[0]=='ticks'];need(len(ticks)==1 and ticks[0][0]=='i','actual model tick field')
 cur=bytes.fromhex(body['current']);exp=bytes.fromhex(body['explored'])
 need(len(cur)==len(exp)==257*257 and set(cur)<={0,255} and set(exp)<={0,128} and all(c==0 or e==128 for c,e in zip(cur,exp)),'actual mask shape')
 return {'stored_sha256':sha_text(stored),'view_sha256':digest(raw),'stored_bytes':len(stored.encode()),'view_bytes':n,'model_tick':int(ticks[0][1]),'current_cells':cur.count(255),'explored_cells':exp.count(128),'current_sha256':sha_text(body['current']),'explored_sha256':sha_text(body['explored'])}

def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path)
 ap.add_argument('--stage-sha',required=True);ap.add_argument('--stage-schema',required=True)
 ap.add_argument('--host-readback',required=True);ap.add_argument('--chromium',default='/tmp/chromium')
 a=ap.parse_args();st=a.stage.resolve();out=a.out.resolve();rp=st/'stage-receipt.json'
 need(re.fullmatch(r'ValleyCrownR[0-9]+NativeOnlyReadback',a.host_readback) is not None,'exact staged host reader name')
 need(sha(rp)==a.stage_sha,'exact private stage receipt')
 s=json.loads(rp.read_text());need(s['schema']==a.stage_schema and s['private'] and not s['public'] and s['native_only_private'],'private native-only stage')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'closed staged tree')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.resolve().is_relative_to(st) and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact staged file '+n)
 manifest=st/'native-only-manifest.json';m=json.loads(manifest.read_text())
 need(sha(manifest)==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native manifest')
 need(s['entry'] in files and m['pack']['path'] in files,'exact entry and pack')
 out.mkdir(exist_ok=False);profile=out/'isolated-profile';profile.mkdir()
 start=time.monotonic();deadline=start+MAX_TIME
 r={'schema':'vc-r121-four-actual-web-save-reopen/1','pass':False,'private':True,'public':False,'phone_verified':False,'continue_enabled':False,'actual_browser':False,'same_origin_reopened':False,'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'checkpoints':[],'actual_input':[],'source_errors':[],'page_errors':[],'network':[],'blocked_phase':None,'failure':None}
 def persist(): (out/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
 def remaining(cap=60000):
  avail=int((deadline-time.monotonic())*1000);need(avail>0,'bounded proof deadline')
  return min(cap,avail)
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**k):super().__init__(*x,directory=str(st),**k)
  def allowed(self):
   u=urlsplit(self.path);return not u.query and not u.fragment and not u.netloc and u.path.startswith('/') and u.path[1:] in files
  def do_GET(self):
   if not self.allowed():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.allowed():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 origin='http://127.0.0.1:'+str(server.server_port);url=origin+'/'+s['entry'];r['origin']=origin;persist()
 env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
 def launch(pw,phase):
  r['blocked_phase']=phase;persist()
  ctx=pw.chromium.launch_persistent_context(str(profile),executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--disk-cache-size=1048576'],viewport={'width':SIZE[0],'height':SIZE[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=remaining())
  page=ctx.pages[0] if ctx.pages else ctx.new_page()
  page.on('pageerror',lambda e:r['page_errors'].append(str(e)[:1000]))
  def console(msg):
   t=msg.text.lower()
   if any(k in t for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):r['source_errors'].append(msg.text[:1500])
  page.on('console',console)
  page.on('response',lambda res:r['network'].append({'phase':phase,'url':res.url,'status':res.status,'bytes':res.header_value('content-length')}))
  page.route('http**/*',lambda rt:rt.continue_() if rt.request.url.startswith(origin+'/') else rt.abort())
  page.add_init_script(PASSIVE);page.goto(url,wait_until='domcontentloaded',timeout=remaining())
  return ctx,page,ctx.new_cdp_session(page)
 def snapshot(page):return page.evaluate(READ,a.host_readback)
 def obs(q):return q['native']['r121_save_controls']
 def valid(q):
  if q.get('host') is None or q.get('native') is None or q.get('canvas') is None:return False
  n=q['native'];c=q['canvas'];o=n.get('r121_save_controls',{})
  return bool(q['host'].get('booted') and not n['transition'] and o.get('schema')=='vc-r121-four-native-save-readonly/1' and o.get('native_observation_only') and not o.get('continue_enabled') and q.get('ageMs') is not None and 0<=q['ageMs']<=3000 and c['rect']==[0,0,*SIZE] and c['backing']==list(SIZE) and c['connected'] and c['dpr']==1 and c['visibility']=='visible' and c['display']!='none' and float(c['opacity'])>0.99 and not q['overlay'] and not q['serviceWorker'])
 def wait(page,label,cond,cap=90000):
  r['blocked_phase']=label;persist();until=time.monotonic()+remaining(cap)/1000
  while time.monotonic()<until:
   if r['source_errors'] or r['page_errors']:raise ValueError('actual source/page error')
   q=snapshot(page)
   if valid(q) and cond(q):return q
   page.wait_for_timeout(500)
  raise TimeoutError(label)
 def control(q,role):
  return obs(q).get('controls',{}).get(role,{})
 def tap(page,cdp,q,row,label):
  need(valid(q) and row.get('enabled') and row.get('actual_pressed_connections')==1 and row['rect']==row['clip'],'actual current visible single callback '+label)
  x,y,w,h=row['rect'];cx,cy,cw,ch=q['canvas']['rect'];vw,vh=q['native']['viewport']
  need(w*cw/vw>=44 and h*ch/vh>=44,'actual minimum 44px touch '+label)
  pos=[cx+(x+w/2)*cw/vw,cy+(y+h/2)*ch/vh]
  need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",pos),'actual DOM canvas hit '+label)
  n=len(q['events']);r['checkpoints'].append({'attempt':label,'point':pos,'native_role':row['role'],'native_tick':obs(q).get('actual_tick')});persist()
  cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':pos[0],'y':pos[1],'id':0,'radiusX':3,'radiusY':3,'force':1}]})
  cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  q2=wait(page,label+'_trusted_input',lambda x:len(x['events'])>=n+2,cap=30000)
  events=q2['events'][n:n+2]
  need([x['type'] for x in events]==['pointerdown','pointerup'] and all(x['isTrusted'] and x['pointerType']=='touch' and x['hit'] and x['target']=='canvas' for x in events),'actual trusted pointer transport '+label)
  r['actual_input'].append({'action':label,'events':events});persist()
  return q2
 def screenshot(cdp,name):
  data=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True)
  need(data[:8]==b'\x89PNG\r\n\x1a\n','actual compositor screenshot')
  from PIL import Image
  f=out/name;f.write_bytes(data)
  with Image.open(f) as im:need(im.size==SIZE and im.format=='PNG','actual raster dimensions');im.verify()
  return {'path':name,'sha256':sha(f),'actual_compositor':True}
 try:
  with sync_playwright() as pw:
   ctx,page,cdp=launch(pw,'first_actual_browser')
   r['actual_browser']=True
   q=wait(page,'native_title',lambda q:obs(q)['actual_title'] and control(q,'new').get('enabled'),cap=120000)
   need(page.url==url and page.evaluate(STORAGE,PREFIX)=={},'fresh isolated new namespace')
   tap(page,cdp,q,control(q,'new'),'new_match')
   q=wait(page,'actual_native_live_tick',lambda q:obs(q)['actual_active'] and obs(q)['actual_tick']>=40 and control(q,'pause').get('enabled'),cap=150000)
   identity=obs(q)['actual_model_instance']
   tap(page,cdp,q,control(q,'pause'),'pause')
   q=wait(page,'actual_paused_same_model',lambda q:obs(q)['actual_active'] and obs(q)['actual_paused'] and obs(q)['actual_model_instance']==identity and not obs(q)['actual_legacy_save_present'] and control(q,'manual_save').get('enabled'))
   tick=obs(q)['actual_tick'];need(tick>=40,'actual progressed model')
   tap(page,cdp,q,control(q,'manual_save'),'manual_save')
   q=wait(page,'actual_verified_manual_save',lambda q:obs(q)['actual_paused'] and obs(q)['actual_model_instance']==identity and obs(q)['actual_last_ok'] and obs(q)['actual_last_tick']==tick and not obs(q)['actual_save_busy'],cap=90000)
   first=page.evaluate(STORAGE,PREFIX)
   need(len(first)==1 and re.fullmatch(r'[0-9a-f]{32}',next(iter(first))) is not None,'one actual create-new slot')
   id,stored=next(iter(first.items()));proof=independently_check(stored)
   need(proof['model_tick']==tick,'persisted native model exact paused tick')
   r['first_save']={**proof,'visible_prefix':id[:12],'native_tick':tick,'actual_namespace_count':1};r['save_screenshot']=screenshot(cdp,'actual-manual-save-paused.png');persist()
   # Complete actual browser close, same server/origin, same profile path.
   ctx.close();ctx=None
   ctx,page,cdp=launch(pw,'second_actual_browser_reopen')
   q=wait(page,'reopened_native_title',lambda q:obs(q)['actual_title'] and not obs(q)['actual_modal'] and control(q,'records').get('enabled'),cap=120000)
   need(page.url==url and page.evaluate(STORAGE,PREFIX)==first,'same exact stored bytes present after browser close/reopen')
   r['same_origin_reopened']=True
   tap(page,cdp,q,control(q,'records'),'open_saved_records')
   q=wait(page,'actual_single_visible_record',lambda q:obs(q)['actual_title'] and obs(q)['actual_modal'] and len(obs(q)['record_rows'])==1 and obs(q)['record_rows'][0]['visible_prefix']==id[:12])
   row=obs(q)['record_rows'][0];tap(page,cdp,q,row,'verify_saved_record')
   q=wait(page,'actual_native_record_verified_after_reopen',lambda q:obs(q)['actual_title'] and obs(q)['actual_modal'] and obs(q)['actual_verified_record'].get('actual_native_read_verified') and obs(q)['actual_verified_record'].get('actual_verified') and obs(q)['actual_verified_record'].get('visible_prefix')==id[:12] and obs(q)['actual_verified_record'].get('actual_tick')==tick and obs(q)['actual_verified_record'].get('actual_button_instance')==row['instance'],cap=90000)
   second=page.evaluate(STORAGE,PREFIX);need(second==first and independently_check(second[id])==proof,'identical actual stored digest and view after read-only verify')
   r['after_reopen']={**proof,'native_verification':obs(q)['actual_verified_record'],'actual_namespace_count':1,'same_exact_stored_bytes':True}
   r['reopened_record_screenshot']=screenshot(cdp,'actual-reopened-verified-record.png')
   pack_req=[x for x in r['network'] if x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes'])]
   need(len({x['phase'] for x in pack_req})==2 and not r['source_errors'] and not r['page_errors'],'actual exact pack transfer both browser sessions without source errors')
   ctx.close()
   r['pass']=True;r['blocked_phase']=None
 except Exception as exc:r['failure']=repr(exc)
 finally:server.shutdown();server.server_close()
 r['elapsed_seconds']=time.monotonic()-start;persist()
 print(json.dumps({'pass':r['pass'],'blocked_phase':r['blocked_phase'],'failure':r['failure']},indent=2))
 return 0 if r['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
