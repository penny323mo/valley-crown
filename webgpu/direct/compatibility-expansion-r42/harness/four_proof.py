"""Pure R40 actual matched keep material/native shortcut/cargo evidence gates. No browser or mutation."""
import math
def close(a,b,eps=1e-5):
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):
        return len(a)==len(b) and all(close(x,y,eps) for x,y in zip(a,b))
    return isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=eps
def same_view(a,b):
    return all(close(a.get(k),b.get(k)) for k in ('basis','position','focus','logical_rect','orthographic_size','keep_aspect')) if isinstance(a,dict) and isinstance(b,dict) else False
def same_keep(a,b):
    return isinstance(a,dict) and isinstance(b,dict) and a.get('id')==b.get('id')==0 and a.get('team')==b.get('team')==0 and a.get('alive') is True and b.get('alive') is True and close(a.get('world'),b.get('world')) and close(a.get('cell'),b.get('cell')) and close(a.get('yaw'),b.get('yaw'))
def exact_cells(a):
    k=a.get('keep') or {};r=a.get('authority') or {};cells=r.get('cells') or [];cell=k.get('cell') or []
    if len(cell)!=2 or not all(isinstance(c,int) and not isinstance(c,bool) for c in cell):return False
    if not all(isinstance(c,list) and len(c)==2 and all(isinstance(i,int) and not isinstance(i,bool) for i in c) for c in cells):return False
    expected={(cell[0]+dx,cell[1]+dz) for dx in range(-4,5) for dz in range(-4,5)}
    return r.get('key')=='keep:0' and r.get('id')==k.get('id')==0 and r.get('kind')=='town_center' and r.get('team')==0 and r.get('complete') is True and len(cells)==81 and len(set(map(tuple,cells)))==81 and set(map(tuple,cells))==expected and close(r.get('cell'),cell) and close((r.get('pose') or {}).get('world'),k.get('world')) and close((r.get('pose') or {}).get('yaw'),k.get('yaw')) and a.get('authority_current_cells')==81 and a.get('authority_eligible') is True
def active(n):
    return n.get('active') is True and n.get('paused') is False and n.get('input_allowed') is True and not n.get('held') and n.get('seat')==0 and n.get('lineage')==3
def gate(obs):
    n=obs.get('native') or {};d=obs.get('displayed') or {};e=obs.get('render') or {};r=e.get('row') or {};c=r.get('actual_keep_court') or {};p=c.get('actualR39HallGallery') or {};tri=r.get('triangles');added=p.get('actualAddedTriangles');m=c.get('actualR40MasonDaylight') or {};l=e.get('lighting') or {}
    checks={
        'live_4p_native_displayed':not obs.get('fatal') and not obs.get('nativeFallback') and active(n) and active(d) and n.get('map_width')==d.get('map_width')==257 and n.get('session')==d.get('session')==e.get('session') and isinstance(n.get('session'),int) and n['session']>0,
        'matched_renderer_sequence':isinstance(n.get('sequence'),int) and isinstance(d.get('sequence'),int) and n['sequence']>=d['sequence'] and d.get('sequence')==e.get('sequence') and d.get('tick')==e.get('tick') and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('missing')==[],
        'native_keep_identity':same_keep(n.get('keep'),d.get('keep')) and exact_cells(n) and exact_cells(d),
        'native_displayed_same_camera':same_view(n.get('camera'),d.get('camera')),
        'rendered_same_keep':r.get('id')=='keep:0' and r.get('kind')=='town_center' and r.get('actual_current_occupied_cells')==81 and r.get('actual_full_triangle_sat') is True and close(r.get('world'),(d.get('keep') or {}).get('world')) and close(r.get('yaw'),(d.get('keep') or {}).get('yaw')) and e.get('static_row')=={'id':'keep:0','kind':'actual-tevy:keep'},
        'retained_r39_geometry':p.get('actualHallGallery')==1 and p.get('actualDeepGabledDormers')==2 and p.get('actualGalleryOpenFrontBays')==3 and p.get('actualGalleryAndDormerRoofTiles')==176 and added==1629 and isinstance(added,int) and not isinstance(added,bool) and added>0 and tri==36413+added and tri==c.get('actualR39QualifiedTotalTriangles'),
        'actual_r40_material':m.get('actualArchitecturalMaterialProfile')=='r40-silver-slate-limewashed-ashlar' and m.get('actualRoofBatches')==4 and m.get('actualAddedTriangles')==0 and m.get('actualAddedDraws')==0 and m.get('actualGeometryPositionNormalIndexByteExact') is True,
        'actual_r40_balanced_daylight':(l.get('lighting') or {}).get('actualR40BalancedDaylight') is True and l.get('actual_source_session')==d.get('session') and l.get('actual_source_sequence')==d.get('sequence'),
    }
    return {'pass':all(checks.values()),'checks':{k:bool(v) for k,v in checks.items()},'keep_id':r.get('id'),'triangles':tri,'added_triangles':added,'r39_marker':p,'r40_material':m,'r40_light':l.get('lighting')}
def bracket(a,b):
    ga,gb=gate(a),gate(b);an=a.get('native') or {};bn=b.get('native') or {};ad=a.get('displayed') or {};bd=b.get('displayed') or {}
    same=ga['pass'] and gb['pass'] and ga['r39_marker']==gb['r39_marker'] and ga['r40_material']==gb['r40_material'] and an.get('session')==bn.get('session') and same_keep(an.get('keep'),bn.get('keep')) and same_view(ad.get('camera'),bd.get('camera')) and bn.get('sequence',-1)>=an.get('sequence',0) and bd.get('sequence',-1)>=ad.get('sequence',0)
    return {'pass':bool(same),'before_gate':ga,'after_gate':gb,'same_camera':same_view(ad.get('camera'),bd.get('camera'))}
def baseline_compare(baseline,before,after):
    cp=(baseline.get('actual_capture_checkpoints') or {}).get('actual-r39-opening.png') or {};a=cp.get('before') or {};b=cp.get('after') or {};r=(a.get('render') or {}).get('row') or {};d=before.get('displayed') or {};k=d.get('keep') or {}
    checks={'baseline_actual_capture':cp.get('actual_screenshot') is True and cp.get('active_after') is True and (cp.get('same_live_keep_bracket') or {}).get('pass') is True,'same_retained_geometry_and_pose':r.get('id')=='keep:0' and r.get('kind')=='town_center' and r.get('actual_full_triangle_sat') is True and r.get('actual_current_occupied_cells')==81 and r.get('triangles')==38042 and close(r.get('world'),k.get('world')) and close(r.get('yaw'),k.get('yaw')),'same_opening_camera':same_view((a.get('displayed') or {}).get('camera'),d.get('camera')) and same_view((b.get('displayed') or {}).get('camera'),d.get('camera')),'matched_current_bracket':bracket(before,after)['pass']}
    return {'eligible':all(checks.values()),'checks':checks,'baseline_tick':(a.get('displayed') or {}).get('tick'),'current_tick':d.get('tick'),'source_comparison':'archived R39 opening vs R40 opening, same camera and keep pose only; ticks/units differ, not cargo comparison'}
def actor(s,id):
    return next((r for r in (s or {}).get('actors',[]) if r.get('id')==id and r.get('kind')=='worker'),{})
def same_live(q,id):
    n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {}
    return (not q.get('fatal') and not q.get('nativeFallback') and all(x.get('active') is True and x.get('inputAllowed') is True and not x.get('hold') and not x.get('paused') and x.get('selected')==[id] and x.get('facility')==-1 for x in (n,d)) and n.get('session')==d.get('session')==e.get('session') and isinstance(n.get('sequence'),int) and isinstance(d.get('sequence'),int) and n['sequence']>=d['sequence']==e.get('sequence') and e.get('tick')==d.get('tick') and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('missing')==[])
def empty(a):
    return bool(a and a.get('has_cargo') is False and a.get('amount')==0)
def positive(a,kind):
    return bool(a and a.get('has_cargo') is True and a.get('amount',0)>0 and a.get('material')==kind)
def order_gate(before,post,req,ack,id,kind,prior,stock_id=None):
    # Earlier polling is merely aiming and must not identify the actual clicked target.
    witness=req.get('click_event_r42') or {};cur=witness.get('fresh_candidate') or {};shown=witness.get('displayed_candidate') or {}
    stock_id=cur.get('stock_id');cell=cur.get('cell')
    n=witness.get('live') or {};d=witness.get('shown') or {};e=witness.get('renderer') or {}
    sw=witness.get('shown_workers') or [];nw=witness.get('live_workers') or []
    workers=[q for q in (ack.get('own_selected_workers') or []) if q.get('id')==id]
    rr=next((r for r in post.get('requests') or [] if r.get('type')=='r40-native-resource-order-receipt' and r.get('session')==ack.get('session') and r.get('request_id')==ack.get('request_id')),{})
    rr_click=rr.get('click_event_r42') or {};status=['村民已出發採集糧食。','村民已出發採集木材。','村民已出發採集鐵礦。'][kind]
    identity=bool(isinstance(stock_id,int) and not isinstance(stock_id,bool) and isinstance(cell,list) and len(cell)==2 and all(isinstance(v,int) and not isinstance(v,bool) for v in cell))
    exact_current=bool(identity and witness.get('schema')=='vc-r42-resource-click/1' and witness.get('trusted') is True and isinstance(witness.get('event_id'),int) and witness['event_id']>0
        and witness.get('local_intent_matched') is True and witness.get('native_assignment_verified') is False and witness.get('reason')=='exact-current-local-intent'
        and witness.get('button_kind')==str(kind) and witness.get('button_stock')==str(stock_id)
        and all(s.get('session')==req.get('session') and s.get('kind')==kind and s.get('stock_id')==stock_id and s.get('cell')==cell and s.get('selected_ids')==s.get('eligible_empty_ids')==[id] for s in (cur,shown))
        and all(isinstance(s.get('sequence'),int) and isinstance(s.get('tick'),int) for s in (cur,shown,n,d,e))
        and shown['sequence']<=cur['sequence']==n['sequence']==req.get('sequence') and shown['tick']<=cur['tick']==n['tick']==req.get('tick')
        and cur.get('displayed_sequence')==d['sequence']==e['sequence']<=n['sequence'] and d['tick']==e['tick']<=n['tick']
        and all(s.get('session')==req.get('session') and s.get('seat')==0 and (s.get('stock') or {}).get('id')==stock_id and s['stock'].get('kind')==kind and s['stock'].get('cell')==cell and s['stock'].get('current') is True and s['stock'].get('owner')==0 and s['stock'].get('left',0)>0 for s in (n,d))
        and e.get('session')==req.get('session') and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('stock_art')=={'id':'stock:'+str(stock_id),'kind':'actual-r210-current-nonwood' if kind!=1 else 'actual-tevy-current-woods'}
        and isinstance(witness.get('camera'),list) and len(witness['camera'])==5
        and req.get('stock_id_intended')==stock_id and req.get('resource_kind')==kind and req.get('cell')==cell and req.get('selected_ids')==req.get('eligible_empty_ids')==[id] and req.get('native_world_tap_only') is True)
    exact_empty=all(len(s)==1 and s[0].get('id')==id and s[0].get('amount')==0 and s[0].get('has_cargo') is False for s in (sw,nw))
    exact_ack=bool(req.get('type')=='r40-native-resource-order' and req.get('request_id',0)>prior and req.get('request_id')==ack.get('request_id') and req.get('session')==ack.get('session') and ack.get('sequence',-1)>req.get('sequence',0) and ack.get('tick',-1)>=req.get('tick',0) and ack.get('accepted') is True and ack.get('reason')=='routed_native_input' and ack.get('selected')==[id] and ack.get('native_status')==status and len(workers)==1 and workers[0].get('mode')=='gather')
    exact_receipt=bool(rr and rr.get('request_id')==req.get('request_id') and rr.get('session')==req.get('session') and rr.get('sequence')==ack.get('sequence') and rr.get('tick')==ack.get('tick') and rr.get('resource_kind')==kind and rr.get('stock_id_intended')==stock_id and rr.get('selected_ids')==[id] and rr.get('actualAccepted') is True and rr.get('native_status')==status and rr.get('gather_ack_confirmed') is True and rr.get('observed_gather_mode_ids')==[id] and all(rr.get(k) is False for k in ('target_verified','individual_assignment_verified','arrival_verified','deposit_verified'))
      and rr_click=={'schema':'vc-r42-resource-click/1','event_id':witness.get('event_id'),'request_id':req.get('request_id'),'session':req.get('session'),'sequence':req.get('sequence'),'tick':req.get('tick'),'stock_id':stock_id,'local_intent_matched':True,'material_ack_only':True})
    checks={'trusted_click_exact_current_local_stock':exact_current,'exact_click_selection_empty':exact_empty,'exact_actual_shortcut_native_material_ack':exact_ack,'exact_shortcut_ui_receipt':exact_receipt}
    return {'pass':all(checks.values()),'checks':checks,'stock_id':stock_id,'stock_cell':cell,'target_verified_by_material_ack':False,'actual_click_witness':witness,'request':req,'ack':ack,'receipt':rr}

def logistics_gate(q,ack,id,kind,stock_id,cell):
    # Native validator already restricts these rows/events to the exact selected
    # own visible worker, entry and current iron source. Never use bank delta.
    n=q.get('native') or {};p=n.get('logistics') or {};a=actor(n,id)
    scope=bool(kind==2 and n.get('active') is True and n.get('inputAllowed') is True and not n.get('hold') and not n.get('paused') and n.get('selected')==[id] and n.get('seat')==0 and n.get('session')==ack.get('session')==p.get('session') and n.get('tick')==p.get('tick') and n.get('tick',-1)>=ack.get('tick',0) and n.get('sequence',-1)>=ack.get('sequence',0) and p.get('schema')=='vc-r272-current-own-iron-logistics/1')
    rows=[r for r in p.get('workers') or [] if r.get('worker')==id and r.get('stock')==stock_id and r.get('stock_cell')==cell and r.get('cargo')==a.get('amount') and r.get('material')==a.get('material')]
    row=rows[0] if len(rows)==1 else {}
    assignment=bool(scope and row and a.get('mode')=='gather')
    positive_cargo=bool(assignment and n.get('tick',-1)>ack.get('tick',0) and positive(a,kind) and row.get('phase')=='deliver')
    events=[v for v in p.get('events') or [] if v.get('session')==ack.get('session') and isinstance(v.get('tick'),int) and ack.get('tick',0)<v['tick']<=n.get('tick',-1) and v.get('worker')==id and v.get('kind')==kind and v.get('stock')==stock_id and v.get('stock_cell')==cell and v.get('crop_origin')==-1 and isinstance(v.get('amount'),int) and v['amount']>0]
    deposit=bool(scope and events)
    return {'available':bool(scope),'exact_selected_stock_observed':assignment,'native_loaded_iron_from_exact_stock':positive_cargo,'native_exact_deposit_event':deposit,'row':row,'events':events,'native_actor':a,'native_tick':n.get('tick'),'native_sequence':n.get('sequence'),'native_session':n.get('session')}
def cargo_gate(before,q,ack,id,kind,witness=None):
    n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {};a=actor(n,id);b=actor(d,id);p=actor(before.get('native'),id);z=actor(before.get('displayed'),id)
    live=same_live(q,id);blank=empty(p) and empty(z)
    new_native=bool(blank and n.get('session')==ack.get('session') and n.get('tick',-1)>ack.get('tick',0) and n.get('sequence',-1)>=ack.get('sequence',0) and positive(a,kind))
    art=next((r for r in e.get('actors',[]) if r.get('id')==id and r.get('kind')=='worker'),{});g=art.get('cargo') or {}
    shown=bool(blank and live and d.get('session')==ack.get('session') and d.get('tick',-1)>=ack.get('tick',0) and d.get('sequence',-1)>=ack.get('sequence',0) and positive(b,kind) and art.get('exact') is True and g.get('status')=='ACTUAL_R35_OWN_NATIVE_CARGO_MODEL' and g.get('actor_id')==id and g.get('material')==kind and g.get('amount')==b.get('amount') and g.get('native_sequence')==d.get('sequence') and g.get('triangle_count',0)>0 and close(g.get('source_world'),b.get('world'),.002) and close(art.get('position'),b.get('world'),.002))
    viable_witness=bool(witness and witness.get('native_positive') is True and positive(witness.get('native_actor') or {},kind) and witness['native_actor'].get('id')==id and witness.get('native_tick',-1)>ack.get('tick',0) and witness.get('native_session')==ack.get('session'))
    return {'pass':bool((new_native or viable_witness) and shown),'native_witness_current_or_seen':bool(new_native or viable_witness),'native_positive':new_native,'displayed_rendered_matching':shown,'live':bool(live),'native_actor':a,'displayed_actor':b,'rendered_actor':art,'native_session':n.get('session'),'native_tick':n.get('tick'),'displayed_tick':d.get('tick'),'rendered_sequence':e.get('sequence'),'before_empty':bool(blank)}
