"""R44 actual road configuration/capture bracket and archived exact-camera comparator.
No hardware, pixel causation or in-game source image claim from fixtures.
"""
from four_proof import same_view,close
def ident(x):
 return tuple(x.get(k) for k in ('session','sequence','tick'))
def art_state_valid(a):
 n=a.get('native') or {};d=a.get('displayed') or {};e=a.get('render') or {};l=a.get('lease') or {};m=e.get('art') or {}
 return bool(a.get('visible') is True and a.get('viewport')==[844,390] and a.get('canvas')==[0,0,844,390] and n.get('active') is True and not n.get('hold') and n.get('paused') is False and n.get('input_allowed') is True and d.get('active') is True and d.get('paused') is False and n.get('session')==d.get('session')==e.get('session') and isinstance(n.get('session'),int) and n['session']>0 and n.get('sequence',-1)>=d.get('sequence',0) and ident(d)==ident(e)==ident(l) and l.get('presented') is True and l.get('visible') is True and l.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('missing')==[] and e.get('terrain_status')=='PRIVATE_LIVE_CURRENT_PBR_TERRAIN' and m.get('schema')=='vc-r44-limestone-cartway/1' and all(m.get(k) is True for k in ('actualNativeCrownAndMeasuredTread','actualSameNativeCurrentReservedMask','actualSameExactLicensedPhotoBindings','actualNoNewSamplerDrawGeometryOrGameplay','actualSameCrossSectionAlpha')) and m.get('actualPhotoBodyWeight')==.43 and m.get('actualPhotoTreadWeight')==.23 and m.get('visualAdmission') is False and same_view(n.get('view'),d.get('view')))
def native_keep(s):return next((k for k in s.get('keeps') or [] if k.get('id')==0),{})
def art_keep(s):return next((k for k in s.get('keepArt') or [] if k.get('id')=='keep:0'),{})
def equal_keep(a,b):
 return bool(a.get('id')==b.get('id')==0 and a.get('alive') is True and b.get('alive') is True and all(close(a.get(k),b.get(k)) for k in ('cell','world','yaw')))
def keep_pose(a):
 n=a.get('native') or {};d=a.get('displayed') or {};r=art_keep(a.get('render') or {});k=native_keep(d)
 return bool(equal_keep(native_keep(n),k) and r.get('id')=='keep:0' and r.get('actual_full_triangle_sat') is True and close(r.get('world'),k.get('world')) and close(r.get('yaw'),k.get('yaw')))
def art_bracket(a,b):
 d=a.get('displayed') or {};f=b.get('displayed') or {};e=a.get('render') or {};g=b.get('render') or {}
 checks={'before_exact_active_visible':art_state_valid(a),'after_exact_active_visible':art_state_valid(b),'same_session_nondecreasing_capture_bracket':d.get('session')==f.get('session') and f.get('sequence',-1)>=d.get('sequence',0) and f.get('tick',-1)>=d.get('tick',0),'exact_same_camera':same_view(d.get('view'),f.get('view')),'same_native_keep_pose':keep_pose(a) and keep_pose(b) and equal_keep(native_keep(d),native_keep(f)),'same_rendered_keep_geometry':bool(art_keep(e) and art_keep(e)==art_keep(g)),'same_road_marker':e.get('art')==g.get('art'),'same_raster':(e.get('raster') or {}).get('actualFramebuffer') is not None and (e.get('raster') or {}).get('actualFramebuffer')==(g.get('raster') or {}).get('actualFramebuffer')}
 return {'pass':all(checks.values()),'checks':checks,'before_tick':d.get('tick'),'after_tick':f.get('tick'),'displayed_before_sequence':d.get('sequence'),'displayed_after_sequence':f.get('sequence'),'physical_gpu_completion_claim':False,'capture_scope':'real PNG if CDP capture succeeds; marker and stable exact current camera/keep/readback bracket, not pixel causation'}
def compare_r40(base,a,b):
 cp=(base.get('actual_capture_checkpoints') or {}).get('actual-r40-opening.png') or {};x=cp.get('before') or {};y=cp.get('after') or {};xd=x.get('displayed') or {};yd=y.get('displayed') or {};ad=a.get('displayed') or {};br=art_bracket(a,b)
 xrow=(x.get('render') or {}).get('row') or {};yrow=(y.get('render') or {}).get('row') or {};r=art_keep(a.get('render') or {})
 checks={'archive_actual_screenshot_and_bracket':cp.get('actual_screenshot') is True and cp.get('active_after') is True and (cp.get('same_live_keep_bracket') or {}).get('pass') is True,'archive_exact_capture_camera':same_view(xd.get('camera'),ad.get('view')) and same_view(yd.get('camera'),ad.get('view')),'archive_keep_pose':equal_keep(xd.get('keep') or {},native_keep(ad)) and equal_keep(yd.get('keep') or {},native_keep(ad)),'archive_keep_asset_geometry':bool(xrow and yrow and r and xrow.get('actual_asset_sha') and xrow.get('actual_asset_sha')==yrow.get('actual_asset_sha')==r.get('actual_asset_sha') and xrow.get('triangles')==yrow.get('triangles')==r.get('triangles')),'r44_exact_active_bracket':br['pass']}
 return {'eligible':all(checks.values()),'checks':checks,'scope':'R40 actual opening archive camera/keep vs R44 genuine terminal frame, ticks/units/UI and raster may differ; no pixel delta causation or R42 exact paired camera proof','baseline_tick':xd.get('tick'),'current_tick':ad.get('tick')}

def selection_gate(aim,req,ack,post):
 from math import hypot
 r=aim.get('readiness') or {};point=aim.get('point') or []
 rows=post.get('trustedEvents') or []
 down=next((x for x in reversed(rows) if x.get('event')=='down' and x.get('target')=='battlefield'),{})
 up=next((x for x in reversed(rows) if x.get('event')=='up' and x.get('target')=='battlefield'),{})
 def pointer(x):
  p=x.get('point') or []
  return x.get('trusted') is True and x.get('type')=='touch' and len(point)==len(p)==2 and hypot(point[0]-p[0],point[1]-p[1])<=2 and isinstance(x.get('at'),(float,int))
 checks={'bounded_read_only_aim':r.get('schema')=='vc-r44-exact-visible-aim/1' and r.get('session')==aim.get('session') and r.get('native_sequence')==aim.get('sequence') and r.get('native_tick')==aim.get('tick') and 0<=r.get('tick_lag',999)<=2 and 0<=r.get('last_render_age_ms',999)<=250 and 0<=r.get('last_visible_lease_age_ms',999)<=250,'both_actual_trusted_touch_edges':pointer(down) and pointer(up) and up['at']>=down['at'],'exact_native_request':req.get('type')=='tap' and req.get('request_id',0)>aim.get('priorRequest',999) and req.get('session')==aim.get('session'),'exact_native_single_selection_ack':ack.get('accepted') is True and req.get('session')==ack.get('session')==aim.get('session') and ack.get('request_id')==req.get('request_id') and ack.get('selected')==[aim.get('id')]}
 return {'pass':all(checks.values()),'checks':checks,'actor_id':aim.get('id'),'trusted_down':down,'trusted_up':up,'passive':post.get('passive'),'touch_diagnostic':post.get('touchDiagnostic'),'actual_pointer_edge_freshness_measured_by_source_only':True}
