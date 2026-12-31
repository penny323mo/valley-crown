#!/usr/bin/env python3
"""Source-only preflight, then strictly seal a NEW actual reviewed direct successor of R366. Never run engine/browser here."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
B361=W/'vc-r361-integrated-private-source';Q366=W/'vc-r366-integrated-product-prep/source-receipt.json';S366=W/'vc-r366-integrated-private-source';ROOF=W/'vc-r367-house-roof-completion-prep/source-receipt.json';FOG=W/'vc-r367-six-site-fog-witness-correction-prep/source-receipt.json';PREP=D/'source-receipt.json';Q374=W/'vc-r374-integrated-product-prep/source-receipt.json';Q379=W/'vc-r379-integrated-product-prep/source-receipt.json';I379=W/'vc-r379-next-import-recipe-prep/seal.json';R379_PINS=D/'composition-pins.json';ANCHOR=W/'vc-r361-next-six-paid-house-stages-witness-prep/frozen-pins.json';HOLD=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json'
Q366_SHA='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed';ROOF_SHA='af591cca14e1229ed19be5e854528781df6081ebb70d172d4080a4453f57a9ba';ROOF_FILE='b3f83072f2218df13fcc097519299d1a0189b49372997e730b082197eae24449';FOG_SHA='d74c6abca51f40c1b0610fb7bd8d8181e0e408bab0bc8ee41dce514267a17726';HOLD_SHA='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9';BASE361_S='ed4058cf57bb17e25a4b77c3ba8f13c76b2e0a47626e934c73f8a582a3e0d95d';BASE361_I='176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text())
def need(a,m):
 if not a:raise RuntimeError(m)
def methods(p,names):
 t=p.read_text();out={}
 for n in names:
  # Full top-level function block (all indented lines, including nested).
  m=re.search(r'^func '+re.escape(n)+r'\([^\n]*\n(?:\t[^\n]*\n|\n)*',t,re.M);need(m is not None,'native method missing '+n);out[n]=m.group()
 return out
def narrow_critical(base,after):
 # Exact inverse reconstruction, not weakened file comparison. These are the
 # only two paid-house critical source files modified in the reviewed product overlay.
 a=(base/'frontier_team_match.gd').read_text();b=(after/'frontier_team_match.gd').read_text()
 first='# R368 current human home material continuation: observation of actual\n# accepted native assignment only, not a harvested/deposited resource.\nsignal r368_home_material_handoff_committed(owner:int,worker:int,kind:int,previous_node:int,next_node:int,native_tick:int)\n'
 intro='# R368: same visible material handoff after a real exhausted finite\n# HOME stock.'
 c='\t# Existing food continuation remains byte-for-byte; authenticated\n\t# current human wood/iron now has its own bounded finite-home branch.\n\tif target.kind in [1,2]:return _r368_continue_home_material(a,target)\n'
 old='\t# Only food uses this bounded first handoff. Wood and iron can gate\n\t# settlement or routes; keep existing job selection for those resources.\n'
 need(b.count(first)==b.count(intro)==b.count(c)==a.count(old)==1,'exact authored same-material handoff anchors')
 i=b.index(intro);j=b.index('func _continue_home_food(',i);part=b[i:j]
 need('func _r368_continue_home_material(a:Dictionary,target:Dictionary)->bool:' in part and 'if not gather(seat,a.id,id):continue' in part and 'a.mode!="gather" or a.phase!="seek" or a.cargo!=0' in part,'exact gather-only handoff, no construction mutation')
 need((b[:i]+b[j:]).replace(first,'',1).replace(c,old,1)==a,'ALL native team match bytes except exact reviewed home depletion helper retained')
 a=(base/'frontier_r301_six_native_hud.gd').read_text();b=(after/'frontier_r301_six_native_hud.gd').read_text()
 row='"r368_native_paid_stable":v.r368_native_stable_receipt() if v.has_method("r368_native_stable_receipt") else {},'
 need(b.count(row)==1 and b.replace(row,'',1)==a,'ALL HUD worker shortcut/select/command source bytes retained; only optional stable readback field')
def verified_product():
 need(sha(Q374)=='fdbc569d93977cb78663a06f215fde38ca0ef6a03083f5628d7f929cfc7ff7d2','immutable reviewed R374 source-only HOLD')
 old=read(Q374);need(old['source_only'] and not old['actual_import'],'R374 source only HOLD')
 pin=read(R379_PINS);need(pin['schema']=='vc-r379-house-witness-composition-pins/1' and pin['source_only'] and sha(Q379)==pin['compose_sha256'] and sha(I379)==pin['conditional_import_seal_sha256'],'exact separately reviewed R379 immutable composition and conditional import receipt')
 new=read(Q379);ns=read(I379);need(new['source_only'] and not new['actual_import'] and new['base_actual_import_receipt_sha256']=='3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db' and new['base_source_receipt_sha256']=='d8d7d45428fb4d9512064ba65d1345d4fe616d5a71d4b027f2cf77418f0c5d38' and ns['compose_receipt_sha256']==pin['compose_sha256'] and ns['source_only'] and not ns['actual_import'],'new distinct reviewed R379 direct actual R366 successor')
 oldc=old['changed_source'];newc=new['changed_source'];wood='frontier_r293_six_woodland.gd'
 need(len(newc)==8 and set(newc)==set(oldc) and all(newc[k]['before']==oldc[k]['before'] and newc[k]['after']==oldc[k]['after'] for k in oldc if k!=wood) and newc[wood]['before']==oldc[wood]['before'] and newc[wood]['after']!=oldc[wood]['after'] and newc[wood]['after']==pin['woodland_corrected_source_sha256'] and sha(W/'vc-r374-light-shadow-composition-correction-prep/source-receipt.json')==pin['woodland_correction_receipt_sha256'],'only exact woodland correction differs from reviewed R374 eight script paths')
 need(all(sha(W/x['from'])==x['after'] for x in newc.values()) and not any(new[n] for n in ('new_raw_paths','new_uid_paths','new_imports','new_source_paths')),'complete exact reviewed R379 source bytes/unchanged assets')
 narrow_critical(S366/'project',Q379.parent/'candidate')
 return new,pin
p=argparse.ArgumentParser();p.add_argument('--check-prepared',action='store_true');p.add_argument('--check-source-only',action='store_true')
for n in ('source','recipe','export','stage'):p.add_argument('--'+n,type=Path);p.add_argument('--'+n+'-sha')
p.add_argument('--import-sha');p.add_argument('--base-source-sha');p.add_argument('--base-import-sha');p.add_argument('--prior-browser',type=Path);p.add_argument('--prior-browser-sha');a=p.parse_args()
for x,h in ((B361/'source-receipt.json',BASE361_S),(B361/'actual-import-receipt.json',BASE361_I),(Q366,Q366_SHA),(ROOF,ROOF_SHA),(FOG,FOG_SHA),(HOLD,HOLD_SHA),(ANCHOR,'153e5a58871740e10db8238d50b251512b0e6aa0d90762dcbb1111271bd480ed'),(W/'vc-r361-actual-house-keep-product-comparison/receipt.json','a9f575656cc28e87e41e455b2ac8e4f76f5b86ccd74fd7bb2691d94b7dd844b0'),(W/'vc-r361-actual-house-keep-product-comparison/worker-woodland-receipt.json','e03bc386dd3ca8e83fd59ac39b9352d576b873e82a312f7bdfd357a27cb66e9e')):need(sha(x)==h,'exact lineage '+str(x))
h=read(HOLD);old=read(ANCHOR);q366=read(Q366);r=read(ROOF);prior=read(B361/'actual-source-files.json');expected366=read(Q366.parent/'expected-source-files.json')
need(h['actual_paid_house_dispatch_pass'] and h['actual_exact_event_time_debit_seen'] and h['actual_build_mode_finished_observed'] and h['actual_gameplay_stopped_without_retry'] and not h['actual_gameplay_house_completed_pass'] and not h['actual_roof_binding_bracket_qualified'] and h['failure']=="RuntimeError('actual current native fog visible site centre')" and 'inspect_completed_house' not in h['touches'],'exact retained R361 paid house HOLD, no replay')
need(sha(ROOF.parent/'frontier_r341_six_house_thatch.gd')==ROOF_FILE==r['candidate_sha256'] and sha(B361/'project/frontier_r341_six_house_thatch.gd')==r['base_sha256']==expected366['frontier_r341_six_house_thatch.gd'] and r['source_original_role_triangles']==284 and r['original_identity_scope_ready_candidate_unchanged'] and not r['actual_material_bound'] and not r['actual_runtime'],'exact R367 automatic completed-roof source candidate')
need(q366['base_source_receipt_sha256']==BASE361_S and q366['base_actual_import_receipt_sha256']==BASE361_I and q366['source_only'] and set(expected366)==set(prior) and set(q366['changed_source'])=={k for k in prior if prior[k]!=expected366[k]},'exact independently sealed R366 predecessor')
# Scope-critical gameplay, source fog index and house stage/worker material are exactly unchanged.
critical=('frontier_team_match.gd','frontier_team_role_occupancy.gd','frontier_map_layout.gd','frontier_compact_storehouse_match.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_realm_construction_art.gd','frontier_r316_six_worker_wool.gd','frontier_r224_native_worker_leather.gd','frontier_r301_six_native_hud.gd','frontier_r121_native_match_router.gd')
for k in critical:need(sha(B361/'project'/k)==prior[k]==expected366[k],'exact authority/observer source '+k)
view='frontier_r46_parallel_fronts_view.gd';ns=['_r316_local_placement','_r316_current_placement_candidates','_r312_native_paid_transition','_r312_current_own_site','r356_construction_receipt','_r289_current_aim_ready'];v366=W/q366['changed_source'][view]['from'];need(sha(v366)==expected366[view] and methods(B361/'project'/view,ns)==methods(v366,ns),'exact retained native legal placement/current whole site proof')
need('footprint.all(func(c):return visible_now(c) and sim._visible(seat,c))' in methods(v366,['_r312_current_own_site'])['_r312_current_own_site'],'authoritative event full current visible footprint gate')
# The intended roof source keeps authentic maps. Require raw source SHA and source role before future bind.
for name,x in r['original_2k_maps_verified'].items():
 found=[k for k in prior if k.endswith('/'+name)];need(len(found)==1 and prior[found[0]]==expected366[found[0]]==x['sha256'] and sha(B361/'project'/found[0])==x['sha256'] and x['width']==x['height']==2048,'original roof map '+name)
need(sha(B361/'project/art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin')=='8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83','actual authenticated worker roughness typo correction')
if PREP.exists():
 for k,v in read(PREP)['files'].items():need(sha(D/k)==v,'exact witness source '+k)
reviewed379,pin379=verified_product()
if a.check_prepared:
 need(not any((a.source,a.recipe,a.export,a.stage,a.source_sha,a.recipe_sha,a.import_sha,a.base_source_sha,a.base_import_sha)),'no future proof on prepared check')
 print(json.dumps({'source_preflight_pass':True,'source_only':True,'exact_R367_roof_source':ROOF_FILE,'retained_R361_HOLD':HOLD_SHA,'prepared_R366_source':Q366_SHA,'reviewed_R379_source':pin379['compose_sha256'],'conditional_R379_import_seal':pin379['conditional_import_seal_sha256'],'future_stage_sealed':False,'actual_browser':False}));raise SystemExit(0)
need(PREP.exists() and all((a.source,a.recipe,a.source_sha,a.recipe_sha,a.import_sha,a.base_source_sha,a.base_import_sha)),'new actual reviewed successor + R366 proof required')
# Verify the actual R366 predecessor entered through the exact reviewed recipe. Never seal a direct R361 replay.
sb=read(S366/'source-receipt.json');bi=read(S366/'actual-import-receipt.json');need(sha(S366/'source-receipt.json')==a.base_source_sha and sha(S366/'actual-import-receipt.json')==a.base_import_sha and sb['actual_materialization'] and bi['actual_import_exit']==0 and sb['candidate_overlay_receipt_sha256']==bi['candidate_overlay_receipt_sha256']==Q366_SHA and bi['source_receipt_sha256']==a.base_source_sha and bi['base_actual_import_receipt_sha256']==BASE361_I and read(S366/'actual-source-files.json')==expected366 and bi['actual_uid_records']==1201,'exact R366 actual import direct predecessor')
# Actual predecessor browser receipt required only when sealing future stage below.
q=read(a.recipe);need(a.recipe.resolve()==Q379 and a.recipe_sha==pin379['compose_sha256'] and sha(a.recipe)==a.recipe_sha and q==reviewed379 and q['base_source_receipt_sha256']==a.base_source_sha and q['base_actual_import_receipt_sha256']==a.base_import_sha and q['source_only'] and not q['public'],'reviewed exact future direct successor recipe')
# Require the exact R367 component receipt in the future recipe lanes.
lanes=q.get('lanes',[]);pins=q.get('source_component_receipt_pins',{});rpin=str(ROOF.relative_to(W));need(pins.get(rpin)==ROOF_SHA or any(x.get('receipt')==rpin and x.get('sha256')==ROOF_SHA for x in lanes),'future recipe must explicitly include exact R367 roof completion helper')
for x in lanes:need(sha(W/x['receipt'])==x['sha256'],'exact reviewed component receipt '+x['receipt'])
for x,v in pins.items():need(sha(W/x)==v,'exact reviewed component receipt '+x)
S=a.source;need(S.resolve()==W/'vc-r379-integrated-private-source','only actual R379 source');sp=S/'source-receipt.json';ip=S/'actual-import-receipt.json';sr=read(sp);ir=read(ip);need(sha(sp)==a.source_sha and sha(ip)==a.import_sha and sr['actual_materialization'] and ir['actual_import_exit']==0 and sr['candidate_overlay_receipt_sha256']==ir['candidate_overlay_receipt_sha256']==a.recipe_sha and sr['conditional_import_seal_sha256']==ir['conditional_import_seal_sha256']==pin379['conditional_import_seal_sha256'] and ir['source_receipt_sha256']==a.source_sha and ir['base_actual_import_receipt_sha256']==a.base_import_sha and not sr['public'] and not ir['public'],'exact actual future import lineage')
for name in ('source','import','full'):need(sha(S/f'actual-{name}-files.json')==ir[f'{name}_files_sha256'],'actual future '+name+' ledger')
cur=read(S/'actual-source-files.json');current_import=read(S/'actual-import-files.json');old_import=read(S366/'actual-import-files.json');changed=q['changed_source'];need(set(expected366)<=set(cur) and set(cur)-set(expected366)==set(q.get('new_source_paths',[]))|set(q.get('new_source_sidecars',[])) and {k for k in expected366 if expected366[k]!=cur[k]}==set(changed)&set(expected366),'exact reviewed future path delta')
for k,row in changed.items():need(row['before']==expected366.get(k) and row['after']==cur[k]==sha(S/'project'/k),'actual reviewed source after bytes '+k)
need(cur['frontier_r341_six_house_thatch.gd']==ROOF_FILE and sha(S/'project/frontier_r341_six_house_thatch.gd')==ROOF_FILE and changed['frontier_r341_six_house_thatch.gd']['after']==ROOF_FILE,'actual exact R367 helper in new imported source')
need(current_import==old_import and ir['actual_uid_records']==1201 and ir['actual_uid_binary_exact'] and ir['actual_uid_path_to_id_map_exact'] and not ir['actual_uid_serialization_order_changed'] and not ir['changed_imports'] and ir['no_import_rerun'],'unchanged actual import/UID authority')
for k in critical:
 if k in ('frontier_team_match.gd','frontier_r301_six_native_hud.gd'):
  need(cur[k]==reviewed379['changed_source'][k]['after']==sha(S/'project'/k),'exact reviewed narrow critical source '+k)
 else:need(cur[k]==expected366[k]==sha(S/'project'/k),'exact retained legal source '+k)
narrow_critical(S366/'project',S/'project')
need(methods(S/'project'/view,ns)==methods(v366,ns) and sha(S/'project'/view)==cur[view],'exact current native legal placement + whole site event identity')
need(cur['frontier_r142_six_ground.gdshader']==expected366['frontier_r142_six_ground.gdshader'],'R366 ground observer exact source; future changed shader needs separate review')
if a.check_source_only:
 need(not any((a.export,a.export_sha,a.stage,a.stage_sha)),'source only no stage');print(json.dumps({'source_preflight_pass':True,'actual_import':True,'future_stage_sealed':False,'source_sha256':a.source_sha,'import_sha256':a.import_sha,'exact_automatic_roof_source':ROOF_FILE}));raise SystemExit(0)
need(all((a.export,a.export_sha,a.stage,a.stage_sha,a.prior_browser,a.prior_browser_sha)),'fresh exact actual export/adoption and finalized predecessor R366 browser')
bp=read(a.prior_browser);need(sha(a.prior_browser)==a.prior_browser_sha and bp['schema']=='vc-r366-live-native-compact-barracks-train-scout/1' and bp['actual_browser_run'] and bp['private'] and not bp['public'] and isinstance(bp.get('elapsed_seconds'),(int,float)) and bp['source_sha256']==a.base_source_sha and bp['import_sha256']==a.base_import_sha,'exact finalized distinct prior R366 browser, PASS or HOLD truth retained')
ep=a.export/'export-receipt.json';rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';e,z,m=read(ep),read(rp),read(mp)
need(sha(ep)==a.export_sha==z['actual_export_sha256'] and sha(rp)==a.stage_sha and sha(mp)==z['manifest_sha256'] and e['actual_export'] and e['source_receipt_sha256']==z['actual_current_source_receipt_sha256']==a.source_sha and e['actual_import_receipt_sha256']==z['actual_current_import_receipt_sha256']==a.import_sha and e['actual_corrected_source_recipe_sha256']==a.recipe_sha and e['pack_sha256']==z['pack_sha256']==m['pack']['sha256'],'exact fresh export/adoption')
ver=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',z['schema']);need(bool(ver) and ver.group(1)=='r379','only exact corrected R379 native stage, no R361/R366/R374 replay');version=ver.group(1)
need(m['schema']==f'vc-{version}-private-native-only-stage/1' and z['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and z['private'] and not z['public'] and not e['public'] and z['native_only_private'] and not z['actual_pack_adoption_runtime_proven'] and not z['actual_memory_rss_proven'] and z['pack_sha256'] not in (h['pack_sha256'],old['pack_sha256'],bp['pack_sha256']),'new exclusive native stage only')
flags=m['private_user_args'];need(flags==old['flags'] and len(flags)==16 and flags[-1]=='--r272-private-six-balanced-web' and m['engine_glue']['sha256']==z['actual_private_engine_glue_sha256'],'exact native 16 flags and glue');boot=(a.stage/'runtime/native-only-boot.mjs').read_text();norm=re.sub(r'\s+','',boot).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';need(guard in norm and norm.index(guard)<norm.index("args:['--main-pack',p.path,'--',...m.private_user_args]") and f'ValleyCrown{version.upper()}NativeOnlyReadback' in boot,'exact exclusive boot and readback global')
f=D/'frozen-pins.json';out=dict(old);out.update(source_directory=str(S.resolve()),source_sha256=a.source_sha,recipe_sha256=a.recipe_sha,import_sha256=a.import_sha,export_sha256=a.export_sha,stage_sha256=a.stage_sha,manifest_sha256=sha(mp),pack_sha256=z['pack_sha256'],readback_version=version.upper(),prep_receipt_sha256=sha(PREP),actual_R379_reviewed_compose_sha256=pin379['compose_sha256'],actual_R379_conditional_import_seal_sha256=pin379['conditional_import_seal_sha256'],actual_prior_R361_house_HOLD_sha256=HOLD_SHA,actual_R367_roof_completion_source_sha256=ROOF_FILE,actual_R367_component_receipt_sha256=ROOF_SHA,actual_R367_atomic_fog_source_receipt_sha256=FOG_SHA,actual_R366_base_source_sha256=a.base_source_sha,actual_R366_base_import_sha256=a.base_import_sha,actual_R366_prior_browser_receipt_sha256=a.prior_browser_sha,actual_r341_worker_shortcut_observer_source_sha256=cur['frontier_r301_six_native_hud.gd'])
with f.open('x') as f:f.write(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(sha(D/'frozen-pins.json'))
