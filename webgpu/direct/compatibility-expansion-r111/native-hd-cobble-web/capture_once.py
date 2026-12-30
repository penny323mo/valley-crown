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
READ="""()=>{const r=window.ValleyCrownR111NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false,actualWebGLContext:(()=>{try{const gl=window.__r111ActualWebGL;if(!gl||gl.canvas!==c)return {observed:false};return {observed:true,drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],defaultContextAntialias:gl.getContextAttributes()?.antialias??null,internalMSAARenderbufferObserved:false,configured2xNotIndependentGPUProof:true};}catch(_){return {observed:false};}})()}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,touches:window.__nativeOnlyTouches??[]};}"""
PASSIVE="""{const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas')window.__r111ActualWebGL=gl;return gl;};}window.__nativeOnlyTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const p=window.ValleyCrownR90FourNativeAim??null,q=window.ValleyCrownR111NativeScope?.()??null,c=document.getElementById('canvas');const t=performance.now();window.__nativeOnlyTouches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,target:e.target?.id||'',browserMs:t,actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:q,actualDomHit:document.elementFromPoint(e.clientX,e.clientY)===c})},{capture:true,passive:true})"""
WITNESS_JS=(D/'fresh-witness-functions.js').read_text()
ART_JS="""q=>{const n=q.title,e=n?.native_environment,p=n?.native_original_cobblestone;return n?.active&&n.tick>=40&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0&&x.actual_existing_gate_stone_pixels===2048&&x.actual_original_query_body_retained&&x.actual_occupied_cells===81)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&!n.native_hud?.actual_geometry_hold&&e?.native_authored_forest_pilot_enabled&&!e?.native_authored_forest_admitted&&e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.actual_leaf_mip_textures_bound&&e?.actual_hd_bark_mip_textures_bound&&e?.actual_leaf_source_dimensions?.beech===2048&&e?.actual_leaf_source_dimensions?.spruce===2048&&[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound))&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&p?.actual_bound&&p?.actual_authorized_aux_shader_enabled&&p?.actual_aux_bound&&p?.actual_rows?.diff?.actual_pixels?.[0]===2048&&e?.normal_source_pixels?.[0]===2048&&e?.normal_source_pixels?.[1]===2048;}"""
def atomic(page,result,persist,key,timeout=90000):
 expr="()=>{"+WITNESS_JS+";return captureOneAtomicCurrentNativeSample("+READ+","+ART_JS+",{requireArtStamp:true,targetBacking:[1280,720]});}"
 try:
  h=page.wait_for_function(expr,timeout=timeout,polling=400)
  obj=h.json_value()
  result[key]=obj
  persist()
  need(obj['actualWitness']['all'] and obj['actualWitness']['artReady'] and obj['actualWitness']['actualSameTaskReadAndGate'],'actual same-task strict native and art evidence')
  return obj['q']
 except Exception:
  try:result[key+'_diagnostic']=page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
  except Exception:pass
  persist()
  raise
def native(q):
 r=q['readback'];n=r['native'];t=q['title'];c=q['nativeCanvas'];l=n['presentation_lease']
 need(r['booted'] and r['nativeFresh'] and n['active'] and n['schema']=='vc-r83-four-watchdog-pulse-transition/1' and l['state']=='native' and not l['actual_viewport_disable_3d'] and n['startup_transition']['state']=='native' and not n['startup_transition'].get('native_changed_process') and t['active'] and t['seats']==4 and t['model_bound'] and c['connected'] and c['visibility']=='visible' and c['display']!='none' and not q['overlay'] and not q['serviceWorker'],'actual fresh visible native only')
 return n
def art(q):
 n=native(q);t=q['title'];e=t['native_environment'];h=t['native_hd'];c=t['native_organic_courtyard'];g=t['native_detailed_keep'];arch=t['native_architecture_hd'];lead=t['native_lead_roof'];civic=t['native_private_civic'];cam=t['native_tactical_camera'];hud=t['native_hud']
 need(not e['native_authored_forest_admitted'] and e['native_authored_forest_pilot_enabled'] and e['authored_forest_profile']=='vc-r107-native-official-2k-lush-woodland/1' and e['actual_active_grove_count']==2 and e['actual_leaf_mip_textures_bound'] and e['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048} and e['actual_hd_bark_mip_textures_bound'] and e['actual_bark_source_dimensions']=={'spruce':[512,2048],'beech':[1024,2048]},'actual native private mature woodland pilot, explicitly not public forest admission')
 groves=e['actual_current_groves']
 need({g['id'] for g in groves}=={1,4} and all(g['triangles']==37114 and g['surface_count']==6 and g['trees']==5 and g['species']==['beech','beech','beech','beech','spruce'] and g['source_color_grade_alpha_preserved'] and g['actual_2k_surface_texture_groups']=={'leaf_groups':{'beech':2,'spruce':1},'bark_groups':{'beech':1,'spruce':2},'actual_all_bound':True} for g in groves),'actual two existing current authored mixed groves')
 need(e['ground_composition_profile']=='vc-r98-coherent-native-landscape/1' and e['ground_boundary_profile']=='vc-r101-continuous-broad-legal-decor/1','actual native continuous landscape boundary material')
 need(e['ground_material_profile']=='vc-r95-original-photo-relief-2k/1' and e['normal_source_pixels']==[2048,2048] and e['normal_source_sha256']==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'],'actual two original 2K ground normals bound')
 need(civic['schema']=='vc-r102-private-native-civic-preview/1' and not civic['actual_view_active'] and not civic['normal_match_replacement_allowed'] and not civic['release_qualified'] and not civic['actual_material_rows'],'visually rejected hall-and-tower experiment is inactive')
 need(g['actual_visible_detail'] and g['original_visible_query_body_retained'] and g['source_triangles']==15600 and g['old_query_triangles']==8570 and len(g['native_2k_structural_slots'])==1 and g['native_2k_structural_slots'][0]['diffuse_pixels']==2048,'actual current mature castle and native query')
 walls=g['actual_curtain_masonry'];need(len(walls)==2 and {x['slot'] for x in walls}=={0,1} and all(x['mesh_triangles']==2534 and [x['diffuse_pixels'],x['normal_pixels'],x['arm_pixels']]==[2048,1024,1024] and abs(x['world_uv_scale']-.68)<.0001 and all(abs(v-u)<.0001 for v,u in zip(x['tint'],[.78,.81,.80] if x['slot']==0 else [.91,.92,.88])) for x in walls),'actual two current darker HD original curtain slots')
 need(len(arch['current_onscreen_castle_roles'])==3 and lead['actual_bound'] and lead['actual_diffuse_normal_arm_dims']==[2048,256,256],'actual current original keep roles and genuine lead roof')
 paving=t['native_original_cobblestone'];need(paving['actual_bound'] and paving['same_material_shader_and_legal_masks'] and paving['actual_authorized_aux_shader_enabled'] and paving['actual_aux_bound'] and len(paving['actual_rows'])==3,'actual current authorized 2K cobblestone including paid-only source shader')
 pins={'diff':'cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc','normal':'f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b','arm':'933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a'}
 need(all(paving['actual_rows'][k]['actual_pixels']==[2048,2048] and paving['actual_rows'][k]['source_sha256']==v for k,v in pins.items()),'actual three exact 2K cobblestone source maps')
 need(h['native_ground_actual_bound'] and h['ground_source_pixels']==[2048,2048],'actual current native original HD ground')
 rows=c['actual_current_retired_paving'];need(any(x['seat']==0 and x['actual_legacy_square_hidden'] and x['actual_original_query_body_retained'] and x['actual_occupied_cells']==81 and x['actual_ground_source_pixels']==[2048,2048] and x['actual_existing_gate_stone_pixels']==2048 for x in rows),'actual native organic courtyard')
 need(cam['applied'] and cam['basis_unchanged'] and cam['input_projection_unchanged'] and cam['new_size']<cam['old_size'],'actual closer camera')
 need(hud['actual_mounted'] and not hud['actual_geometry_hold'] and hud['actual_native_command_identity_retained'],'actual native command UI')
 return {'native_environment':e,'native_hd':h,'native_organic_courtyard':c,'native_private_civic':civic,'native_detailed_keep':g,'native_architecture_hd':arch,'native_lead_roof':lead,'native_original_cobblestone':paving,'native_tactical_camera':cam,'native_hud':hud,'native_worker_detail':t.get('native_worker_detail')}
def camera(n):
 v=n['view'];r=v['logical_rect'];return ({k:x for k,x in v.items() if k!='logical_rect'},r[2]/r[3])
def identity(n):return [n['session'],n['presentation_lease']['offer']['model_instance']]
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--stage-sha',required=True);p.add_argument('--chromium',default='/tmp/chromium');a=p.parse_args()
 st=a.stage.resolve();rp=st/'stage-receipt.json';need(sha(rp)==a.stage_sha,'exact stage receipt');s=json.loads(rp.read_text());need(s['schema']=='vc-r111-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'],'exact private native route')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'exact closed stage')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact served file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native pack manifest')
 a.out.mkdir(exist_ok=False)
 result={'schema':'vc-r111-actual-native-only-playable-browser-proof/1','actual_browser_run':True,'public':False,'deployment':False,'phone_performance_verified':False,'forest_public_quality_admitted':False,'optional_worker_touch_requested':False,'civic_public_quality_admitted':False,'native_cobblestone_qualified':False,'full_integrated_native_pass':False,'private_visual_scope':'actual castle, darker 2K curtain, current 2K foliage/bark and cobblestone; paid house not spawned in browser','cdp_capture_attempted':False,'console_errors':[],'shader_errors':[],'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'native_opening_pass':False,'actual_native_capture':False,'trusted_native_worker_selected':False,'actual_native_down_up_trace':False,'actual_paid_or_move_browser_verified':False,'failure':None,'requests':[],'responses':[],'page_errors':[]}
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
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r111-native-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':1280,'height':720},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]));page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}));page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader']):result['shader_errors'].append(t[:1500])
   page.on('console',console)
   cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=60000)
   page.wait_for_function("()=>{const r=window.ValleyCrownR111NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=100000,polling=400)
   q=page.evaluate(READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas']['rect'];vw,vh=t['viewport'];x,y,w,h=b['rect']
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native title New')
   xy=[c[0]+(x+w/2)*c[2]/vw,c[1]+(y+h/2)*c[3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual native title touch target')
   page.touchscreen.tap(*xy)
   op=atomic(page,result,persist,'opening_atomic_witness');n0=native(op);i0=identity(n0);result['actual_native_art']=art(op);result['native_opening_pass']=True;result['native_cobblestone_qualified']=True
   physical=op['nativeCanvas'];need(physical['rect']==[0,0,1280,720] and [physical['width'],physical['height']]==[1280,720] and physical['reportedDevicePixelRatio']==1 and physical['effectiveBackingDpr']==[1,1],'actual native backing and CSS both 1280x720, DPR1')
   result['actual_native_resolution']=physical
   result['opening_native_identity']=i0;result['opening_tick']=n0['tick'];result['trusted_title_start']=op['touches']
   need(len(op['touches'])==2 and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' for z in op['touches']),'one actual trusted title touch pair')
   result['opening_native_readback']=op;persist()
   # One genuine opening battlefield screenshot before input experiment.
   # Preserve useful visible product evidence even if the native action HOLDs.
   need(not result['shader_errors'],'no actual browser shader compile errors before raster')
   img=a.out/'actual-r111-native-hd-materials-battle-1280x720.png'
   result['cdp_capture_attempted']=True;result['screenshot_pre_q']=op;persist()
   start_ns=time.monotonic_ns()
   # Actual compositor, no Playwright Page.screenshot/font wait, no retry.
   captured=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})
   end_ns=time.monotonic_ns()
   raw=base64.b64decode(captured['data'],validate=True);need(raw.startswith(b'\x89PNG\r\n\x1a\n'),'actual CDP PNG bytes')
   img.write_bytes(raw)
   with Image.open(img) as image:need(image.format=='PNG' and image.size==(1280,720),'actual native compositor 1280x720 raster');image.verify()
   result['actual_native_capture']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'actual_browser_pixels':True,'qualified':False,'raster':[1280,720],'capture_method':'CDP Page.captureScreenshot fromSurface true','capture_monotonic_start_ns':str(start_ns),'capture_monotonic_end_ns':str(end_ns),'capture_duration_ms':(end_ns-start_ns)/1e6};persist()
   cap_after=atomic(page,result,persist,'post_capture_atomic_witness',timeout=30000);result['screenshot_post_q']=cap_after;persist();cap_native=native(cap_after)
   same_capture=identity(cap_native)==i0 and n0['view']==cap_native['view'] and op['nativeCanvas']==cap_after['nativeCanvas']
   result['screenshot']['scope']='actual native battle opening, one CDP compositor screenshot; no worker action or physical phone claim'
   result['screenshot']['actual_art_after_capture']=art(cap_after)
   result['screenshot']['qualified']=same_capture and not result['shader_errors']
   # Prior R105 actual rejected opening preserved, never treat as a quality pass.
   old_path=D.parent/'vc-r105-native-only-browser-proof/receipt.json'
   need(sha(old_path)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65','exact R105 actual comparison receipt')
   old=json.loads(old_path.read_text());oldq=old['screenshot_pre_q'];oldn=old['screenshot_post_q']['readback']['native'];oldpre=oldq['readback']['native']
   old_img=old_path.parent/old['screenshot']['path']
   need(sha(old_img)==old['screenshot']['sha256'] and old['screenshot']['qualified'] and old['native_opening_pass'],'actual old R105 raster verified; art direction HOLD remains')
   same_camera=camera(oldpre)==camera(oldn)==camera(n0)==camera(cap_native)
   result['r105_comparison']={'old_screenshot':str(old_img),'old_sha256':sha(old_img),'old_visual_quality_hold':'actual R105 low hall/tower silhouette rejected','same_camera_projection_and_aspect':same_camera,'same_css_and_backing':False,'old_raster':old['screenshot']['raster'],'new_raster':result['screenshot']['raster'],'old_tick_bracket':[oldpre['tick'],oldn['tick']],'new_tick_bracket':[n0['tick'],cap_native['tick']],'old_sequence_bracket':[oldpre['sequence'],oldn['sequence']],'new_sequence_bracket':[n0['sequence'],cap_native['sequence']],'exact_image_tick_not_observed':True,'same_simulation_tick_not_claimed':True,'actual_screenshots_not_mockups':True}
   if result['screenshot']['qualified'] and same_camera:
    old_box=(315,100,680,435);new_box=(420,133,907,580)
    before=a.out/'01-before-r105-actual-960-crop.png';after=a.out/'02-after-r111-actual-1280-crop.png';down=a.out/'03-after-r111-downsampled-only-960-comparison.png'
    with Image.open(old_img) as im0,Image.open(img) as im1:
     need(im0.size==(960,540) and im1.size==(1280,720),'real different source raster dimensions for corresponding region')
     im0.crop(old_box).save(before);im1.crop(new_box).save(after)
     im1.resize((960,540),Image.Resampling.LANCZOS).crop(old_box).save(down)
    result['actual_comparison_crops']={'old_native_crop_box':list(old_box),'new_native_corresponding_crop_box':list(new_box),'before_sha256':sha(before),'after_sha256':sha(after),'normalized_new_only_sha256':sha(down),'before_path':before.name,'after_path':after.name,'normalized_new_only_path':down.name,'native_crops_not_resized':True,'new_only_downsampled_for_comparison':True,'old_never_upscaled':True,'no_enhancement':True,'same_camera_projection_and_aspect':True,'source_tick_brackets':[result['r105_comparison']['old_tick_bracket'],result['r105_comparison']['new_tick_bracket']],'exact_image_tick_not_observed':True}
   persist()
   previous=D.parent/'vc-r108-native-only-browser-proof/receipt.json'
   need(sha(previous)=='19018054c14aeb70ab203d6e3b0f4da57c578961c1aaaa8798ab9fefe9044a08' and not json.loads(previous.read_text())['actual_native_capture'],'previous R108 native fresh-gate HOLD retained, never a raster')
   result['r108_prior_capture_hold']={'actual_screenshot_available':False,'failure':json.loads(previous.read_text())['failure']}
   result['followup_command']='not requested: private visual evidence only, one title tap and one actual compositor capture, no worker selection or paid Web proof'
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'] and not result['page_errors'] and not result['shader_errors'],'actual exact native pack transferred, clean page, no actual shader errors')
   persist();ctx.close()
 except Exception as e:result['failure']=(result['failure']+'; ' if result['failure'] else '')+repr(e);persist()
 finally:server.shutdown();server.server_close()
 result['private_actual_visual_pass']=result['native_opening_pass'] and result['actual_native_capture'] and result.get('screenshot',{}).get('qualified',False) and result.get('actual_pack_transfer',False) and not result['shader_errors'] and not result['page_errors'] and 'actual_comparison_crops' in result
 result['pass']=result['private_actual_visual_pass'] and result['failure'] is None;result['full_product_pass']=False
 persist();print(json.dumps({k:result[k] for k in ['pass','native_opening_pass','actual_native_capture','trusted_native_worker_selected','actual_native_down_up_trace','failure']},indent=2));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
