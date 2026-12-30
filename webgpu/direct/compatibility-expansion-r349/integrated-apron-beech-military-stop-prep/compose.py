#!/usr/bin/env python3
"""Exact source-only combination after independently sealed R346 imported parent."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,difflib
from materialize import scan,uid_rows
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r346-integrated-private-source';P=B/'project'
R=W/'vc-r346-integrated-six-masonry-formation-save-prep'
A=W/'vc-r347-six-opening-natural-apron-prep';G=W/'vc-r348-native-military-stop-context-prep';T=W/'vc-r348-six-mature-beech-proportion-prep'
def need(v,reason):
 if not v:raise ValueError('HOLD '+reason)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:need(sha(p)==h,'pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def rel(p):return str(p.relative_to(W))
def patch_exact(k,old,new,d):
 for rev,source,want in [(False,old,new),(True,new,old)]:
  with tempfile.TemporaryDirectory(dir=D) as td:
   p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(d)
   c=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if rev else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
   need(c.returncode==0 and c.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',c.stderr) is None,'exact forward/inverse no fuzzy offset '+k)
def patch_set(d,paths):
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td)
  for k in paths:(root/k).write_bytes((P/k).read_bytes())
  for rev in (False,True):
   c=subprocess.run(['patch','--batch','--fuzz=0','-p1']+(['-R'] if rev else ['--forward'])+['-i',str(d)],cwd=root,capture_output=True)
   need(c.returncode==0 and re.search(rb'\b(?:offset|with fuzz)\b',c.stdout+c.stderr) is None,'exact lane patch '+str(d))
   for k,p in paths.items():need(sha(root/k)==sha(P/k if rev else p),'full patch replay byte match '+k)
b=read(B/'actual-import-receipt.json','7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415')
bs=read(B/'source-receipt.json','3f94475c5d98a7d53ae136e52a9d9b8873ba6421e492c52779f9334a1b9b54c2')
r=read(R/'source-receipt.json','1d918520d8a95d8d9b8a76520e054104a01ef0f28d80e403c976822cc7a7942d')
a=read(A/'source-receipt.json','da62c511e9ea96c5a556e1a3c384b277511abe7f1655406d0217a436e8d53300')
g=read(G/'source-receipt.json','879e43290014c6e9accf765f0cae2659b1b99613039b1485333d6a7e3d50611b')
t=read(T/'source-receipt.json','7ad9720235f894eb26c6ef7d8c41f788a75ef6c31b3edc25df9e91cd7a8137df')
need(b['actual_import_exit']==0 and b['no_import_rerun'] and not b['changed_imports'] and b['shared_mutable_inode_count']==0 and b['actual_uid_records']==1198 and b['actual_uid_changed']==b['actual_uid_removed']==0 and b['actual_uid_added']==2 and b['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json'),'exact actual R346')
need(a['source_only'] and t['source_only'] and g['state']=='SOURCE_ONLY' and not a['actual_parser_import_export_runtime'] and not t['actual_candidate_parser_import_runtime'] and not g['actual_import'] and not g['actual_native_runtime'],'all reviewed candidate receipt source-only')
need(a['base_actual_import_receipt_sha256']==t['base_actual_import_receipt_sha256']==g['actual_r342_import_receipt_sha256']==b['base_actual_import_receipt_sha256'] and g['actual_r346_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'exact common earlier R342 and actual R346')
s=read(B/'actual-source-files.json',b['source_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256']);um=read(B/'actual-uid-path-map-files.json',b['actual_uid_semantic_map_sha256'])
need((len(s),len(i),len(f),len(um))==(2657,810,3559,1198) and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact source/full/import closure')
need(uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==b['actual_post_uid_cache_sha256'],'exact old 1198 UID path/id map plus raw bytes')
need(scan(P)==f,'actual R346 project complete rehash')
old=W/'vc-r342-integrated-private-source';ob=read(old/'actual-import-receipt.json',b['base_actual_import_receipt_sha256']);os=read(old/'actual-source-files.json',ob['source_files_sha256'])
need(a['base_source_ledger_sha256']==t['base_source_ledger_sha256']==ob['source_files_sha256'] and a['base_full_ledger_sha256']==t['base_full_ledger_sha256']==ob['full_files_sha256'],'R347 and R348 authentic prior base indices')
changes={};critical=dict(r['unchanged_critical_source_pins']);pins=dict(r['source_component_receipt_pins'])
def add(k,p,before,after,lane):
 need(k not in changes and k not in r['changed_source'],'no overlapping source path versus R346 or candidate '+k)
 need(os[k]==s[k]==before==sha(P/k) and sha(p)==after,'exact R342 to actual R346 unchanged source and candidate '+k)
 oo=(P/k).read_bytes();nn=p.read_bytes();d=''.join(difflib.unified_diff(oo.decode().splitlines(True),nn.decode().splitlines(True),'a/'+k,'b/'+k)).encode()
 patch_exact(k,oo,nn,d);z=D/(k+'.patch');z.write_bytes(d)
 changes[k]={'before':before,'after':after,'from':rel(p),'bytes':len(nn),'patch':rel(z),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':lane}
def pin_critical(rows):
 for k,h in rows.items():
  need(s[k]==h==sha(P/k),'exact original critical '+k)
  if k in critical:need(critical[k]==h,'critical conflict '+k)
  critical[k]=h
# exact separate R347 rebase first, using disjoint existing paths only.
need(sha(A/'r347.patch')==a['source_patch_sha256'] and sha(A/'r347-inverse.patch')==a['source_inverse_patch_sha256'] and a['exact_patch_forward_reverse_byte_replay'] and not a['new_source_uid_expected'] and a['new_asset_bytes']==a['new_early_texture_uploads']==0,'exact prior apron scope')
ar={x['path']:x for x in a['changed_paths']};need(set(ar)=={'frontier_r142_six_detailed_keep.gd','frontier_r296_six_forecourt.gdshader'},'exact two apron paths')
patch_set(A/'r347.patch',{k:A/'project'/k for k in ar})
for k,v in ar.items():add(k,A/'project'/k,v['prior_sha256'],v['candidate_sha256'],'R347 original 366-triangle natural apron early existing 2K path/later actual 2K center')
ap={v['path']:v['sha256'] for v in a['source_assets']}|a['license_ledger_sha256']
pin_critical(ap)
need(all(v['dimensions']==[2048,2048] and v['license']=='CC0-1.0' and (P/v['path']).stat().st_size==v['bytes'] for v in a['source_assets']),'five exact existing original 2048 CC0 assets')
need(a['native_boundary_source_only']['manifest_sha256']==s['candidate-layout-balanced-r218.json'],'same authoritatively bounded layout')
# freeze small rebase delta separately; full ledger commitments computed in memory to avoid duplicate large copies.
hjson=lambda z:hashlib.sha256((json.dumps(z,sort_keys=True,indent=2)+'\n').encode()).hexdigest()
asp=s|{k:v['after'] for k,v in changes.items()};afp=f|{k:v['after'] for k,v in changes.items()}
apron={'schema':'vc-r347-exact-apron-on-r346-source-only/1','base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'original_apron_receipt_sha256':sha(A/'source-receipt.json'),'actual_parent_source_ledger_sha256':b['source_files_sha256'],'actual_parent_full_ledger_sha256':b['full_files_sha256'],'actual_parent_files_rehashed_exact':True,'changed_source':dict(changes),'expected_source_sha256':hjson(asp),'expected_full_sha256':hjson(afp),'expected_source_count':len(asp),'expected_full_count':len(afp),'unchanged_import_sha256':b['import_files_sha256'],'unchanged_import_count':810,'unchanged_preimport_uid_raw_sha256':b['actual_post_uid_cache_sha256'],'unchanged_uid_semantic_sha256':b['actual_uid_semantic_map_sha256'],'unchanged_uid_count':1198,'expected_new_uid_count':0,'exact_original_asset_and_license_pins':ap,'r346_changed_source_disjoint':True,'actual_parser':False,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'public':False,'source_only':True}
dump(D/'r347-exact-apron-rebase-receipt.json',apron)
# R348 stop exact original authority route; no overlap with R346 formation source edits.
need(sha(G/'r348-native-military-stop-context.patch')==g['patch_sha256'] and g['changed_files']==3 and g['added_files']==0 and not g['new_uid_required'],'sealed military stop scope')
pin_critical(g['base_source_pins'])
need(all(s[k]==h for k,h in g['r346_overlap_pins'].items()),'exact R346 shared model/control/view old hashes')
patch_set(G/'r348-native-military-stop-context.patch',{k:G/k for k in g['candidate_pins']})
for k,v in g['candidate_pins'].items():add(k,G/k,g['base_source_pins'][k],v,'R348 native verified-only military Stop and context command UI; no workers or queues')
# Genuine beech original source ratios no new bytes, one existing script.
need(sha(T/'r348.patch')==t['source_patch_sha256'] and sha(T/'r348-inverse.patch')==t['source_inverse_patch_sha256'] and t['exact_patch_forward_reverse_byte_replay'],'sealed woodland scope')
tr={x['path']:x for x in t['changed_paths']};need(set(tr)=={'frontier_r293_six_woodland.gd'},'exact beech proportion source path')
patch_set(T/'r348.patch',{k:T/'project'/k for k in tr})
for k,v in tr.items():add(k,T/'project'/k,v['prior_sha256'],v['candidate_sha256'],'R348 bounded native authored mature beech physical height/canopy/trunk proportions; unchanged resources')
# Exact old R346 formation, masonry, save, previous alpha pine and house scope remain.
put={'frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r46_parallel_fronts_view.gd','frontier_r75_six_semantic_context_bridge.gd','frontier_r345_six_military_formation.gd','frontier_r345_six_paid_barracks_masonry.gd','frontier_v15_civic_crossroads_product_preview_view.gd','frontier_r118_spacing_records_title.gd','frontier_r158_native_title_modes.gd','frontier_r332_six_pine_alpha.gd','frontier_r341_six_house_thatch.gd','frontier_r338_six_beech_depth.gd','frontier_r301_six_native_hud.gd'}
pin_critical({k:s[k] for k in put})
need(len(changes)==6 and set(changes).isdisjoint(r['changed_source']),'six distinct existing paths, no conflict with actual R346 eight changes')
reviewed={k:h for k,h in critical.items() if k in changes};need(all(changes[k]['before']==h for k,h in reviewed.items()),'explicit audited existing critical path modifications')
critical={k:h for k,h in critical.items() if k not in changes}
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2657 and len(full)==3559 and all(target.get(k)==h for k,h in critical.items()),'no new source or UID sidecar count; exact unchanged critical closure')
for n,v in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),v)
for p in (R/'source-receipt.json',A/'source-receipt.json',G/'source-receipt.json',T/'source-receipt.json',D/'r347-exact-apron-rebase-receipt.json',D/'compose.py',D/'materialize.py'):pins[rel(p)]=sha(p)
need(all(sha(W/k)==h for k,h in pins.items()),'all exact reviewed lane components remain')
shader_pins=dict(r['shader_export_exact_source_pins']);shader_pins['frontier_r296_six_forecourt.gdshader']=target['frontier_r296_six_forecourt.gdshader']
need(all(target[k]==h for k,h in (shader_pins|r['explicit_new_raw_export_files']|r['exact_r218_raw_manifest']).items()),'exact shader/raw/manifest overlay')
res={'schema':'vc-r349-r346-reviewed-apron-beech-stop-source-only/1','final_sealed':True,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':b['source_files_sha256'],'base_full_files_sha256':b['full_files_sha256'],'base_import_files_sha256':b['import_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_unchanged_existing_uid_count':1198,'exact_base_uid_cache_sha256':b['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':b['actual_uid_semantic_map_sha256'],'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target),'expected_full_count':len(full),'expected_import_count':len(i),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'new_source_paths':[],'new_source_sidecars':[],'expected_new_uid_cache_paths':[],'new_immutable_raw':{},'new_imports':[],'required_direct_parser_checks':sorted({k for k in changes if k.endswith('.gd')}|{'frontier_r121_native_match_router.gd','frontier_r46_parallel_fronts_view.gd','frontier_r345_six_military_formation.gd','frontier_r345_six_paid_barracks_masonry.gd','frontier_r301_six_native_hud.gd','frontier_r51_spacing_view.gd','frontier_r62_duel_art_view.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'}),'unchanged_critical_source_pins':critical,'reviewed_changed_old_critical_pins':reviewed,'r291_exact_source_dispatch_block_retained':r['r291_exact_source_dispatch_block_retained'],'native_camera_mount_call_retained':r['native_camera_mount_call_retained'],'shader_export_exact_source_pins':shader_pins,'explicit_new_raw_export_files':r['explicit_new_raw_export_files'],'exact_r218_raw_manifest':r['exact_r218_raw_manifest'],'actual_new_uid_raw_bytes_not_known':False,'allow_only_actual_uid_row_order_serialization_change_and_editor_metadata':True,'actual_base_files_rehashed_exact':True,'source_only':True,'actual_materialization':False,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'public':False,'semantic_compatibility':'R347 uses exact current visibility/path and native original apron existing 366-triangle paving geometry with genuine 2K path and later cobble maps, no new upload/asset, one revised existing shader. R348 natural mature beech proportions use unchanged licensed original assets and logical woodland cells. R348 native military stop changes shared base model/view/controls by explicit gated native military stop; R346 formation/R341 pursuit source bytes and routes preserved, combined runtime acceptance still pending and cannot claim no semantic regression before actual proof. No save activation/new UID, no dependency/cache changes. All 1198 existing path/ID pairs expected unchanged. No actual clone, parser/import or runtime/raster.'}
dump(D/'source-receipt.json',res)
print('R347_REBASE',sha(D/'r347-exact-apron-rebase-receipt.json'))
print('R349_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),len(res['required_direct_parser_checks']))
