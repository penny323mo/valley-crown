#!/usr/bin/env python3
"""R346 reviewed exact source-only composition. No Godot execution or source mutations."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,difflib
from materialize import uid_rows,scan
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r342-integrated-private-source';P=B/'project'
R=W/'vc-r342-integrated-six-rally-beech-dock-house-pursuit-prep'
X=W/'vc-r343-on-r342-exact-pine-prep';L=W/'vc-r343-six-pine-non-emissive-fallback-prep'
A=W/'vc-r345-six-paid-barracks-masonry-prep';U=W/'vc-r345-save-availability-ui-prep';G=W/'vc-r345-six-native-military-formations-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:need(sha(p)==h,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def relative(p):return str(p.relative_to(W))
def patch_exact(k,old,new,d):
 for reverse,source,want in [(False,old,new),(True,new,old)]:
  with tempfile.TemporaryDirectory(dir=D) as td:
   p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(d)
   c=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
   need(c.returncode==0 and c.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',c.stderr) is None,'exact forward/reverse no fuzz/offset '+k)
def patch_set(d,candidates):
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td)
  for k,path in candidates.items():
   if (P/k).exists(): (root/k).write_bytes((P/k).read_bytes())
  for reverse in (False,True):
   c=subprocess.run(['patch','-p1','--batch','--fuzz=0']+(['-R'] if reverse else ['--forward'])+['-i',str(d)],cwd=root,capture_output=True)
   need(c.returncode==0 and re.search(rb'\b(?:offset|with fuzz)\b',c.stdout+c.stderr) is None,'exact original multi-path patch forward/inverse '+str(d))
   for k,path in candidates.items():
    want=(P/k) if reverse else path
    need((root/k).is_file()==want.is_file() and (not want.is_file() or sha(root/k)==sha(want)),'original multi-path patch replay bytes '+k)
b=read(B/'actual-import-receipt.json','0758fdf09de10c49ebfabcff9428835259b313daf517cf8f1444880ac9a721b0')
bs=read(B/'source-receipt.json','a0d15853c8462dbbe7450061c177ed4602b501936b98bbacadd2dd3e1a4d80f7')
r=read(R/'source-receipt.json','6df2df785ff35e7e5b73f6a10ea89d05a20beb0629c0163065610e84010e1d73')
x=read(X/'source-receipt.json','73f571ad12f539c2622024e8f7b312982dad6931e7b37105162171e858729bbb')
l=read(L/'source-receipt.json',x['sealed_original_lane_sha256'])
a=read(A/'source-receipt.json','c951a9ec355beb030313b7e324d4edf9908b936c2b55e379ebee5141ecc2c10c')
u=read(U/'source-receipt.json','244b20d6368bc6c4939bd8cc764a89f55be3c45ac8223ad68091422e2bc31ce0')
g=read(G/'source-receipt.json','943e9e48e97b7757b3a2f93428a7935557b67f3d16cec47cbb3430a5b195759c')
need(b['actual_import_exit']==0 and b['no_import_rerun'] and b['shared_mutable_inode_count']==0 and not b['changed_imports'] and b['actual_uid_records']==1196 and b['actual_uid_changed']==b['actual_uid_removed']==0 and b['actual_uid_added']==3 and b['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json'),'exact actual prior R342')
need(x['base_actual_import_receipt_sha256']==a['base_actual_import_receipt_sha256']==u['base_import_receipt']==g['actual_parent_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'same actual R342 parent, all independent lanes')
need(not x['actual_import'] and not a['actual_parser_import_export_runtime'] and not u['actual_runtime'] and not u['actual_storage_read_or_write_invoked'] and not g['actual_import'] and not g['actual_runtime'] and g['state']=='SOURCE_ONLY','all lanes source-only')
s=read(B/'actual-source-files.json',b['source_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256']);um=read(B/'actual-uid-path-map-files.json',b['actual_uid_semantic_map_sha256'])
need((len(s),len(i),len(f),len(um))==(2653,810,3555,1196) and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact 2653/810/3555 base closure')
need(uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==b['actual_post_uid_cache_sha256'],'exact 1196 raw and semantic UID map')
need(scan(P)==f,'all original base files rehash exact')
need(x['base_actual_full_sha256']==a['base_full_ledger_sha256']==b['full_files_sha256'] and x['base_actual_source_sha256']==a['base_source_ledger_sha256']==u['base_source_ledger']==b['source_files_sha256'],'known lane full/source ledgers')
changes={};pins=dict(r['source_component_receipt_pins']);critical=dict(r['unchanged_critical_source_pins'])
def add(k,source,oldsha,newsha,lane):
 need(k not in changes,'overlap HOLD '+k)
 need(s.get(k)==oldsha and sha(source)==newsha,'candidate exact '+k)
 old=(P/k).read_bytes() if oldsha is not None else b''
 need(((P/k).is_file() and sha(P/k)==oldsha) if oldsha is not None else not (P/k).exists(),'prior source exact '+k)
 new=source.read_bytes()
 d=''.join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),'a/'+k if oldsha is not None else '/dev/null','b/'+k)).encode()
 patch_exact(k,old,new,d);z=D/(k+'.patch');z.write_bytes(d)
 changes[k]={'before':oldsha,'after':newsha,'bytes':len(new),'from':relative(source),'patch':relative(z),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':lane}
def add_critical(rows):
 for k,h in rows.items():
  need(s[k]==h==sha(P/k),'exact base critical file '+k)
  if k in critical:need(critical[k]==h,'critical pin conflict '+k)
  critical[k]=h
# Pine exact prior audited patch and no asset alterations.
k='frontier_r332_six_pine_alpha.gd';v=x['source_change'][k];source=L/'project'/k
need(sha(L/'r343-forward.patch')==x['forward_patch_sha256'] and sha(L/'r343-inverse.patch')==x['inverse_patch_sha256'],'exact pine original patch pins')
patch_set(L/'r343-forward.patch',{k:source});add(k,source,v['old'],v['new'],'R343 exact non-emissive pine; existing alpha-aware full mips retained')
need(read(X/'expected-source-files.json',x['expected_source_sha256'])==s|{k:v['new']} and read(X/'expected-full-files.json',x['expected_full_sha256'])==f|{k:v['new']},'exact R343 source-only closure')
add_critical({k:v['actual_R342'] for k,v in x['critical_pins'].items()})
# Masonry genuine 2K references and no imported changes.
need(sha(A/'r345.patch')==a['source_patch_sha256'] and sha(A/'r345-inverse.patch')==a['source_inverse_patch_sha256'] and a['no_new_asset_bytes'] and a['candidate_role_slots']==8 and a['candidate_triangle_count']==3252,'exact masonry lane pins/scope')
ar={v['path']:v for v in a['changed_paths']};patch_set(A/'r345.patch',{k:A/'project'/k for k in ar})
for k,v in ar.items():add(k,A/'project'/k,v['prior_sha256'],v['candidate_sha256'],'R345 fully visible own paid barracks photographic wall/ashlar body & portal only')
add_critical({v['path']:v['sha256'] for v in a['source_assets']+a['authored_geometry_source']}|a['source_license_ledgers'])
need(all(v['dimensions']==[2048,2048] and v['license']=='CC0-1.0' and v['no_new_binary'] and (P/v['path']).stat().st_size==v['bytes'] for v in a['source_assets']),'six original 2K source asset sizes/licences')
# Save copy only, verified native gate/records authority unchanged.
need(u['four_private_continue_gate_unchanged'] and u['already_truthful_six_pause'] and not u['six_player_save_enabled'],'no dormant save activation')
for k,v in u['exact_candidate_files'].items():
 need(sha(U/(k+'.patch'))==v['patch_sha256'],'exact save copy patch')
 patch_set(U/(k+'.patch'),{k:U/k});add(k,U/k,v['base_sha256'],v['candidate_sha256'],'R345 truthful save capability/verified four-player record copy; no new route/storage')
add_critical(u['read_only_authority_evidence'])
# Formation native model/counters/fog preserved, exact R46/R75 source modifications.
need(sha(G/'r345-six-military-formation.patch')==g['patch_sha256'] and g['source_change_counts']=={'changed_existing':2,'added_gd':1,'new_uid_to_be_materialized_by_future_import':1},'exact native formation patch pins')
patch_set(G/'r345-six-military-formation.patch',{k:G/k for k in g['output_source_pins']})
for k,v in g['output_source_pins'].items():add(k,G/k,g['base_source_pins'].get(k),v,'R345 exact native context-command military full frontage/ranks; pure owned selection only')
add_critical(g['base_source_pins'])
# All lane changes distinct, and critical pins that are intentionally changed are recorded separately.
need(len(changes)==8 and set(changes)=={'frontier_r332_six_pine_alpha.gd','frontier_r345_six_paid_barracks_masonry.gd','frontier_v15_civic_crossroads_product_preview_view.gd','frontier_r118_spacing_records_title.gd','frontier_r158_native_title_modes.gd','frontier_r46_parallel_fronts_view.gd','frontier_r75_six_semantic_context_bridge.gd','frontier_r345_six_military_formation.gd'},'exact 8 disjoint paths')
expected_changed_critical={k:h for k,h in critical.items() if k in changes}
need(all(changes[k]['before']==h for k,h in expected_changed_critical.items()),'reviewed actual old critical paths')
critical={k:v for k,v in critical.items() if k not in changes}
add_critical({'frontier_v45_civic_parallel_fronts_match_candidate.gd':s['frontier_v45_civic_parallel_fronts_match_candidate.gd'],'frontier_r341_six_house_thatch.gd':s['frontier_r341_six_house_thatch.gd'],'frontier_r301_six_native_hud.gd':s['frontier_r301_six_native_hud.gd'],'frontier_r338_six_beech_depth.gd':s['frontier_r338_six_beech_depth.gd']})
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()};new=sorted(k for k,v in changes.items() if v['before'] is None)
need((len(target),len(full),len(i))==(2655,3557,810) and len(new)==2,'exact source counts; no cache or new binary')
for k,h in critical.items():need(target[k]==h==sha(P/k),'exact unchanged critical after combined source '+k)
for n,v in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),v)
for path in [R/'source-receipt.json',X/'source-receipt.json',L/'source-receipt.json',A/'source-receipt.json',U/'source-receipt.json',G/'source-receipt.json',D/'compose.py',D/'materialize.py']:
 pins[relative(path)]=sha(path)
need(all(sha(W/p)==h for p,h in pins.items()),'all component receipt and recipe pins unchanged')
# Use exact inherited shader/raw references only, no new assets.
need(all(target[k]==h==sha(P/k) for k,h in (r['shader_export_exact_source_pins']|r['explicit_new_raw_export_files']|r['exact_r218_raw_manifest']).items()),'exact inherited shader, raw export materials, map-layout manifest')
res={'schema':'vc-r346-r342-reviewed-pine-masonry-formation-save-source-only/1','final_sealed':True,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':b['source_files_sha256'],'base_full_files_sha256':b['full_files_sha256'],'base_import_files_sha256':b['import_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_unchanged_existing_uid_count':1196,'exact_base_uid_cache_sha256':b['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':b['actual_uid_semantic_map_sha256'],'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(new),'expected_full_count':len(full)+len(new),'expected_import_count':len(i),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'new_source_paths':new,'new_source_sidecars':[k+'.uid' for k in new],'expected_new_uid_cache_paths':['res://'+k for k in new],'new_immutable_raw':{},'new_imports':[],'required_direct_parser_checks':sorted(set(changes)|{'frontier_r121_native_match_router.gd','frontier_r122_cinematic_direct_title.gd','frontier_r293_six_woodland.gd','frontier_r301_six_native_hud.gd','frontier_r51_spacing_view.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'}),'unchanged_critical_source_pins':critical,'reviewed_changed_old_critical_pins':expected_changed_critical,'r291_exact_source_dispatch_block_retained':r['r291_exact_source_dispatch_block_retained'],'native_camera_mount_call_retained':r['native_camera_mount_call_retained'],'shader_export_exact_source_pins':r['shader_export_exact_source_pins'],'explicit_new_raw_export_files':r['explicit_new_raw_export_files'],'exact_r218_raw_manifest':r['exact_r218_raw_manifest'],'actual_new_uid_raw_bytes_not_known':True,'allow_only_actual_uid_row_order_serialization_change_and_editor_metadata':True,'actual_base_files_rehashed_exact':True,'source_only':True,'actual_materialization':False,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'public':False,'semantic_compatibility':'All prior exact R342 route, R341 house roof, native cost/fog/damage/pursuit, 2/4/6 menu gates, R337 rally, R340 dock remain. R343 pine emission only; authentic 2K R345 masonry current fully visible own paid six drill hall body/portal (eight slots, 3252 source triangles), no new texture bytes. R345 save copy remains truthful, does not activate dormant R343 save. R345 pure military formation intended to use native current-visible routes and full unique destinations, preserves inherited nonmilitary/exploration, no model/AI/codec change. Actual parser/import, new UID registration and runtime/raster still pending; not deployed.'}
dump(D/'source-receipt.json',res);print('R346_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),len(new),len(res['required_direct_parser_checks']))
