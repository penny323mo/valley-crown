#!/usr/bin/env python3
"""Source-only successor actual R354 base plus independent exact lanes."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,difflib,shutil
from materialize import scan,uid_rows,immutable
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r354-integrated-private-source';P=B/'project';U=W/'vc-r354-integrated-product-prep'
H=W/'vc-r355-six-paid-roof-current-eligibility-prep';L=W/'vc-r355-six-worker-leather-source-prep';A=W/'vc-r346-six-live-house-roof-browser-proof'
def need(v,label):
 if not v:raise ValueError('HOLD '+label)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:need(sha(p)==h,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def rel(p):return str(p.relative_to(W))
def replay(patch,old,new):
 need(set(old)==set(new),'patch path set')
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td)
  for k,data in old.items():
   if data is not None:
    (root/k).parent.mkdir(parents=True,exist_ok=True);(root/k).write_bytes(data)
  for reverse in (False,True):
   q=subprocess.run(['patch','--batch','--fuzz=0','-p1']+(['-R'] if reverse else ['--forward'])+['-i',str(patch)],cwd=root,capture_output=True)
   need(q.returncode==0 and not re.search(rb'\b(?:offset|with fuzz)\b',q.stdout+q.stderr),'exact patch replay '+str(patch)+str(q.stdout)+str(q.stderr))
   for k,data in (old if reverse else new).items():
    p=root/k;need(p.exists()==(data is not None) and (data is None or p.read_bytes()==data),'exact patch full byte result '+k)
u=read(U/'source-receipt.json','bdb002ea9e9047726b42fc7f216a9d5c6ff6b7aa5b188b945898a95f48118682')
b=read(B/'actual-import-receipt.json','63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6')
bs=read(B/'source-receipt.json','5e8476dfdbf6af4d96f19f2c5b0995b1705d797bd3e5b9b44db8d370b02fe85e')
h=read(H/'source-receipt.json','2122a256d480e14f47db81931aeca94c17ac679fdfc25fa884b411985727f822')
l=read(L/'receipt.json','25c06af0658f7dc966aafd28a45526b39bbbd8869ced0498478d9838b2b484b8')
need(b['actual_import_exit']==0 and b['actual_uid_path_to_id_map_exact'] and b['actual_uid_records']==1201 and b['actual_uid_added']==3 and b['actual_uid_removed']==b['actual_uid_changed']==0 and not b['actual_uid_serialization_order_changed'] and not b['changed_imports'] and b['shared_mutable_inode_count']==0 and b['candidate_overlay_receipt_sha256']==sha(U/'source-receipt.json')==bs['candidate_overlay_receipt_sha256'] and b['source_receipt_sha256']==sha(B/'source-receipt.json'),'exact actual R354 Godot source import')
s=read(B/'actual-source-files.json',b['source_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);um=read(B/'actual-uid-path-map-files.json',b['actual_uid_semantic_map_sha256'])
need((len(s),len(i),len(f),len(um))==(2665,810,3567,1201) and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')} and scan(P)==f and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==b['actual_post_uid_cache_sha256'],'complete exact actual source/cache/UID rehash')
changes={};critical=dict(u['unchanged_critical_source_pins']);pins=dict(u['source_component_receipt_pins']);reviewed={}
# Re-pin all previous code/assets, even previously-reviewed changed paths.
for k,x in u['changed_source'].items():need(s[k]==x['after'],'actual prior source preserved '+k);critical[k]=s[k]
for k,v in b['new_source_sidecars'].items():need(s[k]==v,'actual new UID sidecar retained '+k);critical[k]=v
for k,v in critical.items():need(s[k]==v==sha(P/k),'actual R354 critical source '+k)
for k,v in pins.items():need(sha(W/k)==v,'exact source component pin '+k)
# R355 exact one observer source, no bind logic or gameplay authority change.
need(h['strict_existing_binder_unchanged'] and h['actual_diagnostic_read_only_not_binding_claim'] and h['actual_same_scope_and_material_acceptance_unchanged'] and not h['actual_engine_or_import'] and not h['actual_raster'] and not h['actual_runtime'] and not h['new_uid'] and not h['new_binary'],'actual roof diagnostic source-only narrow scope')
need(sha(A/'receipt.json')==h['actual_r346_browser_receipt_sha256'],'exact prior actual roof HOLD receipt')
roof=read(A/'receipt.json');need(not roof['actual_roof_binding_bracket_qualified'] and roof['actual_authoritative_site_completion_pass'] and roof['actual_exact_event_time_debit_seen'],'prior actual completed paid house / roof art HOLD')
# Exact worker original texture and source evidence. Hair/face remain held.
need(l['exact_r354_actual_import']==sha(B/'actual-import-receipt.json') and l['exact_r354_actual_source_ledger']==b['source_files_sha256'] and not l['actual_import'] and not l['actual_runtime'] and not l['actual_raster'] and not l['new_uid'] and l['no_new_binary'],'actual worker leather source-only exact R354')
for k,v in l['guard_pins'].items():need(s[k]==v==sha(P/k),'worker exact role/source pin '+k);critical[k]=v
def add(paths,patch,lane):
 need(set(paths).isdisjoint(changes),'future source paths overlap: '+str(set(paths)&set(changes)))
 old={};new={}
 for k,x in paths.items():
  src=W/x['from'];before=s.get(k);actual=(P/k).read_bytes() if (P/k).exists() else None
  need(before==x['before']==(hashlib.sha256(actual).hexdigest() if actual is not None else None) and sha(src)==x['after'],'exact lane source path '+k)
  old[k]=actual;new[k]=src.read_bytes()
 replay(patch,old,new)
 for k,x in paths.items():
  changes[k]={'before':x['before'],'after':x['after'],'from':x['from'],'bytes':len(new[k]),'patch':rel(patch),'patch_sha256':sha(patch),'exact_forward_inverse':True,'lane':lane}
  if k in critical:need(critical.pop(k)==x['before'],'reviewed existing critical '+k);reviewed[k]=x['before']
k=h['actual_source_changed_single_existing_path'];p=H/(k+'.patch');need(sha(p)==h['patch_sha256'],'exact roof observer patch')
add({k:{'before':h['source_before_sha256'],'after':h['source_after_sha256'],'from':rel(H/k)}},p,'R355 bounded native visible owned house roof eligibility diagnostic; original acceptance unchanged')
p=L/'source.patch';need(sha(p)==l['patch_sha256'],'exact native worker leather patch')
add({k:dict(x)|{'from':rel(L/k)} for k,x in l['source_delta'].items()},p,'R355 current exact authored worker leather source 2K three original maps, retains original atlas and skin/rig; hair/face hold')
# Additional independent R356/R357 lanes are explicitly frozen in config
# after sender receipts arrive. No guesswork about absent files.
extra=read(D/'extra-lanes.json')
for cfg in extra['lanes']:
 r=read(W/cfg['receipt'],cfg['receipt_sha256'])
 need(cfg['source_only'] and cfg['base_actual_import_sha256']==sha(B/'actual-import-receipt.json'),'exact reviewed successor '+cfg['receipt'])
 p=W/cfg['patch'];need(sha(p)==cfg['patch_sha256']==r['patch_sha256'],'exact reviewed successor patch '+cfg['patch'])
 if r['schema']=='vc-r357-native-six-progressive-authored-beech/1':
  need(r['source_only'] and not r['actual_runtime_or_raster'] and not r['actual_new_import_or_export'] and not r['source_new_files_or_uid'] and r['exact_forward_inverse'] and r['no_native_gameplay_or_query_change'] and r['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and r['base_actual_source_sha256']==b['source_files_sha256'] and r['R346_prior_actual_browser_receipt_sha256']==sha(A/'receipt.json'),'exact progressive source receipt scope')
  need(set(cfg['files'])=={r['base_existing_file']} and cfg['files'][r['base_existing_file']]['before']==r['before_sha256'] and cfg['files'][r['base_existing_file']]['after']==r['after_sha256'],'exact progressive woodland file bytes')
 elif r['schema']=='vc-r356-six-native-paid-house-graduated-construction-source/1':
  need(r['state']=='SOURCE_ONLY' and not r['actual_engine_parse'] and not r['actual_import'] and not r['actual_runtime'] and not r['actual_raster'] and r['static_patch_forward_reverse']=='PASS zero fuzz' and r['exact_actual_R354_import_sha256']==sha(B/'actual-import-receipt.json') and r['actual_prior_browser_receipt_sha256']==sha(A/'receipt.json'),'exact construction source receipt scope')
  need(set(cfg['files'])==set(r['files']) and all(cfg['files'][k]['before']==x['before_sha256'] and cfg['files'][k]['after']==x['after_sha256'] for k,x in r['files'].items()),'exact construction two existing files and patch')
  need(sha((W/cfg['receipt']).parent/'geometry-result.json')==r['geometry_result_sha256'] and all(sha(Path(x['path']))==x['sha256'] for x in r['actual_prior_screenshots'].values()),'exact prior native actual screenshots and source geometry proof')
  need(r['actual_prior_native_paid_cost']==[0,45,0] and r['actual_prior_native_duration_seconds']==12 and r['actual_prior_native_footprint_cells']==13,'exact native cost/time/footprint scope')
 else:raise ValueError('HOLD unexpected extra lane schema')
 for k,v in cfg.get('import_guard_pins',{}).items():need(i[k]==sha(P/k)==v,'actual prior imported packed resource pin '+k)
 add(cfg['files'],p,cfg['lane'])
 pins[cfg['receipt']]=cfg['receipt_sha256']
 for k,v in cfg.get('guard_pins',{}).items():
  need(s[k]==v==sha(P/k),'exact successor critical guard '+k)
  if k in changes:need(changes[k]['before']==v,'explicit reviewed changed guard');reviewed[k]=v
  else:critical[k]=v
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
new=sorted(set(target)-set(s));sidecars=[k+'.uid' for k in new if k.endswith(('.gd','.gdshader'))]
need(len(new)==len(sidecars) and all(target[k]==v for k,v in critical.items()) and not(set(changes)&set(critical)),'only exact new source code/UID paths, no binary change')
for name,value in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(name+'.json'),value)
for p in [U/'source-receipt.json',H/'source-receipt.json',L/'receipt.json',D/'compose.py',D/'materialize.py',D/'extra-lanes.json']:pins[rel(p)]=sha(p)
checks=sorted({k for k in changes if k.endswith('.gd')}|{'frontier_r121_native_match_router.gd','frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd','frontier_r62_duel_art_view.gd','frontier_team_match.gd','frontier_team_view.gd','frontier_v15_civic_crossroads_product_preview_view.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'})
shader_pins=dict(u['shader_export_exact_source_pins'])
for k in changes:
 if k.endswith('.gdshader'):shader_pins[k]=target[k]
r={'schema':'vc-r358-r354-reviewed-product-source-only/1','final_sealed':True,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':b['source_files_sha256'],'base_full_files_sha256':b['full_files_sha256'],'base_import_files_sha256':b['import_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_unchanged_existing_uid_count':1201,'exact_base_uid_cache_sha256':b['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':b['actual_uid_semantic_map_sha256'],'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(sidecars),'expected_full_count':len(full)+len(sidecars),'expected_import_count':len(i),'expected_new_uid_cache_paths':['res://'+k for k in new],'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'new_source_paths':new,'new_source_sidecars':sidecars,'new_immutable_raw':{},'new_imports':[],'required_direct_parser_checks':checks,'unchanged_critical_source_pins':critical,'reviewed_changed_old_critical_pins':reviewed,'r291_exact_source_dispatch_block_retained':u['r291_exact_source_dispatch_block_retained'],'native_camera_mount_call_retained':u['native_camera_mount_call_retained'],'shader_export_exact_source_pins':shader_pins,'explicit_new_raw_export_files':u['explicit_new_raw_export_files'],'exact_r218_raw_manifest':u['exact_r218_raw_manifest'],'actual_new_uid_raw_bytes_not_known':bool(new),'allow_only_actual_uid_row_order_serialization_change_and_editor_metadata':False,'require_exact_existing_uid_order':True,'actual_base_files_rehashed_exact':True,'source_only':True,'actual_materialization':False,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'public':False,'semantic_compatibility':'Exact R354 prior actual source/import and all 1201 existing UID path/ID/order preserved. R355 roof observer bounded read-only, no claim actual binding or cause resolved. R355 original 2K leather texture set on exact current native role, original 256 color/seam details retained; no whole-body HD claim or face/hair substitution. '+extra['semantic_compatibility']}
dump(D/'source-receipt.json',r)
copies=sum((P/k).stat().st_size for k in f if not immutable(k));guard=copies+sum(x['bytes'] for k,x in changes.items())+97*1024*1024
print('R358_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),'expected post',r['expected_source_count'],r['expected_full_count'],len(checks),'future_clone_guard',guard,'current_free',shutil.disk_usage(W).free)
