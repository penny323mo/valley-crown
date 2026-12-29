"""Pure evidence gate: no game controls, no browser and no dependency on capture timestamps."""
import math

SUPPORTED={'housing':9,'barracks':21}

def footprint(site):
    try:
        v=site['footprint']
        if not isinstance(v,list) or any(not isinstance(c,list) or len(c)!=2 or any(type(x) is not int for x in c) for c in v):
            return None
        return sorted(tuple(c) for c in v)
    except (KeyError,TypeError):
        return None

def finite(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def close(a,b,tol=1e-5):
    if isinstance(a,list) and isinstance(b,list):
        return len(a)==len(b) and all(close(x,y,tol) for x,y in zip(a,b))
    return finite(a) and finite(b) and abs(a-b)<=tol

def equal_camera(a,b):
    if not isinstance(a,dict) or not isinstance(b,dict):return False
    keys=('basis','focus','logical_rect','orthographic_size','position','near','far','keep_aspect')
    return all(k in a and k in b and close(a[k],b[k]) for k in keys)

def site_key(s):
    return s.get('id'),s.get('kind'),s.get('owner'),s.get('cell'),footprint(s)

def extract_art(row,kind):
    if kind=='barracks':
        g=row.get('actual_paid_barracks_mass',{}).get('actual_original_mature_garrison',{})
        p=g.get('actual_original_gatehouse_precinct',{})
        return g,p.get('actualR37ArmouryCraft'),p.get('actualR38GarrisonEntrance')
    g=row.get('actual_paid_house_mass',{})
    return g,g.get('actualR37DwellingWorkshop'),g.get('actualR38DwellingFrontage')

def gate(obs,paid,session):
    n,d,r=(obs.get(x) or {} for x in ('native','displayed','render'))
    a,b=n.get('site') or {},d.get('site') or {}
    row=r.get('row') or {};static=r.get('staticRow') or {}
    kind=paid.get('kind');size=SUPPORTED.get(kind,0);mask=footprint(paid)
    g,old,new=extract_art(row,kind)
    old=old or {};new=new or {}
    base_tri=6753 if kind=='barracks' else 5570
    old_count=old.get('actualOriginalAttachedHallDripMoulds')==4 if kind=='barracks' else (old.get('actualAttachedCrossDormers')==2 and old.get('actualRecessedDormerWindows')==2)
    add1,add2=old.get('actualAddedTriangles'),new.get('actualAddedTriangles')
    new_fields={'actualDressedArchVoussoirs':12,'actualDressedJambBlocks':10,'actualTowerCornerQuoins':14,'actualSculptedStoneWindowHoods':2,'actualPreservedGateOpeningMetres':.84,'actualAddedTriangles':372,'actualR37GeometryRetained':True,'actualNativeTwentyOneCellsUnchanged':True} if kind=='barracks' else {'actualBevelledFoundationAshlar':57,'actualDeepCarvedGableMembers':14,'actualLeadedWindowDiamondFrames':2,'actualRoundedRidgeCaps':9,'actualAddedTriangles':1050,'actualR37GeometryRetained':True,'actualNativeNineCellsUnchanged':True}
    specific=all(k in new and new[k]==v and type(new[k]) is type(v) for k,v in new_fields.items())
    triangles=specific and type(add1) is int and add1==(148 if kind=='barracks' else 366) and type(add2) is int and row.get('triangles')==base_tri+add1+add2
    native_identity=(size and mask and len(mask)==len(set(mask))==size and
                     site_key(a)==site_key(paid)==site_key(b) and a.get('done') is True and b.get('done') is True)
    authority=(session==n.get('session')==d.get('session')==r.get('session') and isinstance(n.get('sequence'),int) and isinstance(d.get('sequence'),int) and r.get('sequence')==d['sequence']<=n['sequence'] and d.get('tick')==r.get('tick') and isinstance(n.get('tick'),int) and isinstance(d.get('tick'),int) and d['tick']<=n['tick'] and n.get('active') is True and n.get('inputAllowed') is True and n.get('paused') is False and d.get('active') is True and d.get('paused') is False and not n.get('hold') and not obs.get('fatal') and not obs.get('nativeFallback'))
    row_id='site:'+str(paid.get('id'))
    visual=(row.get('id')==row_id and row.get('kind')==kind and row.get('actual_full_triangle_sat') is True and row.get('actual_current_occupied_cells')==size and static.get('id')==row_id and bool(g) and row.get('triangles',0)>0 and r.get('backend')=='webgl2' and r.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and r.get('missing')==[] and finite(row.get('yaw')) and isinstance(row.get('world'),list) and len(row['world'])==3 and all(finite(v) for v in row['world']) and close(row['world'],[paid['cell'][0]*.85,0,paid['cell'][1]*.85],1e-4))
    tests={'exact_native_and_displayed_completed_footprint':bool(native_identity),'same_session_current_render_sequence':bool(authority),'same_site_full_live_mesh_row':bool(visual),'r37_marker_exact':bool(old_count),'r38_marker_delta_matches_triangles':bool(triangles)}
    return {'pass':all(tests.values()),'gates':tests,'site_id':paid.get('id'),'kind':kind,'footprint_count':size,'native_tick':n.get('tick'),'displayed_tick':d.get('tick'),'render_sequence':r.get('sequence'),'triangles':row.get('triangles'),'r37':old,'r38':new}

def bracket(before,after,paid,session):
    x,y=gate(before,paid,session),gate(after,paid,session)
    a,b=before.get('displayed') or {},after.get('displayed') or {}
    arow=(before.get('render') or {}).get('row') or {};brow=(after.get('render') or {}).get('row') or {}
    same=bool(x['pass'] and y['pass'] and x['r37']==y['r37'] and x['r38']==y['r38'] and x['triangles']==y['triangles'] and close(arow.get('world'),brow.get('world')) and close(arow.get('yaw'),brow.get('yaw')) and equal_camera(a.get('camera'),b.get('camera')) and a['sequence']<=b['sequence'])
    return {'pass':same,'before_gate':x,'after_gate':y,'same_completed_model_camera':same,'no_claim_exact_presented_pixel_sequence':True}

def baseline_compare(baseline,before,after,paid,session):
    """Camera+world identity vs R33 archived actual completed barracks; separate match IDs are not represented as one session."""
    key='actual-r33-completed-barracks.png'
    cap=baseline.get('actual_capture_checkpoints',{}).get(key,{})
    base_site=baseline.get('payment',{}).get('site',{})
    base_row=baseline.get('completed_same_site_mesh',{}).get('rendered_row') or {}
    displayed=(cap.get('before') or {}).get('displayed') or {}
    base_match=[s for s in displayed.get('sites',[]) if s.get('id')==base_site.get('id') and s.get('kind')==base_site.get('kind') and s.get('cell')==base_site.get('cell') and s.get('done') is True]
    shot=before.get('displayed') or {}
    row=(before.get('render') or {}).get('row') or {}
    same=bool(bracket(before,after,paid,session)['pass'] and baseline.get('completed_mesh_pass') is True and cap.get('actual_screenshot') is True and cap.get('active_after') is True and len(base_match)==1 and paid.get('kind')=='barracks'==base_site.get('kind') and paid.get('cell')==base_site.get('cell') and footprint(paid)==footprint(base_site) and base_row.get('id')=='site:'+str(base_site.get('id')) and base_row.get('actual_full_triangle_sat') is True and close(base_row.get('world'),row.get('world')) and close(base_row.get('yaw'),row.get('yaw')) and equal_camera(displayed.get('camera'),shot.get('camera')))
    return {'eligible_for_same_camera_completed_stage_comparison':same,'baseline_capture':key,'baseline_native_site':base_site.get('id'),'current_native_site':paid.get('id'),'baseline_camera':displayed.get('camera'),'current_camera':shot.get('camera'),'baseline_world':base_row.get('world'),'current_world':row.get('world'),'baseline_yaw':base_row.get('yaw'),'current_yaw':row.get('yaw'),'same_kind_cell_footprint':paid.get('kind')==base_site.get('kind') and paid.get('cell')==base_site.get('cell') and footprint(paid)==footprint(base_site),'lighting_resources_units_and_time_may_differ':True}

def projected_bounds(obs):
    d=obs['displayed'];s=d['site'];v=d['camera'];r=obs['canvas'];row=obs['render']['row'];g,_,_=extract_art(row,s['kind'])
    corners=[]
    width,height=v['logical_rect'][2:];ratio=width/height;wh=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']/ratio;ww=wh*ratio
    def proj(p):
        delta=[x-y for x,y in zip(p,v['position'])]
        dot=lambda axis:sum(a*b for a,b in zip(axis,delta))
        return r['left']+r['width']*(.5+dot(v['basis'][0])/ww),r['top']+r['height']*(.5-dot(v['basis'][1])/wh)
    # Conservative footprint bounds plus known geometry height. This is a crop
    # aid (not an art render or silhouette detection); preserve actual PNG.
    high=g.get('actual_max_world_y',5)
    if not finite(high) or high<=0:high=5
    for x,z in footprint(s):
        for dx,dz in ((-.425,-.425),(-.425,.425),(.425,-.425),(.425,.425)):
            for y in (0,high):
                corners.append(proj([x*.85+dx,y,z*.85+dz]))
    lo_x=min(p[0] for p in corners)-8;hi_x=max(p[0] for p in corners)+8
    lo_y=min(p[1] for p in corners)-8;hi_y=max(p[1] for p in corners)+8
    return [max(0,math.floor(lo_x)),max(0,math.floor(lo_y)),min(obs['viewport'][0],math.ceil(hi_x)),min(obs['viewport'][1],math.ceil(hi_y))]
