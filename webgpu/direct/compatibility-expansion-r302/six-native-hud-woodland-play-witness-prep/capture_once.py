#!/usr/bin/env python3
"""One exact private six-player Web session using R302 actual same-battle native event-time dispatch, selected route, HUD and woodland. No retry."""
import argparse,base64,hashlib,json,math,os,pathlib,shutil,tempfile,threading,time,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
CAP=[1280,720]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def fresh(x):return isinstance(x,(float,int)) and 0<=x<=1500
def ident(q):r=q['r'];return [r.get('scene_instance'),r.get('model_instance'),r.get('epoch')]
def base(q,m,route_fresh=True):
 r=q.get('r') or {};b=q.get('boot') or {};c=q.get('canvas') or {};ad=b.get('actualPackAdoption') or {}
 return b.get('booted') is True and r.get('schema')=='vc-r222-private-native-duel-route/1' and r.get('private') is True and r.get('public') is False and r.get('native_canvas_only') is True and r.get('native_duel_command_host') is False and r.get('web_admission')==[2,4,6] and (not route_fresh or fresh(q.get('routeAge'))) and not r.get('pending') and c.get('visible') and c.get('backing')==CAP and c.get('rect')==[0,0,*CAP] and not q.get('sw') and ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path']
def point(q,p):
 v=q['r']['viewport'];c=q['canvas']['rect'];return [c[0]+(p[0]-v[0])*c[2]/v[2],c[1]+(p[1]-v[1])*c[3]/v[3]]
def button(q,action):
 b=next((x for x in q['r']['buttons'] if x['action']==action),None)
 if not b:return None
 x,y,w,h=b['clip'];v=q['r']['viewport']
 if not all(math.isfinite(k) for k in (x,y,w,h)) or x<v[0] or y<v[1] or x+w>v[0]+v[2]+.01 or y+h>v[1]+v[3]+.01 or w*CAP[0]/v[2]<44 or h*CAP[1]/v[3]<44:return None
 return point(q,[x+w/2,y+h/2])
def hub(q,m,chosen,action=None):
 if not base(q,m):return False
 r=q['r'];t=r.get('title_modes') or {};o=r.get('title_observation') or {};rows=r.get('buttons') or []
 return r.get('state')=='hub' and r.get('current_count')==4 and o.get('schema')=='vc-r222-live-concrete-native-title/1' and o.get('actual_observed_script')==o.get('actual_expected_script')=='res://frontier_r122_cinematic_direct_title.gd' and all(o.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')) and t.get('actual_router_admitted_modes')==[2,4,6] and t.get('actual_selected_count')==chosen and t.get('actual_layout_hold') is False and len(rows)==4 and {x.get('action') for x in rows}=={'mode_2','mode_4','mode_6','start_selected'} and all(x.get('actual_exact_connected_callback') is True and x.get('pressed_connections')==1 for x in rows) and sum(x.get('actual_selected') is True for x in rows)==1 and next(x for x in rows if x.get('actual_selected'))['action']=='mode_'+str(chosen) and next(x for x in rows if x['action']=='start_selected').get('actual_selected_count')==chosen and (action is None or button(q,action) is not None)
def active(q,m,same=None):
 c=q.get('canvas') or {};g=q.get('draw') or {};gl=c.get('gl') or {}
 return base(q,m) and q.get('active') is True and (same is None or ident(q)==same) and gl.get('notLost') and gl.get('buffer')==CAP and g.get('count',0)>0 and fresh(g.get('age')) and not q.get('oldFour') and not q.get('oldDuel')
def worker_selected(q,m,same,actor):
 return active(q,m,same) and q['r'].get('input_allowed') is True and q['n'].get('input_allowed') is True and q['n'].get('picked')==[actor] and len(q['r'].get('own_selected',[]))==1 and q['r']['own_selected'][0].get('id')==actor and q['r']['own_selected'][0].get('own') is True
def compact_selected(q,m,same,actor):
 a=q.get('compactAim') or {};r=q.get('r') or {};n=q.get('n') or {}
 return worker_selected(q,m,same,actor) and a.get('schema')=='vc-r289-native-current-touch-aim/1' and a.get('model')==same[1] and a.get('route_epoch')==same[2] and a.get('picked')==[actor] and a.get('pending')=='' and fresh(q.get('compactAimAge')) and abs(a.get('tick',-100000)-r.get('tick',0))<=5 and abs(a.get('tick',-100000)-n.get('tick',0))<=5
def woodland_auth(q):
 w=(q.get('n') or {}).get('r293_native_woodland') or {};ref=read(W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json')
 expected={x['path']:x['sha'] for x in ref['actual_packed_remaps_and_imported_dependencies']}
 return len(expected)==10 and w.get('r299_actual_verified_packed_paths')==expected and w.get('r299_source_auth_mode')=='packed_import_and_remap_chain' and w.get('r299_original_authored_glb_sha256')=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f' and w.get('r299_actual_raw_glb_verified') is False and w.get('r299_web_raw_glb_verified') is False
def hud(q):
 h=(q.get('n') or {}).get('r301_native_hud') or {};rows=h.get('actual_native_buttons') or [];safe=h.get('actual_safe_rect') or [];scale=h.get('actual_css_scale')
 geometry=h.get('schema')=='vc-r301-six-native-field-hud/1' and h.get('actual_mounted') is True and h.get('actual_css_measurement') is True and isinstance(scale,(int,float)) and scale>0 and h.get('actual_all_visible_44css_targets') is True and h.get('actual_geometry_hold') is False and h.get('actual_all_native_pressed_signals_unchanged') is True and all(h.get(x) is True for x in ('actual_original_command_grid','actual_original_minimap','actual_original_pause','actual_city_actions_remain_native')) and len(rows)>0 and len(safe)==4 and h.get('actual_raster_verified') is False and h.get('phone_verified') is False
 if geometry:
  sx,sy,sw,sh=safe
  for row in rows:
   r=row.get('actual_rect') or [];p=row.get('actual_css_hit_size') or [];l=row.get('actual_logical_hit_size') or []
   if not (len(r)==4 and len(p)==len(l)==2 and all(math.isfinite(z) for z in r+p+l) and r[0]>=sx-.01 and r[1]>=sy-.01 and r[0]+r[2]<=sx+sw+.01 and r[1]+r[3]<=sy+sh+.01 and min(p)>=43.99 and all(abs(x-y*scale)<=.05 for x,y in zip(p,l)) and row.get('actual_inside_safe') is True and row.get('actual_44css_target_verified') is True and row.get('actual_native_pressed_signals_unchanged') is True):geometry=False;break
 assets=read(W/'vc-r301-six-native-hud-prep/receipt.json')['licensed_existing_portrait_assets'];pinned={'res://'+x['path']:x['actual_decoded_pixels'] for x in assets if x.get('role') and x.get('source_existing_rendered_role_portrait')}
 actual=[x for x in rows if x.get('actual_icon_source') in pinned and x.get('actual_icon_size')==pinned[x['actual_icon_source']]]
 return bool(geometry),actual
def terrain(q):
 g=(q.get('n') or {}).get('r142_native_ground') or {}
 return g.get('schema')=='vc-r142-six-native-2k-ground/1' and all(g.get(k) is True for k in ('actual_bound','actual_same_native_mesh_and_transform','actual_native_hex_mask','r289_actual_photo_parity')) and g.get('r289_actual_source_manifest_sha256')=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf' and g.get('r289_actual_layout_identity')=='v218_parallel_fronts_equal_service_geometry_v1' and g.get('r289_actual_road_mask_dimensions')==[674,674] and g.get('actual_mask_dimensions')==[337,337] and g.get('r289_actual_diffuse_and_normal_width')==[2048,2048] and g.get('actual_diffuse_dimensions')==[2048,2048] and g.get('actual_normal_dimensions')==[2048,2048] and g.get('source_shader_sha256')=='8e6f01e6fbfd886de23a90ad63b281a5027c162ee834db02073e5fa9aa75ca4b' and g.get('source_normal_sha256')==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'] and g.get('actual_height_or_query_changed') is False and g.get('actual_raster_verified') is False and g.get('actual_primary_routes')==18 and isinstance(g.get('actual_native_home_feeders'),int) and g['actual_native_home_feeders']>0 and g.get('r289_original_roughness_map_bound') is False
def woodland(q):
 w=(q.get('n') or {}).get('r293_native_woodland') or {};groves=w.get('actual_current_groves',[]);m=w.get('actual_source_leaf_mips') or {}
 if not (woodland_auth(q) and w.get('schema')=='vc-r293-native-six-authored-beech-private/1' and 0<len(groves)<=2 and w.get('max_current_groves')==2 and w.get('actual_source_mesh_sha256')=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f' and m.get('actual_original_raw_sha_verified')=='293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66' and m.get('actual_derived_raw_sha_verified')=='4045c0d2f2643c57520f412a2826bfe38a2a0fca28b054f6ffcb0ad4178b35e6' and m.get('actual_corrected_alpha_bytes')==4 and w.get('actual_raster_verified') is False and w.get('phone_verified') is False and w.get('native_geometry_or_economy_changed') is False):return False
 for g in groves:
  roles=g.get('actual_source_mesh_parts',[])
  if not (g.get('actual_triangles')==17124 and g.get('actual_tree_count')==3 and g.get('native_resource_mesh_and_query_retained') is True and 0<g.get('actual_grove_height',0)<=3.35+.001 and g.get('actual_grove_height',0)<=g.get('old_grove_height',0)+.001 and len(roles)==9 and all(x.get('actual_albedo_bound') is True for x in roles)):return False
  leaf=[x for x in roles if x.get('actual_source_role')=='beech_leaves_lod2'];bark=[x for x in roles if x.get('actual_source_role')=='beech_bark_lod2']
  if len(leaf)!=3 or len(bark)!=6 or not all(x.get('triangles')==3930 and x.get('actual_map_pixels')==[2048,2048] and x.get('actual_normal_pixels')==[512,512] and x.get('actual_alpha_scissor') is True for x in leaf) or sorted(x.get('triangles') for x in bark)!=[308]*3+[1470]*3 or not all(x.get('actual_map_pixels')==[1024,2048] and x.get('actual_normal_pixels')==[512,1024] for x in bark):return False
 return True
def castle(q):
 k=(q.get('n') or {}).get('r142_native_keep') or {};r=k.get('r296_native_six_masonry_forecourt') or {};rows=k.get('native_2k_structural_slots',[])
 same=k.get('schema')=='vc-r78-native-detailed-keep-bindings/1' and k.get('actual_visible_detail') is True and k.get('own_seat')==0 and k.get('source_asset_sha256')=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k.get('original_visible_query_body_retained') is True and k.get('source_triangles')==15600 and k.get('old_query_triangles')==8570 and r.get('new_ground_or_query_geometry') is False and r.get('actual_raster_verified') is False
 masonry=same and r.get('actual_dressed_donor_6702_triangles')==6702 and r.get('actual_dressed_original_2k_diffuse_normal_arm')==[2048,2048,2048] and r.get('actual_dressed_source_mesh_unchanged') is True and r.get('dressed_error')=='' and r.get('actual_original_masonry_2k_slots')==3 and len(rows)==1 and all(rows[0].get(v)==2048 for v in ('diffuse_pixels','normal_pixels','arm_pixels')) and rows[0].get('role')=='stone_l1' and r.get('actual_same_curtain_material_slots')==2 and k.get('r263_original_fort_masonry',{}).get('actual_current_bound') is True and [(x.get('role'),x.get('triangles')) for x in k.get('r263_original_fort_masonry',{}).get('actual_roles',[])]==[('stone_l1',7232),('curtain_wall',400),('curtain_cap',2134)] and all(all(x.get(z)==2048 for z in ('diffuse_pixels','normal_pixels','arm_pixels')) and x.get('same_original_mesh_pose_layers_shadows') is True for x in k.get('r263_original_fort_masonry',{}).get('actual_roles',[]))
 court=same and all(r.get(v) is True for v in ('actual_existing_court_bound','actual_same_paving_mesh_pose','actual_existing_terrain_blend')) and r.get('actual_cobble_diffuse_normal_arm_pixels')==[2048,2048,2048] and r.get('actual_path_diffuse_normal_pixels')==[2048,2048] and r.get('reason')==''
 return bool(masonry),bool(court)
def native_pair(q,baseline,events,model,epoch):
 d=q.get('dispatch') or {};rows=[x for x in d.get('events',[]) if x.get('serial',-1)>baseline]
 if not (d.get('schema')=='vc-r291-native-unhandled-touch-dispatch/1' and d.get('model')==model and d.get('route_epoch')==epoch and d.get('actual_native_handler_observed') is True and d.get('actual_native_input_injected') is False and d.get('last_serial')==baseline+2 and len(rows)==2 and [x.get('serial') for x in rows]==[baseline+1,baseline+2] and [x.get('pressed') for x in rows]==[True,False] and rows[0].get('index')==rows[1].get('index')):return None
 for n,b in zip(rows,events):
  v=n.get('viewport');p=b.get('point');lp=n.get('logical_point');expected=[v[0]+p[0]*v[2]/CAP[0],v[1]+p[1]*v[3]/CAP[1]] if isinstance(v,list) and len(v)==4 and isinstance(p,list) and len(p)==2 else None
  if not (n.get('model')==model and n.get('route_epoch')==epoch and n.get('canceled') is False and isinstance(n.get('device'),int) and n['device']>=0 and n.get('same_native_tick') is True and n.get('before',{}).get('tick')==n.get('after',{}).get('tick') and isinstance(lp,list) and len(lp)==2 and expected and math.dist(lp,expected)<=1.0):return None
 return rows
def actorrow(state,actor):
 return next((x for x in state.get('actor_rows',[]) if x.get('id')==actor),None)
def same_projection(q,b):
 a=q.get('n') or {};n=b.get('n') or {}
 return a.get('ground')==n.get('ground') and a.get('viewport')==n.get('viewport') and q.get('canvas',{}).get('backing')==b.get('canvas',{}).get('backing')==CAP
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args(); st=a.stage.resolve()
 pins=read(D/'frozen-pins.json')
 need(sha(W/'vc-r289-six-current-touch-aim-prep/receipt.json')=='249b829e8eebc695b9ae889b121d21bc23e6dafdf57f1369365d539f4dbdf915' and sha(W/'vc-r289-six-current-touch-aim-prep/WITNESS.md')=='5728a714addc3d69087b63e208e5ac847505d4df8a82866d4c0449c7caa05c79','exact current aim source lineage')
 priord=W/'vc-r297-six-native-dispatch-browser-proof';prior=priord/'receipt.json';old=read(prior)
 need(sha(prior)=='def69645a246305d637127a44bec9f58b9cdbe6b99efbc842a32cacd3f949d6c' and old['actual_route_pass'] and old['actual_screenshot_pass'] and old['actual_native_selection_dispatch_pass'] and not old['actual_selection_pass'] and sha(priord/old['screenshot']['path'])=='bebe90c33948be36c685d223bededefef6c12d6dc5dba3ac2d2cf753bf9ad955','exact real R297 current frame and native selected route-filter HOLD')
 need(sha(W/'vc-r298-six-current-selected-readback-prep/source-receipt.json')=='c6690932857c0dc6f459d697f22b95536af1222f1e8e94ae4ce75985835faea5' and sha(W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json')=='c9a5cf569d701b1018f08a3915d00274293b1519691a36344ec107476d78b439' and sha(W/'vc-r301-six-native-hud-prep/receipt.json')=='2016afdacf46eab4bc19c589c1283815ace8d18196e313849f650f5f57b0ea68','exact new R298/R299/R301 sources')
 need(sha(W/'vc-r291-six-native-dispatch-receipt-prep/receipt.json')=='2edbe6b156b20a0b48c4dad23af332df435d50928e5002f346179b5162b15751' and sha(W/'vc-r291-six-native-dispatch-receipt-prep/WITNESS.md')=='9e3dd1c5c6aa3fdb2567d1956593f8e76b8a3118a2ac0434eb2e1ead60f607e3','exact dispatch source and witness instructions')
 prior_q=old['receipts']['actual_current_six_base_after_terrain_hold'];rp=st/'stage-receipt.json';r=read(rp);mp=st/'native-only-manifest.json';m=read(mp)
 need(sha(rp)==pins['stage_sha256'] and sha(mp)==r['manifest_sha256']==pins['manifest_sha256'],'exact sealed adopted stage')
 need(r.get('actual_current_source_receipt_sha256')==pins['source_sha256'] and r.get('actual_current_import_receipt_sha256')==pins['import_sha256'] and r.get('actual_export_sha256')==pins['export_sha256'] and r.get('transport_variant')=='r179-exclusive-verified-mainpack-adoption' and r.get('native_only_private') and not r.get('public'),'exact source/import/export/adoption')
 flags=m['private_user_args'];need(flags==pins['flags'] and flags[-1]=='--r272-private-six-balanced-web' and len(flags)==16 and not any('ibl' in x or 'msaa' in x for x in flags),'exact six private flags only')
 files=r['files'];need(set(files)=={p.relative_to(st).as_posix() for p in st.rglob('*') if p.is_file() and p!=rp},'exact closed stage files')
 for k,v in files.items():
  p=st/k;need(not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'stage exact '+k)
 need(m['pack']['sha256']==r['pack_sha256']==pins['pack_sha256'] and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256'],'actual pack and adoption glue')
 need(shutil.disk_usage(a.out.parent).free>=100*1024**2 and shutil.disk_usage('/tmp').free>=128*1024**2,'safe disk headroom')
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+480
 out={'schema':'vc-r302-six-native-hud-woodland-play-match/1','private':True,'public':False,'phone_verified':False,'stage_sha256':sha(rp),'source_sha256':pins['source_sha256'],'import_sha256':pins['import_sha256'],'export_sha256':pins['export_sha256'],'pack_sha256':m['pack']['sha256'],'actual_native_event_time_dispatch_authoritative':True,'actual_host_compact_age_diagnostic_only_at_down':True,'actual_compact_current_aim_age_limit_ms':100,'actual_native_selection_dispatch_pass':False,'actual_native_move_dispatch_pass':False,'actual_woodland_bracket_qualified':False,'actual_woodland_packed_auth_bracket_qualified':False,'actual_hud_geometry_bracket_qualified':False,'actual_hud_portrait_before_or_selected_qualified':False,'actual_native_route_compact_selected_crosscheck':False,'actual_masonry_bracket_qualified':False,'actual_forecourt_bracket_qualified':False,'actual_selection_aim_fresh_at_down':False,'actual_move_aim_fresh_at_down':False,'actual_stale_aim_inconclusive':False,'actual_worker_selection_pass':False,'actual_idle_soldier_selection_pass':False,'actual_terrain_bracket_qualified':False,'actual_same_r297_opening_ground_projection':False,'actual_route_pass':False,'actual_selection_pass':False,'actual_move_pass':False,'actual_arrival_pass':False,'actual_pause_return_pass':False,'actual_screenshot_pass':False,'actual_browser_run':True,'pass':False,'failure':None,'blocked_phase':None,'errors':[],'receipts':{},'touches':{},'responses':[]}
 def persist():(a.out/'receipt.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**kw):super().__init__(*x,directory=str(st),**kw)
  def do_GET(self):
   u=urlsplit(self.path)
   if u.query or u.fragment or u.path[1:] not in files:self.send_error(404);return
   super().do_GET()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
 ver=pins['readback_version']
 init=(D/'webgl-actual-target-witness.js').read_text()+"""
 const orig=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__vcR284GL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
 window.__vcR284Readback=()=>window.ValleyCrownVERSIONNativeOnlyReadback?.();
 window.__vcR284Touches=[];for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{const r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,a=window.ValleyCrownR289CurrentAim,at=performance.now();window.__vcR284Touches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id,domHit:document.elementFromPoint(e.clientX,e.clientY)?.id==='canvas',point:[e.clientX,e.clientY],at,routeEpoch:r?.epoch,model:r?.model_instance,routeAge:r?at-r.published_browser_ms:null,sixAge:n?at-n.published_browser_ms:null,sixModel:n?.actual_model_instance,sixTick:n?.tick,picked:n?.picked,compactAge:a?at-a.published_browser_ms:null,compactModel:a?.model,compactEpoch:a?.route_epoch,compactSequence:a?.sequence,compactTick:a?.tick,compactViewport:a?.viewport,compactRows:a?.rows,compactPicked:a?.picked});},{capture:true,passive:true});
 """.replace('VERSION',ver)
 gates=(D/'proof-gates.mjs').read_text().replace('export function','function')
 # null guard for first initial frame: fresh(r,now) short-circuits.
 obs='()=>{'+gates+(D/'observe.js').read_text()+';return observeSix();}'
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r284-six-',dir=str(a.out)) as profile:
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')},args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAP[0],'height':CAP[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort());page.add_init_script(init)
   page.on('pageerror',lambda x:out['errors'].append(str(x)));page.on('console',lambda x:out['errors'].append(x.text[:1500]) if any(z in x.text.lower() for z in ('script error','shader error','parse error','shader compilation failed','invalid call. nonexistent')) else None);page.on('response',lambda x:out['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def wait(label,test,sec):
    end=min(deadline,time.monotonic()+sec);q=None
    while time.monotonic()<end:
     need(not out['errors'],'source/page error');q=page.evaluate(obs)
     if test(q):out['receipts'][label]=q;persist();return q
     page.wait_for_timeout(250)
    out['blocked_phase']=label;out['last_observation']=q;persist();raise RuntimeError('HOLD '+label)
   def tap(label,q,p,match=None,require_six_fresh=True):
    need(label not in out['touches'] and all(math.isfinite(x) for x in p) and page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",p),'exact actual DOM canvas hit')
    before=len(q['events']);out['touches'][label]={'point':p,'before_route_sequence':q['r']['sequence'],'screenshot_not_input':True};persist()
    page.touchscreen.tap(*p)
    after=wait(label+'_events',lambda z:len(z['events'])>=before+2,15);events=after['events'][before:]
    out['touches'][label]['events']=events;persist();need(len(events)==2 and [x['type'] for x in events]==['pointerdown','pointerup'] and all(x['trusted'] and x['pointerType']=='touch' and x['target']=='canvas' and x['domHit'] for x in events),'one trusted actual canvas touch pair')
    down=events[0];need(fresh(down['routeAge']) and down['routeEpoch']==q['r']['epoch'],'actual fresh native route touch event')
    if match:need(down['model']==match[1] and down['sixModel']==match[1] and (not require_six_fresh or fresh(down['sixAge'])),'same current six native model and event')
   # Fresh compact poll returns a candidate; issue input as next browser command.
   # No screenshot, native call, extra DOM evaluation, persistence or logging between.
   compact=(D/'compact.js').read_text()
   def acquire_and_tap(label,cfg,seconds):
    need(label not in out['touches'],'one physical attempt only')
    expr='()=>{'+compact+';return compactCandidate('+json.dumps(cfg,separators=(',',':'))+');}'
    try:target=page.wait_for_function(expr,timeout=min(int(seconds*1000),int((deadline-time.monotonic())*1000)),polling='raf').json_value()
    except Exception as e:out['blocked_phase']=label+'_fresh_compact_candidate';out['actual_stale_aim_inconclusive']=True;persist();raise
    out['touches'][label]={'actual_touch_attempted':True,'target':target}
    page.touchscreen.tap(*target['point'])
    # Persist only once the trusted touch was issued.
    out['touches'][label]={'target':target,'point':target['point'],'actual_no_intervening_action':True};persist()
    q=wait(label+'_events',lambda q:len(q['events'])>=2 and q['events'][-2]['type']=='pointerdown' and q['events'][-1]['type']=='pointerup' and q['events'][-2]['at']>=target['observed_browser_ms'],15)
    ev=q['events'][-2:];out['touches'][label]['events']=ev;persist()
    need(all(e['trusted'] and e['pointerType']=='touch' and e['target']=='canvas' and e['domHit'] for e in ev),'actual trusted physical canvas down/up')
    down=ev[0];aim=target['aim'];actor=target['actor'];need(down.get('model')==cfg['model'] and down.get('routeEpoch')==cfg['epoch'],'actual browser touch same native route identity; age diagnostic only')
    live=next((x for x in down.get('compactRows') or [] if x['id']==actor['id']),None)
    view=down.get('compactViewport') or [];point=down.get('point') or [];dt=down['at']-target['observed_browser_ms']
    fresh_aim=bool(live and down.get('compactModel')==aim['model']==cfg['model'] and down.get('compactEpoch')==aim['route_epoch']==cfg['epoch'] and isinstance(down.get('compactSequence'),int) and down['compactSequence']>=aim['sequence'] and isinstance(down.get('compactAge'),(float,int)) and 0<=down['compactAge']<=100 and fresh(down.get('routeAge')) and down.get('model')==cfg['model'] and down.get('routeEpoch')==cfg['epoch'] and 0<=dt<=100)
    if cfg['selected'] is None:
     actual_logical=[view[0]+point[0]*view[2]/CAP[0],view[1]+point[1]*view[3]/CAP[1]] if len(view)==4 and len(point)==2 else []
     dist=math.dist(actual_logical,live['point']) if live and len(actual_logical)==2 else None
     host_ok=fresh_aim and live.get('native_classifier_direct_id')==actor['id'] and live.get('stationary_across_ticks') is True and live.get('cell')==actor['cell'] and isinstance(dist,(float,int)) and dist<=1.0
     out['actual_selection_aim_fresh_at_down']=bool(host_ok);out['actual_selection_down_diagnostic']={'actual_down_minus_observation_ms':dt,'actual_compact_age_at_down_ms':down.get('compactAge'),'actual_point_delta_logical_px':dist,'actual_observed_selection_row':live}
    else:
     host_ok=fresh_aim and down.get('compactPicked')==[cfg['selected']] and live.get('cargo')==0
     out['actual_move_aim_fresh_at_down']=bool(host_ok);out['actual_move_down_diagnostic']={'actual_down_minus_observation_ms':dt,'actual_compact_age_at_down_ms':down.get('compactAge'),'actual_observed_selection_row':live}
    # Host aim freshness cannot substitute for actual R291 native event-time result.
    out['actual_host_aim_stale_at_'+label]=not bool(host_ok);persist()
    baseline=target['dispatch_baseline']['last_serial']
    try:q=wait(label+'_actual_native_dispatch_pair',lambda q:native_pair(q,baseline,ev,cfg['model'],cfg['epoch']) is not None,35)
    except Exception:
     out['actual_native_pair_missing_or_mismatched']=True;out['actual_stale_aim_inconclusive']=not bool(host_ok);persist();raise
    pair=native_pair(q,baseline,ev,cfg['model'],cfg['epoch']);out['touches'][label]['actual_native_dispatch_pair']=pair;persist()
    down_native,up_native=pair
    if cfg['selected'] is None:
     ok=down_native.get('native_direct_own_id')==actor['id']==up_native.get('native_direct_own_id') and down_native.get('native_direct_own_actor',{}).get('id')==actor['id'] and up_native.get('native_direct_own_actor',{}).get('id')==actor['id'] and down_native['before']['picked']==[] and up_native['after']['picked']==[actor['id']] and up_native['after'].get('pending')=='' and down_native['before'].get('pending')==''
     out['actual_native_selection_dispatch_pass']=bool(ok)
     need(ok,'actual native classifier or selection transition mismatch')
    else:
     old=actorrow(down_native['before'],actor['id']);new=actorrow(up_native['after'],actor['id']);ground=up_native.get('native_current_visible_ground_cell')
     ok=bool(old and new and down_native['before']['picked']==[actor['id']] and up_native['after']['picked']==[actor['id']] and old['cargo']==0 and old['mode']!='build' and ground==cfg['goal']['cell'] and down_native.get('native_current_visible_ground_cell')==ground and new.get('goal')==ground and old.get('goal')!=ground and new.get('mode')=='move' and new.get('path_count',0)>0)
     out['actual_native_move_dispatch_pass']=ok;out['actual_native_move_goal']=ground;out['actual_native_move_pre_actor']=old;out['actual_native_move_post_actor']=new
     need(ok,'actual native ground command acceptance or goal/path mismatch')
    persist();return target
   def snap(name,q):
    p=a.out/name;need(not p.exists(),'no capture overwrite');p.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True))
    with Image.open(p) as im:
     need(im.size==tuple(CAP) and im.format=='PNG','actual screenshot dimensions')
     im.verify()
    with Image.open(p) as im:
     rgb=im.convert('RGB');samples=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];luma=[(77*r+150*g+29*b)/256 for r,g,b in samples]
     need(len(set(samples))>=32 and max(luma)-min(luma)>=16,'actual nonuniform compositor frame')
    return p
   page.goto(origin+'/'+r['entry'],wait_until='domcontentloaded',timeout=60000)
   q=wait('actual_native_hub_default_four',lambda q:hub(q,m,4,'mode_6'),100)
   tap('choose_six',q,button(q,'mode_6'));q2=wait('actual_native_hub_selected_six',lambda q:hub(q,m,6,'start_selected'),25)
   need(q['r']['scene_instance']==q2['r']['scene_instance'] and q['r']['epoch']==q2['r']['epoch'],'same real title instance')
   tap('start_six',q2,button(q2,'start_selected'))
   op=wait('actual_six_native_active',lambda q:active(q,m),180);same=ident(op);out['actual_route_pass']=True;persist()
   # Give the exact current material a bounded natural settle. No false
   # art claim if binding not observed; preserve actual base game screenshot.
   if not (terrain(op) and woodland(op) and all(castle(op)) and hud(op)[0]):
    try:op=wait('actual_current_2k_terrain_before_capture',lambda q:active(q,m,same) and terrain(q) and woodland(q) and all(castle(q)) and hud(q)[0],75)
    except Exception:
     out['actual_optional_terrain_hold']=out.get('blocked_phase');out['blocked_phase']=None;persist()
     op=wait('actual_current_six_base_after_terrain_hold',lambda q:active(q,m,same),15)
   # Actual opening screenshot is deliverable if later mechanics HOLD.
   img=snap('actual-r302-six-opening-1280x720.png',op)
   after=wait('actual_six_opening_raster_bracket',lambda q:active(q,m,same) and q['draw']['count']>op['draw']['count'],35)
   out['actual_same_r297_opening_ground_projection']=same_projection(op,prior_q) and same_projection(after,prior_q)
   out['actual_woodland_packed_auth_bracket_qualified']=woodland_auth(op) and woodland_auth(after)
   out['actual_hud_geometry_bracket_qualified']=hud(op)[0] and hud(after)[0];out['actual_hud_portrait_before_or_selected_qualified']=bool(hud(op)[1] and hud(after)[1]);out['actual_hud_opening_scope']={'pre':op['n'].get('r301_native_hud'),'post':after['n'].get('r301_native_hud'),'actual_pinned_visible_portraits_pre':hud(op)[1],'actual_pinned_visible_portraits_post':hud(after)[1]}
   out['actual_woodland_bracket_qualified']=woodland(op) and woodland(after) and {x['stock'] for x in op['n']['r293_native_woodland']['actual_current_groves']}=={x['stock'] for x in after['n']['r293_native_woodland']['actual_current_groves']}
   out['actual_masonry_bracket_qualified']=castle(op)[0] and castle(after)[0];out['actual_forecourt_bracket_qualified']=castle(op)[1] and castle(after)[1]
   out['actual_visual_binding_scope']={'woodland_pre':op['n'].get('r293_native_woodland'),'woodland_post':after['n'].get('r293_native_woodland'),'keep_pre':op['n'].get('r142_native_keep'),'keep_post':after['n'].get('r142_native_keep'),'actual_bark_and_leaf_normals_not_2k':True,'actual_optional_curtain_observed_current':castle(op)[0] and castle(after)[0],'manual_visual_quality_pending':True}
   out['actual_terrain_bracket_qualified']=terrain(op) and terrain(after) and not out['errors'] and op['canvas']['gl'].get('maxTextureImageUnits',0)>0 and after['canvas']['gl'].get('maxTextureImageUnits',0)>0
   out['actual_terrain_scope']={'pre':op['n'].get('r142_native_ground'),'post':after['n'].get('r142_native_ground'),'original_roughness_bound':False,'actual_prior_r297_ground':prior_q['n'].get('r142_native_ground'),'prior_screenshot_sha256':old['screenshot']['sha256'],'actual_same_projection_not_full_camera_pose':out['actual_same_r297_opening_ground_projection'],'actual_existing_gl_limits_pre':op['canvas']['gl'],'actual_existing_gl_limits_post':after['canvas']['gl'],'source_declared_sampler2D_count':23,'actual_gpu_sampler_active_count_measured':False,'actual_shader_error_count':len(out['errors']),'source_road_rg8_format_verified_by_pinned_source_only':True,'actual_gpu_texture_format_or_coverage_percent_measured':False,'actual_fog_route_and_current_road_binding_qualified':out['actual_terrain_bracket_qualified'],'actual_iPhone_compatible':False}
   out['actual_screenshot_pass']=True;out['screenshot']={'path':img.name,'sha256':sha(img),'actual_native_tick_bracket':[op['r']['tick'],after['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True,'scope':'opening real current 6P native frame; not play command proof'};persist()
   # Exact stable idle spear8 route from prior R290, one physical attempt.
   cfg={'model':same[1],'epoch':same[2],'selected':None,'allowIdleSoldier':True}
   chosen=acquire_and_tap('stable_actor_select',cfg,50);actor=chosen['actor']['id']
   need(actor==8 and chosen['actor']['kind']=='spear','exact R290 stable spear route')
   selected=wait('actual_native_actor_selected_route_compact',lambda q:compact_selected(q,m,same,actor),45)
   out['actual_native_route_compact_selected_crosscheck']=True;out['actual_hud_selected_scope']={'current':selected['n'].get('r301_native_hud'),'actual_geometry_qualified':hud(selected)[0],'actual_pinned_visible_portraits':hud(selected)[1]};out['actual_hud_portrait_before_or_selected_qualified']=out['actual_hud_portrait_before_or_selected_qualified'] or bool(hud(selected)[1])
   out['actual_selection_pass']=True;out['actual_idle_soldier_selection_pass']=True
   out['actual_selection_scope']='idle spear8; worker selection unverified';persist()
   # Actual screenshot only to choose visually empty grass on real map;
   # no hidden authoritative data or synthetic state. Native goal corroboration mandatory.
   current=snap('actual-r302-six-selected-current-ground-reference.png',selected)
   opt=wait('actual_fog_visible_projected_candidate',lambda q:worker_selected(q,m,same,actor) and len(q.get('groundCandidates',[]))>0,25)
   candidates=[]
   with Image.open(current) as im:
    rgb=im.convert('RGB')
    for x in opt['groundCandidates']:
     px,py=[int(round(v)) for v in x['css']];samples=[rgb.getpixel((px+dx,py+dy)) for dx,dy in ((0,0),(-4,0),(4,0),(0,-4),(0,4))]
     # Conservative grass/ground pixel filter; no assertion of native empty
     # until actual exact native goal + mode are observed.
     if all(g>=r*.9 and g>b*1.10 and 35<g<220 for r,g,b in samples):
      candidates.append(x)
   need(candidates,'no current visually ground-like visible candidate; no move attempted')
   goal=candidates[0];origin_cell=opt['r']['own_selected'][0]['cell'];out['actual_move_candidate']={'candidate':goal,'origin':origin_cell,'actual_current_ground_reference_sha256':sha(current),'native_empty_prevalidated':False};persist()
   cfg={'model':same[1],'epoch':same[2],'selected':actor,'allowIdleSoldier':False,'ground':opt['n']['ground'],'goal':goal}
   chosen_move=acquire_and_tap('direct_ground_move',cfg,25)
   origin_cell=out['actual_native_move_pre_actor']['cell'];out['actual_move_candidate']['origin_at_native_event_time_down']=origin_cell;persist()
   moved=wait('actual_native_ground_move',lambda q:worker_selected(q,m,same,actor) and q['r']['own_selected'][0]['cell']!=origin_cell and q['r']['own_selected'][0]['visible_goal']==goal['cell'] and (q['r']['own_selected'][0]['mode']=='move' or q['r']['own_selected'][0]['cell']==goal['cell']),50)
   out['actual_move_pass']=True;persist()
   arrived=wait('actual_native_arrival',lambda q:worker_selected(q,m,same,actor) and q['r']['own_selected'][0]['cell']==goal['cell'],45);out['actual_arrival_pass']=True;persist()
   final=snap('actual-r302-six-actor-arrival-1280x720.png',arrived)
   end=wait('actual_six_move_raster_bracket',lambda q:active(q,m,same) and q['draw']['count']>arrived['draw']['count'],30)
   out['movement_screenshot']={'path':final.name,'sha256':sha(final),'actual_native_tick_bracket':[arrived['r']['tick'],end['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True};persist()
   # Optional pause and actual native return, no safety mutation, no retry.
   if deadline-time.monotonic()>35:
    try:
     z=wait('actual_pause_available',lambda q:active(q,m,same) and button(q,'pause') is not None,10);tap('pause',z,button(z,'pause'),same)
     z=wait('actual_paused_return_available',lambda q:base(q,m) and ident(q)==same and q['r'].get('paused') is True and button(q,'return_title') is not None,12);tap('return_title',z,button(z,'return_title'),same,False)
     z=wait('actual_return_confirmation',lambda q:base(q,m) and ident(q)==same and q['r'].get('paused') is True and button(q,'confirm_return') is not None,12);tap('confirm_return',z,button(z,'confirm_return'),same,False)
     z=wait('actual_shared_hub_return',lambda q:hub(q,m,4) and q['r']['scene_instance']!=same[0],30);out['actual_pause_return_pass']=True;persist()
    except Exception as e:out['optional_pause_return_hold']=repr(e);persist()
   ctx.close()
 except Exception as e:out['failure']=repr(e);persist()
 finally:srv.shutdown();srv.server_close()
 out['pass']=bool(out['actual_route_pass'] and out['actual_selection_pass'] and out['actual_native_selection_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck'] and out['actual_move_pass'] and out['actual_native_move_dispatch_pass'] and out['actual_arrival_pass'] and out['actual_screenshot_pass'] and 'movement_screenshot' in out and not out['failure'] and not out['errors']);out['elapsed_seconds']=time.monotonic()-start;persist();print(json.dumps({k:out.get(k) for k in ('pass','actual_route_pass','actual_selection_pass','actual_move_pass','actual_screenshot_pass','actual_pause_return_pass','blocked_phase','failure')}));return 0 if out['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
