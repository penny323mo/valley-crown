#!/usr/bin/env python3
"""Exact R353 dense grove on sealed R352, source-only no independent project."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,difflib
from materialize import scan,uid_rows
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r346-integrated-private-source'; P=B/'project'
U=W/'vc-r352-integrated-product-prep'; G=W/'vc-r353-six-authored-dense-grove-prep'; A=W/'vc-r346-six-live-house-roof-browser-proof'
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
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td);(root/k).write_bytes(old)
  for reverse in (False,True):
   q=subprocess.run(['patch','--batch','--fuzz=0','-p1']+(['-R'] if reverse else ['--forward'])+['-i',str(patch)],cwd=root,capture_output=True)
   need(q.returncode==0 and not re.search(rb'\b(?:offset|with fuzz)\b',q.stdout+q.stderr) and (root/k).read_bytes()==(old if reverse else new),'exact patch forward/inverse bytes '+str(patch))
u=read(U/'source-receipt.json','fa4ba7e8d44f55088c87ddd7a4e0e4514ed7ae73ceede44d5fc9be7a574d4f92')
b=read(B/'actual-import-receipt.json','7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415')
g=read(G/'source-receipt.json','689436b3311e6eb0e044e9011b79849a2f545314c77fda44a5fc9e29c45a5041')
geo=read(G/'geometry-result.json',g['geometry_result_sha256'])
need(u['schema']=='vc-r352-r346-reviewed-product-source-only/1' and u['final_sealed'] and u['source_only'] and not u['actual_import'] and not u['actual_runtime'] and g['state']=='SOURCE_ONLY' and not g['new_uid'] and not g['actual_runtime'] and not g['actual_raster'] and u['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'sealed source-only successor and actual R346 baseline')
s=read(B/'actual-source-files.json',u['base_source_files_sha256']);f=read(B/'actual-full-files.json',u['base_full_files_sha256']);i=read(B/'actual-import-files.json',u['base_import_files_sha256']);um=read(B/'actual-uid-path-map-files.json',u['exact_unchanged_uid_semantic_map_sha256'])
need(scan(P)==f and len(um)==1198 and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==u['exact_base_uid_cache_sha256'],'full exact actual R346 rehash and old 1198 UID')
us=read(U/'expected-source-files.json',u['expected_source_files_sha256']);uf=read(U/'expected-pre-import-full-files.json',u['expected_pre_import_full_files_sha256']);ui=read(U/'expected-import-files.json',u['expected_import_files_sha256'])
changes=dict(u['changed_source']);pins=dict(u['source_component_receipt_pins'])
need(len(changes)==12 and us==s|{k:v['after'] for k,v in changes.items()} and uf==f|{k:v['after'] for k,v in changes.items()} and ui==i,'closed exact virtual R352 successor')
for k,x in changes.items():
 need(s.get(k)==x['before'] and (sha(P/k) if (P/k).exists() else None)==x['before'] and sha(W/x['from'])==x['after'] and sha(W/x['patch'])==x['patch_sha256'] and x['exact_forward_inverse'],'prior exact path '+k)
for k,h in pins.items():need(sha(W/k)==h,'prior exact source recipe pins '+k)
k=g['file'];need(k=='frontier_r293_six_woodland.gd' and k in changes and changes[k]['after']==us[k]==g['before_sha256'],'R353 sequential exact R349/R352 woodland prior')
old=(P/k).read_bytes();prev=(W/changes[k]['from']).read_bytes();src=G/k;new=src.read_bytes();patch=G/'r353-dense-grove.patch'
need(sha(src)==g['after_sha256'] and len(new)==g['bytes'] and sha(patch)==g['patch_sha256'] and hashlib.sha256(prev).hexdigest()==g['before_sha256'],'exact sealed grove patch before/after')
replay(patch,prev,new)
p=D/(k+'.patch');p.write_text(''.join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),'a/'+k,'b/'+k)))
replay(p,old,new)
changes[k]={'before':s[k],'after':g['after_sha256'],'from':rel(src),'bytes':len(new),'patch':rel(p),'patch_sha256':sha(p),'exact_forward_inverse':True,'lane':'R348 mature authentic beech preserved as exact fallback, R353 5 genuine same-source trees per qualified native stock (3 fallback)'}
need(geo['actual_original_glb_sha256']==g['source_asset_sha256'] and geo['prior_trees']==3 and geo['candidate_trees']==5 and geo['prior_triangles_each_grove']==17124 and geo['candidate_triangles_each_grove']==28540 and geo['two_grove_cap_total_triangles']==57080 and geo['max_additional_triangles_two_groves']==22832 and len(geo['fit_rows'])==4 and all(x['minimum_outside_cell_separating_axis_m']>.04 and x['relative_growth_pct']>0 and x['minimum_transformed_trunk_bounds_center_spacing_m']>.45 for x in geo['fit_rows']),'exact original 4 geometry fits; no raster claim')
assets={k:h for k,h in s.items() if h==g['source_asset_sha256']}
need(assets and all(sha(P/k)==h for k,h in assets.items()),'exact original GLB in actual R346 source')
# The actual browser receipt was extended while the gameplay agent authored
# its source lane. Verify its original raw witnesses and actual native rows
# against the latest completed content, without locking a mutable capture
# as a source dependency.
ar=read(A/'receipt.json');rhash=sha(A/'receipt.json')
need(sha(A/'actual-next-six-opening-1280x720.png')==g['actual_R346_opening_raw_sha256'] and sha(A/'actual-next-six-house-paid-foundation-1280x720.png')==g['actual_R346_foundation_raw_sha256'],'exact actual source opening and foundation raw screenshots')
prior=ar['receipts']['actual_current_house_builder_progress']['n']['r293_native_woodland']
want=g['actual_R346_prior_native_groves']
need(prior['actual_source_mesh_sha256']==g['source_asset_sha256'] and [{x:t[x] for x in want[0]} for t in prior['actual_current_groves']]==want,'latest actual 3-tree native readback agrees source witness')
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
need(len(target)==2660 and len(full)==3562 and (set(target)-set(s))==set(u['new_source_paths']) and set(changes)==set(u['changed_source']) and all(target[k]==v for k,v in u['unchanged_critical_source_pins'].items()),'one existing woodland path replacement; exact other eleven paths and three expected future UIDs')
for name,value in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(name+'.json'),value)
for p in [U/'source-receipt.json',G/'source-receipt.json',G/'geometry-result.json',D/'compose.py',D/'materialize.py']:pins[rel(p)]=sha(p)
r=dict(u);r.update({'schema':'vc-r353-r346-reviewed-product-source-only/1','changed_source':changes,'source_component_receipt_pins':pins,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'dense_grove_original_asset_exact_rehash':assets,'dense_grove_prior_actual_receipt_at_agent_read':g['actual_R346_browser_receipt_sha256'],'dense_grove_native_rows_verified_against_completed_receipt_sha256':rhash,'dense_grove_exact_raw_opening_sha256':g['actual_R346_opening_raw_sha256'],'dense_grove_exact_raw_foundation_sha256':g['actual_R346_foundation_raw_sha256'],'dense_grove_three_to_five_source_only':True,'dense_grove_max_two_qualified_groves_triangles':57080,'dense_grove_max_extra_triangles':22832,'dense_grove_first_frame_claim':False,'dense_grove_optional_trunk_overlap_not_included':True,'semantic_compatibility':u['semantic_compatibility']+' R353 actual original beech mesh current full visible 19-cell fit guard, 5 genuine same-asset trees vs mature 3 then legacy3 fallback, no new asset/authority. Source geometry 4 exact fit results, two-grove cap 57,080 tris maximum (+22,832), genuine leaf2048 but mixed source normals and bark not full2K, no new screenshot. Prior raw actual R346 and native 3-tree rows re-confirmed at later receipt SHA; no claim this is R353 rendering.'})
dump(D/'source-receipt.json',r)
print('R353_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),'expected post',r['expected_source_count'],r['expected_full_count'],len(r['required_direct_parser_checks']))
