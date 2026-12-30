"""Detached gates: exact actual stable payment, phase and current render; never fabricate."""
from r45_proof import current,stable_frame
from four_proof import close
SHA='5beea3d1d54f057e4713591ed72b6c7ed3c903604ee7ea6bbe14e0291778ecc0'
MASK={(x,z) for x in range(-2,3) for z in range(-2,3) if abs(x)+abs(z)<=3}
TRIS=[444,1284,1872,2628]
MATS=sorted(['Boards','Boards2','Door_Wood','Hay','Hay2','Iron','Tile_Red','Timber','Water','Window_Dark'])
def mask(site):
 try:
  x,z=site['cell'];f=site['footprint'];return len(f)==21 and {(a-x,b-z) for a,b in f}==MASK
 except (TypeError,ValueError,KeyError):return False
def paid_site(reply,aim):
 r=reply.get('currentBuildEvidence') or {};sites=[s for s in r.get('ownVisibleSites',[]) if s.get('kind')=='stable' and s.get('id') not in aim['oldSites']]
 a=sites[0] if len(sites)==1 else None
 ok=bool(reply.get('accepted') is True and reply.get('session')==aim['session']==r.get('session') and r.get('tick')==reply.get('tick') and a and a.get('owner')==0 and a.get('cell')==aim['cell'] and a.get('done') is False and mask(a))
 try:delta=[x-y for x,y in zip(aim['bank'],r['bank'])]
 except (KeyError,TypeError):delta=None
 exact=delta==[0,84,0]
 return {'pass':ok,'exact_debit':exact,'site':a,'delta':delta,'same_tick':reply.get('tick')==aim.get('tick'),'concurrent_economy_possible':reply.get('tick')!=aim.get('tick')}
def same_site(s,p,done):
 return bool(s and s.get('id')==p['id'] and s.get('kind')=='stable' and s.get('owner')==0 and s.get('team')==0 and s.get('cell')==p['cell'] and s.get('done') is done and mask(s) and {tuple(x) for x in s['footprint']}=={tuple(x) for x in p['footprint']})
def native_phase(s,p):
 if not same_site(s,p,False):return None
 a=s.get('construction_art_pose') or {};v=a.get('construction_progress') or {}
 k=v.get('phase')
 if (a.get('schema')=='vc-current-native-site-construction-presentation/2' and a.get('site_id')==p['id'] and a.get('actual_kind')=='stable' and a.get('actual_owner')==0 and a.get('actual_team')==0 and a.get('native_footprint_cells')==21 and a.get('legacy_pad') is False and not a.get('native_halted') and v.get('schema')=='vc-current-native-construction-progress/1' and v.get('basis')=='actual_paid_work_milestone' and v.get('phase_count')==4 and type(k) is int and 0<=k<=3):return k
def gate(q,p,session):
 n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {};sid=p['id']
 a=next((v for v in n.get('sites',[]) if v.get('id')==sid),{});b=next((v for v in d.get('sites',[]) if v.get('id')==sid),{});rows=[v for v in e.get('staticRows') or [] if v.get('id')=='site:'+str(sid)]
 row=rows[0] if len(rows)==1 else {};m=row.get('actualR47LicensedStable') or {};src=e.get('stableSource') or {};stage=row.get('actual_progress_art_v3') or {}
 pn=native_phase(a,p);pd=native_phase(b,p)
 common=current(q) and n.get('session')==session
 phase_ok=bool(common and pn is not None and pn==pd==stage.get('phase')==stage.get('actual_native_milestone') and stage.get('kind')=='stable' and stage.get('actual_current_occupied_cells')==21 and stage.get('actual_full_current_triangle_support') is True and row.get('actual_total_stage_triangles')==TRIS[pd] and row.get('actual_not_final_complete_art') is True and not m)
 complete=bool(common and same_site(a,p,True) and same_site(b,p,True) and close(a.get('world'),b.get('world')) and close(a.get('yaw'),b.get('yaw')) and m.get('schema')=='vc-r47-current-paid-stable-source/1' and m.get('actualStableSiteId')==sid and m.get('actualOwner')==m.get('actualTeam')==0 and m.get('actualNativeCell')==p['cell'] and close(m.get('actualNativeWorld'),b.get('world')) and close(m.get('actualNativeYaw'),b.get('yaw')) and m.get('actualNativeOccupiedCells')==21 and m.get('actualFullTriangleSAT') is True and m.get('actualSourceTriangles')==1411 and m.get('actualSourcePrimitives')==10 and m.get('actualSourceEmbeddedImages')==11 and m.get('actualSourceMaterialNames')==MATS and m.get('actualCanonicalSourceSha')==m.get('actualTeamSourceSha')==SHA and row.get('actual_source_sha256')==SHA and row.get('actual_full_paid_site_triangle_support') is True and m.get('actualNativePaidCompleteOnly') is True and m.get('visualAdmission') is False and src.get('state')=='ready' and src.get('attempts')==1 and src.get('existingPayloadBytes')==1935151)
 return {'current':common,'native_phase':pn,'displayed_phase':pd,'phase_art_pass':phase_ok,'complete_pass':complete,'native_site':a,'displayed_site':b,'rendered_row':row,'source':src}
def bracket(x,y,p,session):
 a=gate(x,p,session);b=gate(y,p,session)
 c={'same_current_camera_raster_session':stable_frame(x,y),'both_exact_paid_complete':a['complete_pass'] and b['complete_pass'],'same_source_and_pose':bool(a['rendered_row'] and a['rendered_row']==b['rendered_row'])}
 return {'pass':all(c.values()),'checks':c,'physical_display_claim':False}
