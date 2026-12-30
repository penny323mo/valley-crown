#!/usr/bin/env python3
"""One real native WebGL2 title tap, one current direct worker touch; no retries or overlay."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math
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
READ="""()=>{const r=window.ValleyCrownR102NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,touches:window.__nativeOnlyTouches??[]};}"""
PASSIVE="""window.__nativeOnlyTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const p=window.ValleyCrownR90FourNativeAim??null,q=window.ValleyCrownR102NativeScope?.()??null,c=document.getElementById('canvas');const t=performance.now();window.__nativeOnlyTouches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,target:e.target?.id||'',browserMs:t,actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:q,actualDomHit:document.elementFromPoint(e.clientX,e.clientY)===c})},{capture:true,passive:true})"""
def native(q):
 r=q['readback'];n=r['native'];t=q['title'];c=q['nativeCanvas'];l=n['presentation_lease']
 need(r['booted'] and r['nativeFresh'] and n['active'] and n['schema']=='vc-r83-four-watchdog-pulse-transition/1' and l['state']=='native' and not l['actual_viewport_disable_3d'] and n['startup_transition']['state']=='native' and not n['startup_transition'].get('native_changed_process') and t['active'] and t['seats']==4 and t['model_bound'] and c['connected'] and c['visibility']=='visible' and c['display']!='none' and not q['overlay'] and not q['serviceWorker'],'actual fresh visible native only')
 return n
def art(q):
 n=native(q);t=q['title'];e=t['native_environment'];h=t['native_hd'];c=t['native_organic_courtyard'];g=t['native_detailed_keep'];arch=t['native_architecture_hd'];lead=t['native_lead_roof'];cam=t['native_tactical_camera'];hud=t['native_hud']
 need(not e['native_authored_forest_admitted'] and e['native_authored_forest_pilot_enabled'] and e['authored_forest_profile']=='vc-r101-native-lush-overlapping-woodland/1' and e['actual_active_grove_count']==2 and e['actual_leaf_mip_textures_bound'] and e['actual_leaf_source_dimensions']=={'spruce':1024,'beech':512},'actual native private mature woodland pilot, explicitly not public forest admission')
 groves=e['actual_current_groves']
 need({g['id'] for g in groves}=={1,4} and all(g['triangles']==37114 and g['surface_count']==6 and g['trees']==5 and g['species']==['beech','beech','beech','beech','spruce'] and g['source_color_grade_alpha_preserved'] for g in groves),'actual two existing current authored mixed groves')
 need(e['ground_composition_profile']=='vc-r98-coherent-native-landscape/1' and e['ground_boundary_profile']=='vc-r101-continuous-broad-legal-decor/1','actual native continuous landscape boundary material')
 roles=arch['current_onscreen_castle_roles']
 for role in ['dressed_l1','wood_l1']:
  need(any(r['role']==role and r['r93_actual_material_uv_scale_verified'] and r['diffuse_pixels']==2048 and r['normal_pixels']==1024 and r['arm_pixels']==1024 and r['estimated_logical_photo_tile_pixels_after']>=4.99*r['estimated_logical_photo_tile_pixels_before'] for r in roles),'actual castle '+role+' corrected native material repetition')
 need(e['ground_material_profile']=='vc-r95-original-photo-relief-2k/1' and e['normal_source_pixels']==[2048,2048] and e['normal_source_sha256']==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'],'actual two original 2K ground normals bound')
 need(lead['actual_bound'] and lead['actual_role']=='lead_l1' and lead['triangles']==94 and lead['old_map_dimensions']==[128,128,128] and lead['actual_diffuse_normal_arm_dims']==[2048,256,256] and lead['source_photo_sha256']=='76381656476ede2a9b31e58c8c260871e8e8ca9eb776176788c78d1715d5193d' and lead['same_original_metal_roughness'] and lead['photo_license']=='CC-BY-SA-4.0','actual authentic roof role photo and native auxiliaries')
 need(h['native_ground_actual_bound'] and h['ground_source_pixels']==[2048,2048] and g['actual_visible_detail'] and g['source_triangles']==15600 and g['original_visible_query_body_retained'],'actual native original HD ground and keep')
 rows=c['actual_current_retired_paving'];need(any(x['seat']==0 and x['actual_legacy_square_hidden'] and x['actual_original_query_body_retained'] and x['actual_occupied_cells']==81 and x['actual_ground_source_pixels']==[2048,2048] for x in rows),'actual native organic courtyard')
 need(cam['applied'] and cam['basis_unchanged'] and cam['input_projection_unchanged'] and cam['new_size']<cam['old_size'],'actual closer camera')
 need(hud['actual_mounted'] and not hud['actual_geometry_hold'] and hud['actual_native_command_identity_retained'],'actual native command UI')
 return {'native_environment':e,'native_hd':h,'native_organic_courtyard':c,'native_detailed_keep':g,'native_architecture_hd':arch,'native_lead_roof':lead,'native_tactical_camera':cam,'native_hud':hud,'native_worker_detail':t.get('native_worker_detail')}
def identity(n):return [n['session'],n['presentation_lease']['offer']['model_instance']]
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--stage-sha',required=True);p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--worker-touch',action='store_true',help='optional single direct native worker tap after screenshot; default visual only');a=p.parse_args()
 st=a.stage.resolve();rp=st/'stage-receipt.json';need(sha(rp)==a.stage_sha,'exact stage receipt');s=json.loads(rp.read_text());need(s['schema']=='vc-r102-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'],'exact private native route')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'exact closed stage')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact served file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native pack manifest')
 a.out.mkdir(exist_ok=False)
 result={'schema':'vc-r102-actual-native-only-playable-browser-proof/1','actual_browser_run':True,'public':False,'deployment':False,'phone_performance_verified':False,'forest_public_quality_admitted':False,'optional_worker_touch_requested':a.worker_touch,'console_errors':[],'shader_errors':[],'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'native_opening_pass':False,'actual_native_capture':False,'trusted_native_worker_selected':False,'actual_native_down_up_trace':False,'actual_paid_or_move_browser_verified':False,'failure':None,'requests':[],'responses':[],'page_errors':[]}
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
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r102-native-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':960,'height':540},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]));page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}));page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader']):result['shader_errors'].append(t[:1500])
   page.on('console',console)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=60000)
   page.wait_for_function("()=>{const r=window.ValleyCrownR102NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=100000,polling=400)
   q=page.evaluate(READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas']['rect'];vw,vh=t['viewport'];x,y,w,h=b['rect']
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native title New')
   xy=[c[0]+(x+w/2)*c[2]/vw,c[1]+(y+h/2)*c[3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual native title touch target')
   page.touchscreen.tap(*xy)
   page.wait_for_function("()=>{const r=window.ValleyCrownR102NativeScope?.(),n=window.ValleyCrownSpacingReadback;return r?.fresh&&r.active&&r.lease==='native'&&r.transition==='native'&&n?.active&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&n.native_environment?.native_authored_forest_pilot_enabled&&!n.native_environment?.native_authored_forest_admitted&&n.native_environment?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&n.native_environment?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&n.native_environment?.actual_leaf_mip_textures_bound&&[1,4].every(id=>n.native_environment?.actual_current_groves?.some(g=>g.id===id&&g.triangles===37114&&g.surface_count===6&&g.trees===5))&&['dressed_l1','wood_l1'].every(role=>n.native_architecture_hd?.current_onscreen_castle_roles?.some(x=>x.role===role&&x.r93_actual_material_uv_scale_verified&&x.diffuse_pixels===2048))&&n.tick>=40&&n.native_environment?.ground_material_profile==='vc-r95-original-photo-relief-2k/1'&&n.native_environment?.normal_source_pixels?.[0]===2048&&n.native_environment?.normal_source_pixels?.[1]===2048&&n.native_lead_roof?.actual_bound&&n.native_lead_roof?.actual_role==='lead_l1'&&n.native_lead_roof?.actual_diffuse_normal_arm_dims?.[0]===2048}",timeout=90000,polling=400)
   op=page.evaluate(READ);n0=native(op);i0=identity(n0);result['actual_native_art']=art(op);result['native_opening_pass']=True
   physical=op['nativeCanvas'];need(physical['rect']==[0,0,960,540] and [physical['width'],physical['height']]==[960,540] and physical['reportedDevicePixelRatio']==1 and physical['effectiveBackingDpr']==[1,1],'actual native backing and CSS both 960x540, DPR1')
   result['actual_native_resolution']=physical
   result['opening_native_identity']=i0;result['opening_tick']=n0['tick'];result['trusted_title_start']=op['touches']
   need(len(op['touches'])==2 and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' for z in op['touches']),'one actual trusted title touch pair')
   result['opening_native_readback']=op;persist()
   # One genuine opening battlefield screenshot before input experiment.
   # Preserve useful visible product evidence even if the native action HOLDs.
   need(not result['shader_errors'],'no actual browser shader compile errors before raster')
   img=a.out/'actual-r102-native-lush-continuous-battle.png';page.screenshot(path=str(img),timeout=12000);need(Image.open(img).size==(960,540),'actual native raster')
   result['actual_native_capture']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'actual_browser_pixels':True,'qualified':False,'raster':[960,540]};result['screenshot_pre_q']=op;persist()
   cap_after=page.evaluate(READ);result['screenshot_post_q']=cap_after;persist();cap_native=native(cap_after)
   same_capture=identity(cap_native)==i0 and n0['view']==cap_native['view'] and op['nativeCanvas']==cap_after['nativeCanvas']
   result['screenshot']['scope']='actual native battle opening before trusted direct worker touch; action evidence is separate native readback'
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
    before=a.out/'01-before-r100-actual-grove-ground.png';after=a.out/'02-after-r102-actual-grove-ground.png'
    with Image.open(old_img) as im0,Image.open(img) as im1:
     need(im0.size==im1.size==(960,540),'same raster dimensions for genuine comparison crop')
     im0.crop(box).save(before);im1.crop(box).save(after)
    result['actual_comparison_crops']={'identical_crop_box':list(box),'before_sha256':sha(before),'after_sha256':sha(after),'before_path':before.name,'after_path':after.name,'no_resize':True,'no_enhancement':True,'same_camera':True,'source_tick_brackets':[rcomp['old_tick_bracket'],rcomp['new_tick_bracket']],'exact_image_tick_not_observed':True}
   persist()
   # Exact root native event witness only, no polling guessed projection,
   # no command injection, no second selection attempt.
   if a.worker_touch:
    try:
     witness=page.evaluate("async()=>{const m=await import('./runtime/wait-current-four-native-aim-r90.mjs');return m.waitCurrentFourNativeAim(window,{timeoutMs:25000,maxAgeMs:120,minStableMs:250});}")
     result['actual_current_aim_witness']=witness
     need(witness.get('candidate') and witness['readOnly'],'actual current stable native worker')
     candidate=witness['candidate']
     need([candidate['actualNativeSession'],candidate['actualNativeModel']]==i0 and candidate['actualNativeDirectCandidate'] and 0<=candidate['ageMs']<=120,'actual native scope at event')
     id=candidate['id'];before_count=len(op['touches']);result['worker_touch_attempted_once']=True
     # First and only trusted physical worker tap immediately after the current
     # compact event: no second evaluate/readback, serialize or disk write.
     page.touchscreen.tap(*candidate['point'])
     persist()
     page.wait_for_function("id=>{const r=window.ValleyCrownR102NativeOnlyReadback?.(),t=window.ValleyCrownSpacingReadback;return r?.nativeFresh&&r.native?.hud?.selected?.includes(id)&&t?.actual_native_direct_touch_trace?.some(x=>!x.down&&x.picked_after?.includes(id));}",arg=id,timeout=15000,polling=250)
     post=page.evaluate(READ);nn=native(post);need(identity(nn)==i0 and nn['hud']['selected']==[id] and one(nn['actors'],id)['selected'],'actual native selected own unique actor')
     trace=post['title']['actual_native_direct_touch_trace'];result['actual_native_touch_trace']=trace
     need(len(trace)==2,'exact actual native direct DOWN/UP pair')
     down,up=trace;point=down['own_direct_candidate']
     need(down['down'] and not up['down'] and not down['canceled'] and not up['canceled'] and down['index']==up['index'] and down['model']==up['model']==candidate['model_instance'] and down['first_pick_eligible'] and down['clear_ground'] and point.get('actor')==id and math.dist(down['screen'],candidate['logical'])<=2.5 and point.get('offset_px',999)<=8 and down['picked_before']==[] and down['owned_intent_after']==id and up['owned_intent_before']==id and up['picked_after']==[id] and up['native_tick_after']-down['native_tick_before']<=4 and up['native_ms']-down['native_ms']<=450,'actual strict direct DOWN intent -> UP selection')
     touches=post['touches'][before_count:];need(len(touches)==2 and [z['type'] for z in touches]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' for z in touches),'one actual trusted worker touch pair')
     # Native model identity string is independently exact before/after; the
     # observer/trace uses JSON numeric model ID, retained in original form.
     actual_event=touches[0];current=actual_event['actualCurrentCompact'];scope=actual_event['actualCurrentNativeScope']
     need(actual_event['actualDomHit'] and scope and [scope['session'],scope['model']]==i0 and scope['lease']=='native' and scope['transition']=='native','actual worker event native scope')
     result['actual_compact_event_age_ms']=None if current is None else current['ageMs']
     result['actual_compact_event_age_le150']=current is not None and 0<=current['ageMs']<=150
     result['actual_native_down_up_trace']=True;result['trusted_native_worker_selected']=True;result['actual_selected_worker']=id;result['trusted_worker_touch']=touches
     result['native_after_selection']=post;persist()
     # Same real selection, no new UI input. Frozen source has no direct Web
     # selected-card texture readback: source/pack/native proof are separate.
     portrait=post['title'].get('native_current_portrait_art',{}).get('selected_card',{})
     actual_512=portrait.get('actual_r93_texture_identity') is True and portrait.get('native_actor_ids')==[id] and portrait.get('actual_source',{}).get('actual_source_pixels')==[512,512] and portrait.get('actual_source',{}).get('texture_path')=='res://ui/portraits/r93/villager.png'
     result['actual_web_visible_512_portrait_binding_verified']=actual_512
     result['actual_web_portrait_binding_scope']='actual current native selected card texture readback, not a raster quality proof'
     result['actual_current_native_portrait']=portrait
     result['actual_selected_hud_capture']=False
     selected_img=a.out/'actual-r102-selected-worker-hud.png'
     pre_selection_art=art(post)
     page.screenshot(path=str(selected_img),timeout=12000)
     need(Image.open(selected_img).size==(960,540),'actual selected native HUD raster')
     result['actual_selected_hud_capture']=True
     result['selected_hud_screenshot']={'path':selected_img.name,'sha256':sha(selected_img),'actual_browser_pixels':True,'qualified':False,'raster':[960,540],'selected_native_id':id,'pre_sequence':nn['sequence'],'pre_tick':nn['tick'],'actual_web_512_texture_binding_verified':actual_512}
     persist()
     selected_after=page.evaluate(READ);sa=native(selected_after)
     result['selected_hud_screenshot']['actual_art_after_capture']=art(selected_after)
     result['selected_hud_screenshot']['post_sequence']=sa['sequence'];result['selected_hud_screenshot']['post_tick']=sa['tick']
     result['selected_hud_screenshot']['qualified']=actual_512 and not result['shader_errors'] and selected_after['title'].get('native_current_portrait_art',{}).get('selected_card')==portrait and identity(sa)==i0 and sa['view']==nn['view'] and selected_after['nativeCanvas']==post['nativeCanvas'] and sa['hud']['selected']==[id] and one(sa['actors'],id)['selected']
     result['selected_hud_readback_after_capture']=selected_after;persist()
     # No extra paid/ground input without fresh native classifier for target.
     # Root compact observer certifies only first own worker aim, not target
     # legality/payment; separate actual native contact/farm proof is distinct.
     result['followup_command']='not attempted: no exact current post-selection native ground/paid target witness; no guessed move or payment'
    except Exception as err:
     result['failure']='native direct worker HOLD: '+repr(err)
     result['actual_post_action_readback']=page.evaluate(READ);persist()
   else:result['followup_command']='not requested: opening visual proof only; no worker tap or gameplay claim'
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'] and not result['page_errors'] and not result['shader_errors'],'actual exact native pack transferred, clean page, no actual shader errors')
   persist();ctx.close()
 except Exception as e:result['failure']=(result['failure']+'; ' if result['failure'] else '')+repr(e);persist()
 finally:server.shutdown();server.server_close()
 result['private_actual_visual_pass']=result['native_opening_pass'] and result['actual_native_capture'] and result.get('screenshot',{}).get('qualified',False) and result.get('actual_pack_transfer',False) and not result['shader_errors'] and not result['page_errors'] and 'actual_comparison_crops' in result
 result['pass']=result['private_actual_visual_pass'] and (not a.worker_touch or result['trusted_native_worker_selected'] and result['actual_native_down_up_trace'] and result.get('selected_hud_screenshot',{}).get('qualified',False)) and result['failure'] is None
 persist();print(json.dumps({k:result[k] for k in ['pass','native_opening_pass','actual_native_capture','trusted_native_worker_selected','actual_native_down_up_trace','failure']},indent=2));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
