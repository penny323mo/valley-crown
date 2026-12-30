#!/usr/bin/env python3
"""One real native title tap and one direct CDP compositor capture. No retries or input experiment."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math,base64
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
OLD_R100_RECEIPT='8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd'
OLD_R100_QUALITY_HOLD='f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def one(rows,id):
 q=[r for r in rows if r.get('id')==id];need(len(q)==1,'actual unique actor');return q[0]
READ="""()=>{const r=window.ValleyCrownR105NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,touches:window.__nativeOnlyTouches??[]};}"""
PASSIVE="""window.__nativeOnlyTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const p=window.ValleyCrownR90FourNativeAim??null,q=window.ValleyCrownR105NativeScope?.()??null,c=document.getElementById('canvas');const t=performance.now();window.__nativeOnlyTouches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,target:e.target?.id||'',browserMs:t,actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:q,actualDomHit:document.elementFromPoint(e.clientX,e.clientY)===c})},{capture:true,passive:true})"""
def native(q):
 r=q['readback'];n=r['native'];t=q['title'];c=q['nativeCanvas'];l=n['presentation_lease']
 need(r['booted'] and r['nativeFresh'] and n['active'] and n['schema']=='vc-r83-four-watchdog-pulse-transition/1' and l['state']=='native' and not l['actual_viewport_disable_3d'] and n['startup_transition']['state']=='native' and not n['startup_transition'].get('native_changed_process') and t['active'] and t['seats']==4 and t['model_bound'] and c['connected'] and c['visibility']=='visible' and c['display']!='none' and not q['overlay'] and not q['serviceWorker'],'actual fresh visible native only')
 return n
def art(q):
 n=native(q);t=q['title'];e=t['native_environment'];h=t['native_hd'];c=t['native_organic_courtyard'];g=t['native_detailed_keep'];arch=t['native_architecture_hd'];lead=t['native_lead_roof'];civic=t['native_private_civic'];cam=t['native_tactical_camera'];hud=t['native_hud']
 need(not e['native_authored_forest_admitted'] and e['native_authored_forest_pilot_enabled'] and e['authored_forest_profile']=='vc-r101-native-lush-overlapping-woodland/1' and e['actual_active_grove_count']==2 and e['actual_leaf_mip_textures_bound'] and e['actual_leaf_source_dimensions']=={'spruce':1024,'beech':512},'actual native private mature woodland pilot, explicitly not public forest admission')
 groves=e['actual_current_groves']
 need({g['id'] for g in groves}=={1,4} and all(g['triangles']==37114 and g['surface_count']==6 and g['trees']==5 and g['species']==['beech','beech','beech','beech','spruce'] and g['source_color_grade_alpha_preserved'] for g in groves),'actual two existing current authored mixed groves')
 need(e['ground_composition_profile']=='vc-r98-coherent-native-landscape/1' and e['ground_boundary_profile']=='vc-r101-continuous-broad-legal-decor/1','actual native continuous landscape boundary material')
 need(e['ground_material_profile']=='vc-r95-original-photo-relief-2k/1' and e['normal_source_pixels']==[2048,2048] and e['normal_source_sha256']==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'],'actual two original 2K ground normals bound')
 need(civic['schema']=='vc-r102-private-native-civic-preview/1' and civic['actual_view_active'] and civic['private_preview_only'] and not civic['release_qualified'] and civic['actual_group_triangles']==32246 and civic['native_query_retained'] and civic['old_castle_art_hidden_only'],'actual native private hall/tower compound, exact original query retained')
 need(civic['source_asset_shas']=={'hall':'de6b1816a8d3fef08d70024cc4421477087337203a67b8be4fc842ff8730d17b','tower':'6ec2e9661d907e3c1a157b566c1862fa397c2eff1511e185ae03c75cfb9335fc'},'actual authored private hall and tower exact source')
 expected={('hall','body_daub'):('daub',1168),('hall','body_dressed'):('dressed',2048),('hall','body_oak'):('oak',7932),('hall','body_plank'):('plank',4028),('hall','body_shingle'):('shingle',1012),('hall','body_stone'):('stone',1244),('hall','body_wood'):('wood',1628),('hall','door_wood'):('wood',20),('tower','body_dressed'):('dressed',3840),('tower','body_slate'):('slate',1106),('tower','body_stone'):('stone',2588),('tower','body_wood'):('wood',96),('tower','door_L_wood'):('wood',44),('tower','door_R_wood'):('wood',44)}
 material_rows=civic['actual_material_rows']
 need(len(material_rows)==len(expected) and {(r['component'],r['node']):(r['role'],r['triangles']) for r in material_rows}==expected,'actual 14 semantic native material rows in 25-mesh group')
 need(all(r['actual_diffuse_pixels']==2048 and [r['actual_normal_pixels'],r['actual_arm_pixels']]==([0,0] if r['role']=='shingle' else [1024,1024]) and .055<=r['uv_scale']<=1.4 and bool(r['actual_texture_resource']) for r in material_rows),'actual 2K diffuse, honest shingle color-only and other 1K auxiliaries')
 need(not g['actual_visible_detail'] and g['retained_query_and_art_provenance'] and not arch['current_onscreen_castle_roles'] and not lead['actual_bound'] and lead['retained_castle_material_provenance'],'old castle/lead explicitly invisible provenance, never current artwork')
 need(h['native_ground_actual_bound'] and h['ground_source_pixels']==[2048,2048],'actual current native original HD ground')
 rows=c['actual_current_retired_paving'];need(any(x['seat']==0 and x['actual_legacy_square_hidden'] and x['actual_original_query_body_retained'] and x['actual_occupied_cells']==81 and x['actual_ground_source_pixels']==[2048,2048] for x in rows),'actual native organic courtyard')
 need(cam['applied'] and cam['basis_unchanged'] and cam['input_projection_unchanged'] and cam['new_size']<cam['old_size'],'actual closer camera')
 need(hud['actual_mounted'] and not hud['actual_geometry_hold'] and hud['actual_native_command_identity_retained'],'actual native command UI')
 return {'native_environment':e,'native_hd':h,'native_organic_courtyard':c,'native_private_civic':civic,'native_detailed_keep_inactive':g,'native_architecture_hd_inactive':arch,'native_lead_roof_inactive':lead,'native_tactical_camera':cam,'native_hud':hud,'native_worker_detail':t.get('native_worker_detail')}
def identity(n):return [n['session'],n['presentation_lease']['offer']['model_instance']]
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--stage-sha',required=True);p.add_argument('--chromium',default='/tmp/chromium');a=p.parse_args()
 st=a.stage.resolve();rp=st/'stage-receipt.json';need(sha(rp)==a.stage_sha,'exact stage receipt');s=json.loads(rp.read_text());need(s['schema']=='vc-r105-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'],'exact private native route')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'exact closed stage')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact served file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native pack manifest')
 a.out.mkdir(exist_ok=False)
 result={'schema':'vc-r105-actual-native-only-playable-browser-proof/1','actual_browser_run':True,'public':False,'deployment':False,'phone_performance_verified':False,'forest_public_quality_admitted':False,'optional_worker_touch_requested':False,'civic_public_quality_admitted':False,'cdp_capture_attempted':False,'console_errors':[],'shader_errors':[],'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'native_opening_pass':False,'actual_native_capture':False,'trusted_native_worker_selected':False,'actual_native_down_up_trace':False,'actual_paid_or_move_browser_verified':False,'failure':None,'requests':[],'responses':[],'page_errors':[]}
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
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r105-native-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':960,'height':540},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]));page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}));page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader']):result['shader_errors'].append(t[:1500])
   page.on('console',console)
   cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=60000)
   page.wait_for_function("()=>{const r=window.ValleyCrownR105NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=100000,polling=400)
   q=page.evaluate(READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas']['rect'];vw,vh=t['viewport'];x,y,w,h=b['rect']
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native title New')
   xy=[c[0]+(x+w/2)*c[2]/vw,c[1]+(y+h/2)*c[3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual native title touch target')
   page.touchscreen.tap(*xy)
   page.wait_for_function("()=>{const r=window.ValleyCrownR105NativeScope?.(),n=window.ValleyCrownSpacingReadback;return r?.fresh&&r.active&&r.lease==='native'&&r.transition==='native'&&n?.active&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&n.native_environment?.native_authored_forest_pilot_enabled&&!n.native_environment?.native_authored_forest_admitted&&n.native_environment?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&n.native_environment?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&n.native_environment?.actual_leaf_mip_textures_bound&&[1,4].every(id=>n.native_environment?.actual_current_groves?.some(g=>g.id===id&&g.triangles===37114&&g.surface_count===6&&g.trees===5))&&n.native_private_civic?.actual_view_active&&n.native_private_civic?.actual_group_triangles===32246&&n.native_private_civic?.native_query_retained&&n.native_private_civic?.actual_material_rows?.length===14&&n.tick>=40&&n.native_environment?.ground_material_profile==='vc-r95-original-photo-relief-2k/1'&&n.native_environment?.normal_source_pixels?.[0]===2048&&n.native_environment?.normal_source_pixels?.[1]===2048&&!n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.retained_query_and_art_provenance&&!n.native_lead_roof?.actual_bound}",timeout=90000,polling=400)
   op=page.evaluate(READ);n0=native(op);i0=identity(n0);result['actual_native_art']=art(op);result['native_opening_pass']=True
   physical=op['nativeCanvas'];need(physical['rect']==[0,0,960,540] and [physical['width'],physical['height']]==[960,540] and physical['reportedDevicePixelRatio']==1 and physical['effectiveBackingDpr']==[1,1],'actual native backing and CSS both 960x540, DPR1')
   result['actual_native_resolution']=physical
   result['opening_native_identity']=i0;result['opening_tick']=n0['tick'];result['trusted_title_start']=op['touches']
   need(len(op['touches'])==2 and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' for z in op['touches']),'one actual trusted title touch pair')
   result['opening_native_readback']=op;persist()
   # One genuine opening battlefield screenshot before input experiment.
   # Preserve useful visible product evidence even if the native action HOLDs.
   need(not result['shader_errors'],'no actual browser shader compile errors before raster')
   img=a.out/'actual-r105-native-civic-gameplay-battle.png'
   result['cdp_capture_attempted']=True;result['screenshot_pre_q']=op;persist()
   start_ns=time.monotonic_ns()
   # Actual compositor, no Playwright Page.screenshot/font wait, no retry.
   captured=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})
   end_ns=time.monotonic_ns()
   raw=base64.b64decode(captured['data'],validate=True);need(raw.startswith(b'\x89PNG\r\n\x1a\n'),'actual CDP PNG bytes')
   img.write_bytes(raw)
   with Image.open(img) as image:need(image.format=='PNG' and image.size==(960,540),'actual native compositor 960x540 raster');image.verify()
   result['actual_native_capture']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'actual_browser_pixels':True,'qualified':False,'raster':[960,540],'capture_method':'CDP Page.captureScreenshot fromSurface true','capture_monotonic_start_ns':str(start_ns),'capture_monotonic_end_ns':str(end_ns),'capture_duration_ms':(end_ns-start_ns)/1e6};persist()
   cap_after=page.evaluate(READ);result['screenshot_post_q']=cap_after;persist();cap_native=native(cap_after)
   same_capture=identity(cap_native)==i0 and n0['view']==cap_native['view'] and op['nativeCanvas']==cap_after['nativeCanvas']
   result['screenshot']['scope']='actual native battle opening, one CDP compositor screenshot; no worker action or physical phone claim'
   result['screenshot']['actual_art_after_capture']=art(cap_after)
   result['screenshot']['qualified']=same_capture and not result['shader_errors']
   # Exact R100 genuine opening proof already obtained in a separate real run.
   old_path=D.parent/'vc-r100-native-only-browser-proof/receipt.json'
   need(sha(old_path)==OLD_R100_RECEIPT,'exact R100 actual comparison receipt')
   old=json.loads(old_path.read_text());qualpath=old_path.parent/'reduced-actual-private-visual-pass-quality-hold.json'
   need(sha(qualpath)==OLD_R100_QUALITY_HOLD and old['private_actual_visual_pass'] and old['native_opening_pass'] and old['screenshot']['qualified'] and not json.loads(qualpath.read_text())['forest_public_quality_admitted'],'actual R100 private opening and visual quality HOLD preserved');oldq=old['screenshot_pre_q'];oldn=old['screenshot_post_q']['readback']['native']
   old_img=old_path.parent/old['screenshot']['path']
   need(sha(old_img)==old['screenshot']['sha256'] and old['screenshot']['qualified'],'actual qualified R100 source screenshot')
   oldpre=oldq['readback']['native']
   result['r100_comparison']={'old_screenshot':str(old_img),'old_sha256':sha(old_img),'old_visual_quality_hold':json.loads(qualpath.read_text())['visual_judgment'],'same_camera_view':oldn['view']==cap_native['view']==n0['view']==oldpre['view'],'same_css_and_backing':oldq['nativeCanvas']['rect']==physical['rect'] and [oldq['nativeCanvas']['width'],oldq['nativeCanvas']['height']]==[physical['width'],physical['height']],'old_raster':old['screenshot']['raster'],'new_raster':result['screenshot']['raster'],'old_tick_bracket':[oldpre['tick'],oldn['tick']],'new_tick_bracket':[n0['tick'],cap_native['tick']],'old_sequence_bracket':[oldpre['sequence'],oldn['sequence']],'new_sequence_bracket':[n0['sequence'],cap_native['sequence']],'exact_image_tick_not_observed':True,'same_simulation_tick_not_claimed':True,'actual_screenshots_not_mockups':True}
   rcomp=result['r100_comparison']
   if result['screenshot']['qualified'] and rcomp['same_camera_view'] and rcomp['same_css_and_backing']:
    box=(315,100,680,435)
    before=a.out/'01-before-r100-actual-grove-ground.png';after=a.out/'02-after-r105-actual-grove-ground.png'
    with Image.open(old_img) as im0,Image.open(img) as im1:
     need(im0.size==im1.size==(960,540),'same raster dimensions for genuine comparison crop')
     im0.crop(box).save(before);im1.crop(box).save(after)
    result['actual_comparison_crops']={'identical_crop_box':list(box),'before_sha256':sha(before),'after_sha256':sha(after),'before_path':before.name,'after_path':after.name,'no_resize':True,'no_enhancement':True,'same_camera':True,'source_tick_brackets':[rcomp['old_tick_bracket'],rcomp['new_tick_bracket']],'exact_image_tick_not_observed':True}
   old96path=D.parent/'vc-r96-native-only-browser-proof/receipt.json'
   need(sha(old96path)=='c08f214de4d0c3daa8e1568a5a5cab7b204f9f94dbc4e2c32b979aec056c43f5','exact R96 prior real baseline')
   ref96=json.loads(old96path.read_text());p96=ref96['screenshot_pre_q']['readback']['native'];q96=ref96['screenshot_post_q']['readback']['native']
   result['r96_reference']={'same_camera':p96['view']==q96['view']==n0['view']==cap_native['view'],'tick_bracket':[p96['tick'],q96['tick']],'actual_screenshot_sha256':ref96['screenshot']['sha256'],'native_opening_qualified':ref96['screenshot']['qualified'],'exact_image_tick_not_observed':True}
   persist()
   # Prior R102 capture failure is preserved; never treat it as a screenshot.
   r102path=D.parent/'vc-r102-native-only-browser-proof/receipt.json'
   need(sha(r102path)=='d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact prior R102 capture HOLD')
   held=json.loads(r102path.read_text());need(not held['actual_native_capture'] and held['native_opening_pass'],'prior actual opening no raster')
   result['r102_prior_capture_hold']={'opening_tick':held['opening_tick'],'failure':held['failure'],'actual_screenshot_available':False}
   result['followup_command']='not requested: private visual evidence only, one title tap and one actual compositor capture, no worker selection or paid Web proof'
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'] and not result['page_errors'] and not result['shader_errors'],'actual exact native pack transferred, clean page, no actual shader errors')
   persist();ctx.close()
 except Exception as e:result['failure']=(result['failure']+'; ' if result['failure'] else '')+repr(e);persist()
 finally:server.shutdown();server.server_close()
 result['private_actual_visual_pass']=result['native_opening_pass'] and result['actual_native_capture'] and result.get('screenshot',{}).get('qualified',False) and result.get('actual_pack_transfer',False) and not result['shader_errors'] and not result['page_errors'] and 'actual_comparison_crops' in result
 result['pass']=result['private_actual_visual_pass']  and result['failure'] is None
 persist();print(json.dumps({k:result[k] for k in ['pass','native_opening_pass','actual_native_capture','trusted_native_worker_selected','actual_native_down_up_trace','failure']},indent=2));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
