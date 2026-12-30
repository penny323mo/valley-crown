#!/usr/bin/env python3
"""Exact R328 two-path source overlay on independently adjudicated actual R326."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,struct
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r326-integrated-private-source';P=B/'project';A=W/'vc-r326-semantic-uid-closure';R=W/'vc-r326-integrated-six-title-art-hud-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(A/'actual-semantic-import-receipt.json','412831a9cfab323217a49388f539e42f30a202dc509cce4551784fbbfe2da7bb');b=read(B/'source-receipt.json','9d1440c78c9c92809ff40abc1f10c606cab2d761275293e5bb4536b027dee716');prev=read(R/'source-receipt.json','924b5a7c97a128a045b6efad5c09ecd654b4e2f16825dd70aca24388af84bb01')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json') and not a['changed_imports'] and a['shared_mutable_inode_count']==0,'exact R326 clean actual base')
need(not (B/'actual-import-receipt.json').exists() and a['original_sealed_strict_hold_preserved'] and a['actual_uid_path_to_id_map_exact'] and not a['actual_uid_binary_exact'] and a['actual_uid_serialization_order_changed'] and a['actual_uid_added']==a['actual_uid_changed']==a['actual_uid_removed']==0 and a['actual_uid_records']==1192 and a['no_import_rerun'],'independent prior semantic adjudication, original strict HOLD preserved')
s=read(A/'actual-source-files.json',a['source_files_sha256']);i=read(A/'actual-import-files.json',a['import_files_sha256']);f=read(A/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2643 and len(i)==810 and len(f)==3545 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact actual prior ledgers')
need(s==read(R/'expected-source-files.json',prev['expected_source_files_sha256']) and not a['new_source_sidecars'] and i==read(R/'expected-import-files.json',prev['expected_import_files_sha256']),'no prior source/asset/import delta after actual clean import')
before=read(B/'pre-import-full-files.json',prev['expected_pre_import_full_files_sha256'])
metadata={k:{'before':before[k],'after':f[k]} for k in before if before[k]!=f[k]}
need(metadata==a['actual_metadata_only_changes'] and set(metadata)=={'.godot/editor/filesystem_cache10','.godot/uid_cache.bin'} and set(before)==set(f),'exact prior binary metadata-only change')
from materialize import uid_rows
mp=A/'actual-uid-path-map-files.json';m=read(mp,'a363bcfaca9b9fa415a3512cb5046b922af58e8ccddd51234ab2defd5fc1bd80')
need(sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==a['actual_post_uid_cache_sha256']=='271bac98e31b7ead5f8d86dc2744f058687279808cd3c014097b96d56e4a54fd' and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==m and len(m)==1192,'exact current prior UID bytes and actual map')
Q=W/'vc-r328-six-current-route-publication-prep';q=read(Q/'receipt.json','fb480c07e5af115e541bd91ff143df49fb7d6c13512349fc7913a997107dec76')
need(q['actual_r326_semantic_import_receipt_sha256']==sha(A/'actual-semantic-import-receipt.json') and q['exact_forward_inverse'] and not any(q[k] for k in ['actual_export','actual_import','actual_parser','actual_public','actual_runtime']),'exact reviewed R328 source only')
need(set(q['changed_source'])=={'frontier_r121_native_match_router.gd','frontier_r46_parallel_fronts_view.gd'},'exact sole two R328 existing paths')
def patch_exact(k,source,patch,want,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0','--verbose']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/inverse no fuzz/offset '+k)
changes={}
for k,v in q['changed_source'].items():
 src=Q/k;forward=Q/(k+'.forward.patch');inverse=Q/(k+'.inverse.patch')
 need(s[k]==sha(P/k)==v['before'] and sha(src)==v['after'] and sha(forward)==v['forward_sha256'] and sha(inverse)==v['inverse_sha256'],'exact lane pins '+k)
 old=(P/k).read_bytes();new=src.read_bytes();d=forward.read_bytes();patch_exact(k,old,d,new);patch_exact(k,new,d,old,True);patch_exact(k,new,inverse.read_bytes(),old)
 z=D/(k+'.patch');z.write_bytes(d);changes[k]={'before':v['before'],'after':v['after'],'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':'R328 actual current route/aim publication order observer'}
view=(Q/'frontier_r46_parallel_fronts_view.gd').read_text();old=(P/'frontier_r46_parallel_fronts_view.gd').read_text()
need(view.count('super._process(delta)')==old.count('super._process(delta)')==1 and view.count('r293_woodland.refresh(self)')==old.count('r293_woodland.refresh(self)')==1 and view.count('r316_worker.tick(self)')==old.count('r316_worker.tick(self)')==1 and view.index('_r328_publish_current_aim()')<view.index('r293_woodland.refresh(self)'),'actual process publication ordering only, art stages each once')
for name,end in [('func _r291_native_touch_state','func _show_lab_menu'),('func refresh(delta:float)','func focus_home')]:
 need(old[old.index(name):old.index(end)]==view[view.index(name):view.index(end)],'exact native input/paid preview and refresh remaining '+name)
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2643 and len(full)==3545 and set(k for k in target if s.get(k)!=target[k])==set(changes),'exact two paths, no new source/assets/UID')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source']) if k not in changes}
for k in ['frontier_r122_cinematic_direct_title.gd','frontier_r158_native_title_modes.gd','frontier_r301_six_field_skin.gd','frontier_r301_six_native_hud.gd','frontier_r316_six_worker_wool.gd','frontier_r142_six_detailed_keep.gd','frontier_r306_six_fort_caps.gd','frontier_r293_six_woodland.gd','frontier_r296_six_forecourt.gdshader','frontier_r142_six_ground_atlas.gd','frontier_team_view.gd','frontier_team_match.gd','frontier_r118_spacing_records_title.gd','frontier_v9_pocket_console_restore_base.gd','candidate-layout-balanced-r218.json','export_presets.cfg','ui/fonts/r316_title_body_hk_fallback.otf','ui/fonts/r316_title_display_hk_fallback.otf','ui/fonts/R316-TITLE-HK-FONT-CREDITS.md']:
 need(k not in changes,'critical untouched '+k);critical[k]=s[k]
need(all(s[k]==target[k]==v and sha(P/k)==v for k,v in critical.items()),'exact original critical sources')
pins={str(p.relative_to(W)):sha(p) for p in [Q/'receipt.json',A/'actual-semantic-import-receipt.json']}
o={'schema':'vc-r329-r326-reviewed-six-current-route-source-only/1','final_sealed':True,'source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_semantic_receipt_directory':A.name,'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(A/'actual-semantic-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target),'expected_import_count':len(i),'expected_full_count':len(full),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':[],'new_immutable_raw':{},'new_source_sidecars':[],'new_imports':[],'required_direct_parser_checks':sorted(set(changes)|{'frontier_r122_cinematic_direct_title.gd','frontier_r158_native_title_modes.gd','frontier_r51_spacing_view.gd','frontier_v9_pocket_console_restore_base.gd'}),'shader_source_requires_actual_import_and_raster':[],'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'native_camera_mount_call_retained':True,'exact_base_uid_cache_sha256':a['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':sha(mp),'expected_unchanged_existing_uid_count':1192,'allow_only_actual_uid_row_order_serialization_change_and_editor_metadata':True,'actual_new_r329_uid_raw_bytes_not_known':True,'all_existing_r326_title_hk_font_worker_caps_paid_placement_preserved':True,'semantic_compatibility':'Only actual R328 private exact native six current-route publication after inherited simulation/refresh, before optional art stages, shared original timer throttle350ms, current sample timestamps (no cached refresh), native aim also earlier. R291 real input, R312 paid observer, R316 placement preview/authority and original refresh/cap/worker native source retained; 2/4, title pause and route callbacks preserved. No new source assets, UID or imports. Actual R327 route stale observed, not gameplay failure established. Future actual gameplay proof required.'}
dump(D/'source-receipt.json',o);print('R329_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full))
