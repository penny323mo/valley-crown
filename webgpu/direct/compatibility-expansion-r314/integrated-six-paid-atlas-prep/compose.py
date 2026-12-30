#!/usr/bin/env python3
"""Exact two disjoint reviewed R312/R313 source-only lanes."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,shutil
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r308-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(sha(p)==h,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','60b13b6bc0815a9a72f1819e944b3f71a26425b1e5c74c9da006f36a4d9dc6f0');b=read(B/'source-receipt.json','e772351b8367a475f6a51f026535fd391b3b9bfdfa693d1e8c5aab6c708b2857')
prior_dir=W/'vc-r308-integrated-six-construction-title-caps-prep';prev=read(prior_dir/'source-receipt.json','a00704070e62de6d63cc31dcef27416142caedb72d9cd3fc035d34668e86035a')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(prior_dir/'source-receipt.json') and not a['changed_imports'] and a['shared_mutable_inode_count']==0,'exact prior R308 actual closure')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2636 and len(i)==806 and len(f)==3532 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact prior ledgers')
ps=read(prior_dir/'expected-source-files.json',prev['expected_source_files_sha256'])
need(s==ps|a['new_source_sidecars'] and set(a['new_source_sidecars'])==set(prev['new_source_sidecars']) and all(sha(P/k)==v for k,v in a['new_source_sidecars'].items()) and i==read(prior_dir/'expected-import-files.json',prev['expected_import_files_sha256']),'actual previous UID and imports')
Q=W/'vc-r312-six-native-paid-dispatch-readback-prep';T=W/'vc-r313-six-title-atlas-auth-prep'
q=read(Q/'receipt.json','731659d92c46cedd7fd61133444cf96dd4781a2afcbc5593a4eeb08d92603762');t=read(T/'receipt.json','85afeac86a03422ef49d866d07c806cb7b7000015f52100274cce6c979d6e2b6')
need(q['actual_r308_import_receipt_sha256']==t['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and t['base_actual_source_receipt_sha256']==sha(B/'source-receipt.json') and q['exact_forward_inverse'] and t['exact_forward_inverse'],'each exact R308 base')
need(not any(q[k] for k in ['actual_export','actual_import','actual_parser','actual_public','actual_runtime','new_assets','new_source_sidecars']) and not any(t[k] for k in ['actual_import','actual_runtime','actual_browser','actual_raster','public','new_raw','new_imports','new_uid']),'source only lanes')
changes={}
def patch_exact(k,base,patch,expect,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/k;p.write_bytes(base)
  strip='-p2' if patch.read_bytes().startswith(b'--- a/rebuild/') else '-p1'
  x=subprocess.run(['patch','--batch','--fuzz=0',strip]+(['-R'] if reverse else [])+['-i',str(patch)],cwd=td,capture_output=True,text=True)
  need(x.returncode==0 and 'fuzz' not in x.stdout and 'offset' not in x.stdout and p.read_bytes()==expect,'exact forward/inverse no fuzz or offset '+k+' '+x.stdout+x.stderr)
def add(k,src,patch,before,after,lane,explicit_inverse=None):
 need(k not in changes and s[k]==before and sha(P/k)==before and sha(src)==after,'exact disjoint source '+k)
 base=(P/k).read_bytes();cand=src.read_bytes()
 patch_exact(k,base,patch,cand)
 patch_exact(k,cand,patch,base,True)
 if explicit_inverse is not None:patch_exact(k,cand,explicit_inverse,base)
 dest=D/(k+'.patch');shutil.copy2(patch,dest)
 changes[k]={'before':before,'after':after,'bytes':len(cand),'from':str(src.relative_to(W)),'patch':str(dest.relative_to(W)),'patch_sha256':sha(dest),'exact_forward_inverse':True,'lane':lane}
k=Path(q['path']).name;need(k=='frontier_r46_parallel_fronts_view.gd','exact R312 path')
qp=Q/'r312-forward.patch';qi=Q/'r312-inverse.patch';need(sha(qp)==q['forward_sha256'] and sha(qi)==q['inverse_sha256'],'R312 patches')
add(k,Q/k,qp,q['before_sha256'],q['after_sha256'],'R312 native paid observer',qi)
for k,v in q['unchanged_native_authority_sources'].items():need(s[k]==sha(P/k)==v,'exact authority source '+k)
need(set(t['changed_source'])=={'frontier_r158_native_title_modes.gd'},'exact R313 atlas path')
for k,v in t['changed_source'].items():
 tp=T/'r313.patch';need(sha(tp)==t['source_patch_sha256'],'R313 patch')
 add(k,T/k,tp,v['before'],v['after'],'R313 native atlas authentication')
for k,v in t['exact_original_layouts'].items():need(s[k]==sha(P/k)==v['sha256'],'exact native atlas source '+k)
need(len(changes)==2,'two disjoint exact source paths only')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2636 and len(full)==3532 and set(k for k in target if s.get(k)!=target[k])==set(changes),'closed exact delta')
for n,o in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),o)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source'])|set(a['new_source_sidecars'])|set(q['unchanged_native_authority_sources']) if k not in changes}
for k in ('frontier_r122_cinematic_direct_title.gd','frontier_r142_six_detailed_keep.gd','frontier_r306_six_fort_caps.gd','frontier_v9_pocket_console_restore_base.gd','frontier_r301_six_field_skin.gd','frontier_r301_six_native_hud.gd','frontier_r293_six_woodland.gd','frontier_r296_six_forecourt.gdshader','frontier_r142_six_ground_atlas.gd','frontier_r142_six_ground.gdshader','frontier_r142_six_materials.gd','frontier_team_view.gd','frontier_team_match.gd','frontier_r121_native_match_router.gd','frontier_r118_spacing_records_title.gd','candidate-layout-balanced-r218.json','export_presets.cfg'):critical[k]=s[k]
need(all(s[k]==target[k]==v and sha(P/k)==v for k,v in critical.items()),'critical source exact')
pins={str(p.relative_to(W)):sha(p) for p in [Q/'receipt.json',T/'receipt.json']}
o={'schema':'vc-r314-r308-reviewed-six-paid-atlas-source-only/1','final_sealed':True,'source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target),'expected_import_count':len(i),'expected_full_count':len(full),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':[],'new_immutable_raw':{},'new_source_sidecars':[],'new_imports':[],'required_direct_parser_checks':sorted(set(changes)|{'frontier_r122_cinematic_direct_title.gd','frontier_r121_native_match_router.gd','frontier_r51_spacing_view.gd','frontier_v9_pocket_console_restore_base.gd'}),'shader_source_requires_actual_import_and_raster':[],'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'native_camera_mount_call_retained':True,'all_existing_r308_context_title_caps_ground_router_pins_retained_except_reviewed_readback':True,'actual_R309_prior_title_hold_receipt_sha256':t['actual_r309_hold_receipt_sha256'],'semantic_compatibility':'R312 extends existing private six native R291 dispatch observation only, no payment function interception, cost or authority change. R313 exact original atlas integral validation and failure status only, original R306 title card callbacks unchanged. R308 original six construction context/caps/terrain/HUD and route preserved. No new assets/imports/UID or standalone save codecs; actual R303/R309 untouched. Actual title atlas authentication, paid placement and visible cap raster need real subsequent evidence.'}
dump(D/'source-receipt.json',o);print('R314_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full))
