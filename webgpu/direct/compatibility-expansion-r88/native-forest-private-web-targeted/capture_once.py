#!/usr/bin/env python3
"""One future native-only Chromium visual witness. No Three overlay, no retry."""
import argparse,json,hashlib,pathlib,os,struct,tempfile,threading,time,re,math
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def one(rows,id):
 q=[a for a in rows if a['id']==id];need(len(q)==1,'exact current stock row');return q[0]
def canvas(q):
 c=q['nativeCanvas'];return {'rect':c['rect'],'width':c['width'],'height':c['height'],'visibility':c['visibility'],'display':c['display'],'connected':c['connected']}
def witness(q):
 n=q['readback']['native'];t=q['title'];return {'native_session':n['session'],'native_model_instance':n['presentation_lease']['offer']['model_instance'],'sequence':n['sequence'],'tick':n['tick'],'view':n['view'],'stocks':n['stocks'],'stock_art_current':n['stock_art_current'],'native_canvas':q['nativeCanvas'],'native_environment':t['native_environment'],'native_tactical_camera':t['native_tactical_camera'],'actual_readback_only':True}
def acheck(p,expected,id):
 need(sha(p)==expected,'exact R87 A actual browser receipt')
 a=json.loads(p.read_text());r=a['forest_ab_A'];f=p.parent/r['screenshot_path']
 need(a['actual_browser_run'] and not a['public'] and not a['deployment'] and a['native_pass'] and len(a['stage_sha256'])==len(a['pack_sha256'])==64,'actual canonical A native browser')
 s=[x for x in a['screenshots'] if x['path']==f.name];need(len(s)==1 and s[0]['qualified'] and s[0]['actual_browser_pixels'] and sha(f)==s[0]['sha256']==r['screenshot_sha256'] and Image.open(f).size==(960,540),'actual exact A screenshot')
 need(r['same_session_model'] and r['same_actual_camera_and_native_canvas'],'actual A native model/camera/canvas bracket')
 prev,after=r['actual_before'],r['actual_after']
 for w in (prev,after):
  e=w['native_environment'];need(not e['native_authored_forest_admitted'] and e['actual_active_grove_count']==0 and one(e['actual_prior_native_photo_groves'],id)['actual_existing_native_photo_mesh'],'A actual old dense grove')
  x=one(w['stocks'],id);y=one(w['stock_art_current']['rows'],id)
  need(x['kind']==1 and x['left']>0 and x['owner']==0 and x['world']==y['world'] and x['cell']==y['cell'] and x['left']==y['left'] and y['cells'],'A genuine complete current grove')
 need(one(prev['stocks'],id)==one(after['stocks'],id) and one(prev['stock_art_current']['rows'],id)==one(after['stock_art_current']['rows'],id),'A exact target current stock and full mask unchanged')
 need(one(prev['native_environment']['actual_prior_native_photo_groves'],id)==one(after['native_environment']['actual_prior_native_photo_groves'],id),'A exact target visual identity unchanged')
 return a,r,prev
def bcheck(q,id):
 n=q['readback']['native'];r=q['readback'];t=q['title'];c=q['nativeCanvas'];l=n['presentation_lease'];e=t['native_environment']
 need(r['booted'] and r['nativeFresh'] and n['active'] and l['state']=='native' and not l['actual_viewport_disable_3d'] and n['startup_transition']['state']=='native' and c['connected'] and c['visibility']=='visible' and c['display']!='none' and not q['overlay'] and not q['serviceWorker'],'actual native-only canvas')
 need(not e['native_authored_forest_admitted'] and e['native_authored_forest_pilot_enabled'] and e['actual_leaf_mip_textures_bound'] and one(e['actual_current_groves'],id)['species']==['spruce','spruce','beech'],'actual authored current grove bound')
 x=one(n['stocks'],id);y=one(n['stock_art_current']['rows'],id)
 need(x['kind']==1 and x['owner']==0 and x['left']>0 and x['world']==y['world'] and x['cell']==y['cell'] and x['left']==y['left'] and y['cells'],'actual complete current native finite wood')
 return witness(q)
def static(w,id):return w['view'],{k:w['native_canvas'][k] for k in ['rect','width','height','visibility','display','connected']},one(w['stocks'],id),one(w['stock_art_current']['rows'],id)
READ="""()=>{const r=window.ValleyCrownR88NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,touches:window.__nativeOnlyTouches??[]};}"""
PASSIVE="""window.__nativeOnlyTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>window.__nativeOnlyTouches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,target:e.target?.id||''}),{capture:true,passive:true})"""
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--stage-sha',required=True);p.add_argument('--a-receipt',type=pathlib.Path,required=True);p.add_argument('--a-sha',required=True);p.add_argument('--stock',type=int,default=1);p.add_argument('--chromium',default='/tmp/chromium');a=p.parse_args()
 A,ar,aw=acheck(a.a_receipt,a.a_sha,a.stock)
 st=a.stage.resolve();r=st/'stage-receipt.json';need(sha(r)==a.stage_sha,'exact B stage receipt');s=json.loads(r.read_text());need(s['schema']=='vc-r88-native-only-stage-receipt/1' and s['private'] and not s['public'] and not s['quality_admitted'] and s['pack_sha256']!=A['pack_sha256'],'distinct private B')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=r},'exact B stage closure')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'],'exact manifest pack')
 a.out.mkdir(exist_ok=False)
 result={'schema':'vc-r88-private-actual-native-only-forest-browser-proof/1','actual_browser_run':True,'public':False,'deployment':False,'quality_admitted':False,'phone_performance_verified':False,'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'A_receipt_sha256':a.a_sha,'actual_native_capture':False,'exact_same_camera_current_stock':False,'comparison_scope':'exact target grove only, no identical global stock/tick/actors claim','A_global_current_stock_equal':ar['actual_current_stock_art_before_after_equal'],'failure':None,'requests':[],'responses':[],'page_errors':[]}
 def persist():save(a.out/'receipt.json',result)
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**k):super().__init__(*x,directory=str(st),**k)
  def ok(self):
   u=urlsplit(self.path);return not u.query and not u.fragment and not u.netloc and u.path.startswith('/') and u.path[1:] in files
  def do_GET(self):
   if not self.ok():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.ok():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port)
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r88-native-visual-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':960,'height':540},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]));page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}));page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=60000)
   page.wait_for_function("()=>{const r=window.ValleyCrownR88NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=100000,polling=400)
   q=page.evaluate(READ);n=q['title'];b=n['buttons'][0];c=q['nativeCanvas']['rect'];vw,vh=n['viewport'];x,y,w,h=b['rect']
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native title New')
   at=[c[0]+(x+w/2)*c[2]/vw,c[1]+(y+h/2)*c[3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",at),'real canvas touch target');page.touchscreen.tap(*at)
   page.wait_for_function("target=>{const r=window.ValleyCrownR88NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const row=r?.native?.stocks?.find(x=>x.id===target.id);return r?.booted&&r.nativeFresh&&r.native?.active&&n?.active&&n.native_environment?.actual_current_groves?.some(x=>x.id===target.id)&&n.native_environment.actual_leaf_mip_textures_bound&&row?.left===target.left}",arg={'id':a.stock,'left':one(aw['stocks'],a.stock)['left']},timeout=90000,polling=400)
   pre=page.evaluate(READ);w0=bcheck(pre,a.stock);need(any(x['trusted'] and x['pointerType']=='touch' and x['type']=='pointerdown' and x['target']=='canvas' for x in pre['touches']),'native trusted physical title touch')
   result['trusted_start']=pre['touches']
   # Exactly one genuine screenshot. Camera mismatch is retained but not an A/B.
   img=a.out/'actual-native-forest-B.png';page.screenshot(path=str(img),timeout=12000);need(Image.open(img).size==(960,540),'actual native screenshot raster')
   result['actual_native_capture']=True;result['actual_B_screenshot']={'path':img.name,'sha256':sha(img),'actual_browser_pixels':True,'raster':[960,540]};result['raw_before_capture_q']=pre;persist()
   post=page.evaluate(READ);result['raw_after_capture_q']=post;persist();w1=bcheck(post,a.stock)
   result['forest_ab_B']={'screenshot_path':img.name,'screenshot_sha256':sha(img),'actual_before':w0,'actual_after':w1,'same_session_model':(w0['native_session'],w0['native_model_instance'])==(w1['native_session'],w1['native_model_instance']),'same_actual_camera_and_native_canvas':w0['view']==w1['view'] and w0['native_canvas']==w1['native_canvas'],'actual_current_stock_art_before_after_equal':w0['stock_art_current']==w1['stock_art_current'],'scope':'real native-only browser pixels, current stock and projection readback'}
   result['exact_same_camera_current_stock']=result['forest_ab_B']['same_session_model'] and static(w0,a.stock)==static(w1,a.stock)==static(aw,a.stock) and one(w0['native_environment']['actual_current_groves'],a.stock)==one(w1['native_environment']['actual_current_groves'],a.stock)
   result['raw_before_capture_q']=pre;result['raw_after_capture_q']=post
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'] and not result['page_errors'],'actual pack delivery and clean page')
   if not result['exact_same_camera_current_stock']:result['failure']='matched A/B camera/current stock HOLD; genuine B screenshot retained'
   persist();ctx.close()
 except Exception as e:result['failure']=repr(e);persist()
 finally:server.shutdown();server.server_close()
 persist();print(json.dumps({k:result[k] for k in ['actual_native_capture','exact_same_camera_current_stock','failure']},indent=2));return 0 if result['actual_native_capture'] and result['exact_same_camera_current_stock'] and result['failure'] is None else 1
if __name__=='__main__':raise SystemExit(main())
