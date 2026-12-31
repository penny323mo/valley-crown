#!/usr/bin/env python3
"""Prepare one future stage witness. No runtime, export, or browser."""
from pathlib import Path
import hashlib,json,re,ast,math,shutil
D=Path(__file__).resolve().parent;W=D.parent
P=W/'vc-r346-next-six-live-house-roof-witness-prep'
N=W/'vc-r358-integrated-private-source/project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
oldmeta=read(P/'source-receipt.json')
actual=read(W/'vc-r346-six-live-house-roof-browser-proof/receipt.json')
assert sha(W/'vc-r346-six-live-house-roof-browser-proof/receipt.json')=='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf'
assert actual['actual_gameplay_house_completed_pass'] and actual['actual_exact_event_time_debit_seen'] and not actual['actual_roof_binding_bracket_qualified']
site=actual['actual_r312_paid_site_event_time']['native_site'];preview=actual['actual_r316_event_time_footprint']
assert site['native_cost_spec']==[0,45,0] and site['native_work_duration_spec']==12 and site['legacy_pad'] is False and len(site['footprint'])==13 and site['footprint']==[p['cell'] for p in preview['actual_native_footprint']]
center=site['cell'];mask=sorted((x-center[0],y-center[1]) for x,y in site['footprint'])
# Independent exact source SAT using current V45 compact housing footprint.
role=(N/'frontier_team_role_occupancy.gd').read_text()
assert '"housing":Vector2(1.10,0.90)' in role
assert 'settlement in ["production_halls","production_halls_combat"] and HALL_DIMS.has(kind)' in role and '2.0*HALF[kind]' in role and '"housing"' not in role.split('const HALL_DIMS=',1)[1].splitlines()[0]
def sat_mask(hx,hy):
 c=.85;h=c*.5;z=c/math.sqrt(3);tile=[(0,-z),(h,-z/2),(h,z/2),(0,z),(-h,z/2),(-h,-z/2)]
 corners=[(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]
 def sat(a,b):
  for poly in [a,b]:
   for j,(x,y) in enumerate(poly):
    u,v=poly[(j+1)%len(poly)];l=math.hypot(u-x,v-y);ax,ay=-(v-y)/l,(u-x)/l
    pa=[x*ax+y*ay for x,y in a];pb=[x*ax+y*ay for x,y in b]
    if max(pa)<min(pb)-.00001 or max(pb)<min(pa)-.00001:return False
  return True
 polys=[]
 for j in range(6):
  s,co=math.sin(j*math.tau/6),math.cos(j*math.tau/6)
  polys.append([(x*co-y*s,x*s+y*co) for x,y in corners])
 out=[]
 for x in range(-4,5):
  for y in range(-4,5):
   if max(abs(x),abs(y),abs(x+y))>4:continue
   wx,wy=(x+y*.5)*c,math.sqrt(3)*.5*y*c
   if any(sat([(px+wx,py+wy) for px,py in tile],p) for p in polys):out.append((x,y))
 return sorted(out)
assert sat_mask(1.1,.9)==mask and len(mask)==13
def one(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
jsmask=json.dumps([f'{x},{y}' for x,y in mask],separators=(',',':'))
helper=f''' const exactHousingMask=x=>{{const c=x?.cell,rows=x?.actual_native_footprint;if(x?.footprint_count!==13||!Array.isArray(c)||c.length!==2||!c.every(Number.isInteger)||!Array.isArray(rows)||rows.length!==13||!rows.every(row=>Array.isArray(row.cell)&&row.cell.length===2&&row.cell.every(Number.isInteger)))return false;return JSON.stringify(rows.map(row=>`${{row.cell[0]-c[0]}},${{row.cell[1]-c[1]}}`).sort())===JSON.stringify({jsmask}.sort());}};\n'''
for f in ('compact.js','observe.js','capture_once.py','proof-gates.mjs','webgl-actual-target-witness.js'):
 assert sha(P/f)==oldmeta['files'][f]
 if f.endswith('.mjs') or f=='webgl-actual-target-witness.js':shutil.copy2(P/f,D/f)
for f,anchor,bad,replacement in (
 ('observe.js',' const local=n?.r316_native_local_placement;','x.footprint_count!==13||x.actual_native_footprint?.length!==13','!exactHousingMask(x)'),
 ('compact.js','  const local=n.r316_native_local_placement;','x.footprint_count===13&&x.actual_native_footprint?.length===13','exactHousingMask(x)')):
 t=one((P/f).read_text(),anchor,helper+anchor);t=one(t,bad,replacement);(D/f).write_text(t)
t=(P/'capture_once.py').read_text()
t=one(t,'CAP=[1280,720]\n','CAP=[1280,720]\nfrom house_art_gates import exact_housing_rows,exact_housing_preview,stage_row,stage_signature,eligibility_diagnostic,leather_rows,forest_rows,keep_scope\n')
# Current source anchors come from the exact separately authenticated future pins.
lines=t.splitlines()
for idx,line in enumerate(lines):
 if "pins.get('schema')=='vc-r346-live-native-house-roof-witness-pins/1'" in line:
  lines[idx]=" need(pins.get('schema')=='vc-next-live-native-house-stages-witness-pins/1' and pins.get('actual_house_mask_offsets')=="+repr([list(x) for x in mask])+" and sha(D/'source-receipt.json')==pins.get('prep_receipt_sha256') and pins.get('actual_prior_R346_completed_house_receipt_sha256')=='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf' and pins.get('actual_prior_R354_compact_barracks_HOLD_sha256')=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e' and pins.get('actual_r341_worker_shortcut_observer_source_sha256') and pins.get('actual_prior_R341_raw_hold_receipt_sha256')=='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6','exact successor source/import + witness receipt independently sealed; no spent R346/R354 stage')"
  break
else:raise RuntimeError('parent pin anchor')
t='\n'.join(lines)+'\n'
t=one(t,"'schema':'vc-r346-live-native-hud-worker-paid-house-roof/1'","'schema':'vc-next-live-native-hud-worker-paid-house-stages/1'")
t=one(t,"preview.get('footprint_count')==13","exact_housing_preview(preview)")
t=one(t,"site.get('footprint_count')==len(site.get('footprint',[]))==13","site.get('footprint_count')==13 and site.get('legacy_pad') is False and exact_housing_rows(site.get('cell'),site.get('footprint')) and {tuple(z['cell']) for z in preview['actual_native_footprint']}=={tuple(z) for z in site['footprint']}")
t=one(t,"goal['actual_native_local_clear_footprint']['footprint_count']==13","exact_housing_preview(goal['actual_native_local_clear_footprint'])")
# Existing wait loop only; take <=3 distinct natural phases, bracket pending
# raw with next naturally polled fresh state. Capture never delays to await art.
anchor="    try:\n     progress=wait('actual_current_house_builder_progress'"
insert='''    # Optional R356 current render sampling only in existing build wait loop.
    # Existing native completion observation remains the gameplay authority.
    # No art readiness polling or second placement; at most three stage raws.
    out['actual_R356_stage_samples']=[];out['actual_R356_observer_first']=(accepted['n'].get('r356_native_paid_house_progress') or {});persist()
    stage_open={};stage_attempted=set()
    def sample_stage(q):
     if out.get('actual_R356_stage_optional_HOLD'):return
     try:
      if not active(q,m,same):return
      row=stage_row(q,site)
      if row is None:return
      crop=house_crop_scope(q,site['cell'])
      if not crop['inside_canvas'] or crop['actual_native_ui_exclusion_overlaps']:return
      sig=stage_signature(row);phase=row['actual_current_phase']
      for s in out['actual_R356_stage_samples']:
       if s['phase']!=phase or s.get('actual_post_draw_bracket_qualified'):continue
       old=stage_open.get(phase)
       if old and same_projection(q,old) and q['draw']['count']>old['draw']['count'] and sig==s['native_role_signature']:
        s.update(actual_post_draw_bracket_qualified=True,actual_post_tick=q['r']['tick'],actual_post_row=row);persist()
      if len(stage_attempted)>=3 or phase in stage_attempted:return
      stage_attempted.add(phase)
      pic=snap(f'actual-next-six-house-stage-{phase}-1280x720.png',q);stage_open[phase]=q
      out['actual_R356_stage_samples'].append({'phase':phase,'path':pic.name,'sha256':sha(pic),'raster':CAP,'actual_pixels':True,'actual_pre_tick':q['r']['tick'],'actual_pre_row':row,'native_role_signature':sig,'actual_post_draw_bracket_qualified':False,'actual_crop_scope':crop,'actual_manual_review_pending':True})
      persist()
     except Exception as exc:
      out['actual_R356_stage_optional_HOLD']=repr(exc);persist()
    def during_construction(q,test):
     sample_stage(q)
     return test(q)
    sample_stage(accepted)
'''
t=one(t,anchor,insert+anchor)
t=one(t,"lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>=accepted['r']['tick']+25 and q['r']['own_selected'][0]['mode']=='build',45","lambda q:during_construction(q,lambda z:worker_selected(z,m,same,actor) and z['r']['tick']>=accepted['r']['tick']+25 and z['r']['own_selected'][0]['mode']=='build'),45")
t=one(t,"lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>accepted['r']['tick'] and q['r']['own_selected'][0]['mode']!='build',155","lambda q:during_construction(q,lambda z:worker_selected(z,m,same,actor) and z['r']['tick']>accepted['r']['tick'] and z['r']['own_selected'][0]['mode']!='build'),155")
# Replace spent old 45-second roof wait with one current diagnostic before
# completing native same-site inspection. No optional art-readiness wait.
begin=t.index('    # Primary optional art diagnostic occurs AFTER actual paid construction,')
end=t.index("    q,finished,actual=inspect_site('inspect_completed_house',site);",begin)
t=t[:begin]+'''    # R355 eligibility + R341 actual binding are independent evidence.
    # Do not repeat the prior 45s roof wait. Capture only if already bound
    # in current raw done frame and then bundle the existing site inspection.
    out['actual_R355_roof_diagnostic_before_inspection']=eligibility_diagnostic(done,site)
    roof_before=roof_row(done,site)
    roof_crop=house_crop_scope(done,site['cell'])
    out['actual_R356_stage_observer_at_builder_finished']=done['n'].get('r356_native_paid_house_progress')
    persist()
'''+t[end:]
anchor="    out['actual_authoritative_site_completion_literal_zero']"
insert='''    out['actual_R355_roof_diagnostic_after_inspection']=eligibility_diagnostic(q,site)
    out['actual_R355_completed_site_diagnostic_observed']=bool((out['actual_R355_roof_diagnostic_after_inspection'] or {}).get('site_row',{}).get('actual_done') is True)
    out['actual_R356_stage_observer_after_completion']=q['n'].get('r356_native_paid_house_progress')
    if roof_before and roof_crop['inside_canvas'] and not roof_crop['actual_native_ui_exclusion_overlaps'] and roof_row(q,site)==roof_before and same_projection(q,done) and q['draw']['count']>done['draw']['count']:
     out['actual_roof_screenshot']=dict(out['completion_screenshot'],actual_roof_row_pre=roof_before,actual_roof_row_post=roof_row(q,site),actual_crop_scope=roof_crop,actual_post_draw_bracket_qualified=True,actual_post_native_tick=q['r']['tick'])
     out['actual_roof_binding_bracket_qualified']=True
    else:out['actual_roof_art_hold']='current actual paid-site 2K roof not independently bound/bracketed; diagnostic only, no repeat wait'
    out['actual_R356_qualified_stage_count']=sum(s.get('actual_post_draw_bracket_qualified') is True for s in out['actual_R356_stage_samples'])
    out['actual_R356_stage_HOLD_if_absent']=('no qualified current visible R356 roles in actual paid construction; original rendering not treated as staged' if not out['actual_R356_qualified_stage_count'] else '')
    persist()
'''
t=one(t,anchor,insert+anchor)
# One available postgame capture and already-existing opening raw, no
# additional polling. Derive exact material metadata independently.
anchor="   except Exception as e:out['actual_later_optional_art_hold']=repr(e);persist()"
insert='''    # Source-authenticated current worker leather and woodland are separate
    # from house payment. Same actor/stock and matching material metadata
    # across a real raw screenshot + fresh draw; projected position/clip may move.
    if out.get('actual_later_art_screenshot',{}).get('actual_post_draw_bracket_qualified'):
     lb,la=leather_rows(current_art),leather_rows(art_after);fb,fa=forest_rows(current_art),forest_rows(art_after);kb,ka=keep_scope(current_art),keep_scope(art_after)
     out['actual_R355_leather_scope']={'pre':lb,'post':la,'actual_current_overlay_actor_ids':sorted(set(lb)&set(la)),'actual_matching_material_actor_ids':sorted(k for k in set(lb)&set(la) if lb[k]==la[k]),'actual_raw':out['actual_later_art_screenshot'],'actual_full_body_hd_claim':False}
     out['actual_R360_keep_material_scope']={'pre':kb,'post':ka,'actual_same_ground_projection':same_projection(current_art,art_after),'actual_same_R354_current_projection':same_projection(current_art,prior354q) and same_projection(art_after,prior354q),'actual_wood_iron_bracket_qualified':kb.get('wood_iron_qualified') and ka.get('wood_iron_qualified') and kb.get('wood_iron_stable_slots')==ka.get('wood_iron_stable_slots'),'actual_slate_bracket_qualified':kb.get('slate_qualified') and ka.get('slate_qualified') and kb.get('slate_stable_maps')==ka.get('slate_stable_maps'),'actual_full_keep_hd_claim':False,'actual_raw':out['actual_later_art_screenshot']}
     out['actual_R357_woodland_scope']={'pre':fb,'post':fa,'actual_matching_material_stock_ids':sorted(k for k in set(fb)&set(fa) if fb[k]==fa[k]),'actual_same_ground_projection':same_projection(current_art,art_after),'actual_raw':out['actual_later_art_screenshot'],'actual_phone_verified':False}
     persist()
'''
t=one(t,anchor,insert+anchor)
# Exact prior R354 actual material HOLD and current crop reference.
t=one(t," prior_q=h330['receipts']['actual_six_native_active'];"," prior354=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json';h354=read(prior354);need(sha(prior354)==pins['actual_prior_R354_compact_barracks_HOLD_sha256'] and not h354['actual_paid_barracks_dispatch_pass'] and h354['actual_R354_dense_tree_bracket_qualified'],'exact actual R354 current dense forest reference and preplacement HOLD');prior354q=h354['receipts']['actual_R354_product_visual_before']\n prior_q=h330['receipts']['actual_six_native_active'];")
t=one(t,"out['actual_opening_raster_raw']['actual_post_route_not_yet_bracketed']=False;persist();return True","out['actual_opening_raster_raw']['actual_post_route_not_yet_bracketed']=False;out['actual_R357_opening_woodland_pre']=forest_rows(op);out['actual_R357_opening_woodland_post']=forest_rows(after);out['actual_R355_opening_leather_pre']=leather_rows(op);out['actual_R355_opening_leather_post']=leather_rows(after);persist();return True")
# Capture natural opening art metadata too, independently; no readiness wait.
anchor="    out['actual_worker_2k_bracket_qualified']="
insert="    out['actual_independent_art_woodland_pre']=forest_rows(op);out['actual_independent_art_woodland_post']=forest_rows(after);out['actual_independent_art_leather_pre']=leather_rows(op);out['actual_independent_art_leather_post']=leather_rows(after);persist()\n"
t=one(t,anchor,insert+anchor)
# Gameplay PASS is independent of nonessential art; optional HOLD retained.
t=one(t,"out['pass']=bool(out['actual_roof_same_paid_site_proof_pass'] and out['actual_screenshot_pass'] and not out['failure'] and not out['errors'])","out['pass']=bool(out['actual_gameplay_house_completed_pass'] and out['actual_screenshot_pass'] and not out['failure'] and not out['errors']);out['actual_R356_staged_product_pass']=bool(out['pass'] and out.get('actual_R356_qualified_stage_count',0)>=2)")
ast.parse(t);(D/'capture_once.py').write_text(t)
(D/'verified-house-mask.json').write_text(json.dumps({'exact_native_source_half_dims':[1.10,.90],'offsets':mask,'independent_SAT_matches_actual_R346_preview_and_paid_append':True,'actual_R346_paid_site_receipt_sha256':'33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf'},sort_keys=True,indent=2)+'\n')
print('exact 13 cell future source candidate, native gameplay logic unchanged')
