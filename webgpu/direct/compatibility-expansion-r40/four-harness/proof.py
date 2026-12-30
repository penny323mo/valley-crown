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
def order_gate(before,post,req,ack,id,kind,prior,stock_id):
    n=before.get('native') or {};d=before.get('displayed') or {};workers=[q for q in (ack.get('own_selected_workers') or []) if q.get('id')==id]
    rr=next((r for r in post.get('requests') or [] if r.get('type')=='r40-native-resource-order-receipt' and r.get('session')==ack.get('session') and r.get('request_id')==ack.get('request_id')),{})
    status=['村民已出發採集糧食。','村民已出發採集木材。','村民已出發採集鐵礦。'][kind]
    rows=[v for v in n.get('stocks',[]) if v.get('id')==stock_id and v.get('kind')==kind and v.get('owner')==n.get('seat') and v.get('left',0)>0]; dr=[v for v in d.get('stocks',[]) if v.get('id')==stock_id and v.get('kind')==kind and v.get('owner')==d.get('seat') and v.get('left',0)>0]
    intended=bool(len(rows)==len(dr)==1 and rows[0].get('cell')==dr[0].get('cell')==req.get('cell') and req.get('stock_id_intended')==stock_id and req.get('resource_kind')==kind and req.get('selected_ids')==[id] and req.get('eligible_empty_ids')==[id] and req.get('native_world_tap_only') is True)
    checks={'intended_current_own_stock':intended,'exact_preselection_empty':bool(same_live(before,id) and empty(actor(n,id)) and empty(actor(d,id))),'exact_actual_shortcut_native_ack':bool(req.get('type')=='r40-native-resource-order' and req.get('request_id',0)>prior and req.get('request_id')==ack.get('request_id') and req.get('session')==ack.get('session')==n.get('session') and ack.get('accepted') is True and ack.get('reason')=='routed_native_input' and ack.get('selected')==[id] and ack.get('native_status')==status and len(workers)==1 and workers[0].get('mode')=='gather'),
    'exact_shortcut_ui_receipt':bool(rr and rr.get('request_id')==req.get('request_id') and rr.get('session')==req.get('session') and rr.get('sequence')==ack.get('sequence') and rr.get('tick')==ack.get('tick') and rr.get('resource_kind')==kind and rr.get('stock_id_intended')==stock_id and rr.get('selected_ids')==[id] and rr.get('actualAccepted') is True and rr.get('native_status')==status and rr.get('gather_ack_confirmed') is True and rr.get('observed_gather_mode_ids')==[id] and rr.get('target_verified') is False and rr.get('individual_assignment_verified') is False)}
    return {'pass':all(checks.values()),'checks':checks,'request':req,'ack':ack,'receipt':rr}
def cargo_gate(before,q,ack,id,kind,witness=None):
    n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {};a=actor(n,id);b=actor(d,id);p=actor(before.get('native'),id);z=actor(before.get('displayed'),id)
    live=same_live(q,id);blank=empty(p) and empty(z)
    new_native=bool(blank and n.get('session')==ack.get('session') and n.get('tick',-1)>ack.get('tick',0) and n.get('sequence',-1)>=ack.get('sequence',0) and positive(a,kind))
    art=next((r for r in e.get('actors',[]) if r.get('id')==id and r.get('kind')=='worker'),{});g=art.get('cargo') or {}
    shown=bool(blank and live and d.get('session')==ack.get('session') and d.get('tick',-1)>=ack.get('tick',0) and d.get('sequence',-1)>=ack.get('sequence',0) and positive(b,kind) and art.get('exact') is True and g.get('status')=='ACTUAL_R35_OWN_NATIVE_CARGO_MODEL' and g.get('actor_id')==id and g.get('material')==kind and g.get('amount')==b.get('amount') and g.get('native_sequence')==d.get('sequence') and g.get('triangle_count',0)>0 and close(g.get('source_world'),b.get('world'),.002) and close(art.get('position'),b.get('world'),.002))
    viable_witness=bool(witness and witness.get('native_positive') is True and positive(witness.get('native_actor') or {},kind) and witness['native_actor'].get('id')==id and witness.get('native_tick',-1)>ack.get('tick',0) and witness.get('native_session')==ack.get('session'))
    return {'pass':bool((new_native or viable_witness) and shown),'native_witness_current_or_seen':bool(new_native or viable_witness),'native_positive':new_native,'displayed_rendered_matching':shown,'live':bool(live),'native_actor':a,'displayed_actor':b,'rendered_actor':art,'native_session':n.get('session'),'native_tick':n.get('tick'),'displayed_tick':d.get('tick'),'rendered_sequence':e.get('sequence'),'before_empty':bool(blank)}
