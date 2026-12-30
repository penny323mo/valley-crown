#!/usr/bin/env python3
"""Exact source-only independent R305/R306 presentation/context lanes."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r302-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):
 need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','34395ec61e4e4fcef038cfb1db6629d9796ee244345696f7940e667bc72b4840');b=read(B/'source-receipt.json','2252686b371ed7e6a6855f8ee8878de181109d87f3c09916007005b601b1b93b');prev=read(W/'vc-r302-integrated-six-hud-selection-woodland-prep/source-receipt.json','d8a0a0f2837f1f0aa233faf1dac179f05ef59c71eb286b0f19fa35d3eee42440')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(W/'vc-r302-integrated-six-hud-selection-woodland-prep/source-receipt.json') and a['changed_imports']=={} and a['shared_mutable_inode_count']==0,'exact prior R302 actual closure')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2634 and len(i)==806 and len(f)==3530 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact prior ledgers')
ps=read(W/'vc-r302-integrated-six-hud-selection-woodland-prep/expected-source-files.json',prev['expected_source_files_sha256'])
need(s==ps|a['new_source_sidecars'] and set(a['new_source_sidecars'])==set(prev['new_source_sidecars']) and all(sha(P/k)==v for k,v in a['new_source_sidecars'].items()) and i==read(W/'vc-r302-integrated-six-hud-selection-woodland-prep/expected-import-files.json',prev['expected_import_files_sha256']),'actual previous new UID and imports')
Q=W/'vc-r305-six-paid-construction-context-prep';T=W/'vc-r306-native-battlefield-title-prep';C=W/'vc-r306-six-authentic-fort-caps-prep'
q=read(Q/'receipt.json','ed02637bb689bf4d811114c19956151dce930f923c0159eac543a86179259a4f');t=read(T/'source-receipt.json','1d5b0b4310aea3fd08d3a63b08999654ff854b031b25118ff37a7d28a3beeb50');c=read(C/'receipt.json','0f2228279c9ec9f8344ef01315c6bbfe173a5a403b451b23b0eee0fad375f36f')
need(q['actual_r302_import_receipt_sha256']==t['base_actual_r302_import_receipt_sha256']==c['base_actual_r302_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'each exact R302 base')
need(all(not v['actual_runtime'] and not v['actual_raster'] for v in [q,t,c]) and not t['actual_import'] and not c['actual_import'] and not c['actual_web_export'] and not c['actual_push'],'source only lanes')
need(t['native_mode_start_and_admission_functions_byte_identical'] and t['native_mode_exact_button_and_callback_unchanged'] and t['unavailable_mode_is_noninteractive_panel_not_button'] and c['candidate_no_new_query_or_gameplay'] and c['actual_imported_query_envelope_and_sight_guard_required'],'source semantic guard, no actual claims')
def patch_bytes(base,patch,rev=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  x=Path(td)/'source';y=Path(td)/'patch';x.write_bytes(base);y.write_bytes(patch)
  return subprocess.check_output(['patch','--batch','--silent','--fuzz=0']+(['-R'] if rev else [])+['-o','-','-i',str(y),str(x)])
def blocks(raw):
 rows=[];cur=[]
 for line in raw.splitlines(keepends=True):
  if line.startswith(b'--- ') and cur:rows.append(b''.join(cur));cur=[]
  cur.append(line)
 rows.append(b''.join(cur));need(b''.join(rows)==raw,'exact partition')
 out={}
 for z in rows:
  k=z.splitlines()[1].decode().removeprefix('+++ b/');need(k not in out,'overlap '+k);out[k]=z
 return out
changes={}
def add(k,p,patch,before,after,lane):
 need(k not in changes and s.get(k)==before and k.endswith('.gd'),'disjoint existing/new source '+k)
 base=(P/k).read_bytes() if before is not None else b'';cand=p.read_bytes()
 need((h(base) if before is not None else None)==before and h(cand)==after,'exact source bytes '+k)
 need(patch_bytes(base,patch)==cand and patch_bytes(cand,patch,True)==base,'zero-fuzz forward inverse '+k)
 z=D/(k+'.patch');z.write_bytes(patch)
 changes[k]={'before':before,'after':after,'bytes':len(cand),'from':str(p.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':lane}
k=Path(q['path']).name;qp=Q/'r305-forward.patch';qi=Q/'r305-inverse.patch';need(sha(qp)==q['forward_sha256'] and sha(qi)==q['inverse_sha256'],'R305 exact patches');add(k,Q/k,qp.read_bytes(),q['before_sha256'],q['after_sha256'],'R305 exact six construction context')
need(patch_bytes((Q/k).read_bytes(),qi.read_bytes())==(P/k).read_bytes(),'R305 explicit inverse exact')
for k,v in q['unchanged_source_pins'].items():need(s[k]==sha(P/k)==v,'R305 original model and HUD source '+k)
need(set(t['changed_source'])=={'frontier_r122_cinematic_direct_title.gd','frontier_r158_native_title_modes.gd'},'explicit title source paths')
for k,v in t['changed_source'].items():
 p=T/(k+'.patch');need(sha(p)==v['patch_sha256'],'title patch pin '+k);add(k,T/k,p.read_bytes(),v['before'],v['after'],'R306 native title cards')
for k,v in t['original_art_asset_pins'].items():need(s[k]==sha(P/k)==v,'original native key art '+k)
for k,v in t['exact_static_map_preview_data'].items():need(s['candidate-layout-balanced-'+k+'.json']==sha(P/('candidate-layout-balanced-'+k+'.json'))==v['sha256'],'authored static map schematic '+k)
need(s['frontier_r121_native_match_router.gd']==sha(P/'frontier_r121_native_match_router.gd')==t['original_route_gate_source_sha256'] and s['frontier_r118_spacing_records_title.gd']==sha(P/'frontier_r118_spacing_records_title.gd')==t['original_save_route_source_sha256'],'exact existing router/record gate')
manifest=c['source_files'];need(manifest==json.loads((C/'manifest.json').read_text()) and set(manifest)=={'frontier_r142_six_detailed_keep.gd','frontier_r306_six_fort_caps.gd'},'exact cap paths')
raw=(C/'r306.patch').read_bytes();need(h(raw)==c['source_patch_sha256'],'exact combined cap patch')
bp=blocks(raw);need(set(bp)==set(manifest),'exact two cap patch partitions')
need(read(C/'candidate-source-files.json',c['candidate_source_ledger_sha256'])==s|{k:v['candidate_sha256'] for k,v in manifest.items()} and read(C/'candidate-full-files.json',c['candidate_full_ledger_sha256'])==f|{k:v['candidate_sha256'] for k,v in manifest.items()},'exact standalone cap candidate ledgers')
for k,v in manifest.items():add(k,C/'project'/k,bp[k],v['base_sha256'],v['candidate_sha256'],'R306 authentic six cap/gate')
for asset in [c['exact_source_donor'],c['exact_source_fort']]+c['source_original_2k_ashlar']:need(s[asset['path']]==sha(P/asset['path'])==asset['sha256'],'actual original cap donor/source '+asset['path'])
need(s['art/fort/modular_fort_01.bin']==sha(P/'art/fort/modular_fort_01.bin')==c['exact_source_fort']['external_bin_sha256'],'exact original modular fort BIN')
need(len(changes)==5,'five disjoint exact code paths')
new=[k for k,v in changes.items() if v['before'] is None];uid=[k+'.uid' for k in new];need(new==['frontier_r306_six_fort_caps.gd'] and all(k not in s for k in uid),'one new helper + expected UID only')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()};need(len(target)==2635 and len(full)==3531 and set(k for k in target if s.get(k)!=target[k])==set(changes),'closed exact delta')
for n,o in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),o)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source'])|set(a['new_source_sidecars'])|set(q['unchanged_source_pins']) if k not in changes}
for k in ('frontier_r46_parallel_fronts_view.gd','frontier_r301_six_field_skin.gd','frontier_r301_six_native_hud.gd','frontier_r293_six_woodland.gd','frontier_r296_six_forecourt.gdshader','frontier_r142_six_ground_atlas.gd','frontier_r142_six_ground.gdshader','frontier_r142_six_materials.gd','frontier_team_view.gd','frontier_team_match.gd','frontier_r121_native_match_router.gd','frontier_r118_spacing_records_title.gd','candidate-layout-balanced-r218.json','export_presets.cfg'):critical[k]=s[k]
need(all(s[k]==target[k]==v for k,v in critical.items()),'native critical source preserved')
pins={str(p.relative_to(W)):sha(p) for p in [Q/'receipt.json',T/'source-receipt.json',C/'receipt.json']}
o={'schema':'vc-r308-r302-reviewed-six-construction-title-caps-source-only/1','final_sealed':True,'source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(uid),'expected_import_count':len(i),'expected_full_count':len(full)+len(uid),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':new,'new_immutable_raw':{},'new_source_sidecars':uid,'new_imports':[],'required_direct_parser_checks':sorted(set(changes)|{'frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd','frontier_r121_native_match_router.gd'}),'shader_source_requires_actual_import_and_raster':[],'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'native_camera_mount_call_retained':True,'all_existing_r302_hud_woodland_ground_router_pins_retained':True,'semantic_compatibility':'R305 calls original ancestor point and card then annotates only exact six rejected/paid state; existing R46 native dispatch and R301 HUD source unchanged. R306 title layout only presentation with original buttons/router/save gates, unavailable mode noninteracting. R306 six authentic cap/gate visual attachments within old query envelope with actual guard required; R142 existing forecourt/dressed logic retained under source patch. No new query, authority, assets or standalone save codecs. Actual combined work/upload cost, native input/phone geometry, loaded mesh and raster unverified.'}
dump(D/'source-receipt.json',o);print('R308_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full),'expected post',o['expected_source_count'],o['expected_full_count'])
