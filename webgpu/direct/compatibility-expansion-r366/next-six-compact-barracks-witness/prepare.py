from pathlib import Path
import json,hashlib,re,ast,subprocess
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r359-future-six-compact-barracks-witness-prep';O=W/'vc-r354-next-six-paid-barracks-spear-visual-witness-prep';Q=W/'vc-r366-integrated-product-prep/source-receipt.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
assert sha(B/'source-receipt.json')=='e0dfce212e90f391f96a392517bce2e88b36ddae0a7109eeac10b151456af7d5'
assert sha(Q)=='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed'
base=read(B/'source-receipt.json');print(base.keys())
# Copy exact already-corrected compact 19-cell acquisition / observer; prior
# page is out of scope until fresh new seal. No command executed.
for k in ('compact.js','observe.js'):(D/k).write_bytes((B/(k+'.candidate')).read_bytes())
for k in ('webgl-actual-target-witness.js','proof-gates.mjs'):(D/k).write_bytes((O/k).read_bytes())
s=(B/'capture_once.py.candidate').read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a[:120];s=s.replace(a,b)
rep(' raise RuntimeError("SOURCE-ONLY COMPACT WITNESS: future independently sealed native source/import/export/adoption required; spent R354 cannot replay")\n from playwright.sync_api import sync_playwright',' # No browser import or session until exact separate future seal exists.\n need((D/\'frozen-pins.json\').is_file(),\'HOLD: future exact R366 actual source/import/export/adoption seal required\')')
anchor=" need(pins.get('schema')=='vc-r354-live-native-barracks-witness-pins/1'"
a=s.index(anchor);z=s.index('\n',a)
s=s[:a]+''' need(pins.get('schema')=='vc-r366-live-native-compact-barracks-witness-pins/1' and pins.get('recipe_sha256')=='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed' and pins.get('actual_prior_R354_compact_barracks_HOLD_sha256')=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e' and pins.get('actual_prior_R361_source_receipt_sha256')=='ed4058cf57bb17e25a4b77c3ba8f13c76b2e0a47626e934c73f8a582a3e0d95d','exact distinct R366 future source seal; no R354 replay')
 prep=read(D/'source-receipt.json');need(sha(D/'source-receipt.json')==pins['prep_receipt_sha256'],'exact future witness prep receipt')
 for k,digest in prep['files'].items():need(sha(D/k)==digest,'exact future witness source '+k)
 source=pathlib.Path(pins['source_directory']);need(sha(source/'source-receipt.json')==pins['source_sha256'] and sha(source/'actual-import-receipt.json')==pins['import_sha256'],'exact actual imported source receipts')
 prior_house=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json';need(sha(prior_house)==pins['actual_prior_R361_house_receipt_sha256'] and isinstance(read(prior_house).get('elapsed_seconds'),(float,int)),'exact prior complete single R361 capture, no retry')'''+s[z:]
rep(" a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+690"," from playwright.sync_api import sync_playwright\n a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+690")
rep("'schema':'vc-r354-live-native-hud-worker-paid-barracks-train-scout/1'","'schema':'vc-r366-live-native-compact-barracks-train-scout/1'")
rep("g.get('source_shader_sha256')=='0093a5c15acb6f3811a7b4f061fb7d46341f13fa3e64207e582cb5a8f69c96c2'","g.get('source_shader_sha256')=='f6a07564ce0c7dd25b592e61d8454d97f8f78ff7bbe7c591e8e7fa98c3084a3a' and g.get('r366_actual_original_scan_relief_bound') is True and g.get('r366_original_diffuse_normal_dimensions')==[2048,2048] and g.get('r366_original_roughness_map_bound') is False and g.get('r366_terrain_geometry_changed') is False")
# Distinct art receipts, matching paid native site and actor only. No claim
# whole building/actor. Stable row identity excludes ongoing animation phase.
anchor='def barracks_masonry_crop(q,site):'
new='''def r366_finish_row(q,site):
 h=(q.get('n') or {}).get('r301_native_hud') or {};b=(h.get('r345_native_paid_barracks_masonry') or {}).get('r366_original_roof_door') or {}
 if not (b.get('schema')=='vc-r366-six-paid-barracks-original-roof-door/1' and b.get('new_texture_uploads')==0 and b.get('collision_gameplay_authority_changed') is False and b.get('full_hall_2k_claim') is False and b.get('actual_raster_verified') is False and b.get('phone_verified') is False):return None
 rows=[x for x in b.get('actual_current_bound_halls',[]) if x.get('site')==site['id']]
 if len(rows)!=1 or any(x.get('site')==site['id'] for x in b.get('current_held_sites',[])):return None
 r=rows[0];roles=r.get('roles',[])
 expected={'Tile_Red':(62,.55,['5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4','4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e','2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193']),'Door_Wood':(202,1.59,['90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413','499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56','73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2'])}
 if r.get('triangles')!=264 or len(roles)!=2 or {x.get('role') for x in roles}!=set(expected):return None
 for row in roles:
  n,f,p=expected[row['role']]
  if not (row.get('triangles')==n and row.get('prior_color_normal_pixels')==[512,512] and row.get('current_original_color_normal_arm_pixels')==[2048,2048,2048] and row.get('actual_source_sha256')==p and row.get('same_mesh_pose_layers_shadow') is True and isinstance(row.get('source_uv_repeats_per_world_metre'),(int,float)) and row['source_uv_repeats_per_world_metre']>0 and abs(row.get('target_repeats_per_world_metre',0)-f)<.0001):return None
 return {'site':r['site'],'roles':sorted(roles,key=lambda x:x['role']),'triangles':264}

def r359_spear_row(q,sid):
 r=(q.get('n') or {}).get('r359_native_six_authored_spear') or {}
 if not (r.get('schema')=='vc-r359-six-native-authored-spear/1' and r.get('current_source_scope') is True and r.get('actual_source_role_complete') is True and r.get('actual_original_source_auth_files')==12 and r.get('max_bound')==2 and r.get('original2k_role_triangles_per_current_actor')==4042 and r.get('original_author_body_triangles_per_current_actor')==5333 and r.get('retained_512_role_triangles_per_current_actor')==1291 and r.get('full_body_hd_claim') is False and r.get('actual_raster_verified') is False and r.get('actual_phone_verified') is False):return None
 rows=[x for x in r.get('actual_current_rows',[]) if x.get('id')==sid]
 roles=r.get('role_receipts',[])
 if len(rows)!=1 or len(roles)!=5 or not all(x.get('actual_current_bound') is True for x in roles):return None
 a=rows[0]
 if not (a.get('actual_author_body_triangles')==5333 and a.get('actual_native_hand_and_prop_triangles')==736 and a.get('actual_same_native_skin_animation_selection_shield') is True and a.get('actual_old_mesh_preserved_hidden') is True and a.get('full_hd_body_texture_claim') is False):return None
 return {k:a[k] for k in ('id','actual_author_body_triangles','actual_native_hand_and_prop_triangles','actual_same_native_skin_animation_selection_shield','actual_old_mesh_preserved_hidden','full_hd_body_texture_claim')}

def spear_crop(q,sid):
 # Native current logical actor anchor from the exact compact aim observer.
 # Source-visible only, never screen guess or host-side manufactured model.
 rows=[x for x in (q.get('compactAim') or {}).get('rows',[]) if x.get('id')==sid and x.get('kind')=='spear' and x.get('native_classifier_direct_id')==sid]
 if len(rows)!=1 or not fresh(q.get('compactAimAge')):return None
 row=rows[0];p=row.get('point')
 if not isinstance(p,list) or len(p)!=2 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in p):return None
 x,y=map(round,point(q,p));box=[x-32,y-65,x+32,y+24]
 if not (0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1] and fixed_crop_clear(q,box)):return None
 return {'native_actor_id':sid,'native_logical_anchor':p,'actual_original_pixel_box':box}

'''
rep(anchor,new+anchor)
# Existing normal builder-completion raw image; qualification is independent
# from native gameplay and consumes no extra polling or input.
anchor="    persist()\n    # Separate one later native current masonry observation only when"
rep(anchor,"""    finish_pre=r366_finish_row(done,site);finish_post=r366_finish_row(q,site)
    out['actual_R366_paid_barracks_roof_door_scope']={'same_paid_site':site['id'],'before':finish_pre,'after':finish_post,'raw':out['completion_screenshot'],'crop':crop,'actual_independent_optional_gate':True,'actual_same_projection':same_projection(done,q),'actual_full_hall_hd_claim':False}
    out['actual_R366_paid_barracks_roof_door_bracket_qualified']=bool(finish_pre and finish_pre==finish_post and out['actual_authoritative_site_completion_pass'] and active(done,m,same) and active(q,m,same) and q['draw']['count']>done['draw']['count'] and same_projection(done,q) and crop['inside_canvas'] and not crop['actual_native_ui_exclusion_overlaps'] and fixed_crop_clear(q,crop['actual_original_pixel_box']))
    persist()
    # Separate one later native current masonry observation only when""")
# Remove prior optional art-specific wait. Normal spawn polling creates natural
# next genuine picture, with normal semantic site inspection as post bracket.
a=s.index('    # Separate one later native current masonry observation only when');z=s.index("    need(actual['queue_count']==0",a)
s=s[:a]+"    # Do not stall paid training for optional material readiness.\n"+s[z:]
anchor="    q,afterqueue,completedqueue=inspect_site('inspect_barracks_queue_after_spawn',site);"
rep(anchor,"""    late_finish=r366_finish_row(born,site);late_crop=barracks_masonry_crop(born,site)
    late_raw=None
    if not out.get('actual_R366_paid_barracks_roof_door_bracket_qualified') and late_finish and late_crop['inside_canvas'] and not late_crop['actual_native_ui_exclusion_overlaps']:
     late=snap('actual-r366-six-current-paid-barracks-roof-door-1280x720.png',born);late_raw={'path':late.name,'sha256':sha(late),'actual_pixels':True,'raster':CAP};out['actual_R366_paid_barracks_later_raw']=late_raw;persist()
    q,afterqueue,completedqueue=inspect_site('inspect_barracks_queue_after_spawn',site);""")
anchor="    if hud_btn(q,'close') is not None:tap('close_native_deck_for_new_spear_selection',q,hud_btn(q,'close'),same,False)"
rep(anchor,"""    if late_raw:
     post_finish=r366_finish_row(q,site);qualified=bool(late_finish and late_finish==post_finish and active(born,m,same) and active(q,m,same) and q['draw']['count']>born['draw']['count'] and same_projection(born,q) and fixed_crop_clear(q,late_crop['actual_original_pixel_box']))
     out['actual_R366_paid_barracks_roof_door_scope']={'same_paid_site':site['id'],'before':late_finish,'after':post_finish,'raw':late_raw,'crop':late_crop,'actual_independent_optional_gate':True,'actual_same_projection':same_projection(born,q),'actual_full_hall_hd_claim':False};out['actual_R366_paid_barracks_roof_door_bracket_qualified']=qualified;persist()
    if hud_btn(q,'close') is not None:tap('close_native_deck_for_new_spear_selection',q,hud_btn(q,'close'),same,False)""")
anchor="    move=wait('actual_new_spear_current_visible_scout_ground',lambda z:spear_compact_selected(z,m,same,sid) and bool(z.get('moveCandidates')),30);goal=move['moveCandidates'][0];out['actual_new_spear_scout_goal_candidate']=goal;persist()"
rep(anchor,anchor+"""
    sp=r359_spear_row(sel,sid);post=r359_spear_row(move,sid);sc=spear_crop(sel,sid)
    out['actual_R359_new_paid_spear_art_scope']={'id':sid,'before':sp,'after':post,'raw':out['actual_new_spear_screenshot'],'crop':sc,'actual_same_projection':same_projection(sel,move),'actual_full_body_hd_claim':False}
    out['actual_R359_new_paid_spear_art_bracket_qualified']=bool(sp and sp==post and sc and spear_crop(move,sid)==sc and active(sel,m,same) and active(move,m,same) and move['draw']['count']>sel['draw']['count'] and same_projection(sel,move));persist()""")
anchor="   except Exception as e:out['failure']=repr(e);out['actual_gameplay_stopped_without_retry']=True;persist()"
rep(anchor,"""    # No additional cavalry order. Arrival is an already required normal
    # native gameplay observation; collect only a genuine existing art row.
    arr_art=r359_spear_row(reached,sid);arr_crop=spear_crop(reached,sid)
    out['actual_R359_new_paid_spear_arrival_art_current']={'id':sid,'row':arr_art,'crop':arr_crop,'raw':out['actual_new_spear_arrival_screenshot'],'actual_post_draw_bracket_qualified':False,'actual_full_body_hd_claim':False}
    out['actual_R366_horse_not_purchased_in_this_witness']=True;persist()
   except Exception as e:out['failure']=repr(e);out['actual_gameplay_stopped_without_retry']=True;persist()""")
# Future exact bound R359 spear anchor uses existing compact JS row name;
# if unavailable, report art HOLD and still retain actual gameplay result.
(D/'capture_once.py').write_text(s)
ast.parse(s)
for k in ('compact.js','observe.js','webgl-actual-target-witness.js'):
 p=subprocess.run(['node','--check',str(D/k)],capture_output=True,text=True);assert p.returncode==0,(k,p.stderr)
p=subprocess.run(['node','--check',str(D/'proof-gates.mjs')],capture_output=True,text=True);assert p.returncode==0,p.stderr
print('source syntax PASS')
