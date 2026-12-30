#!/usr/bin/env python3
"""Future private native-only Web same-origin manual save/reopen proof. No browser actions executed by author."""
import argparse,math,base64,hashlib,json,os,pathlib,re,threading,time,zlib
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
READ=r"""(a)=>{const n=window.ValleyCrownSpacingReadback,c=document.getElementById('canvas'),b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c),h=window[a.reader]?.(),f=h?.freshness,p=h?.native,l=p?.presentation_lease,t=p?.startup_transition,now=performance.now(),o=n?.r121_save_controls;
 const artAge=now-n?.actual_art_browser_published_ms,hostAge=now-f?.actualHostReceivedAtMs;
 const gates={booted:h?.booted===true,observer:o?.schema==='vc-r121-four-native-save-readonly/1'&&o?.native_observation_only===true&&o?.continue_enabled===false,artCurrent:Number.isFinite(artAge)&&artAge>=0&&artAge<=1500,transition:n?.transition===false,canvas:!!c?.isConnected&&b.x===0&&b.y===0&&b.width===960&&b.height===540&&c.width===960&&c.height===540&&devicePixelRatio===1&&s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)>.99&&s.pointerEvents!=='none',nativeOnly:!document.querySelector('main[data-actual-r53-spacing-three]')&&!navigator.serviceWorker?.controller};
 const title=o?.actual_title===true;
 if(title){gates.titleIdentity=n?.title===true&&n?.active===false;}
 else {Object.assign(gates,{active:o?.actual_active===true&&n?.active===true&&n?.model_bound===true&&n?.seats===4&&p?.active===true,hostCurrent:h?.nativeFresh===true&&f?.sameHostSnapshot===true&&Number.isFinite(hostAge)&&hostAge>=0&&hostAge<=1500&&f?.actualAgeBeforeCloneMs>=0&&f?.actualAgeBeforeCloneMs<=1500&&f?.actualAgeAfterCloneMs>=0&&f?.actualAgeAfterCloneMs<=1500,nativeAuthority:p?.schema==='vc-r83-four-watchdog-pulse-transition/1'&&l?.state==='native'&&l?.actual_viewport_disable_3d===false&&t?.state==='native'&&t?.native_changed_process===false,hostIdentity:f?.actualHostFrameSession===p?.session&&f?.actualHostFrameSequence===p?.sequence&&f?.actualHostFrameTick===p?.tick,artIdentity:n?.actual_art_session===p?.session&&n?.actual_art_model_instance===l?.offer?.model_instance&&o?.actual_model_instance===l?.offer?.model_instance&&n?.actual_art_tick===n?.tick&&o?.actual_tick===n?.tick,pauseState:o?.actual_paused===n?.paused&&o?.actual_paused===p?.paused&&(!o?.actual_paused||o?.actual_tick===p?.tick),currentProductScope:n?.native_command_route_trace?.actual_trace_profile==='vc-r137-root-passive-all-pointer/1'&&n?.native_environment?.ground_photo_response_profile==='vc-r130-authentic-biome-material-footprint/1'&&n?.r130_native_lighting?.actual_current_light_properties_bound===true&&n?.r126_native_render_quality?.explicit_private_mode===true&&n?.native_armored_spear_private?.private_enabled===true&&n?.native_armored_spear_private?.native_leather_semantic_source?.enabled===true,sameModel:!a.identity||(o?.actual_model_instance===a.identity[1]&&p?.session===a.identity[0])});}
 const current=Object.values(gates).every(Boolean),q={native:{viewport:n?.viewport,r121_save_controls:o,session:p?.session,tick:n?.tick},canvas:b?{rect:[b.x,b.y,b.width,b.height],backing:[c.width,c.height]}:null,events:window.__r142VerifiedTouches??[],gates,artAge,hostAge,actualCurrentSameTask:current};
 window.__r142SaveDiagnostic={gates,phase:a.phase,artAge,hostAge,title,actual_tick:o?.actual_tick,actual_save_busy:o?.actual_save_busy,actual_last_ok:o?.actual_last_ok,actual_error:o?.actual_error,actual_modal:o?.actual_modal,controls:Object.keys(o?.controls??{})};
 if(!current)return false;
 let pass=false,role=null,row=null;
 switch(a.phase){
 case 'native_title':pass=title&&!o.actual_modal;role='new';break;
 case 'actual_native_live_tick':pass=!title&&!o.actual_paused&&o.actual_tick>=40;role='pause';break;
 case 'actual_paused_same_model':pass=!title&&o.actual_paused&&!o.actual_legacy_save_present;role='manual_save';break;
 case 'actual_verified_manual_save':pass=!title&&o.actual_paused&&o.actual_last_ok&&o.actual_last_tick===a.tick&&o.actual_tick===a.tick&&!o.actual_save_busy;break;
 case 'reopened_native_title':pass=title&&!o.actual_modal;role='records';break;
 case 'actual_single_visible_record':pass=title&&o.actual_modal&&o.record_rows?.length===1&&o.record_rows[0].visible_prefix===a.prefix;row=o.record_rows?.[0];break;
 case 'actual_native_record_verified_after_reopen':{const v=o.actual_verified_record;pass=title&&o.actual_modal&&v?.actual_native_read_verified===true&&v?.actual_verified===true&&v.visible_prefix===a.prefix&&v.actual_tick===a.tick&&v.actual_button_instance===a.instance;break}
 }
 if(!pass)return false;
 if(role)row=o.controls?.[role];
 if(role||a.phase==='actual_single_visible_record'){
  if(!row?.enabled||row.actual_pressed_connections!==1||JSON.stringify(row.rect)!==JSON.stringify(row.clip))return false;
  const [x,y,w,h]=row.rect,[vw,vh]=n.viewport;if(![x,y,w,h,vw,vh].every(Number.isFinite)||vw<=0||vh<=0||w*b.width/vw<44||h*b.height/vh<44)return false;
  const point=[b.x+(x+w/2)*b.width/vw,b.y+(y+h/2)*b.height/vh];if(document.elementFromPoint(...point)!==c)return false;
  q.actualTarget={...row,point,actualDomHit:true};
 }
 // Clone only current compact observation and recheck timestamp within this task.
 const out=structuredClone(q),end=performance.now();if(end-n?.actual_art_browser_published_ms>1500||(!title&&end-f?.actualHostReceivedAtMs>1500))return false;
 return out;}"""
PASSIVE=r"""{window.__r142VerifiedTouches=[];window.__r142AllTouchEvents=[];for(const type of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel'])addEventListener(type,e=>{const c=document.getElementById('canvas'),isPointer=type.startsWith('pointer'),points=isPointer?[{x:e.clientX,y:e.clientY}]:Array.from(e.changedTouches??[],p=>({x:p.clientX,y:p.clientY}));const row={type,isTrusted:e.isTrusted,pointerType:isPointer?e.pointerType:'touch',target:e.target?.id||'',x:points[0]?.x??null,y:points[0]?.y??null,hit:points.length>0&&points.every(p=>document.elementFromPoint(p.x,p.y)===c),ms:performance.now()};window.__r142AllTouchEvents.push(row);if(type==='pointerdown'||type==='pointerup')window.__r142VerifiedTouches.push(row);},{capture:true,passive:true});}"""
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
 ap.add_argument('--host-readback',required=True);ap.add_argument('--source-receipt',type=pathlib.Path,required=True);ap.add_argument('--source-sha',required=True);ap.add_argument('--import-receipt',type=pathlib.Path,required=True);ap.add_argument('--import-sha',required=True);ap.add_argument('--export-receipt',type=pathlib.Path,required=True);ap.add_argument('--chromium',default='/tmp/chromium')
 a=ap.parse_args();st=a.stage.resolve();out=a.out.resolve();rp=st/'stage-receipt.json'
 need(a.host_readback=='ValleyCrownR142NativeOnlyReadback' and a.stage_schema=='vc-r142-native-only-stage-receipt/1','exact R142 staged reader/schema')
 need(sha(rp)==a.stage_sha and sha(a.source_receipt)==a.source_sha and sha(a.import_receipt)==a.import_sha,'exact private stage/source/import receipts')
 s=json.loads(rp.read_text());need(s['schema']==a.stage_schema and s['private'] and not s['public'] and s['native_only_private'] and s['entry']=='frontier-four-r142-native-playable-private.html','exact private native-only R142 stage')
 source=json.loads(a.source_receipt.read_text());imp=json.loads(a.import_receipt.read_text());ex=json.loads(a.export_receipt.read_text())
 need(sha(a.export_receipt)==s['actual_export_sha256'] and ex['schema']=='vc-r142-private-native-only-actual-export/1' and ex['actual_export'] and ex['native_only_private'] and not ex['public'] and ex['source_receipt_sha256']==a.source_sha and ex['actual_import_receipt_sha256']==a.import_sha and ex['pack_sha256']==s['pack_sha256'],'actual exact imported R142 pack export')
 need(imp['actual_import_exit']==0 and imp['godot_version']=='4.6.3.stable.official.7d41c59c4' and imp['source_receipt_sha256']==a.source_sha and not imp['public'] and not source['public'],'actual clean source importer')
 actual_files=a.import_receipt.parent/'actual-source-files.json';need(sha(actual_files)==imp['source_files_sha256'],'exact actual imported source file hashes')
 actual=json.loads(actual_files.read_text());overlay={'frontier_r51_spacing_view.gd':'f51e605b9544c6ef590ace058bd9e6616c2f900c7705aaae1962f962843e6e4d','frontier_r121_native_save_observer.gd':'d44e509394dbd10860f0970c75bd6d28430fe9fd812adf28e185d203aa24595d','frontier_r118_spacing_records_title.gd':'c334a2e439ff8c3202eadf4f11c33883ca7dee772db755f2254431f25d16c64c','frontier_r118_four_manual_slot.gd':'1e27bdd0a31823a4b7ebf55ac1b5215da696b0bb4e581d7b2ebee9424c9f024c'}
 need(all(actual.get(k)==v for k,v in overlay.items()),'exact R142 genuine save observer/unchanged R118 slot source')
 prior=pathlib.Path(__file__).resolve().parent.parent/'vc-r139-four-stable-command-armored-private-source/actual-source-files.json'
 need(sha(prior)=='0c05aa373a1f22ee743bd129c3565944211b3a779ac8ccb22f8c96f476f09097','exact R139 inherited source manifest')
 baseline=json.loads(prior.read_text());expected={**baseline,**overlay}
 need(set(actual)-set(expected)=={'frontier_r121_native_save_observer.gd.uid'} and all(actual.get(k)==v for k,v in expected.items()),'exact 3-file observer-only additive source on R139')

 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'closed staged tree')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.resolve().is_relative_to(st) and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact staged file '+n)
 manifest=st/'native-only-manifest.json';m=json.loads(manifest.read_text())
 need(sha(manifest)==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'] and m['schema']=='vc-r142-private-native-only-stage/1','exact native manifest')
 need(s['entry'] in files and m['pack']['path'] in files,'exact entry and pack')
 pilot_args=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot']
 boot=st/'runtime/native-only-boot.mjs';text=boot.read_text()
 need(m.get('private_user_args')==pilot_args and text.count("JSON.stringify(m.private_user_args)===JSON.stringify(['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot'])")==1 and text.count("args:['--main-pack',p.path,'--',...m.private_user_args]")==1,'actual exact hash-bound private R142 boot arguments')
 out.mkdir(exist_ok=False);profile=out/'isolated-profile';profile.mkdir()
 start=time.monotonic();deadline=start+MAX_TIME
 r={'schema':'vc-r142-four-actual-web-save-reopen/1','pass':False,'private':True,'public':False,'phone_verified':False,'continue_enabled':False,'actual_browser':False,'actual_browser_run':False,'source_sha256':a.source_sha,'actual_import_sha256':a.import_sha,'actual_export_sha256':s['actual_export_sha256'],'no_restore_or_continue_claim':True,'same_origin_reopened':False,'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'checkpoints':[],'actual_input':[],'source_errors':[],'page_errors':[],'network':[],'blocked_phase':None,'failure':None}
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
 def obs(q):return q['native']['r121_save_controls']
 def wait(page,label,cap=90000,**data):
  r['blocked_phase']=label;persist()
  args={'reader':a.host_readback,'phase':label,**data}
  try:
   h=page.wait_for_function(READ,arg=args,timeout=remaining(cap),polling=700);q=h.json_value()
   need(q['actualCurrentSameTask'] and all(q['gates'].values()) and not r['source_errors'] and not r['page_errors'],'actual strict same-task native GUI')
   r['checkpoints'].append({'phase':label,'native_tick':q['native']['tick'],'art_age_ms':q['artAge'],'host_age_ms':q['hostAge'],'gates':q['gates'],'actual_target':q.get('actualTarget')});persist()
   return q
  except Exception:
   try:r['last_failed_witness']=page.evaluate('()=>window.__r142SaveDiagnostic??null')
   except Exception:pass
   persist();raise
 used=set()
 def tap(page,cdp,q,label):
  need(label not in used and q['actualCurrentSameTask'] and all(q['gates'].values()),'one current physical action '+label);used.add(label)
  row=q['actualTarget'];pos=row['point'];n=len(q['events'])
  transport={'action':label,'point':pos,'actual_target':row,'attempted':True,'cdp_acks':[],'delivery_observed':False}
  r['actual_input'].append(transport);persist()
  start=time.monotonic_ns()
  cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':pos[0],'y':pos[1],'id':0,'radiusX':1,'radiusY':1,'force':1}]})
  transport['cdp_acks'].append({'type':'touchStart','elapsed_ms':(time.monotonic_ns()-start)/1e6});persist()
  cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  transport['cdp_acks'].append({'type':'touchEnd','elapsed_ms':(time.monotonic_ns()-start)/1e6});persist()
  try:
   h=page.wait_for_function("(before)=>{const p=window.__r142VerifiedTouches??[];return p.length>=before+2?p.slice(before):false;}",arg=n,timeout=remaining(15000),polling=250);events=h.json_value()
  except Exception:
   try:events=page.evaluate("(before)=>(window.__r142VerifiedTouches??[]).slice(before)",n)
   except Exception:events=[]
  transport['events']=events;transport['delivery_observed']=len(events)==2 and [x['type'] for x in events]==['pointerdown','pointerup'] and all(x['isTrusted'] and x['pointerType']=='touch' and x['hit'] and x['target']=='canvas' and math.hypot(x['x']-pos[0],x['y']-pos[1])<=2 for x in events);persist()
  need(transport['delivery_observed'],'actual trusted native canvas transport '+label)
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
   r['actual_browser']=True;r['actual_browser_run']=True
   need(page.url==url and page.evaluate(STORAGE,PREFIX)=={},'fresh isolated new namespace')
   q=wait(page,'native_title',cap=120000)
   tap(page,cdp,q,'new_match')
   q=wait(page,'actual_native_live_tick',cap=150000)
   identity=[q['native']['session'],obs(q)['actual_model_instance']]
   tap(page,cdp,q,'pause')
   q=wait(page,'actual_paused_same_model',identity=identity)
   tick=obs(q)['actual_tick'];need(tick>=40,'actual progressed model')
   tap(page,cdp,q,'manual_save')
   q=wait(page,'actual_verified_manual_save',identity=identity,tick=tick)
   first=page.evaluate(STORAGE,PREFIX)
   need(len(first)==1 and re.fullmatch(r'[0-9a-f]{32}',next(iter(first))) is not None,'one actual create-new slot')
   id,stored=next(iter(first.items()));proof=independently_check(stored)
   need(proof['model_tick']==tick,'persisted native model exact paused tick')
   r['first_save']={**proof,'visible_prefix':id[:12],'native_tick':tick,'actual_namespace_count':1};persist()
   # Entire isolated browser context closes; same real profile and origin reopen.
   ctx.close();ctx=None
   ctx,page,cdp=launch(pw,'second_actual_browser_reopen')
   need(page.url==url and page.evaluate(STORAGE,PREFIX)==first,'same exact stored bytes present after browser close/reopen')
   q=wait(page,'reopened_native_title',cap=120000)
   r['same_origin_reopened']=True
   tap(page,cdp,q,'open_saved_records')
   q=wait(page,'actual_single_visible_record',prefix=id[:12]);row=q['actualTarget']
   tap(page,cdp,q,'verify_saved_record')
   q=wait(page,'actual_native_record_verified_after_reopen',prefix=id[:12],tick=tick,instance=row['instance'])
   second=page.evaluate(STORAGE,PREFIX);need(second==first and independently_check(second[id])==proof,'identical actual stored digest and view after read-only verify')
   r['after_reopen']={**proof,'native_verification':obs(q)['actual_verified_record'],'actual_namespace_count':1,'same_exact_stored_bytes':True};persist()
   # Evidence is already complete for persistence. A screenshot is optional
   # and only of the genuine currently verified native records modal.
   if deadline-time.monotonic()>25:
    try:r['reopened_record_screenshot']=screenshot(cdp,'actual-reopened-verified-record.png')
    except Exception as err:r['actual_screenshot_hold']=repr(err)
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
