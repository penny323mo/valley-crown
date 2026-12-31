#!/usr/bin/env python3
"""Strict source-only R349 + R350 + additive R301 integration on sealed actual R346."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re
from materialize import scan,uid_rows
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r346-integrated-private-source'; P=B/'project'
U=W/'vc-r349-integrated-apron-beech-military-stop-prep'; O=W/'vc-r350-six-native-original-ore-prep'; H=W/'vc-r346-alternate-six-live-barracks-witness-prep'
def need(v,label):
 if not v:raise ValueError('HOLD '+label)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:need(sha(p)==h,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def rel(p):return str(p.relative_to(W))
def replay(patch,paths):
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td)
  for k,src in paths.items():
   if (P/k).exists():(root/k).write_bytes((P/k).read_bytes())
  for rev in (False,True):
   z=subprocess.run(['patch','--batch','--fuzz=0','-p1']+(['-R'] if rev else ['--forward'])+['-i',str(patch)],cwd=root,capture_output=True)
   need(z.returncode==0 and not re.search(rb'\b(?:offset|with fuzz)\b',z.stdout+z.stderr),'exact patch replay '+str(patch)+' '+str(z.stdout)+str(z.stderr))
   for k,src in paths.items():
    want=P/k if rev else src
    need((root/k).exists()==want.exists() and (not want.exists() or sha(root/k)==sha(want)),'full patch replay bytes '+k)
u=read(U/'source-receipt.json','5979e7a528fc3affbf050f874ccc73e25a67d30ba13795293f549972e60661d3')
b=read(B/'actual-import-receipt.json','7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415')
o=read(O/'source-receipt.json','52179eb2de9ade98eda5312513b7710e9076b35b69f6bb46c92c655a46a9f4d9')
h=read(H/'native-masonry-observer-receipt.json','c9096ff0735418befbaedfcc1cdea8005084fa3921740acbba003c78de60df3d')
need(u['final_sealed'] and u['source_only'] and not u['actual_materialization'] and not u['actual_runtime'] and u['actual_base_files_rehashed_exact'] and b['actual_import_exit']==0 and b['actual_uid_path_to_id_map_exact'] and b['actual_uid_records']==1198 and b['actual_uid_changed']==b['actual_uid_removed']==0 and b['actual_uid_added']==2 and not b['changed_imports'] and b['shared_mutable_inode_count']==0 and b['no_import_rerun'],'exact R349 source and R346 actual boundary')
need(u['base_actual_import_receipt_sha256']==o['exact_parent_import_receipt_sha256']==h['base_actual_import_sha256']==sha(B/'actual-import-receipt.json') and u['base_source_receipt_sha256']==h['base_source_sha256']==sha(B/'source-receipt.json'),'common R346 parent')
need(o['state']=='SOURCE_ONLY' and not o['actual_import'] and not o['actual_runtime'] and not h['actual_import'] and not h['actual_runtime'] and h['one_dict_field_additive_exact_reverse'] and h['current_exact_R346_accessor_exists_but_unpublished'] and not h['new_material_or_input_or_economy_code'],'additive observer and ore candidates source-only')
s=read(B/'actual-source-files.json',b['source_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256']);um=read(B/'actual-uid-path-map-files.json',b['actual_uid_semantic_map_sha256'])
need((len(s),len(i),len(f),len(um))==(2657,810,3559,1198) and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact actual R346 ledgers')
need(uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==b['actual_post_uid_cache_sha256'],'exact old 1198 UID semantic/raw')
# Independent complete base rehash: no copy of the parent project.
need(scan(P)==f,'unchanged actual R346 complete source cache')
us=read(U/'expected-source-files.json',u['expected_source_files_sha256']);uf=read(U/'expected-pre-import-full-files.json',u['expected_pre_import_full_files_sha256']);ui=read(U/'expected-import-files.json',u['expected_import_files_sha256'])
changes=dict(u['changed_source']); require=dict(u['unchanged_critical_source_pins']); reviewed=dict(u['reviewed_changed_old_critical_pins']); pins=dict(u['source_component_receipt_pins'])
need(len(changes)==6 and us==s|{k:v['after'] for k,v in changes.items()} and uf==f|{k:v['after'] for k,v in changes.items()} and ui==i,'R349 exact closed overlay')
for k,x in changes.items():
 need(s[k]==x['before']==sha(P/k) and sha(W/x['from'])==x['after'] and sha(W/x['patch'])==x['patch_sha256'] and x['exact_forward_inverse'],'reviewed R349 source '+k)
for k,h0 in pins.items():need(sha(W/k)==h0,'reviewed prior source receipt '+k)
# One shared READ-only R350 dependency is intentionally changed by R349 Stop.
# Check the only hunks in that source: native military command context, retract,
# refresh and routing. No ore resource/presentation/camera/placement method.
overlap=set(changes)&set(o['base_source_pins'])
need(overlap=={'frontier_team_view.gd'},'only shared base dependency is the R348 Stop view')
view_patch=(W/changes['frontier_team_view.gd']['patch']).read_text()
need('func r348_military_command_context()' in view_patch and 'func _r348_refresh_military_context()' in view_patch and 'func _r348_issue_military_stop()' in view_patch and 'action=="r348_military_stop"' in view_patch and view_patch.count('@@')==8,'exact four known Stop hunks')
need(not re.search(r'^[+-](?:.*\b(?:resource_views|visible_now|where|camera|stock_mask|stock_cover|realm_stock_photo|realm_stock_original)\b.*)$',view_patch,re.M) or all('visible_now(actor.pos)' in l for l in view_patch.splitlines() if l.startswith(('+','-')) and re.search(r'\b(?:resource_views|visible_now|where|camera|stock_mask|stock_cover|realm_stock_photo|realm_stock_original)\b',l)),'only existing native visible actor use in shared view diff')
for k,h0 in o['base_source_pins'].items():
 need(s[k]==sha(P/k)==h0,'R350 exact original base pin '+k)
 if k in changes:
  need(k in overlap and changes[k]['before']==h0,'reviewed inherited differing dependency')
  reviewed[k]=h0
 else:require[k]=h0
# Exact original assets already in the current source tree.
assets={}
for k,row in o['verified_existing_original_same_donor_maps'].items():
 path=row['source_path'].removeprefix('res://');need(s[path]==sha(P/path)==row['sha256'] and (P/path).stat().st_size==row['bytes'],'original publisher bytes '+k)
 assets[path]=row['sha256']
for _,row in o['verified_existing_512_maps'].items():
 path=row['exact_existing_extracted_path'];need(s[path]==sha(P/path)==row['embedded_and_extracted_sha256'],'old true source 512 '+path);assets[path]=s[path]
for label,h0 in [('model',o['source_model']['actual_glb_sha256']),('license',o['source_license_sha256']),('auth_receipt',o['source_auth_receipt_sha256'])]:
 paths=[k for k,v in s.items() if v==h0];need(paths,'existing pinned '+label)
 for path in paths:need(sha(P/path)==h0,'original source '+label);assets[path]=h0
require.update(assets)
op=O/'r350-six-original-ore.patch';hp=H/'native-masonry-observer.patch'
need(sha(op)==o['patch_sha256'] and sha(hp)==h['patch_sha256'],'sealed exact patches')
opths={k:O/k for k in o['candidate_pins']};hpths={h['native_filename']:H/h['native_filename']}
need(len(opths)==3 and set(opths).isdisjoint(changes) and set(hpths).isdisjoint(changes|opths),'four disjoint paths on R349 virtual candidate')
replay(op,opths);replay(hp,hpths)
def add(k,src,expected_before,expected_after,patch,lane):
 need(k not in changes and s.get(k)==us.get(k)==expected_before and (sha(P/k) if (P/k).exists() else None)==expected_before and sha(src)==expected_after,'exact R349 unchanged before and candidate after '+k)
 changes[k]={'before':expected_before,'after':expected_after,'from':rel(src),'bytes':src.stat().st_size,'patch':rel(patch),'patch_sha256':sha(patch),'exact_forward_inverse':True,'lane':lane}
 if k in require:
  need(require.pop(k)==expected_before,'retained prior critical pin moved to reviewed '+k);reviewed[k]=expected_before
for k,p in opths.items():add(k,p,s.get(k),o['candidate_pins'][k],op,'R350 exact original 2048 diffuse +1024 normal/ARM on current own native ore, unchanged native geometry/stock')
for k,p in hpths.items():add(k,p,h['before_sha256'],h['after_sha256'],hp,'R301 native current paid barracks masonry additive passive observer only')
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
new='frontier_r350_six_native_ore.gd';need(len(changes)==10 and len(target)==2658 and len(full)==3560 and set(target)-set(s)=={new} and all(target[k]==v for k,v in require.items()) and set(require).isdisjoint(changes),'closed candidate, six R349 + four disjoint paths, one new script')
for n,v in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),v)
for p in [U/'source-receipt.json',O/'source-receipt.json',H/'native-masonry-observer-receipt.json',D/'compose.py',D/'materialize.py']:pins[rel(p)]=sha(p)
checks=set(u['required_direct_parser_checks'])|{k for k in changes if k.endswith('.gd')}
v=dict(u);v.update({'schema':'vc-r351-r346-reviewed-apron-beech-stop-ore-observer-source-only/1','changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':2658,'expected_pre_import_full_count':3560,'expected_source_count':2659,'expected_full_count':3561,'expected_new_uid_cache_paths':['res://'+new],'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'new_source_paths':[new],'new_source_sidecars':[new+'.uid'],'required_direct_parser_checks':sorted(checks),'unchanged_critical_source_pins':require,'reviewed_changed_old_critical_pins':reviewed,'actual_new_uid_raw_bytes_not_known':True,'original_ore_assets_exact_rehash':assets,'r350_true_pixels':[2048,1024,1024],'r350_not_all_2k':True,'r349_r350_shared_read_dependency_reviewed':{'frontier_team_view.gd':changes['frontier_team_view.gd']['after'],'reason':'Only R348 native military Stop/control changes; no source ore method or field writes in the exact reviewed delta.'},'semantic_compatibility':u['semantic_compatibility']+' R350 switches only exact current visible own ore material, mixed true original 2048/1024/1024, unchanged geometry, native ownership/current sight/stock masks/query. R301 single passive current masonry receipt field, not a binding or raster claim. All 1198 existing UID path/IDs unchanged expected plus one new actual UID not synthesized. No actual parser, import, export, runtime, raster or phone claim.'})
dump(D/'source-receipt.json',v)
print('R351_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),'expected post',v['expected_source_count'],v['expected_full_count'],len(checks))
