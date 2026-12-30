#!/usr/bin/env python3
"""Exact R284 closure plus two pinned disjoint lanes; optional separately sealed explicit paths."""
import hashlib,json,subprocess,sys,re
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r284-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
a=load(B/'actual-import-receipt.json','cb2953d6898bc795345234fade44e390999319f7be6b00de986743de52a07099')
b=load(B/'source-receipt.json','03a8b96d5ce776b0b7e0b9a277825f3e4d98f9b7b7d21f60ecff38d8f0884ef3')
prior=load(W/'vc-r284-integrated-private-six-web-prep/source-receipt.json','ba17b6dae273c372b43fe655e0e8d971e2f8df224e8c7a0e44cabc1089d5ed15')
need(a['actual_import_exit']==0 and a['changed_imports']=={} and a['shared_mutable_inode_count']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(W/'vc-r284-integrated-private-six-web-prep/source-receipt.json'),'actual R284 closure')
src=load(B/'actual-source-files.json',a['source_files_sha256']);imp=load(B/'actual-import-files.json',a['import_files_sha256']);full=load(B/'actual-full-files.json',a['full_files_sha256'])
need(len(src)==2626 and len(imp)==806 and len(full)==3522 and src=={k:v for k,v in full.items() if not k.startswith('.godot/')} and imp=={k:v for k,v in full.items() if k.startswith('.godot/imported/')},'actual R284 ledger closure')
need(src==load(W/'vc-r284-integrated-private-six-web-prep/expected-source-files.json',prior['expected_source_files_sha256']) and imp==load(W/'vc-r284-integrated-private-six-web-prep/expected-import-files.json',prior['expected_import_files_sha256']),'actual R284 expected source/import exact')
pins={'vc-r284-integrated-private-six-web-prep/source-receipt.json':sha(W/'vc-r284-integrated-private-six-web-prep/source-receipt.json')}
changes={}; lanes=[]; critical=dict(prior['unchanged_critical_source_pins'])
base_lane_specs=[
 {'name':'crown','receipt':'vc-r286-round-shoulder-coping-prep/source-receipt.json','sha256':'7e57318c1f5e19437a123fc9b7f61dfcddf88547a07d7b9b87295699b2dbfa05','paths':{'frontier_r78_native_detailed_keep.gd':{'candidate':'vc-r286-round-shoulder-coping-prep/frontier_r78_native_detailed_keep.gd','patch':'vc-r286-round-shoulder-coping-prep/frontier_r78_native_detailed_keep.gd.patch'}}},
 {'name':'authored-six-assault-routing','receipt':'vc-r284-six-authored-assault-routing-prep/source-receipt.json','sha256':'25b07f170136819faba591b4e2133491ac3d063017f856f459bf3b5b938443e5','paths':{'frontier_r46_parallel_fronts_ai.gd':{'candidate':'vc-r284-six-authored-assault-routing-prep/frontier_r46_parallel_fronts_ai.gd','patch':'vc-r284-six-authored-assault-routing-prep/frontier_r46_parallel_fronts_ai.gd.patch'}}}]
manifest=D/'additional-reviewed-lanes.json'
need(len(sys.argv) in [1,2],'compose.py [reviewed exact additional lanes manifest SHA]')
if len(sys.argv)==1:
 m=json.loads(manifest.read_text());need(m=={'schema':'vc-r287-additional-reviewed-lanes/1','lanes':[]},'nonempty lanes require exact reviewed manifest SHA')
else:m=load(manifest,sys.argv[1]);need(m.get('schema')=='vc-r287-additional-reviewed-lanes/1' and isinstance(m.get('lanes'),list),'sealed lane manifest schema')
def safe_file(s):
 q=W/s
 need(Path(s).is_relative_to('.') and not Path(s).is_absolute() and '..' not in Path(s).parts and q.is_file() and q.resolve().is_relative_to(W) and not q.is_symlink(),'safe explicit source file '+s)
 return q
for l in base_lane_specs+m['lanes']:
 need(set(l)=={'name','receipt','sha256','paths'} and l['name'] not in lanes and isinstance(l['paths'],dict) and len(l['paths'])>0,'explicit disjoint lane declaration')
 if l not in base_lane_specs:need(l['name'] in {'terrain','aim','reviewed-terrain-aim-merge'},'additional lanes must be explicitly named terrain or aim')
 receipt=safe_file(l['receipt']);r=load(receipt,l['sha256']);pins[l['receipt']]=l['sha256'];lanes.append(l['name'])
 need(r.get('public',r.get('actual_push')) is False and r.get('actual_import',r.get('new_import')) is False and r.get('actual_raster',r.get('actual_source_raster',False)) is False and r.get('actual_runtime',r.get('actual_source_runtime',False)) is False,'source-only private lane')
 need(r.get('base_actual_import_receipt_sha256',r.get('base_import_receipt_sha256',r.get('base_r284_import_receipt_sha256')))==sha(B/'actual-import-receipt.json'),'lane exact R284 base')
 for x in ['new_assets','new_source_assets','new_raw_bytes','new_source_sidecars','new_imports','new_immutable_raw']:
  if x in r:need(not r[x],'new assets, sidecars or imports forbidden '+x)
 if 'changed_source' in r: rr=r['changed_source']
 elif 'source_change' in r:
  z=r['source_change'];rr={z['path']:z}
 elif r['schema']=='vc-r289-six-compact-observation-source-only/1':
  need(l['name']=='aim' and l['sha256']=='249b829e8eebc695b9ae889b121d21bc23e6dafdf57f1369365d539f4dbdf915' and r['only_observer'] and r['exact_forward_inverse'],'exact reviewed aim lane')
  k=Path(r['path']).name;rr={k:{'before':r['original'],'after':r['candidate'],'patch_sha256':r['forward_sha256']}}
  inv=receipt.parent/'r289-inverse.patch';need(sha(inv)==r['inverse_sha256'] and subprocess.check_output(['patch','--silent','--fuzz=0','-o','-','-i',str(inv),str(W/l['paths'][k]['candidate'])])==(P/k).read_bytes(),'exact explicit inverse')
 elif r['schema']=='vc-r289-six-native-terrain-parity-source-only/1':
  need(l['name']=='terrain' and l['sha256']=='9d0bd3542d56dbc14bc6f3b3bb505a05a88f8b9da3b4c4d78a10cdab1fe341b1' and r['native_world_axial_authority_changed'] is False and r['exact_forward_inverse'],'exact reviewed terrain scope')
  raw=receipt.parent/'r289.patch';need(sha(raw)==r['patch_sha256'],'combined source patch pin')
  blocks=[]; current=[]
  for line in raw.read_bytes().splitlines(keepends=True):
   if line.startswith(b'--- a/') and current:blocks.append(b''.join(current));current=[]
   current.append(line)
  blocks.append(b''.join(current));need(len(blocks)==3 and b''.join(blocks)==raw.read_bytes(),'combined exact partition')
  rr={}
  for block in blocks:
   k=block.splitlines()[0].decode().removeprefix('--- a/');f=l['paths'][k];row=r['source_paths_changed'][k]
   need((W/f['patch']).read_bytes()==block,'exact partition bytes '+k)
   rr[k]={'before':row['base_sha256'],'after':row['candidate_sha256'],'patch_sha256':sha(W/f['patch'])}
  need(set(rr)==set(r['source_paths_changed']),'exact terrain changed set')
  for f in r['actual_source_assets']:
   need(src[f['path']]==sha(P/f['path'])==f['sha256'] and f['actual_decoded_size']==[2048,2048] and f['actual_encoding']=='JPEG','true original 2K terrain map '+f['path'])
 else:raise RuntimeError('HOLD unrecognized reviewed source lane schema')

 need(set(rr)==set(l['paths']),'every reviewed changed path must be explicitly declared')
 for k,f in l['paths'].items():
  need(k in src and k not in changes and k.endswith(('.gd','.gdshader')) and not k.startswith(('art/','ui/','.godot/')),'overlap or non-existing source path '+k+'; supply a separate reviewed exact disjoint merge')
  need(k not in {'frontier_r121_native_match_router.gd','frontier_r158_native_title_modes.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'},'route / exact six authority scope preserved '+k)
  need(set(f)=={'candidate','patch'},'explicit candidate and patch '+k)
  cand=safe_file(f['candidate']);patch=safe_file(f['patch']);row=rr[k]
  need(src[k]==full[k]==row['before']==sha(P/k) and sha(cand)==row['after'] and sha(patch)==row.get('patch_sha256',row.get('patch')),'before/after/patch pin '+k)
  need(subprocess.check_output(['patch','--silent','--fuzz=0','-o','-','-i',str(patch),str(P/k)])==cand.read_bytes(),'forward exact '+k)
  need(subprocess.check_output(['patch','--silent','--fuzz=0','-R','-o','-','-i',str(patch),str(cand)])==(P/k).read_bytes(),'inverse exact '+k)
  changes[k]={'before':row['before'],'after':row['after'],'bytes':cand.stat().st_size,'from':f['candidate'],'patch':f['patch'],'patch_sha256':sha(patch),'exact_forward_inverse':True,'lane':l['name']}
 critical.update(r.get('unchanged_critical_source_pins',{}))
need(len(changes)>=2 and {'frontier_r78_native_detailed_keep.gd','frontier_r46_parallel_fronts_ai.gd'}<=set(changes),'mandatory exact two lanes')
for k in changes:critical.pop(k,None)
for k,h in critical.items():need(src[k]==h,'critical exact unchanged '+k)
for k in ('candidate-layout-balanced-r218.json','export_presets.cfg','frontier_r121_native_match_router.gd','frontier_r158_native_title_modes.gd','frontier_r46_parallel_fronts_private.gd','frontier_r46_parallel_fronts_scope.gd','frontier_r46_parallel_fronts_slot_fence.gd','frontier_r46_parallel_fronts_view.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_team_match.gd','frontier_r178_native_meadow_understory.gd','frontier_r219_native_horse_detail.gd'):
 if k not in changes:critical[k]=src[k]
manifest_pin={'candidate-layout-balanced-r218.json':'8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf'}
need(manifest_pin==prior['exact_r218_raw_manifest'] and all(src[k]==sha(P/k)==h for k,h in manifest_pin.items()),'exact R218 raw manifest preserved')
need('candidate-layout-balanced-r218.json' in (P/'export_presets.cfg').read_text() and src['export_presets.cfg']==sha(P/'export_presets.cfg'),'exact inherited export preset')
target=src|{k:v['after'] for k,v in changes.items()};tf=full|{k:v['after'] for k,v in changes.items()}
need(set(target)==set(src) and set(tf)==set(full) and set(k for k in src if src[k]!=target[k])==set(changes),'closed source changes')
for n,rows in [('expected-source-files',target),('expected-import-files',imp),('expected-pre-import-full-files',tf)]:dump(D/(n+'.json'),rows)
checks=sorted({k for k in changes if k.endswith('.gd')}|{'frontier_r51_spacing_view.gd','frontier_r46_parallel_fronts_view.gd'})
r={'schema':'vc-r287-r284-reviewed-crown-six-routing-source-only/1','source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'expected_source_count':len(src),'expected_import_count':len(imp),'expected_full_count':len(tf),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_immutable_raw':{},'new_source_sidecars':[],'new_imports':[],'changed_source':changes,'source_component_receipt_pins':pins,'additional_reviewed_lanes_manifest_sha256':sha(manifest),'sealed_lane_names':lanes,'required_direct_parser_checks':checks,'shader_source_requires_actual_import_and_raster':sorted(k for k in changes if k.endswith('.gdshader')),'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':manifest_pin,'default_native_admitted':prior['default_native_admitted'],'default_private_web_admitted':prior['default_private_web_admitted'],'six_web_only_argument':prior['six_web_only_argument'],'optional_crown_argument':'--r286-round-shoulder-coping-private','scope':'Exact R284 actual source/import closure + authored six assault coordinates and genuine round tower modeled coping/deck. Optional explicitly reviewed disjoint source-only terrain and/or aim lanes. No new assets, UID/imports; preserve original R218 manifest and export inclusion and routing/fog authority; actual runtime and raster unproven.'}
dump(D/'source-receipt.json',r)
print('R287_SOURCE_ONLY',sha(D/'source-receipt.json'),'changed',sorted(changes),'counts',len(target),len(imp),len(tf))
