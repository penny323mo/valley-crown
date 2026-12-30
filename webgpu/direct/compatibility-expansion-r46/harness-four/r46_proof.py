"""Detached gates for actual 4P contextual-feedback readback; no browser writes."""
from math import hypot,isfinite
from four_proof import same_view,close,cargo_gate
from art_proof import selection_gate
MATERIALS={0:'糧食',1:'木材'}
KINDS={0:'food',1:'wood'}
def raw_order_gate(aim,req,ack,post):
    worker=aim.get('id');kind=aim.get('kind');status='村民已出發採集'+MATERIALS.get(kind,'?')+'。'
    p=aim.get('point') or [];rows=post.get('trustedEvents') or []
    def edge(x):
        a=x.get('point') or []
        return x.get('target')=='battlefield' and x.get('type')=='touch' and x.get('trusted') is True and len(a)==len(p)==2 and hypot(a[0]-p[0],a[1]-p[1])<=2 and x.get('at',-1)>aim.get('eventFloor',-1)
    ds=[x for x in rows if x.get('event')=='down' and edge(x)];us=[x for x in rows if x.get('event')=='up' and edge(x)]
    worker_before=aim.get('worker_before') or [];b=worker_before[0] if len(worker_before)==1 else {};r=aim.get('readiness') or {};stock=aim.get('current_stock') or {}
    current=post.get('native') or {};actual_worker=next((x for x in current.get('actors',[]) if x.get('id')==worker),{})
    checks={'exact_current_aim_lease':r.get('schema')=='vc-r44-exact-visible-aim/1' and r.get('session')==aim.get('session') and r.get('native_sequence')==aim.get('sequence') and r.get('native_tick')==aim.get('tick') and 0<=r.get('tick_lag',999)<=2 and 0<=r.get('last_render_age_ms',999)<=250 and 0<=r.get('last_visible_lease_age_ms',999)<=250,'actual_current_stock_art':aim.get('actual_stock_art_id')=='stock:'+str(aim.get('stock_id')) and aim.get('actual_stock_art_kind')==('actual-tevy-current-woods' if kind==1 else 'actual-r210-current-nonwood') and all(x.get('id')==aim.get('stock_id') and x.get('kind')==kind and x.get('owner')==0 and x.get('cell')==aim.get('cell') and x.get('left',0)>0 for x in (stock.get('native') or {},stock.get('displayed') or {})),'new_distinct_scope_food_or_wood':kind in MATERIALS and aim.get('raw_canvas_center_only') is True and aim.get('stock_id') is not None,'actual_trusted_edges':len(ds)==len(us)==1 and us[0]['at']>=ds[0]['at'],'exact_native_tap':req.get('kind')=='ui-routed-request' and req.get('type')=='tap' and req.get('request_id',0)>aim.get('priorRequest',999) and req.get('session')==aim.get('session') and not req.get('direct_iron_r43') and not req.get('touch_actor_intent') and not req.get('hostile_contact_r28') and not req.get('military_ground_intent') and close(req.get('at'),aim.get('at'),3.5),'same_native_request_ack':ack.get('request_id')==req.get('request_id') and ack.get('session')==req.get('session')==aim.get('session') and ack.get('accepted') is True and ack.get('selected')==[worker] and ack.get('tick',-1)>=aim.get('tick',0) and ack.get('sequence',-1)>aim.get('sequence',0),'exact_material_report':ack.get('native_status')==status,'fresh_report_or_actual_mode':aim.get('prior_status')!=status or b.get('mode')!='gather','same_empty_selected_worker_before':b.get('id')==worker and b.get('amount')==0 and aim.get('eligible_empty_ids')==[worker] and aim.get('selected_ids')==[worker]}
    return {'pass':all(checks.values()),'checks':checks,'request_id':req.get('request_id'),'session':req.get('session'),'material':kind,'intended_stock':aim.get('stock_id'),'native_status':ack.get('native_status'),'actual_target_verified':False,'arrival_verified':False,'deposit_verified':False,'before_worker':b,'latest_worker':actual_worker,'trusted_down':ds,'trusted_up':us}
def feedback_gate(order,post):
    rid=order.get('request_id');session=order.get('session');material=order.get('material');matches=[r for r in post.get('requests',[]) if r.get('type')=='r46-native-contextual-feedback' and r.get('requestId')==rid and r.get('session')==session]
    ev=matches[0] if len(matches)==1 else {};allowed={'exact-current-native-material','inherited-exact-gather'}
    flags=('actualTargetVerified','arrivalVerified','damageVerified','cargoVerified','depositVerified')
    rcheck=bool(len(matches)==1 and ev.get('kind')=='ui-routed-request' and ev.get('feedback_kind')==KINDS.get(material) and ev.get('material')==material and ev.get('tone')=='success' and ev.get('proof') in allowed and ev.get('nativeEcho')==order.get('native_status') and all(ev.get(k) is False for k in flags))
    seen=[x for x in post.get('feedbackTrace',[]) if x.get('request')==str(rid) and x.get('session')==str(session) and x.get('visible') is True and x.get('tone')=='success' and x.get('proof')==ev.get('proof')]
    good=[]
    for x in seen:
        # Only collapse matching native status; different/changed native text may remain.
        native_same=x.get('nativeText')==ev.get('nativeEcho')
        duplicate=not native_same or (x.get('nativeEchoHidden') is True and x.get('nativeEchoMarker') is True)
        if x.get('visibleCount')==1 and x.get('icon') is True and x.get('material')==str(material) and x.get('title')=='採集'+MATERIALS.get(material,'?') and '已下令' in (x.get('detail') or '') and duplicate and x.get('resourceStatusVisible') is not True:good.append(x)
    checks={'one_exact_contextual_receipt':rcheck,'one_actual_compact_glyph_visible_no_native_echo_or_shortcut_duplicate':bool(good)}
    return {'pass':all(checks.values()),'checks':checks,'event':ev,'observations':seen,'matched_dom':good[-1] if good else None,'physical_display_latency_verified':False}
def capture_state_valid(a):
    n=a.get('native') or {};d=a.get('displayed') or {};e=a.get('render') or {};l=a.get('lease') or {}
    ident=lambda x:tuple(x.get(k) for k in ('session','sequence','tick'))
    return bool(a.get('visible') is True and a.get('viewport')==[844,390] and a.get('canvas')==[0,0,844,390] and n.get('active') is True and n.get('input_allowed') is True and not n.get('hold') and n.get('paused') is False and d.get('active') is True and d.get('paused') is False and n.get('session')==d.get('session') and n.get('sequence',-1)>=d.get('sequence',0) and ident(d)==ident(e)==ident(l) and l.get('presented') is True and l.get('visible') is True and l.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('missing')==[] and same_view(n.get('view'),d.get('view')))
def capture_bracket(a,b,order,feedback):
    x=a.get('displayed') or {};y=b.get('displayed') or {};ra=(a.get('render') or {}).get('raster') or {};rb=(b.get('render') or {}).get('raster') or {}
    r=order.get('request_id');s=order.get('session')
    def exact(z):
        c=z.get('feedbackNow') or {};return c.get('request')==str(r) and c.get('session')==str(s) and c.get('visible') is True and c.get('tone')=='success' and c.get('proof')==(feedback.get('event') or {}).get('proof') and c.get('visibleCount')==1 and c.get('icon') is True
    checks={'current_live_before_and_after':capture_state_valid(a) and capture_state_valid(b),'same_camera_raster_session':x.get('session')==y.get('session') and y.get('sequence',-1)>=x.get('sequence',0) and y.get('tick',-1)>=x.get('tick',0) and same_view(x.get('view'),y.get('view')) and ra.get('actualFramebuffer') is not None and ra.get('actualFramebuffer')==rb.get('actualFramebuffer'),'same_visible_exact_feedback_both_capture_edges':feedback.get('pass') is True and exact(a) and exact(b)}
    return {'pass':all(checks.values()),'checks':checks,'physical_display_claim':False}
def groundcover_state(a):
 e=a.get('render') or {};t=e.get('terrain') or {};g=e.get('tuft') or {};sha='2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2'
 return bool(capture_state_valid(a) and e.get('terrainStatus')=='PRIVATE_LIVE_CURRENT_PBR_TERRAIN' and t.get('schema')=='vc-r46-connected-groundcover/1' and t.get('actualExistingLicensedMeadowPhotoSHA')==sha and all(t.get(k) is True for k in ('actualFourExistingPhotoReadsOnly','actualCoherentNativeHabitatRootAndCrownCarpets','actualUnchangedNativePaintAndCurrentGate','actualNoNewTextureDrawGeometryOrGameplay')) and t.get('visualAdmission') is False and e.get('tuftStatus')=='PRIVATE_ACTUAL_CURRENT_TUFTS' and isinstance(e.get('living'),int) and e['living']>0 and g.get('sourceSha')==sha and g.get('software') is True and g.get('rosettes')==3 and g.get('broadLeaves')==9 and g.get('uprightBlades')==6 and g.get('triangles')==54 and g.get('actualNativeCurrentCellFitChecked') is True and g.get('visualAdmission') is False)
def landscape_bracket(a,b):
 from art_proof import keep_pose,equal_keep,native_keep,art_keep
 x=a.get('displayed') or {};y=b.get('displayed') or {};ra=a.get('render') or {};rb=b.get('render') or {}
 checks={'exact_groundcover_source_and_admitted_instanced_rosettes':groundcover_state(a) and groundcover_state(b),'same_camera_raster_session':x.get('session')==y.get('session') and y.get('sequence',-1)>=x.get('sequence',0) and y.get('tick',-1)>=x.get('tick',0) and same_view(x.get('view'),y.get('view')) and (ra.get('raster') or {}).get('actualFramebuffer') is not None and (ra.get('raster') or {}).get('actualFramebuffer')==(rb.get('raster') or {}).get('actualFramebuffer'),'same_native_keep_pose':keep_pose(a) and keep_pose(b) and equal_keep(native_keep(x),native_keep(y)) and art_keep(ra)==art_keep(rb),'same_groundcover_source_marker':ra.get('terrain')==rb.get('terrain') and ra.get('tuft')==rb.get('tuft')}
 return {'pass':all(checks.values()),'checks':checks,'software_triangles_per_living_instance':54 if checks['exact_groundcover_source_and_admitted_instanced_rosettes'] else None,'physical_display_claim':False}
