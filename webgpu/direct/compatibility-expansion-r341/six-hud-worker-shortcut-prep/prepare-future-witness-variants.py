from pathlib import Path
import hashlib,json,ast,shutil,difflib
D=Path(__file__).resolve().parent;W=D.parent
P=W/'vc-r341-six-barracks-training-witness';H=W/'vc-r330-six-gameplay-first-witness-prep'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'capture_once.py')=='36c1fb34c41585b9ba3ca19e0fc2e685b7d480f30409f62dfabb8b435fdbebb9'
assert sha(P/'source-receipt.json')=='1bf02511d9c1b6ebaa217b162181c5bf7702da52cbeb09eab4390ef77422240a'
assert sha(H/'capture_once.py')=='b24b9aa58460700fe1b24879837a04bbe6ea5dfd47342d6600df2e322097a4eb'
assert sha(D/'native-observer-source-receipt.json')=='c64ff3860ca755189837bab7161eb463b7c1677233c6c269a1bc0725a08ab123'
assert sha(D/'roof-readback-source-receipt.json')=='9e157f8f2e439d608248c467ab26a6516754ba0a82445f215bd144bbe9341cfc'
raw=P/'capture_once.py';original=raw.read_text()
def once(s,a,b):
 assert s.count(a)==1,a[:160];return s.replace(a,b,1)
helper='''def shortcut_observation(q):
 h=(q.get('n') or {}).get('r301_native_hud') or {};w=h.get('r341_native_worker_shortcut') or {}
 rows=[x for x in h.get('actual_native_buttons',[]) if x.get('name')=='R119SelectVisibleWorker']
 return w,rows[0] if len(rows)==1 else None

def shortcut_source_identity(q,same):
 w,b=shortcut_observation(q)
 return bool(b and w.get('schema')=='vc-r341-six-native-worker-shortcut-observer/1' and w.get('actual_current_model_instance')==same[1] and w.get('actual_button_name')==b.get('name')=='R119SelectVisibleWorker' and isinstance(w.get('actual_button_instance'),str) and w['actual_button_instance'] and w.get('actual_original_pressed_connections_unchanged') is True and w.get('actual_exact_existing_callback') is True and w.get('actual_pressed_connections')==1 and w.get('actual_observation_only') is True and b.get('actual_inside_safe') is True and b.get('actual_44css_target_verified') is True and b.get('actual_native_pressed_signals_unchanged') is True)

def shortcut_ready(q,m,same):
 w,b=shortcut_observation(q);r=q.get('r') or {};n=q.get('n') or {}
 return bool(active(q,m,same) and r.get('input_allowed') is True and n.get('input_allowed') is True and r.get('own_selected')==[] and n.get('picked')==[] and n.get('pending')=='' and shortcut_source_identity(q,same) and b.get('actual_enabled') is True and w.get('actual_last_native_selection')=={} and w.get('actual_last_selection_current_model') is False and hud_btn(q,'worker_shortcut') is not None)

def shortcut_selected(q,m,same,pre):
 w,b=shortcut_observation(q);p,_=shortcut_observation(pre);r=q.get('r') or {};n=q.get('n') or {};last=w.get('actual_last_native_selection') or {};a=last.get('actor')
 before=last.get('native_tick_before');after=last.get('native_tick_after')
 return bool(active(q,m,same) and shortcut_source_identity(q,same) and w.get('actual_button_instance')==p.get('actual_button_instance') and p.get('actual_last_native_selection')=={} and w.get('actual_last_selection_current_model') is True and last.get('model_instance')==same[1] and last.get('actual_pressed') is True and type(a) is int and a>=0 and last.get('actual_own_visible_at_press') is True and last.get('actual_cargo')==0 and isinstance(last.get('actual_mode'),str) and last.get('actual_mode')!='build' and type(before) is int and type(after) is int and before==after and before>=min(pre['r']['tick'],pre['n']['tick']) and r.get('tick',-1)>=after and n.get('tick',-1)>=after and last.get('actual_selected_before')==[] and last.get('actual_selected_after')==[a] and last.get('actual_bank_unchanged') is True and last.get('actual_actor_unchanged') is True and last.get('authority')=='native_local_selection_only' and len(last.get('actual_current_projected_point',[]))==2 and all(math.isfinite(x) for x in last['actual_current_projected_point']) and compact_selected(q,m,same,a))

def canonical_button_row_sha(b):
 return hashlib.sha256(json.dumps(b,sort_keys=True,separators=(',',':')).encode()).hexdigest()

'''
select='''    # One fixed native GUI control. Actual pressed callback recomputes
    # current visible owned cargo0 non-builder; no moving actor chase.
    q=wait('actual_native_worker_shortcut_visible_enabled',lambda z:shortcut_ready(z,m,same),55)
    before_observer,before_row=shortcut_observation(q);out['actual_worker_shortcut_before']={'observer':before_observer,'native_button_row':before_row,'canonical_button_row_sha256':canonical_button_row_sha(before_row),'route_tick':q['r']['tick'],'native_tick':q['n']['tick']};persist()
    tap('select_worker_via_native_hud',q,hud_btn(q,'worker_shortcut'),same,False)
    selected=wait('actual_native_worker_shortcut_callback_current_route_compact',lambda z:shortcut_selected(z,m,same,q),35)
    after_observer,after_row=shortcut_observation(selected);last=after_observer['actual_last_native_selection'];actor=last['actor']
    out['actual_worker_shortcut_after']={'observer':after_observer,'native_button_row':after_row,'canonical_button_row_sha256':canonical_button_row_sha(after_row),'route_tick':selected['r']['tick'],'native_tick':selected['n']['tick']};out['actual_native_worker_shortcut_event_time_callback']=last;out['actual_native_worker_shortcut_dispatch_pass']=True
    opening_bracket(selected);out['actual_r328_selected_current_route_publication']=r328_route_observation(selected);out['actual_selection_pass']=True;out['actual_worker_selection_pass']=True;out['actual_native_route_compact_selected_crosscheck']=True;persist()
'''
old_select="""    cfg={'model':same[1],'epoch':same[2],'selected':None,'pending':'','allowIdleSoldier':False}
    chosen=acquire_and_tap('stable_worker_select',cfg,55);actor=chosen['actual_native_event_time_selected_actor_id'];need(chosen['actor']['kind']=='worker' and type(actor) is int,'actual native eligible own worker')
    selected=wait('actual_native_worker_selected_route_compact',lambda q:compact_selected(q,m,same,actor),35);opening_bracket(selected);out['actual_r328_selected_current_route_publication']=r328_route_observation(selected);out['actual_selection_pass']=True;out['actual_worker_selection_pass']=True;out['actual_native_route_compact_selected_crosscheck']=True;persist()
"""
common=once(original,"One exact private six-player Web session using R308 one native battlefield title and paid house construction. No replay.","Future separately sealed one private six-player Web session, existing native HUD worker shortcut, genuine paid gameplay. Source only. No replay.")
common=once(common,"or (kind=='training' and x.get('name')=='TrainingCategory')","or (kind=='worker_shortcut' and x.get('name')=='R119SelectVisibleWorker') or (kind=='training' and x.get('name')=='TrainingCategory')")
common=once(common,'def native_pair(q,baseline,events,model,epoch):\n',helper+'def native_pair(q,baseline,events,model,epoch):\n')
common=once(common," pins=read(D/'frozen-pins.json')\n",''' pins=read(D/'frozen-pins.json')
 # Never reuse spent R341 or old R336 witness pins.
 need(pins.get('schema')=='vc-next-six-hud-worker-shortcut-actual-witness-pins/1' and pins.get('actual_r341_worker_shortcut_observer_source_sha256') and pins.get('actual_prior_R341_raw_hold_receipt_sha256')=='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6','future actual native shortcut source stage must be independently sealed')
 q341=W/'vc-r341-six-barracks-training-browser-proof/receipt.json';need(sha(q341)=='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6','exact spent R341 raw HOLD, no replay')
''')
common=once(common,"'actual_native_selection_dispatch_pass':False,","'actual_native_selection_dispatch_pass':False,'actual_native_worker_shortcut_dispatch_pass':False,")
common=once(common,old_select,select)
common=once(common,"out['actual_selection_pass'] and out['actual_native_selection_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck']","out['actual_selection_pass'] and out['actual_native_worker_shortcut_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck']")
barracks=once(common,"'schema':'vc-next-six-paid-barracks-train-scout/1'","'schema':'vc-next-six-native-hud-worker-paid-barracks-train-scout/1'")
# Roof-primary separate variant. No barracks command in this variant, so a
# future troop qualification cannot invalidate an observed paid roof.
house=common
house=once(house,"(kind=='barracks' and x.get('text')=='兵營')","(kind=='house' and x.get('text','').startswith('民居 45木'))")
house=once(house,"'schema':'vc-next-six-paid-barracks-train-scout/1'","'schema':'vc-next-six-native-hud-worker-paid-house-roof/1'")
house=once(house,"'actual_barracks_armed':False,'actual_paid_barracks_dispatch_pass':False,","'actual_house_armed':False,'actual_paid_house_dispatch_pass':False,'actual_roof_binding_bracket_qualified':False,")
for a,b in [("down_native['before']['pending']=='barracks'","down_native['before']['pending']=='housing'"),("preview.get('footprint_count')==43","preview.get('footprint_count')==13"),("site.get('kind')=='barracks'","site.get('kind')=='housing'"),("site.get('native_work_duration_spec')==19","site.get('native_work_duration_spec')==12"),("site.get('work_remaining')==19","site.get('work_remaining')==12"),("site.get('native_cost_spec')==[0,70,0]","site.get('native_cost_spec')==[0,45,0]"),("==43 and site.get('footprint_count')<=128","==13 and site.get('footprint_count')<=128"),("out['actual_paid_barracks_dispatch_pass']=ack","out['actual_paid_house_dispatch_pass']=ack")]:
 house=once(house,a,b)
house=house.replace("[0,70,0]","[0,45,0]")
roof_helpers='''def roof_row(q,site):
 h=(q.get('n') or {}).get('r301_native_hud') or {};x=h.get('r341_native_house_thatch') or {}
 if not (x.get('schema')=='vc-r341-six-current-paid-house-roof/1' and x.get('actual_scope') is True and x.get('geometry_query_authority_changed') is False and x.get('actual_raster_verified') is False and x.get('phone_verified') is False):return None
 rows=[r for r in x.get('actual_current_own_visible_roofs',[]) if r.get('actual_site')==site['id']]
 if len(rows)!=1 or any(e.get('site')==site['id'] for e in x.get('actual_current_errors',[])):return None
 r=rows[0]
 def close(v,target,tolerance):return isinstance(v,(float,int)) and math.isfinite(v) and abs(v-target)<=tolerance
 expected=['dd544436986e9be6ae80996fbd132c67b38c81e8ed1b7c4384a961efe87460b7','e7b71772b830fb1a45f82cb796ace9233e5c331f4c3410aba142d8c69a8710e0','1d843bd2cf4476d1ae00c55a5d43a8a29a2dbc6e2215779bb51cee957f5893e7']
 return r if r.get('actual_role')=='thatch_l2' and r.get('actual_source_triangles')==284 and r.get('actual_previous_pixels')==[128,0,32] and r.get('actual_original_2k_pixels')==[2048,2048,2048] and r.get('actual_original_sha256')==expected and close(r.get('actual_native_repeats_before'),1.7903121673694,.07) and close(r.get('actual_native_repeats_after'),1.8518518518518516,.0001) and close(r.get('actual_physical_tile_m'),.54,.0001) and close(r.get('actual_normal_scale'),.65,.0001) and r.get('actual_same_mesh_pose_layers_shadow') is True else None

def house_point(q,cell):
 g=q['n']['ground'];logical=[g['origin_point'][i]+(cell[0]-g['origin_cell'][0])*g['q_axis'][i]+(cell[1]-g['origin_cell'][1])*g['r_axis'][i] for i in range(2)]
 return logical,point(q,logical)

def house_crop_scope(q,cell):
 logical,css=house_point(q,cell);cx,cy=[round(x) for x in css];box=[cx-82,cy-105,cx+82,cy+56];v=q['r']['viewport'];c=q['canvas']['rect']
 exclusions=[]
 for x,y,w,h in q['n'].get('world_input_exclusions',[]):
  a,b=point(q,[x,y]);d,e=point(q,[x+w,y+h])
  if min(box[2],d)>max(box[0],a) and min(box[3],e)>max(box[1],b):exclusions.append([a,b,d,e])
 return {'cell':cell,'actual_ground_logical_center':logical,'actual_css_center':css,'actual_original_pixel_box':box,'inside_canvas':0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1],'actual_native_ui_exclusion_overlaps':exclusions,'manual_visible_roof_review_still_required':True}

'''
house=once(house,'def native_pair(q,baseline,events,model,epoch):\n',roof_helpers+'def native_pair(q,baseline,events,model,epoch):\n')
start=house.index('   # Production progression:')
end=house.index('   # Optional independent later art view,')
newgame="""   # Primary roof qualification: one genuine paid housing only.
   # No training command in this independent variant.
   def visible_site(row,siteid):
    st=next((x for x in row.get('current_visible_own_sites',[]) if x.get('id')==siteid),None)
    return st if st and row.get('selected_facility')==siteid and st.get('kind')=='housing' and st.get('owner')==0 else None
   def close_grid_if_obscuring(label,q,logical):
    blocked=any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in q['n'].get('world_input_exclusions',[]))
    if not blocked:return q
    btn=hud_btn(q,'close');need(btn is not None,'native UI obscures site and no actual safe close button')
    tap(label+'_close_native_grid',q,btn,same,False)
    return wait(label+'_current_grid_closed',lambda z:active(z,m,same) and not any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in z['n'].get('world_input_exclusions',[])),25)
   def inspect_site(label,site):
    q=wait(label+'_actual_current_route',lambda z:active(z,m,same) and z['n'].get('pending')=='' and z['n'].get('ground') is not None,25)
    g=q['n']['ground'];cell=site['cell'];logical,p=house_point(q,cell)
    q=close_grid_if_obscuring(label,q,logical);need(q['n']['ground']==g,'actual current site projection unchanged')
    need(all(32<=p[i]<=CAP[i]-32 for i in range(2)),'actual visible site centre inside raster')
    fog=page.evaluate('a=>{const n=window.ValleyCrownR122SixNativeReadback;return !!n&&n.actual_model_instance===a.model&&n.route_epoch===a.epoch&&performance.now()-n.published_browser_ms>=0&&performance.now()-n.published_browser_ms<=1500&&atob(n.current_b64).charCodeAt((a.cell[1]+n.radius)*n.width+a.cell[0]+n.radius)>0}',{'model':same[1],'epoch':same[2],'cell':cell});need(fog,'actual current native fog visible site centre')
    dispatch=q.get('dispatch') or {};need(dispatch.get('model')==same[1] and dispatch.get('route_epoch')==same[2],'actual same native dispatch baseline');serial=dispatch['last_serial']
    tap(label,q,p,same,False);ev=out['touches'][label]['events'];z=wait(label+'_native_pair',lambda x:native_pair(x,serial,ev,same[1],same[2]) is not None,35);pair=native_pair(z,serial,ev,same[1],same[2]);out['touches'][label]['actual_native_dispatch_pair']=pair;persist()
    actual=visible_site(pair[-1]['after'],site['id']);need(actual and actual.get('cell')==site['cell'] and actual.get('footprint')==site['footprint'],'actual same paid house native inspection identity');return z,pair[-1]['after'],actual
   try:
""" + select + """    if hud_btn(selected,'house') is None:
     q=wait('actual_native_command_reopen',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'open') is not None,25);tap('reopen_native_commands',q,hud_btn(q,'open'),same,False)
    q=wait('actual_native_paid_house_button',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'house') is not None,25)
    out['actual_native_house_button_bank']=q['n']['bank'];persist();tap('arm_native_house',q,hud_btn(q,'house'),same,False)
    armed=wait('actual_native_house_armed',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='housing',25);out['actual_house_armed']=True;persist()
    pic=snap('actual-next-six-armed-house-1280x720.png',armed);out['actual_house_armed_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP};persist()
    opt=wait('actual_native_visible_house_ground_candidates',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='housing' and bool(q.get('groundCandidates')),35)
    # Prefer old R330 centre only if it is among actual visible clear current
    # native candidates! Never force historical coordinate or cheat.
    goal=next((x for x in opt['groundCandidates'] if x['cell']==[42,-106]),opt['groundCandidates'][0]);need(goal['cell']!=[47,-119] and goal['actual_native_local_clear_footprint']['actual_static_road_cells']==[] and goal['actual_native_local_clear_footprint']['footprint_count']==13 and goal['native_legal_permission_claimed'] is False,'actual full visible clear 13-cell current candidate, not prior road')
    out['actual_native_locally_clear_candidate_observed']=True;out['actual_house_placement_candidate']=goal;out['actual_same_R330_house_cell_candidate']=goal['cell']==[42,-106];persist()
    cfg={'model':same[1],'epoch':same[2],'selected':actor,'pending':'housing','ground':opt['n']['ground'],'goal':goal};acquire_and_tap('place_native_house',cfg,30)
    accepted=wait('actual_native_house_builder_current',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='' and q['r']['own_selected'][0]['mode']=='build',35);opening_bracket(accepted);out['actual_r328_paid_current_route_publication']=r328_route_observation(accepted)
    site=out['actual_r312_paid_site_event_time']['native_site'];pic=snap('actual-next-six-house-paid-foundation-1280x720.png',accepted);out['foundation_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':accepted['r']['tick']};persist()
    try:
     progress=wait('actual_current_house_builder_progress',lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>=accepted['r']['tick']+25 and q['r']['own_selected'][0]['mode']=='build',45);pic=snap('actual-next-six-house-progress-1280x720.png',progress);out['progress_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'actual_native_tick':progress['r']['tick'],'raster':CAP};persist()
    except Exception as e:out['optional_progress_hold']=repr(e);out['blocked_phase']=None;persist()
    done=wait('actual_native_house_builder_work_finished',lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>accepted['r']['tick'] and q['r']['own_selected'][0]['mode']!='build',155);pic=snap('actual-next-six-house-builder-finished-1280x720.png',done);out['actual_build_mode_finished_observed']=True;out['completion_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':done['r']['tick']};persist()
    # Primary optional art diagnostic occurs AFTER actual paid construction,
    # before opening the site inspection deck which may occlude that roof.
    # Art HOLD never erases actual payment and completed-site inspection.
    try:
     crop=house_crop_scope(done,site['cell'])
     if crop['actual_native_ui_exclusion_overlaps'] and hud_btn(done,'close') is not None:
      tap('close_native_deck_for_roof_raster',done,hud_btn(done,'close'),same,False)
     art=wait('actual_completed_owned_house_original_2k_roof_binding',lambda q:active(q,m,same) and roof_row(q,site) is not None,45)
     before_roof=roof_row(art,site);crop=house_crop_scope(art,site['cell']);pic=snap('actual-next-six-authentic-house-roof-1280x720.png',art)
     out['actual_roof_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_pre_native_tick':art['r']['tick'],'actual_post_draw_bracket_qualified':False,'actual_roof_row_pre':before_roof,'actual_crop_scope':crop,'actual_same_R330_opening_ground_projection':same_projection(art,prior_q),'actual_same_R330_house_cell':site['cell']==[42,-106],'actual_manual_review_pending':True};persist()
     after=wait('actual_completed_owned_house_roof_post_draw_bracket',lambda q:active(q,m,same) and roof_row(q,site)==before_roof and q['draw']['count']>art['draw']['count'],20)
     out['actual_roof_screenshot']['actual_post_draw_bracket_qualified']=True;out['actual_roof_screenshot']['actual_post_native_tick']=after['r']['tick'];out['actual_roof_screenshot']['actual_roof_row_post']=roof_row(after,site);out['actual_roof_screenshot']['actual_same_R330_opening_ground_projection']=same_projection(art,prior_q) and same_projection(after,prior_q);out['actual_roof_binding_bracket_qualified']=True;out['actual_roof_same_footprint_geometry_pose_layers_shadow_runtime_scope']=True;persist()
    except Exception as e:out['actual_roof_art_hold']=repr(e);out['blocked_phase']=None;persist()
    q,finished,actual=inspect_site('inspect_completed_house',site);out['actual_completed_site_event_time']=actual
    out['actual_authoritative_site_completion_literal_zero']=actual['work_remaining']==0;out['actual_authoritative_site_completion_pass']=actual.get('done') is True and 0<=actual['work_remaining']<=.00001 and not actual['actual_current_visible_assigned_builder'];out['actual_construction_completion_unverified']=not out['actual_authoritative_site_completion_pass'];persist();need(out['actual_authoritative_site_completion_pass'],'actual native same site done/remaining <= original threshold not observed')
   except Exception as e:out['failure']=repr(e);out['actual_gameplay_stopped_without_retry']=True;persist()
"""
house=house[:start]+newgame+house[end:]
# Preserve independent gameplay/roof gates instead of depending on barracks.
start=house.index(" out['actual_gameplay_paid_pass']=bool(")
house=house[:start]+""" out['actual_gameplay_paid_pass']=bool(out['actual_route_pass'] and out['actual_selection_pass'] and out['actual_native_worker_shortcut_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck'] and out['actual_paid_house_dispatch_pass'] and out['actual_exact_event_time_debit_seen'] and not out['errors'])
 out['actual_gameplay_house_completed_pass']=bool(out['actual_gameplay_paid_pass'] and out['actual_authoritative_site_completion_pass'])
 out['actual_roof_same_paid_site_proof_pass']=bool(out['actual_gameplay_house_completed_pass'] and out['actual_roof_binding_bracket_qualified'] and out.get('actual_roof_screenshot',{}).get('actual_post_draw_bracket_qualified'))
 out['pass']=bool(out['actual_roof_same_paid_site_proof_pass'] and out['actual_screenshot_pass'] and not out['failure'] and not out['errors']);out['elapsed_seconds']=time.monotonic()-start;persist();print(json.dumps({k:out.get(k) for k in ('pass','actual_route_pass','actual_gameplay_house_completed_pass','actual_roof_binding_bracket_qualified','actual_roof_same_paid_site_proof_pass','actual_screenshot_pass','blocked_phase','failure')}));return 0 if out['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
"""
for name,code,assets in [('vc-r341-next-six-house-roof-witness-prep',house,H),('vc-r341-next-six-barracks-hud-witness-prep',barracks,P)]:
 dst=W/name;assert not dst.exists();dst.mkdir()
 (dst/'capture_once.py').write_text(code);ast.parse(code)
 for n in ['compact.js','observe.js']:
  shutil.copyfile(assets/n,dst/n)
 for n in ['proof-gates.mjs','webgl-actual-target-witness.js','native-source-semantics.json','crop_compare.py','title_compare.py']:
  shutil.copyfile(P/n,dst/n)
 # Exact source changed only by audited substitutions; no live/browser/pins.
 p=dst/'witness-from-spent-r341.patch';p.write_text(''.join(difflib.unified_diff(original.splitlines(True),code.splitlines(True),fromfile='a/capture_once.py',tofile='b/capture_once.py')))
 print(name,sha(dst/'capture_once.py'),sha(p))
