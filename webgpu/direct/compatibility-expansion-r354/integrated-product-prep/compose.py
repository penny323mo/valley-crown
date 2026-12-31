#!/usr/bin/env python3
"""Exact R354 two original 2K timber aux raw assets on sealed R353. No materialization."""
from pathlib import Path
import hashlib,json,stat,re,shutil
from PIL import Image
from materialize import scan,uid_rows,immutable
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r346-integrated-private-source'; P=B/'project'
U=W/'vc-r353-integrated-product-prep'; A=W/'vc-r353-six-original-timber-aux-prep'; V=W/'vc-r351-six-keep-original-material-prep'
def need(v,label):
 if not v:raise ValueError('HOLD '+label)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:need(sha(p)==h,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def rel(p):return str(p.relative_to(W))
u=read(U/'source-receipt.json','3c665596d483ce3e19973535825f70729ed6ad546054114fb970d8c73516899f')
b=read(B/'actual-import-receipt.json','7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415')
a=read(A/'actual-raw-pair-receipt.json','dc46715442b3d4fdffbe5ce23ca0f023a07c82e1f9e798840f9279d6274ca16a')
v=read(V/'source-receipt.json',a['source_parent_receipt_sha256'])
need(u['final_sealed'] and u['source_only'] and not u['actual_import'] and not u['actual_runtime'] and u['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and a['binary_staging_only'] and a['source_files_verified'] and a['both_original_2048x2048'] and not a['actual_import'] and not a['actual_PCK'] and not a['actual_runtime'] and not a['new_import_entries'] and not a['new_uid_entries'],'exact R353 source and actual raw pair only')
s=read(B/'actual-source-files.json',u['base_source_files_sha256']);f=read(B/'actual-full-files.json',u['base_full_files_sha256']);i=read(B/'actual-import-files.json',u['base_import_files_sha256']);um=read(B/'actual-uid-path-map-files.json',u['exact_unchanged_uid_semantic_map_sha256'])
need(scan(P)==f and len(um)==1198 and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==u['exact_base_uid_cache_sha256'],'complete exact actual source/cache and existing UID rehash')
us=read(U/'expected-source-files.json',u['expected_source_files_sha256']);uf=read(U/'expected-pre-import-full-files.json',u['expected_pre_import_full_files_sha256']);ui=read(U/'expected-import-files.json',u['expected_import_files_sha256'])
changes=dict(u['changed_source']);pins=dict(u['source_component_receipt_pins']);critical=dict(u['unchanged_critical_source_pins'])
need(len(changes)==12 and us==s|{k:v['after'] for k,v in changes.items()} and uf==f|{k:v['after'] for k,v in changes.items()} and ui==i and not u['new_immutable_raw'],'exact closed virtual R353 source')
for k,x in changes.items():
 need(s.get(k)==x['before'] and (sha(P/k) if (P/k).exists() else None)==x['before'] and sha(W/x['from'])==x['after'] and sha(W/x['patch'])==x['patch_sha256'] and x['exact_forward_inverse'],'exact prior source path '+k)
for k,h in pins.items():need(sha(W/k)==h,'exact source receipt and prior recipe pin '+k)
raw=a['new_explicit_raw_export_entries'];old_absent=set(u['optional_original_keep_assets_absent'])
need(set(raw)==old_absent=={x['future_native_path'] for x in v['optional_future_unpacked_original_2k_wood_aux'].values()} and sum(x['bytes'] for x in raw.values())==a['actual_pair_bytes']==3662178,'same exact previously absent source pair')
presets=(P/'export_presets.cfg').read_text()
need('art/native-r80-paid-halls/*.bin' in presets and 'art/native-r80-paid-halls/SOURCE-MAPS.json' in presets and 'art/native-r80-paid-halls/SOURCE-CREDITS.md' in presets and sha(P/'export_presets.cfg')==s['export_presets.cfg']==us['export_presets.cfg'],'existing exact raw export include filter; no preset edit')
prov='art/native-r80-paid-halls/SOURCE-MAPS.json';credit='art/native-r80-paid-halls/SOURCE-CREDITS.md'
official=read(P/prov,s[prov]);need(sha(P/credit)==s[credit],'exact retained original license ledger')
critical.update({prov:s[prov],credit:s[credit]})
wood=(W/changes['frontier_r351_six_keep_materials.gd']['from']).read_text()
for k,row in raw.items():
 src=W/row['adapter_input'];need(k not in s and k not in us and not (P/k).exists() and row['actual_staged'] and immutable(k) and src.is_file() and not src.is_symlink() and src.stat().st_dev==P.stat().st_dev and stat.S_IMODE(src.stat().st_mode)==0o444 and sha(src)==row['sha256'] and src.stat().st_size==row['bytes'],'exact immutable original staged bytes '+k)
 with Image.open(src) as im:need(im.format=='JPEG' and im.size==tuple(row['source_dimensions'])==(2048,2048),'actual source JPEG pixel dimensions '+k);im.verify()
 role='normal' if '_nor_gl_' in k else 'arm'
 rows=[x for x in official['assets'] if x['band']=='timber' and x['role']==role]
 need(len(rows)==1 and rows[0]['derived'] and rows[0]['officialSha256']==row['sha256'] and rows[0]['sourceDimensions']==[2048,2048] and rows[0]['source_url']==row['provider_source_url'] and rows[0]['license']==row['license']=='CC0 1.0','existing exact original publisher provenance '+role)
 need(Path(k).name in wood and row['sha256'] in wood and str(row['bytes']) in wood and 'FULL_WOOD_AUX' in wood and 'if n!=a:return false' in wood and 'if n and a:' in wood,'existing exact paired native original guard '+role)
 changes[k]={'before':None,'after':row['sha256'],'from':row['adapter_input'],'bytes':row['bytes'],'patch':None,'patch_sha256':None,'exact_forward_inverse':True,'lane':'original CC0 2048² timber auxiliary map; immutable raw .bin packed explicitly, no Godot import or UID'}
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
new=sorted(set(target)-set(s));sidecars=[k+'.uid' for k in new if k.endswith(('.gd','.gdshader'))];newuid=['res://'+k for k in new if k.endswith(('.gd','.gdshader'))]
need(len(changes)==14 and len(target)==2662 and len(full)==3564 and set(new)==set(u['new_source_paths'])|set(raw) and set(sidecars)==set(u['new_source_sidecars']) and set(newuid)==set(u['expected_new_uid_cache_paths']) and len(newuid)==3 and all(target[k]==v for k,v in critical.items()),'exact two raw additions, all twelve code paths unchanged, no binary UID')
for name,value in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(name+'.json'),value)
for p in [U/'source-receipt.json',A/'actual-raw-pair-receipt.json',D/'compose.py',D/'materialize.py']:pins[rel(p)]=sha(p)
r=dict(u);r.update({'schema':'vc-r354-r346-reviewed-product-source-only/1','changed_source':changes,'source_component_receipt_pins':pins,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(sidecars),'expected_full_count':len(full)+len(sidecars),'new_source_paths':new,'new_source_sidecars':sidecars,'expected_new_uid_cache_paths':newuid,'new_immutable_raw':raw,'explicit_new_raw_export_files':dict(u['explicit_new_raw_export_files'])|{k:x['sha256'] for k,x in raw.items()},'unchanged_critical_source_pins':critical,'optional_original_keep_assets_absent':[],'prior_absent_original_keep_assets_now_staged':sorted(raw),'actual_original_timber_aux_raw_pair_staged':True,'actual_original_timber_aux_raw_pair_bytes':3662178,'keep_candidate_all_three_original_timber_maps_now_available_for_future_pack':True,'actual_timber_aux_packed':False,'actual_keep_native_original_pair_bound':False,'semantic_compatibility':u['semantic_compatibility']+' R354 stages two actual original 2048² Poly Haven normal and ARM JPEG .bin maps (3,662,178B), existing exact source publisher provenance and no resizing; unchanged R351 paired guard can use them only after actual export admits both. Existing export include filter already covers new exact names. No new .import or UID from raw files, no pack/runtime/native binding/raster claim.'})
dump(D/'source-receipt.json',r)
# compute fresh exact independent clone threshold without copying source.
copies=sum((P/k).stat().st_size for k in f if not immutable(k));guard=copies+sum(x['bytes'] for k,x in changes.items() if k not in raw)+97*1024*1024
print('R354_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),'expected post',r['expected_source_count'],r['expected_full_count'],len(r['required_direct_parser_checks']),'fresh_clone_minimum_guard',guard,'current_free',shutil.disk_usage(W).free)
