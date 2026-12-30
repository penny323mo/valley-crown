"""Pure evidence gates; no browser, no inferred visual quality, no phone claims."""
import math
from four_proof import same_view,close
DONOR='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d'
def ids(q):return tuple(q.get(k) for k in ('session','sequence','tick'))
def active(q):
 return bool(q.get('active') is True and q.get('paused') is False and q.get('input_allowed') is True and not q.get('hold'))
def current(q):
 n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {};l=q.get('lease') or {}
 return bool(q.get('visible') is True and not q.get('fatal') and not q.get('nativeFallback') and q.get('canvas')==[0,0,844,390] and q.get('viewport')==[844,390] and active(n) and active(d) and n.get('session')==d.get('session')==e.get('session') and isinstance(n.get('session'),int) and n['session']>0 and n.get('sequence',-1)>=d.get('sequence',0) and n.get('tick',-1)>=d.get('tick',0) and ids(d)==ids(e)==ids(l) and l.get('presented') is True and l.get('visible') is True and l.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('missing')==[] and same_view(n.get('view'),d.get('view')))
def physical_edges(target,q):
 def belongs(r):
  p=r.get('point',[]);a=target.get('point',[])
  return bool(r.get('trusted') is True and r.get('type')=='touch' and r.get('target')==target.get('target') and r.get('at',-1)>target.get('eventFloor',-1) and len(p)==len(a)==2 and math.hypot(p[0]-a[0],p[1]-a[1])<=2 and (target['target']!='command' or r.get('token')==target.get('token')) and (target['target']!='quick-worker' or r.get('actor')==str(target.get('id'))) and (target['target']!='quick-facility' or r.get('facility')==str(target.get('id'))))
 rows=[r for r in q.get('trustedEvents',[]) if belongs(r)]
 a=next((r for r in rows if r['event']=='pointerdown'),None);b=next((r for r in rows if r['event']=='pointerup'),None)
 return {'pass':bool(a and b and b['at']>=a['at']),'down':a,'up':b,'physical_display_latency_claim':False}
def within(a,b):
 return len(a)==len(b)==4 and a[2]>0 and a[3]>0 and a[0]>=b[0]-.5 and a[1]>=b[1]-.5 and a[0]+a[2]<=b[0]+b[2]+.5 and a[1]+a[3]<=b[1]+b[3]+.5
def overlap(a,b):return len(a)==len(b)==4 and min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])>1 and min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])>1
def belt_gate(q):
 n=q.get('native') or {};d=q.get('displayed') or {};b=q.get('belt') or {};head=b.get('head') or {};deck=b.get('deck') or {};rows=b.get('buttons') or [];nr=n.get('commands') or [];dr=d.get('commands') or []
 tokens=lambda r:[x.get('token') for x in r]
 dt=[x.get('attrs',{}).get('actualToken') for x in rows]
 match=bool(5<=len(rows)<=10 and len(dt)==len(set(dt)) and set(dt)==set(tokens(nr))==set(tokens(dr)) and all(r.get('token') and r in dr for r in nr))
 for row in rows:
  a=row.get('attrs') or {};r=next((x for x in nr if x.get('token')==a.get('actualToken')),None)
  match=bool(match and r and r.get('action')==a.get('actualAction') and r.get('method')==a.get('actualMethod') and row.get('ariaLabel')==r.get('label'))
 def rect(r):
  t=r or {}
  return [t.get(k,0) for k in ('x','y','width','height')]
 drc=rect(deck.get('rect'));hrc=rect(head.get('rect'));rr=[x.get('rect') or [] for x in rows]
 geometry=bool(within(drc,[0,0,844,390]) and within(hrc,drc) and drc[3]<=390*.48 and all(len(r)==4 and r[2]>=44 and r[3]>=44 and within(r,drc) and not overlap(r,hrc) for r in rr) and all(not overlap(x,y) for i,x in enumerate(rr) for y in rr[:i]) and all(x.get('visible') and x.get('hit') and x.get('fits') for x in rows))
 ctx=bool(n.get('facility')==d.get('facility') and n.get('selected')==d.get('selected') and not n.get('pending') and not d.get('pending') and (n.get('selected') or n.get('facility',-1)>=0) and n.get('category')==d.get('category'))
 checks={'current_live_webgl2':current(q),'active_r45_actual_belt':b.get('state')=='active' and head.get('visible') is True and deck.get('visible') is True and bool(head.get('context')),'same_native_context':ctx,'exact_native_tokens_labels_methods':match,'actual_nonoverlapping_hit_geometry':geometry}
 return {'pass':all(checks.values()),'checks':checks,'actual_native_buttons':len(rows),'context':head.get('context'),'last_enqueue':head.get('last'),'historical_enqueue_not_queue':True}
def site_match(s,paid):
 return bool(s and s.get('id')==paid.get('id') and s.get('owner')==paid.get('owner')==0 and s.get('kind')==paid.get('kind')=='housing' and s.get('done') is True and s.get('cell')==paid.get('cell') and len(s.get('footprint',[]))==len(paid.get('footprint',[]))==9 and len(set(map(tuple,s['footprint'])))==9 and set(map(tuple,s['footprint']))==set(map(tuple,paid['footprint'])))
def roof_gate(q,paid,session):
 n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {};sid=paid['id']
 a=next((v for v in n.get('sites',[]) if v.get('id')==sid),{});b=next((v for v in d.get('sites',[]) if v.get('id')==sid),{});r=next((v for v in e.get('houses') or [] if v.get('id')=='site:'+str(sid)),{})
 m=r.get('actual_paid_house_mass') or {};t=m.get('actualR45RoofSource') or {}
 expected_thatch=sid%3!=2;tri=6898 if expected_thatch else 6986
 checks={'actual_live_current_frame':current(q) and n.get('session')==session,'exact_paid_completed_native_and_displayed':site_match(a,paid) and site_match(b,paid),'pose':bool(close(a.get('world'),b.get('world')) and close(a.get('yaw'),b.get('yaw')) and close(r.get('world'),b.get('world')) and close(r.get('yaw'),b.get('yaw'))),'full_native_nine_cell_sat':r.get('actual_full_triangle_sat') is True and r.get('actual_current_occupied_cells')==9 and r.get('triangles')==tri and r.get('actual_asset_sha')==DONOR and m.get('actual_total_triangles')==tri}
 tch={'expected_variant':expected_thatch,'exact_real_source_marker':t.get('schema')=='vc-r45-actual-source-thatch-house/1' and t.get('actualSiteId')==sid and t.get('actualStableRoofVariant') is True and t.get('actualLicensedGeometrySourceSHA')==DONOR and t.get('actualSourceMesh')=='body_thatch' and t.get('actualSourcePbrMaterial')=='thatch_l1' and t.get('actualSourceRoofTriangles')==824 and t.get('actualRemovedRoofTriangles')==912 and t.get('actualWholeHouseTriangles')==6898 and t.get('actualNetTriangleDelta')==-88 and t.get('actualSourceUvColorsRetained') is True and t.get('actualNativeNineCellsUnchanged') is True and t.get('actualNoSelectionCollisionResourceMutations') is True and t.get('visualAdmission') is False}
 variant=m.get('actualR45RoofVariant') or {}
 slate=not expected_thatch and variant.get('profile')=='retained slate' and variant.get('actualSiteId')==sid and variant.get('actualStableRoofVariant') is True and not t
 site_model=all(checks.values()) and (all(tch.values()) or slate)
 return {'site_model_pass':site_model,'thatch_pass':site_model and expected_thatch,'expected_thatch':expected_thatch,'retained_slate_observed':site_model and slate,'checks':checks,'thatch_checks':tch,'site_id':sid,'native':a,'displayed':b,'rendered_row':r}
def stable_frame(a,b):
 ad=a.get('displayed') or {};bd=b.get('displayed') or {};ar=(a.get('render') or {}).get('raster') or {};br=(b.get('render') or {}).get('raster') or {}
 return bool(current(a) and current(b) and ad.get('session')==bd.get('session') and bd.get('tick',-1)>=ad.get('tick',0) and bd.get('sequence',-1)>=ad.get('sequence',0) and same_view(ad.get('view'),bd.get('view')) and ar.get('actualFramebuffer') is not None and ar.get('actualFramebuffer')==br.get('actualFramebuffer'))
def roof_bracket(a,b,paid,session):
 x=roof_gate(a,paid,session);y=roof_gate(b,paid,session);r=x['rendered_row'];s=y['rendered_row']
 c={'same_current_camera_raster_session':stable_frame(a,b),'both_actual_same_paid_site_model':x['site_model_pass'] and y['site_model_pass'],'same_roof_geometry_and_pose':bool(r and r==s),'both_actual_thatch':x['thatch_pass'] and y['thatch_pass']}
 return {'pass':all(v for k,v in c.items() if k!='both_actual_thatch'),'checks':c,'feature':'actual thatch' if c['both_actual_thatch'] else 'retained slate or unproven','physical_display_claim':False}
def belt_bracket(a,b,rid):
 x=belt_gate(a);y=belt_gate(b)
 c={'same_current_camera_raster_session':stable_frame(a,b),'both_exact_native_context_belt':x['pass'] and y['pass'] and x['context']==y['context'],'exact_same_historical_enqueue':x['last_enqueue']==y['last_enqueue']==rid}
 return {'pass':all(c.values()),'checks':c,'physical_display_claim':False}
def house_crop(q,paid):
 """Projection aid from actual camera and exact site's body extent, not image segmentation."""
 s=q.get('displayed') or {};v=s.get('view') or {};site=next((x for x in s.get('sites',[]) if x.get('id')==paid.get('id')),{})
 try:
  x0,z0=site['world'][0],site['world'][2];w,h=q['viewport'];vx,vy,vw,vh=v['logical_rect'];ratio=vw/vh
  H=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']/ratio;W=H*ratio
  pts=[]
  for dx in (-1.275,1.275):
   for dz in (-1.275,1.275):
    for y in (0,4.12):
     delta=[x0+dx-v['position'][0],y-v['position'][1],z0+dz-v['position'][2]]
     dot=lambda basis:sum(a*b for a,b in zip(delta,basis))
     pts.append((w*(.5+dot(v['basis'][0])/W),h*(.5-dot(v['basis'][1])/H)))
  left=max(0,math.floor(min(p[0] for p in pts)-10));top=max(0,math.floor(min(p[1] for p in pts)-10));right=min(w,math.ceil(max(p[0] for p in pts)+10));bottom=min(h,math.ceil(max(p[1] for p in pts)+10))
  return [left,top,right,bottom] if left<right and top<bottom else None
 except (TypeError,ValueError,IndexError,KeyError,ZeroDivisionError):return None
