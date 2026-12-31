#!/usr/bin/env python3
"""Exact source-only R359 successor; actual R358 source read-only, no engine or deployment."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,shutil,stat,difflib
from PIL import Image
from materialize import scan,uid_rows,immutable
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r358-integrated-private-source';P=B/'project';U=W/'vc-r358-integrated-product-prep';Q=W/'vc-r354-integrated-private-source'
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
u=read(U/'source-receipt.json','eca57b8a8e93b40231736b347dc8edad043a84204585db6e952bb087dc1160aa')
extra=read(D/'extra-lanes.json')
b=read(B/'actual-import-receipt.json',extra['base_actual_import_sha256'])
bs=read(B/'source-receipt.json',extra['base_source_receipt_sha256'])
need(b['schema']=='vc-r358-integrated-product-actual-semantic-uid-import/1' and b['actual_import_exit']==0 and b['actual_uid_path_to_id_map_exact'] and b['actual_uid_records']==1201 and b['actual_uid_added']==b['actual_uid_removed']==b['actual_uid_changed']==0 and b['actual_uid_binary_exact'] and not b['actual_uid_serialization_order_changed'] and not b['new_source_sidecars'] and not b['changed_imports'] and b['shared_mutable_inode_count']==0 and b['no_import_rerun'] and b['candidate_overlay_receipt_sha256']==sha(U/'source-receipt.json')==bs['candidate_overlay_receipt_sha256'] and b['source_receipt_sha256']==sha(B/'source-receipt.json'),'exact actual R358 import')
s=read(B/'actual-source-files.json',b['source_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);um=read(B/'actual-uid-path-map-files.json',b['actual_uid_semantic_map_sha256'])
need((len(s),len(i),len(f),len(um))==(2665,810,3567,1201) and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')} and scan(P)==f and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==b['actual_post_uid_cache_sha256'],'complete actual R358 base source/import/UID hash recheck')
q=read(Q/'actual-import-receipt.json','63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6')
old354=read(Q/'actual-source-files.json',q['source_files_sha256'])
need(u['base_source_files_sha256']==q['source_files_sha256'] and u['base_actual_import_receipt_sha256']==sha(Q/'actual-import-receipt.json'),'exact older actual R354 lane provenance')
critical=dict(u['unchanged_critical_source_pins']);pins=dict(u['source_component_receipt_pins']);reviewed={};changes={}
for k,x in u['changed_source'].items():
 need(s[k]==x['after'],'exact actual R358 integrated prior path '+k);critical[k]=s[k]
for k,v in critical.items():need(s[k]==v==sha(P/k),'actual R358 critical path '+k)
for k,v in pins.items():need(sha(W/k)==v,'exact retained source pin '+k)
def add(paths,patch,lane):
 need(set(paths).isdisjoint(changes),'candidate overlap '+str(set(paths)&set(changes)))
 old={};new={}
 for k,x in paths.items():
  src=W/x['from'];before=s.get(k);actual=(P/k).read_bytes() if (P/k).exists() else None
  need(Path(k).suffix in {'.gd','.gdshader'} and not immutable(k) and before==x['before']==(hashlib.sha256(actual).hexdigest() if actual is not None else None) and sha(src)==x['after'],'exact candidate input path '+k)
  old[k]=actual;new[k]=src.read_bytes()
 replay(patch,old,new)
 for k,x in paths.items():
  changes[k]={'before':x['before'],'after':x['after'],'from':x['from'],'bytes':len(new[k]),'patch':rel(patch),'patch_sha256':sha(patch),'exact_forward_inverse':True,'lane':lane}
  if k in critical:need(critical.pop(k)==x['before'],'reviewed exact changed critical '+k);reviewed[k]=x['before']
def add_sequential(paths,patch,lane,member_receipt):
 need(len(paths)==1 and set(paths)<=set(changes),'sequential exact existing reviewed lane')
 k,x=next(iter(paths.items()));prev=changes[k]
 need(k=='frontier_r351_six_keep_materials.gd' and prev['after']==x['before'] and sha(W/prev['from'])==x['before'] and sha(W/x['from'])==x['after'] and sha(P/k)==s[k]==prev['before'],'exact prior candidate and actual base sequence')
 intermediate=(W/prev['from']).read_bytes();final=(W/x['from']).read_bytes();base=(P/k).read_bytes()
 replay(patch,{k:intermediate},{k:final})
 # Combined patch is a deterministic exact base→final full byte transform,
 # with independent forward/inverse replay in addition to each constituent.
 dst=D/'frontier_r351_six_keep_materials.gd-combined.patch'
 ds=''.join(difflib.unified_diff(base.decode('utf-8').splitlines(keepends=True),final.decode('utf-8').splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k))
 need(ds and ds.endswith('\n'),'canonical combined source patch')
 dst.write_text(ds);replay(dst,{k:base},{k:final})
 changes[k]=dict(prev)|{'after':x['after'],'from':x['from'],'bytes':len(final),'patch':rel(dst),'patch_sha256':sha(dst),'exact_forward_inverse':True,'lane':prev['lane']+" + "+lane,'sequential_member_paths':[{'patch':prev['patch'],'patch_sha256':prev['patch_sha256'],'before':prev['before'],'after':prev['after']},{'patch':rel(patch),'patch_sha256':sha(patch),'before':x['before'],'after':x['after'],'receipt':member_receipt}]}
 pins[prev['patch']]=prev['patch_sha256'];pins[rel(patch)]=sha(patch);pins[rel(dst)]=sha(dst)
for cfg in extra['lanes']:
 receipt=W/cfg['receipt'];r=read(receipt,cfg['receipt_sha256'])
 need(cfg['source_only'] and cfg['base_actual_import_sha256'] in {sha(B/'actual-import-receipt.json'),sha(Q/'actual-import-receipt.json')},'exact reviewed lane prior provenance '+cfg['receipt'])
 if r['schema']=='vc-r359-six-original-slate-roof-source-only/1':
  need(r['source_only'] and r['exact_forward_inverse'] and r['R358_changed_files_disjoint'] and r['R358_candidate_receipt_sha256']==sha(U/'source-receipt.json') and r['base_actual_import_receipt_sha256']==sha(Q/'actual-import-receipt.json') and r['base_actual_source_ledger_sha256']==q['source_files_sha256'] and r['source_delta']==cfg['files'] and r['guard_pins']==cfg['guard_pins'] and r['new_genuine_original_maps']==[2048,2048,2048] and r['source_triangles']==94 and r['same_original_mesh_pose_query_fog_rules'] and not r['actual_export'] and not r['actual_import'] and not r['actual_runtime'] and not r['actual_raster'] and not r['new_imports'] and not r['new_source_uid'] and r['raw_receipt_sha256']==extra['raw_receipt']['sha256'] and sha(W/r['prior_actual_native_readback'])==r['prior_actual_native_readback_sha256'],'exact source-only current slate roof lane scope')
 elif r['schema']=='vc-r359-r218-native-ai-paid-repair/source-preparation-1':
  need(r['actual_base_import_receipt_sha256']==sha(Q/'actual-import-receipt.json') and r['r358_source_receipt_sha256']==sha(U/'source-receipt.json') and r['r358_exact_disjoint_path'] and r['previous_policy_byte_identical_except_renamed_entry'] and r['native_authority_guard_pins']==cfg['guard_pins'] and not r['actual_native_import'] and not r['actual_native_runtime'] and not r['actual_native_repair_order'] and not r['actual_native_repair_payment'] and not r['actual_visual'] and not r['release_or_remote_push'] and r['new_source_count']==r['new_uid_count']==0,'exact AI maintenance source-only lane scope')
  need(set(r['changed_source'])==set(cfg['files']) and all(r['changed_source'][k]['before']==cfg['files'][k]['before'] and r['changed_source'][k]['after']==cfg['files'][k]['after'] for k in cfg['files']),'exact AI source changed byte paths')
 elif r['schema']=='vc-r359-six-authored-spear-source-overlay/1':
  need(r['source_only'] and r['base_actual_R354_import_sha256']==sha(Q/'actual-import-receipt.json') and r['exact_R358_source_overlay_sha256']==sha(U/'source-receipt.json') and r['exact_R358_worker_provider_sha256']==s['frontier_r316_six_worker_wool.gd'] and r['changed_source']==cfg['files'] and r['source_guard_pins']==cfg['guard_pins'] and r['role_triangles']['total_distinct_original_2k_role_triangles']==4042 and r['role_triangles']['remaining_mixed_512_triangles']==1291 and not r['full_body_hd_claim'] and not r['changed_gameplay_authority'] and not r['actual_new_export'] and not r['actual_new_import'] and not r['actual_runtime'] and not r['actual_raster'] and not r['new_raw_assets'] and not r['new_source_paths'] and not r['new_uid'],'exact authored spear source-only lane scope')
  er=W/'vc-r354-split-native-only-export/export-receipt.json';ex=read(er,r['exact_actual_R354_export_receipt_sha256']);need(ex['actual_export'] and ex['pack_sha256']==r['exact_actual_R354_pack_sha256'],'exact prior actual original rigged spear pack');pins[rel(er)]=sha(er)
  for k,x in r['original_maps'].items():
   need(s[k]==x['sha256']==sha(P/k) and (P/k).stat().st_size==x['bytes'] and x['size']==[2048,2048],'exact reused native original spear map '+k)
   with Image.open(P/k) as im:need(im.size==(2048,2048),'true source original spear map '+k);im.verify()
 elif r['schema']=='vc-r360-six-two-early-authentic-depth-lit-groves-source/1':
  need(r['source_only'] and r['exact_forward_inverse'] and r['base_R358_candidate_sha256']==sha(U/'source-receipt.json') and r['base_actual_R354_import_sha256']==sha(Q/'actual-import-receipt.json') and r['base_R357_lane_sha256']==sha(W/'vc-r357-six-progressive-authored-woodland-prep/source-receipt.json') and r['source_delta']==cfg['files'] and r['guard_pins']==cfg['guard_pins'] and r['actual_prior_opening_authored_groves']==0 and r['actual_prior_later_authored_groves']==2 and r['actual_prior_later_total_triangles']==57080 and r['provisional_cap_before']==1 and r['provisional_cap_after']==2 and r['eventual_max_triangles_unchanged']==57080 and r['genuine_leaf_texture_reused_no_new_upload'] and r['unchanged_fog_stock_mesh_query_authority'] and not r['interim_is_final_quality'] and not r['actual_import'] and not r['actual_runtime'] and not r['actual_raster'] and not r['new_binary'] and not r['new_source_paths'] and not r['new_uid'],'exact authored early two-grove source-only lane scope')
  prior=W/r['actual_prior_R354_browser_receipt'];need(sha(prior)==r['actual_prior_R354_browser_receipt_sha256'] and all(sha(W/x['path'])==x['sha256'] and x['actual_prior_raster'] for x in r['actual_prior_screenshots'].values()),'exact actual earlier native grove evidence')
  # Actual witness contains raw pixels not a runtime claim for R360.
  pins[rel(prior)]=sha(prior)
 elif r['schema']=='vc-r359-six-native-batch-production/source-preparation-1':
  need(r['actual_base_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and r['actual_base_source_receipt_sha256']==sha(B/'source-receipt.json') and r['native_authority_guard_pins']==cfg['guard_pins'] and r['all_original_hud_functions_byte_equal_except_exact_new_reflow_and_receipt_hooks'] and not r['actual_native_button_raster'] and not r['actual_native_fee'] and not r['actual_native_import'] and not r['actual_native_queue_append'] and not r['actual_native_runtime'] and not r['actual_paid_batch_order'] and not r['release_or_remote_push'] and r['new_source_count']==r['new_uid_count']==0 and len(r['static_ranking_and_fee_examples'])==7 and all(x['static_only'] for x in r['static_ranking_and_fee_examples']),'exact new native paid batch production source-only lane scope')
  need(set(r['changed_source'])==set(cfg['files']) and all(r['changed_source'][k]['before']==cfg['files'][k]['before'] and r['changed_source'][k]['after']==cfg['files'][k]['after'] for k in cfg['files']),'exact batch production source path bytes')
 elif r['schema']=='vc-r360-six-keep-strict-authored-partition-source-fix/1':
  need(cfg['sequential_existing'] and r['source_only'] and r['base_actual_import_sha256']==sha(Q/'actual-import-receipt.json') and r['base_exact_prior_slate_source_receipt_sha256']==sha(W/'vc-r359-keep-original-slate-prep/source-receipt.json') and r['changed_source']==cfg['files'] and r['guard_pins']==cfg['guard_pins'] and r['actual_R354_wood_iron_HOLD_preserved'] and r['unchanged_R359_independent_slate_code'] and r['remaining_other_role_gates_unverified'] and not r['actual_export'] and not r['actual_import'] and not r['actual_raster'] and not r['actual_runtime_fixed_verified'] and not r['new_raw_paths'] and not r['new_source_paths'] and not r['new_uid'],'exact sequential actual R354 HOLD correction source only')
  need(len(r['original_author_glb_nodes'])==8 and sum(x[1] for x in r['original_author_glb_nodes'].values())==r['original_author_triangle_total']==15600 and r['R306_actual_verified_parts']=={'AuthenticGateArchTrim':984,'AuthenticInnerCopingLeft':574,'AuthenticInnerCopingRight':574} and sum(r['R306_actual_verified_parts'].values())==r['R306_added_total_triangles']==2132,'exact authentic original mesh and approved R306 partition scope')
  prior=W/r['actual_R354_runtime_receipt'];need(sha(prior)==r['actual_R354_runtime_receipt_sha256'],'exact actual original material HOLD evidence')
  pins[rel(prior)]=sha(prior)
 else:
  raise ValueError('HOLD unknown successor receipt schema '+r['schema'])
 # Explicit lane origin pins accepted only when each exact before byte equals the actual R358 ledger.
 patch=W/cfg['patch'];need(sha(patch)==cfg['patch_sha256'],'exact reviewed lane patch '+cfg['patch'])
 for k,x in cfg['files'].items():
  need((changes[k]['after'] if cfg.get('sequential_existing',False) and k in changes else s.get(k))==x['before'],'lane archived variant not current '+k)
  if cfg.get('base_r354_only',False):need(old354.get(k)==x['before'],'older exact source verified unchanged '+k)
 for k,v in cfg.get('import_guard_pins',{}).items():need(i[k]==sha(P/k)==v,'exact prior imported resource '+k)
 if cfg.get('sequential_existing',False):add_sequential(cfg['files'],patch,cfg['lane'],cfg['receipt'])
 else:add(cfg['files'],patch,cfg['lane'])
 pins[cfg['receipt']]=cfg['receipt_sha256']
 for k,v in cfg.get('guard_pins',{}).items():
  if cfg.get('sequential_existing',False) and k in cfg['files'] and v==cfg['files'][k]['before']:
   need(changes[k]['sequential_member_paths'][-1]['before']==v,'exact reviewed intermediate guard '+k)
   continue
  need(s[k]==v==sha(P/k),'exact current native guard '+k)
  if k in changes:need(changes[k]['before']==v,'explicit reviewed guard change '+k);reviewed[k]=v
  else:critical[k]=v
raw={}
if extra.get('raw_receipt'):
 rr=W/extra['raw_receipt']['path'];a=read(rr,extra['raw_receipt']['sha256'])
 need(a['schema']=='vc-r359-exact-original-2k-slate-raw/1' and a['no_upscale_or_derivative'] and not a['actual_import'] and not a['actual_runtime'] and not a['actual_raster'] and not a['native_import_entries'] and not a['uid_entries'],'exact original slate auxiliary raw receipt')
 prov='art/native-r80-paid-halls/SOURCE-MAPS.json';credit='art/native-r80-paid-halls/SOURCE-CREDITS.md'
 official=read(P/prov,s[prov]);need(sha(P/credit)==s[credit] and 'art/native-r80-paid-halls/*.bin' in (P/'export_presets.cfg').read_text(),'current native exact slate provenance and explicit export filter')
 critical.update({prov:s[prov],credit:s[credit]})
 expected={'art/native-r80-paid-halls/roof_slates_02_arm_2k.jpg.bin':'2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193','art/native-r80-paid-halls/roof_slates_02_nor_gl_2k.jpg.bin':'4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e'}
 need(set(a['raw_additions'])==set(expected) and a['actual_pair_bytes']==3707273 and sha(W/a['source_manifest'])==a['source_manifest_sha256'],'exact two native original raw bytes provenance')
 keep=(W/changes['frontier_r351_six_keep_materials.gd']['from']).read_text()
 for k,x in a['raw_additions'].items():
  src=W/x['source'];need(k not in s and k not in changes and not (P/k).exists() and immutable(k) and src.is_file() and not src.is_symlink() and src.stat().st_dev==P.stat().st_dev and stat.S_IMODE(src.stat().st_mode)==0o444 and sha(src)==expected[k]==x['sha256'] and src.stat().st_size==x['bytes'],'exact immutable source-only original slate auxiliary map '+k)
  with Image.open(src) as im:need(im.format=='JPEG' and im.size==(2048,2048) and list(im.size)==x['original_dimensions'],'true original JPEG pixel dimensions '+k);im.verify()
  role='normal' if '_nor_gl_' in k else 'arm';matches=[v for v in official['assets'] if v['band']=='roof' and v['role']==role]
  need(len(matches)==1 and matches[0]['officialSha256']==x['sha256'] and matches[0]['sourceDimensions']==[2048,2048] and matches[0]['source_url']==x['provider_source_url'] and matches[0]['license']==x['license']=='CC0 1.0','current exact native official source ledger '+role)
  need(Path(k).name in keep and x['sha256'] in keep and str(x['bytes']) in keep,'reviewed native roof actual pair guard '+k)
  raw[k]={'sha256':x['sha256'],'bytes':x['bytes'],'source_dimensions':x['original_dimensions'],'adapter_input':x['source'],'provider_source_url':x['provider_source_url'],'license':x['license'],'actual_staged':True}
  changes[k]={'before':None,'after':x['sha256'],'from':x['source'],'bytes':x['bytes'],'patch':None,'patch_sha256':None,'exact_forward_inverse':True,'lane':'actual original CC0 2048² slate auxiliary .bin; source only, no import/UID'}
 pins[rel(rr)]=sha(rr);pins[a['source_manifest']]=a['source_manifest_sha256']
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
new=sorted(set(target)-set(s));sidecars=sorted(k+'.uid' for k in new if k.endswith(('.gd','.gdshader')));newuid=sorted('res://'+k for k in new if k.endswith(('.gd','.gdshader')))
need(set(new)==set(raw)|{k[:-4] for k in sidecars} and all(target[k]==v for k,v in critical.items()) and not(set(changes)&set(critical)),'exact new code or approved raw only and critical ledger retained')
for name,value in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(name+'.json'),value)
for p in [U/'source-receipt.json',D/'compose.py',D/'materialize.py',D/'extra-lanes.json']:pins[rel(p)]=sha(p)
checks=sorted({k for k in changes if k.endswith('.gd')}|{'frontier_r121_native_match_router.gd','frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd','frontier_r62_duel_art_view.gd','frontier_team_match.gd','frontier_team_view.gd','frontier_v15_civic_crossroads_product_preview_view.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'})
shader_pins=dict(u['shader_export_exact_source_pins'])
for k in changes:
 if k.endswith('.gdshader'):shader_pins[k]=target[k]
r=dict(u);r.update({'schema':'vc-r359-r358-reviewed-product-source-only/1','base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':b['source_files_sha256'],'base_full_files_sha256':b['full_files_sha256'],'base_import_files_sha256':b['import_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'exact_base_uid_cache_sha256':b['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':b['actual_uid_semantic_map_sha256'],'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(sidecars),'expected_full_count':len(full)+len(sidecars),'expected_import_count':len(i),'expected_new_uid_cache_paths':newuid,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'new_source_paths':new,'new_source_sidecars':sidecars,'new_immutable_raw':raw,'new_imports':[],'required_direct_parser_checks':checks,'unchanged_critical_source_pins':critical,'reviewed_changed_old_critical_pins':reviewed,'shader_export_exact_source_pins':shader_pins,'explicit_new_raw_export_files':dict(u['explicit_new_raw_export_files'])|{k:x['sha256'] for k,x in raw.items()},'actual_new_uid_raw_bytes_not_known':bool(newuid),'actual_base_files_rehashed_exact':True,'source_only':True,'actual_materialization':False,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'public':False,'semantic_compatibility':'Exact R358 official actual source import and all 1201 existing semantic UID records retained. '+extra['semantic_compatibility']})
dump(D/'source-receipt.json',r)
copies=sum((P/k).stat().st_size for k in f if not immutable(k));guard=copies+sum(x['bytes'] for k,x in changes.items() if k not in raw)+97*1024*1024
print('R359_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),'post',r['expected_source_count'],r['expected_full_count'],len(checks),'future_clone_guard',guard,'current_free',shutil.disk_usage(W).free)
