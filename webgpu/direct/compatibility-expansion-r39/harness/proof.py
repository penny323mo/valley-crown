"""Pure evidence gates for R39 real 4P startup keep and trusted zoom. No browser or mutation."""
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
    n=obs.get('native') or {};d=obs.get('displayed') or {};e=obs.get('render') or {};r=e.get('row') or {};c=r.get('actual_keep_court') or {};p=c.get('actualR39HallGallery') or {};tri=r.get('triangles');added=p.get('actualAddedTriangles')
    checks={
        'live_4p_native_displayed':not obs.get('fatal') and not obs.get('nativeFallback') and active(n) and active(d) and n.get('map_width')==d.get('map_width')==257 and n.get('session')==d.get('session')==e.get('session') and isinstance(n.get('session'),int) and n['session']>0,
        'matched_renderer_sequence':isinstance(n.get('sequence'),int) and isinstance(d.get('sequence'),int) and n['sequence']>=d['sequence'] and d.get('sequence')==e.get('sequence') and d.get('tick')==e.get('tick') and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('missing')==[],
        'native_keep_identity':same_keep(n.get('keep'),d.get('keep')) and exact_cells(n) and exact_cells(d),
        'native_displayed_same_camera':same_view(n.get('camera'),d.get('camera')),
        'rendered_same_keep':r.get('id')=='keep:0' and r.get('kind')=='town_center' and r.get('actual_current_occupied_cells')==81 and r.get('actual_full_triangle_sat') is True and close(r.get('world'),(d.get('keep') or {}).get('world')) and close(r.get('yaw'),(d.get('keep') or {}).get('yaw')) and e.get('static_row')=={'id':'keep:0','kind':'actual-tevy:keep'},
        'new_geometry':p.get('actualHallGallery')==1 and p.get('actualDeepGabledDormers')==2 and p.get('actualGalleryOpenFrontBays')==3 and p.get('actualGalleryAndDormerRoofTiles')==176 and added==1629 and isinstance(added,int) and not isinstance(added,bool) and added>0 and tri==36413+added and tri==c.get('actualR39QualifiedTotalTriangles'),
    }
    return {'pass':all(checks.values()),'checks':{k:bool(v) for k,v in checks.items()},'keep_id':r.get('id'),'triangles':tri,'added_triangles':added,'r39_marker':p}
def bracket(a,b):
    ga,gb=gate(a),gate(b);an=a.get('native') or {};bn=b.get('native') or {};ad=a.get('displayed') or {};bd=b.get('displayed') or {}
    same=ga['pass'] and gb['pass'] and ga['r39_marker']==gb['r39_marker'] and an.get('session')==bn.get('session') and same_keep(an.get('keep'),bn.get('keep')) and same_view(ad.get('camera'),bd.get('camera')) and bn.get('sequence',-1)>=an.get('sequence',0) and bd.get('sequence',-1)>=ad.get('sequence',0)
    return {'pass':bool(same),'before_gate':ga,'after_gate':gb,'same_camera':same_view(ad.get('camera'),bd.get('camera'))}
def zoom_gate(before,after,requests,replies,prior):
    a=before.get('native') or {};b=after.get('native') or {};c=a.get('camera') or {};d=b.get('camera') or {};old_size=c.get('orthographic_size');new_size=d.get('orthographic_size');ratio=new_size/old_size if isinstance(old_size,(int,float)) and old_size>0 and isinstance(new_size,(int,float)) else 1000
    valid=[q for q in requests if q.get('request_id',-1)>prior and q.get('session')==a.get('session') and q.get('type')=='pinch-pan' and q.get('native_only') is True and q.get('r20_frame_paired') is True]
    accepted={q.get('request_id') for q in replies if q.get('session')==a.get('session') and q.get('accepted') is True and q.get('sequence',-1)<=b.get('sequence',-2)}
    valid_zoom=[q for q in valid if q.get('request_id') in accepted and isinstance(q.get('zoom'),(int,float)) and 0<q['zoom']<.97]
    checks={'same_keep_session':a.get('session')==b.get('session') and same_keep(a.get('keep'),b.get('keep')) and gate(before)['pass'] and gate(after)['pass'],'matched_accepted_zoom':bool(valid_zoom),'actual_zoom_in':ratio<.80 and ratio>0 and b.get('tick',0)>=a.get('tick',0),'no_other_world_input':all(q.get('request_id',-1)<=prior or q.get('type')=='pinch-pan' for q in requests)}
    return {'pass':all(checks.values()),'checks':checks,'before_size':c.get('orthographic_size'),'after_size':d.get('orthographic_size'),'size_ratio':ratio,'zoom_requests':valid,'accepted_ids':[q.get('request_id') for q in valid_zoom]}
def baseline_compare(baseline,before,after):
    cp=(baseline.get('actual_capture_checkpoints') or {}).get('actual-r37-opening.png') or {};r=next((x for x in (baseline.get('opening') or {}).get('settlement',{}).get('rendered',[]) if x.get('id')=='keep:0'),{});d=before.get('displayed') or {};k=d.get('keep') or {}
    checks={'baseline_actual_capture':cp.get('actual_screenshot') is True and cp.get('active_after') is True and (cp.get('before') or {}).get('render',{}).get('backend')=='webgl2','baseline_keep_authority':r.get('kind')=='town_center' and r.get('actual_full_triangle_sat') is True and r.get('actual_current_occupied_cells')==81 and r.get('triangles')==36413 and close(r.get('world'),k.get('world')) and close(r.get('yaw'),k.get('yaw')),'same_opening_camera':same_view((cp.get('before') or {}).get('displayed',{}).get('camera'),d.get('camera')) and same_view((baseline.get('opening') or {}).get('camera'),d.get('camera')),'matched_current_bracket':bracket(before,after)['pass']}
    return {'eligible':all(checks.values()),'checks':checks,'baseline_art_row_separate_from_capture':True,'baseline_tick':(cp.get('before') or {}).get('displayed',{}).get('tick'),'current_tick':d.get('tick'),'source_comparison':'archived R37 opening versus R39 opening; same native camera/keep pose, different live ticks and units, no zoomed-before claim'}
