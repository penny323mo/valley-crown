#!/usr/bin/env python3
"""One genuine current 2P private route, physical selection and actual native move; no synthetic state."""
import pathlib as P,hashlib,json,time,base64,math,threading,os,argparse,tempfile
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=P.Path(__file__).resolve().parent;W=D.parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p):return json.loads(p.read_text())
def need(ok,why):
 if not ok:raise ValueError(why)
CAP=[1168,540]
PINS=get(D/'frozen-pins.json') if (D/'frozen-pins.json').is_file() else {}
VER=PINS.get('readback_version','R251')
INIT=(D/'webgl-actual-target-witness.js').read_text()+"""
const originalGetContext=HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(originalGetContext,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__r251ActualGL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
window.__r251Physical=[];
for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{const r=window.ValleyCrownR222NativeRoute,d=window.ValleyCrownR87NativeReadback,a=window.ValleyCrownR247DuelAim,at=performance.now();window.__r251Physical.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id,actualDomHit:document.elementFromPoint(e.clientX,e.clientY)?.id==='canvas',point:[e.clientX,e.clientY],routeSequence:r?.sequence,routeEpoch:r?.epoch,model:r?.model_instance,routeAge:Number.isFinite(r?.published_browser_ms)?at-r.published_browser_ms:null,duelAge:Number.isFinite(d?.published_browser_ms)?at-d.published_browser_ms:null,aimAge:Number.isFinite(a?.published_browser_ms)?at-a.published_browser_ms:null,aimModel:a?.model_instance,aimEpoch:a?.route_epoch,aimSequence:a?.sequence,aimCell:a?.candidate?.cell,aimSelectionActor:a?.selection_candidate?.actor,aimMoveKind:a?.candidate?.actual_native_move_kind});},{capture:true,passive:true});
"""
OBS="""()=>{const r=window.ValleyCrownR222NativeRoute,d=window.ValleyCrownR87NativeReadback,a=window.ValleyCrownR247DuelAim,b=window.ValleyCrownR251NativeOnlyReadback?.(),c=document.querySelector('#canvas'),x=c?.getBoundingClientRect(),s=c&&getComputedStyle(c),g=window.__r127GLWitness,gl=c&&g?.actualAnyDrawCount>0&&window.__r251ActualGL?.canvas===c?window.__r251ActualGL:null,now=performance.now(),hit=(candidate)=>{const p=candidate?.point,v=r?.viewport;if(!Array.isArray(p)||p.length!==2||!Array.isArray(v)||v.length!==4||!x)return false;return document.elementFromPoint(x.x+p[0]*x.width/v[2],x.y+p[1]*x.height/v[3])?.id==='canvas';};return {actualSelectionDomHit:hit(a?.selection_candidate),actualMoveDomHit:hit(a?.candidate),route:r??null,duel:d??null,aim:a??null,aimAge:a?now-a.published_browser_ms:null,boot:b?{schema:b.schema,booted:b.booted,actualPackAdoption:b.actualPackAdoption}:null,routeAge:r?now-r.published_browser_ms:null,duelAge:d?now-d.published_browser_ms:null,canvas:c?{rect:[x.x,x.y,x.width,x.height],backing:[c.width,c.height],opacity:s.opacity,visible:s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)===1,actualGL:gl?{notLost:!gl.isContextLost(),drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight]}:null}:null,draw:g?{count:g.actualAnyDrawCount,age:now-g.actualAnyLastDrawBrowserMs,method:g.actualAnyLastDrawMethod}:null,events:window.__r251Physical??[],sw:!!navigator.serviceWorker?.controller,oldFour:!!window.ValleyCrownSpacingReadback,oldParallel:!!window.ValleyCrownParallelFrontsReadback,oldSix:!!window.ValleyCrownR122SixNativeReadback};}"""
OBS=OBS.replace("ValleyCrownR251NativeOnlyReadback","ValleyCrown"+VER+"NativeOnlyReadback")
def fresh(n):return isinstance(n,(int,float)) and 0<=n<=1500
def ident(q):
 r=q['route'];return [r['scene_instance'],r['model_instance'],r['epoch']]
def base(q,m,require_route_fresh=True):
 r=q.get('route') or {};b=q.get('boot') or {};c=q.get('canvas') or {};ad=b.get('actualPackAdoption') or {}
 return b.get('schema')==f'vc-{VER.lower()}-native-only-private-visual-readback/1' and b.get('booted') is True and r.get('schema')=='vc-r222-private-native-duel-route/1' and r.get('private') is True and not r.get('public') and r.get('native_canvas_only') is True and r.get('native_duel_command_host') is False and r.get('web_admission')==[2,4] and (not require_route_fresh or fresh(q.get('routeAge'))) and not r.get('pending') and c.get('visible') and c.get('backing')==CAP and c.get('rect')==[0,0,*CAP] and not q.get('sw') and ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path']
def hub(q,m,chosen,action=None):
 if not base(q,m):return False
 r=q['route'];d=r.get('title_observation') or {};t=r.get('title_modes') or {};rows=r.get('buttons') or []
 if r.get('state')!='hub' or r.get('current_count')!=4 or d.get('schema')!='vc-r222-live-concrete-native-title/1' or d.get('actual_observed_script')!=d.get('actual_expected_script') or d.get('actual_expected_script')!='res://frontier_r122_cinematic_direct_title.gd' or not all(d.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')):return False
 if t.get('actual_router_admitted_modes')!=[2,4] or t.get('actual_selected_count')!=chosen or t.get('actual_layout_hold') is not False or t.get('actual_default_four')!=(chosen==4):return False
 if len(rows)!=3 or {x.get('action') for x in rows}!={'mode_2','mode_4','start_selected'} or len({x.get('actual_instance') for x in rows})!=3:return False
 if any(x.get('actual_exact_connected_callback') is not True or x.get('pressed_connections')!=1 or not x.get('actual_instance') for x in rows):return False
 selected=[x for x in rows if x.get('actual_selected') is True]
 primary=next(x for x in rows if x['action']=='start_selected')
 if len(selected)!=1 or selected[0]['action']!='mode_'+str(chosen) or primary.get('actual_selected_count')!=chosen or primary.get('name')!=('NewSpacingFour' if chosen==4 else 'R158StartNativeMatch'+str(chosen)):return False
 if action is not None:
  b=next((x for x in rows if x['action']==action),None)
  if b is None:return False
  vp=r['viewport'];scale_x=q['canvas']['rect'][2]/vp[2];scale_y=q['canvas']['rect'][3]/vp[3]
  if b['clip'][2]*scale_x<44 or b['clip'][3]*scale_y<44:return False
 return True
def duel(q,m,same=None):
 if not base(q,m):return False
 r=q['route'];d=q.get('duel') or {};g=q.get('draw') or {};gl=q['canvas'].get('actualGL') or {}
 return r.get('state')=='duel' and r.get('current_count')==2 and r.get('seats')==2 and r.get('bot_count')==1 and r.get('human_seat')==0 and r.get('width')==197 and r.get('hex') is False and r.get('keep_nodes')==2 and r.get('view_script')=='res://frontier_r62_duel_art_view.gd' and r.get('model_script')=='res://frontier_v17_civic_crossroads_timber_match.gd' and r.get('native_identity')=='v17_civic_crossroads_timber_model_2p_v1' and r.get('geometry')=='v15_civic_crossroads_2p_geometry_v1' and r.get('fog_size')==197**2 and 0<r.get('current_fog_nonzero',0)<=r.get('explored_fog_nonzero',0)<197**2 and r.get('input_allowed') is True and r.get('save_mode')=='fresh_only_codec_unqualified' and r.get('actual_no_save_button') is True and r.get('static_resources',{}).get('authored_equal') is True and bool(r.get('model_instance')) and bool(r.get('scene_instance')) and (same is None or ident(q)==same) and fresh(q.get('duelAge')) and d.get('schema')=='vc-r87-duel-native-web-readback/1' and d.get('active') is True and d.get('model_bound') is True and d.get('geometry')==r['geometry'] and d.get('model')==r['native_identity'] and d.get('route_epoch')==r['epoch'] and d.get('width')==197 and d.get('seats')==2 and d.get('fog_size')==197**2 and d.get('native_canvas_only') is True and d.get('renderer_created') is False and d.get('native_draw_lease') is False and d.get('input_allowed') is True and not q.get('oldFour') and not q.get('oldParallel') and not q.get('oldSix') and gl.get('notLost') is True and gl.get('drawingBuffer')==CAP and g.get('count',0)>0 and fresh(g.get('age'))
def compact_route(q,m,same=None):
 # Native current compact publication + actual native event is the input authority;
 # independent full route and duel publications are retained for identity/diagnostics.
 if not base(q,m,False):return False
 r=q['route'];d=q.get('duel') or {};g=q.get('draw') or {};gl=q['canvas'].get('actualGL') or {}
 return r.get('state')=='duel' and r.get('current_count')==2 and r.get('seats')==2 and r.get('bot_count')==1 and r.get('human_seat')==0 and r.get('width')==197 and r.get('hex') is False and r.get('keep_nodes')==2 and r.get('view_script')=='res://frontier_r62_duel_art_view.gd' and r.get('model_script')=='res://frontier_v17_civic_crossroads_timber_match.gd' and r.get('native_identity')=='v17_civic_crossroads_timber_model_2p_v1' and r.get('geometry')=='v15_civic_crossroads_2p_geometry_v1' and r.get('fog_size')==197**2 and 0<r.get('current_fog_nonzero',0)<=r.get('explored_fog_nonzero',0)<197**2 and r.get('input_allowed') is True and r.get('save_mode')=='fresh_only_codec_unqualified' and r.get('actual_no_save_button') is True and r.get('static_resources',{}).get('authored_equal') is True and bool(r.get('model_instance')) and bool(r.get('scene_instance')) and (same is None or ident(q)==same) and gl.get('notLost') is True and gl.get('drawingBuffer')==CAP and g.get('count',0)>0 and fresh(g.get('age')) and not q.get('oldFour') and not q.get('oldParallel') and not q.get('oldSix') and compact_native_aim(q)
def compact_native_aim(q):
 a=q.get('aim') or {};r=q['route']
 return a.get('schema')=='vc-r247-duel-current-selection-loaded-move-aim/1' and fresh(q.get('aimAge')) and a.get('model_instance')==r.get('model_instance') and a.get('route_epoch')==r.get('epoch') and a.get('actual_current_scope') is True and a.get('actual_readonly_no_dispatch') is True and a.get('actual_hidden_data_disclosed') is False and a.get('actual_authority_path_search_called') is False
def current_hud(q):
 h=(q.get('duel') or {}).get('r239_duel_field_hud') or {}
 return h.get('schema')=='vc-r239-duel-native-field-instrument/1' and h.get('actual_mounted') is True and h.get('actual_duel_route') is True and h.get('actual_4p_layout_reused') is True and h.get('actual_geometry_hold') is False and h.get('actual_css_measured') is True and h.get('actual_unsupported_worker_control_hidden') is True and not h.get('actual_raster_verified') and len(h.get('actual_safe_rect',[]))==4

def clear(d,p):
 vw,vh=d['viewport'];return 16<p[0]<vw-16 and 16<p[1]<vh-16 and not any(x-6<=p[0]<=x+w+6 and y-6<=p[1]<=y+h+6 for x,y,w,h in d['world_input_exclusions'])
def scale(q,p,v):
 x,y,w,h=q['canvas']['rect'];return [x+p[0]*w/v[0],y+p[1]*h/v[1]]
def actual_hit(kind,body,actor,p):
 if kind=='native_original_direct':return True
 if kind!='native_current_body_bounded' or not isinstance(body,dict) or body.get('actor')!=actor or body.get('actual_source_skin_bound') is not True or body.get('actual_animated_pixel_mask') is not False:return False
 r=body.get('actual_body_rest_projected_rect');center=body.get('point');pad=body.get('actual_forgiving_padding');radius=body.get('actual_anchor_radius');h=body.get('actual_body_projected_height')
 if not isinstance(r,list) or len(r)!=4 or not isinstance(center,list) or len(center)!=2 or not isinstance(p,list) or len(p)!=2 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in [*r,*center,*p,pad,radius,h]):return False
 x,y,w,rh=r
 return 8<=h<=90 and h==rh and 1<=w<=1.8*h and 3<=pad<=7 and 10<=radius<=22 and x-pad<=p[0]<=x+w+pad and y-pad<=p[1]<=y+rh+pad and math.dist(center,p)<=radius
def event_hit(x,actor):
 d=x.get('actual_current_hit_diagnostic') or {}
 return d.get('actual_no_prior_id_target_override') is True and d.get('prior_published_actor')==actor and d.get('actual_live_rejection_reason')=='' and actual_hit(d.get('actual_live_hit_kind'),d.get('actual_current_hit_body'),actor,x.get('actual_screen'))
def selection_target(q):
 a=q.get('aim') or {};g=a.get('selection_candidate') or {};p=g.get('point')
 if q.get('actualSelectionDomHit') is not True or a.get('actual_selected_worker') or g.get('actual_native_direct_classifier') is not True or g.get('actual_native_clear_structure') is not True or g.get('actual_current_native_move_eligible') is not True or g.get('actual_native_move_kind') not in ('ordinary_empty','loaded_manual') or g.get('actual_render_pose_stable_ms',0)<900 or not actual_hit(g.get('actual_native_hit_kind'),g.get('actual_current_body_projection'),g.get('actor'),p) or g.get('actual_model_tick')!=a.get('tick') or not isinstance(g.get('actor'),int) or not isinstance(p,list) or len(p)!=2 or not all(isinstance(z,(int,float)) and math.isfinite(z) for z in p):return None
 return {'actor':g['actor'],'logical':p,'point':scale(q,p,q['route']['viewport'][2:]),'native_model':a['model_instance'],'native_epoch':a['route_epoch'],'aimSequence':a['sequence'],'native_ms':a['native_ms'],'actual_source_native_first_selection':g}
def accepted_native_selection(q,g):
 a=q.get('aim') or {};rows=a.get('events') or []
 if not compact_native_aim(q) or a.get('model_instance')!=g['native_model'] or a.get('route_epoch')!=g['native_epoch']:return None
 candidates=[x for x in rows if x.get('kind')=='first_selection' and x.get('actual_model_instance')==g['native_model'] and x.get('route_epoch')==g['native_epoch'] and x.get('candidate_sequence',-1)>=g['aimSequence'] and x.get('native_event_ms',-1)>=g['native_ms'] and x.get('actual_candidate_actor')==g['actor'] and x.get('actual_current_native_direct_own_actor')==g['actor'] and x.get('actual_selection_candidate_matched') is True and x.get('actual_native_first_worker_eligible') is True and event_hit(x,g['actor']) and fresh(x.get('native_candidate_age_ms')) and not x.get('canceled') and isinstance(x.get('actual_screen'),list) and math.dist(x['actual_screen'],g['logical'])<=2.0]
 for up in candidates:
  if up.get('down') is not False or up.get('actual_same_selection_down_candidate') is not True or up.get('actual_native_selection_accepted') is not True or up.get('after',{}).get('id')!=g['actor']:continue
  down=next((x for x in candidates if x.get('down') is True and x.get('index')==up.get('index') and x.get('native_event_ms',-1)<=up.get('native_event_ms',-2)),None)
  if down and a.get('actual_selected_worker',{}).get('id')==g['actor']:return {'down':down,'up':up}
 return None
def ground_target(q,wid):
 a=q.get('aim') or {};r=q['route'];g=a.get('candidate') or {};w=a.get('actual_selected_worker') or {}
 if q.get('actualMoveDomHit') is not True or not compact_native_aim(q) or w.get('id')!=wid or w.get('cargo',0)<=0 or a.get('actual_selected_move_eligible') is not True or a.get('actual_loaded_manual_move_eligible') is not True or a.get('actual_selected_move_kind')!='loaded_manual':return None
 if g.get('actor')!=wid or g.get('actual_native_move_kind')!='loaded_manual' or g.get('actual_current_cargo')!=w['cargo'] or not all(g.get(k) is True for k in ('actual_visible_free','actual_exact_inverse_projection','actual_native_context_clear','actual_native_move_order_not_attempted','actual_loaded_manual_move_eligible')) or g.get('actual_visible_local_path_steps',0)<=0:return None
 cell=g.get('cell');p=g.get('point')
 if not isinstance(cell,list) or len(cell)!=2 or not all(isinstance(z,int) for z in cell) or cell==w.get('goal') or cell==w.get('cell') or not isinstance(p,list) or len(p)!=2 or not all(isinstance(z,(int,float)) and math.isfinite(z) for z in p):return None
 return {'actor':wid,'cell':cell,'logical':p,'point':scale(q,p,r['viewport'][2:]),'aimSequence':a['sequence'],'native_tick':a['tick'],'native_model':a['model_instance'],'native_epoch':a['route_epoch'],'actual_current_worker':w,'actual_source_native_aim':g}
def accepted_native_move(q,g,wid,event_ms_floor):
 a=q.get('aim') or {};rows=a.get('events') or [];cargo=g['actual_current_worker']['cargo'];material=g['actual_current_worker']['cargo_material']
 if not compact_native_aim(q) or a.get('model_instance')!=g['native_model'] or a.get('route_epoch')!=g['native_epoch']:return None
 candidates=[x for x in rows if x.get('kind')=='ground_move' and x.get('actual_model_instance')==g['native_model'] and x.get('route_epoch')==g['native_epoch'] and x.get('candidate_sequence',-1)>=g['aimSequence'] and x.get('native_event_ms',-1)>=event_ms_floor and x.get('actual_cell')==g['cell'] and x.get('before',{}).get('id')==wid and x['before'].get('cargo')==cargo and x['before'].get('cargo_material')==material and x.get('actual_native_move_kind')=='loaded_manual' and x.get('actual_candidate_matched') is True and x.get('actual_current_context_clear') is True and fresh(x.get('native_candidate_age_ms')) and not x.get('canceled') and isinstance(x.get('actual_screen'),list) and math.dist(x['actual_screen'],g['logical'])<=2.0]
 for up in candidates:
  if up.get('down') is not False or up.get('actual_same_down_candidate') is not True or up.get('actual_native_order_accepted') is not True or up.get('actual_loaded_cargo_provenance_preserved') is not True or up.get('after',{}).get('id')!=wid or up['after'].get('mode')!='move' or up['after'].get('goal')!=g['cell'] or up['after'].get('cargo')!=cargo or up['after'].get('cargo_material')!=material:continue
  down=next((x for x in candidates if x.get('down') is True and x.get('index')==up.get('index') and x.get('native_event_ms',-1)<=up.get('native_event_ms',-2)),None)
  if down:return {'down':down,'up':up}
 return None
def loaded_progress(q,g,wid):
 p=(q.get('aim') or {}).get('actual_move_progress') or {};w=g['actual_current_worker']
 if not compact_native_aim(q) or p.get('actor')!=wid or p.get('model_instance')!=g['native_model'] or p.get('route_epoch')!=g['native_epoch'] or p.get('target_cell')!=g['cell'] or p.get('start_cell')!=w['cell'] or p.get('move_kind')!='loaded_manual' or p.get('cargo')!=w['cargo'] or p.get('cargo_material')!=w['cargo_material']:return None
 return p
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=P.Path);ap.add_argument('out',type=P.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args();s=a.stage.resolve();pins=get(D/'frozen-pins.json');st=get(s/'stage-receipt.json');m=get(s/'native-only-manifest.json')
 prior=W/'vc-r216-native-duel-physical-browser-proof/receipt.json';old=get(prior)
 need(sha(prior)=='6d7bc079588290df726ab841aeb21457200685cc00e08965a5c98f8b079aa80d' and old.get('blocked_phase')=='actual_private_hub' and not old.get('actual_native_route_pass') and not old.get('actual_input_receipts') and old['last_observation']['route']['buttons']==[] and 'title_modes' not in old['last_observation']['route'],'exact prior actual HOLD, no physical action')
 route_source=W/pins['source_directory']/'project/frontier_r121_native_match_router.gd'
 aim_source=W/pins['source_directory']/'project/frontier_r235_duel_move_aim.gd'
 need(sha(aim_source)==pins['actual_aim_source_sha256'],'exact new current native selected-worker aim source')
 native_proof=W/'vc-r243-integrated-private-source/actual-native-loaded-receipt.json';npr=get(native_proof)
 current_source=W/pins['source_directory']/'project'
 prior_model= native_proof.parent/'project/frontier_v17_civic_crossroads_timber_match.gd'
 current_model=current_source/prior_model.name
 need(sha(current_model)==sha(prior_model)==pins['unchanged_loaded_model_sha256'],'exact unchanged prior proven native model; current view proof remains unverified before browser')
 need(sha(current_source/'frontier_r62_duel_art_view.gd')==pins['actual_duel_view_sha256'],'exact new current R247 native bounded hit view')
 r246=W/'vc-r246-native-duel-loaded-physical-hud-browser-proof/receipt.json';old246=get(r246)
 need(sha(r246)=='c54cbfbf0a171b4f92c56c7d409bba2f92abe159f3ff4cd5e936c00263d29f4a' and old246['actual_native_route_pass'] and old246['actual_screenshot_pass'] and not old246['actual_worker_selection_pass'] and not old246['actual_movement_order_pass'],'exact prior R246 actual physical selection HOLD preserved')
 need(sha(native_proof)==pins['actual_native_loaded_proof_sha256'] and npr['source_receipt_sha256']=='b0881ebb1c7577e43c6cde7322fb9e18f0fca5d21207f9b381f4472200fc2d2c' and npr['import_receipt_sha256']=='607bdf399e71eb0049ceb07370759fbd82777ca36fcf244188c376ca3e4450c5' and npr['actual_native_exit']==0 and npr['actual']['pass'] and not npr['actual']['actual_physical_input'] and not npr['actual_browser'] and not npr['actual_raster'] and sha(native_proof.parent/'actual-native-loaded.log')==npr['actual_native_log_sha256'],'exact prior R243 actual native loaded-waypoint proof, not current browser')
 old_move=W/'vc-r233-native-duel-physical-browser-proof/receipt.json';old_move_q=get(old_move)
 r238=W/'vc-r238-native-duel-aim-physical-browser-proof/receipt.json';r238_q=get(r238)
 need(sha(r238)=='3d17f1c8766d6abb17bf0f27b212e771c66708afc2440c7b4ce1171770d7c925' and r238_q['actual_native_route_pass'] and not r238_q['actual_movement_order_pass'],'exact R238 actual partial HOLD source preserved')
 need(sha(old_move)=='8a7302ca685bb1549d8c3ae49710b45698a8b75984cf2f59caaeb5be985a7c90' and old_move_q['actual_native_route_pass'] and old_move_q['actual_worker_selection_pass'] and not old_move_q['actual_movement_order_pass'],'prior actual partial move HOLD preserved')
 need(sha(route_source)=='cb65e4b95f4d6c32bb17767033dd96958e4853bed95138378a53b8195832629e','exact distinct R222 corrected observer source')
 need(sha(s/'stage-receipt.json')==pins['actual_stage_sha256'] and st['schema']==f'vc-{VER.lower()}-native-only-stage-receipt/1' and st['actual_export_sha256']==pins['actual_export_sha256'] and st['actual_prior_stage_sha256']==pins['actual_original_stage_sha256'] and st['native_export_reused'] and not st['public'] and st['transport_variant']=='r179-exclusive-verified-mainpack-adoption','exact adopted private stage')
 need(sha(s/'native-only-manifest.json')==st['manifest_sha256'] and m['schema']==f'vc-{VER.lower()}-private-native-only-stage/1' and m['private_user_args']==pins['private_user_args'] and '--r210-native-msaa2-private' not in m['private_user_args'] and m['pack']['sha256']==st['pack_sha256']==pins['actual_pack_sha256'] and m['native_art_proof_sha256']==pins['actual_native_art_proof_sha256'],'exact pack/private flags/prior-material-only lineage')
 ex=W/pins['actual_export_directory']/'export-receipt.json';actual=get(ex);need(sha(ex)==pins['actual_export_sha256'] and actual['actual_export'] and actual['source_receipt_sha256']==pins['source_receipt_sha256'] and actual['actual_import_receipt_sha256']==pins['import_receipt_sha256'],'exact current actual export/import/source')
 files=st['files'];need(set(files)=={x.relative_to(s).as_posix() for x in s.rglob('*') if x.is_file() and x.name!='stage-receipt.json'},'closed stage')
 for k,v in files.items():need((s/k).stat().st_size==v['bytes'] and sha(s/k)==v['sha256'],'exact staged '+k)
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+450;result={'schema':'vc-r251-actual-private-two-player-native-touch-play/1','private':True,'public':False,'physical_phone':False,'actual_browser_run':True,'prior_r216_hold_sha256':sha(prior),'prior_r233_partial_move_hold_sha256':sha(old_move),'prior_r238_partial_hold_sha256':sha(r238),'actual_current_native_aim_source_sha256':sha(aim_source),'prior_r243_actual_native_loaded_proof_sha256':sha(native_proof),'prior_r246_selection_hold_sha256':sha(r246),'actual_unchanged_loaded_model_sha256':sha(current_model),'actual_r247_duel_view_sha256':sha(current_source/'frontier_r62_duel_art_view.gd'),'actual_new_corrected_router_sha256':sha(route_source),'stage_sha256':pins['actual_stage_sha256'],'pack_sha256':m['pack']['sha256'],'actual_native_route_pass':False,'actual_worker_selection_pass':False,'actual_movement_order_pass':False,'actual_movement_arrival_pass':False,'actual_loaded_cargo_preserved_pass':False,'actual_loaded_deposit_pass':False,'actual_new_duel_hud_qualified':False,'actual_movement_cell_changed_pass':False,'actual_screenshot_pass':False,'pass':False,'errors':[],'receipts':{},'actual_input_receipts':{},'requests':[],'responses':[]}
 def persist():(a.out/'receipt.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**kw):super().__init__(*x,directory=str(s),**kw)
  def do_GET(self):
   u=urlsplit(self.path)
   if u.query or u.fragment or u.path[1:] not in files:self.send_error(404);return
   super().do_GET()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r251-duel-',dir=str(a.out)) as profile:
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')},args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAP[0],'height':CAP[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(INIT);page.on('pageerror',lambda x:result['errors'].append(str(x)));page.on('console',lambda x:result['errors'].append(x.text[:1500]) if x.type=='error' or any(z in x.text.lower() for z in ('script error','shader error','parse error','shader compilation failed')) else None);page.on('response',lambda x:result['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def wait(label,test,seconds):
    end=min(deadline,time.monotonic()+seconds);last=None
    while time.monotonic()<end:
     need(not result['errors'],'actual source/page error');last=page.evaluate(OBS)
     if test(last):result['receipts'][label]=last;persist();return last
     page.wait_for_timeout(350)
    result['blocked_phase']=label;result['last_observation']=last;persist();raise RuntimeError('HOLD '+label)
   def tap(label,q,point,duel_id=None,move=None,selection=None):
    need(label not in result['actual_input_receipts'] and all(math.isfinite(z) for z in point) and (q.get('actualSelectionDomHit') is True if selection is not None else q.get('actualMoveDomHit') is True if move is not None else page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",point)),'exact current native canvas physical hit')
    before=len(q['events']);result['actual_input_receipts'][label]={'point':point,'before_sequence':q['route']['sequence'],'event':None};persist()
    page.touchscreen.tap(*point)
    post=wait(label+'_events',lambda x:len(x['events'])>=before+2,12);ev=post['events'][before:]
    result['actual_input_receipts'][label]['event']=ev;persist()
    need(len(ev)==2 and [e['type'] for e in ev]==['pointerdown','pointerup'] and all(e['trusted'] and e['pointerType']=='touch' and e['target']=='canvas' and e['actualDomHit'] for e in ev),'actual trusted canvas touch pair')
    if not duel_id:need(fresh(ev[0]['routeAge']) and ev[0]['routeEpoch']==q['route']['epoch'],'actual fresh native title event')
    if duel_id and move is None and selection is None:need(all(e['model']==duel_id[1] and e['routeEpoch']==duel_id[2] for e in ev) and fresh(ev[0]['routeAge']) and fresh(ev[0]['duelAge']),'same actual native event route and fresh physical down')
    if selection is not None:need(ev[0]['aimModel']==duel_id[1] and ev[0]['aimEpoch']==duel_id[2] and ev[0]['aimSequence']>=selection['aimSequence'] and ev[0]['aimSelectionActor']==selection['actor'] and fresh(ev[0]['aimAge']),'same exact current compact native first selection at trusted physical down')
    if move is not None:need(ev[0]['aimModel']==duel_id[1] and ev[0]['aimEpoch']==duel_id[2] and ev[0]['aimSequence']>=move['aimSequence'] and ev[0]['aimCell']==move['cell'] and ev[0]['aimMoveKind']=='loaded_manual' and fresh(ev[0]['aimAge']),'same actual native compact aim physical down and unchanged1500ms age')
    result['actual_input_receipts'][label]['event']=ev;persist()
   def hub_button(action,chosen):
    q=wait(action+'_available',lambda x:hub(x,m,chosen,action),60)
    b=next(b for b in q['route']['buttons'] if b['action']==action);x,y,w,h=b['clip'];v=q['route']['viewport'];tap(action,q,scale(q,[x+w/2-v[0],y+h/2-v[1]],v[2:]));return q
   page.goto(origin+'/'+st['entry'],wait_until='domcontentloaded',timeout=60000)
   initial_hub=wait('actual_private_hub_corrected_real_buttons',lambda q:hub(q,m,4,'mode_2'),100)
   initial_mode=hub_button('mode_2',4);selected_hub=wait('actual_mode_two_selected',lambda q:hub(q,m,2,'start_selected'),25)
   need(initial_mode['route']['scene_instance']==selected_hub['route']['scene_instance'] and initial_mode['route']['epoch']==selected_hub['route']['epoch'] and {x['action']:x['actual_instance'] for x in initial_mode['route']['buttons']}=={x['action']:x['actual_instance'] for x in selected_hub['route']['buttons']},'same actual native mode and primary button objects, no title replacement')
   hub_button('start_selected',2);op=wait('actual_current_duel_opening',lambda q:duel(q,m),140);same=ident(op);result['actual_native_route_pass']=True;persist()
   # Real physical selection and current visible ground move each attempted once.
   try:
    q=wait('actual_compact_current_native_first_selection',lambda x:compact_route(x,m,same) and selection_target(x) is not None,70);gsel=selection_target(q);wid=gsel['actor'];tap('select_actual_worker',q,gsel['point'],same,selection=gsel)
    sel=wait('actual_native_current_first_selection_accepted',lambda x:compact_route(x,m,same) and accepted_native_selection(x,gsel) is not None,30)
    result['actual_native_selection_trace']=accepted_native_selection(sel,gsel);result['actual_worker_selection_pass']=True;persist()
    # Natural gathering may fill a worker after selection; only actual
    # R242 loaded eligibility is accepted. No auto commands or force time.
    q=wait('actual_current_native_loaded_blank_move_aim',lambda x:compact_route(x,m,same) and ground_target(x,wid) is not None,90);g=ground_target(q,wid);floor=q['aim']['native_ms'];result['actual_move_target']=g;persist();tap('actual_ground_move',q,g['point'],same,move=g)
    ack=wait('actual_native_same_candidate_loaded_move_callback',lambda x:compact_route(x,m,same) and accepted_native_move(x,g,wid,floor) is not None,35)
    result['actual_native_move_trace']=accepted_native_move(ack,g,wid,floor);result['actual_movement_order_pass']=True;result['actual_loaded_cargo_preserved_pass']=True;persist()
    def arrived(q):
     p=loaded_progress(q,g,wid)
     if not p:return False
     a=p.get('actual_native_waypoint_stop') or {}
     return a.get('actual_native_waypoint_stopped_signal') is True and a.get('actual_exact_accepted_target_cell') is True and a.get('actual_loaded_cargo_provenance_preserved') is True and a.get('cell')==g['cell'] and a.get('cargo')==g['actual_current_worker']['cargo']
    mv=wait('actual_native_loaded_waypoint_exact_arrival',lambda x:compact_route(x,m,same) and arrived(x),55)
    result['actual_loaded_waypoint_progress']=loaded_progress(mv,g,wid);result['actual_movement_cell_changed_pass']=True;result['actual_movement_arrival_pass']=True;persist()
    def deposited(q):
     p=loaded_progress(q,g,wid)
     if not p or not arrived(q):return False
     d=p.get('actual_deposit_signal') or {};a=p['actual_native_waypoint_stop']
     return d.get('actual_native_resource_deposited_signal') is True and d.get('actor')==wid and d.get('owner')==0 and d.get('kind')==g['actual_current_worker']['cargo_material'] and d.get('amount')==g['actual_current_worker']['cargo'] and d.get('native_tick',-1)>a.get('native_tick',-1)
    deposit=wait('actual_native_owned_delivery_after_manual_waypoint',lambda x:compact_route(x,m,same) and deposited(x),65)
    result['actual_loaded_delivery_progress']=loaded_progress(deposit,g,wid);result['actual_loaded_deposit_pass']=True;persist()
   except Exception as exc:
    result['actual_command_hold']=repr(exc);persist()
   # Exactly one real current duel image, even if command failed: unlike
   # product playability, genuine route/raster may be independently valid.
   pre=wait('actual_current_duel_before_single_capture',lambda q:duel(q,m,same) and current_hud(q),25)
   img=a.out/'actual-r251-native-two-player-play.png';result['actual_capture_attempted']=True;persist();img.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True))
   with Image.open(img) as im:
    need(im.size==tuple(CAP) and im.format=='PNG','actual current native compositor size')
    rgb=im.convert('RGB');samples=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];need(len(set(samples))>=32,'actual nonuniform gameplay raster')
   result['screenshot']={'path':img.name,'sha256':sha(img),'raster':CAP,'actual_browser_pixels':True,'qualified':False};persist()
   post=wait('actual_current_duel_after_single_capture',lambda q:duel(q,m,same) and current_hud(q) and q['route']['tick']>=pre['route']['tick'] and q['route']['sequence']>=pre['route']['sequence'],20)
   result['screenshot'].update({'qualified':True,'native_tick_bracket':[pre['route']['tick'],post['route']['tick']],'exact_image_tick_not_observed':True});result['actual_screenshot_pass']=True;result['actual_new_duel_hud_qualified']=True;result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses']);persist();ctx.close()
 except Exception as exc:result['failure']=repr(exc);persist()
 finally:srv.shutdown();srv.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-start;result['pass']=all(result[k] for k in ('actual_native_route_pass','actual_worker_selection_pass','actual_movement_order_pass','actual_movement_cell_changed_pass','actual_movement_arrival_pass','actual_loaded_cargo_preserved_pass','actual_loaded_deposit_pass','actual_new_duel_hud_qualified','actual_screenshot_pass','actual_pack_transfer')) if 'actual_pack_transfer' in result and not result['errors'] and not result.get('failure') else False;persist();print(json.dumps({k:v for k,v in result.items() if k.startswith('actual_') and isinstance(v,bool)}));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
