#!/usr/bin/env python3
"""Exact three independent source-only R323/R325/R326 lanes."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r321-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20');b=read(B/'source-receipt.json','8836c69adcc54bb3a89d309d46a6b7767cff78edede7979d3eb96c81c10dfb2b')
R=W/'vc-r321-integrated-six-hk-worker-cap-prep';prev=read(R/'source-receipt.json','ae273e1d2c94f4b58cebe716d761775f14d2bd7ef9ff7d330391a5ee911527c0')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json') and not a['changed_imports'] and a['shared_mutable_inode_count']==0,'exact R321 actual base')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2643 and len(i)==810 and len(f)==3545 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact prior actual ledgers')
need(s==read(R/'expected-source-files.json',prev['expected_source_files_sha256'])|a['new_source_sidecars'] and i==read(R/'expected-import-files.json',prev['expected_import_files_sha256'])|a['new_imports'] and set(a['new_source_sidecars'])==set(prev['new_source_sidecars']) and set(a['new_imports'])==set(prev['new_imports']),'exact original prior font import/source sidecars')
T=W/'vc-r323-title-native-atlas-spacing-prep';A=W/'vc-r325-six-visible-art-admission-prep';H=W/'vc-r326-six-hud-idle-glyph-prep'
t=read(T/'receipt.json','241d67fad5bb10dcbafa1d5a59808c98478d20d12af3352a2c7bdfdece999ef9');u=read(A/'receipt.json','e56d96e69fce62c51d4873732b68c01144d1d67f2bb1ea83d9e9c53e37ea6891');v=read(H/'receipt.json','b529cd43591b5fa6bbbba67b47c63da58cba63552da77edbde52b4748b49b51b')
need(t['actual_base_import_receipt_sha256']==u['actual_base_import_sha256']==v['actual_base_import_sha256']==sha(B/'actual-import-receipt.json') and t['actual_base_source_receipt_sha256']==v['actual_base_source_sha256']==sha(B/'source-receipt.json'),'all exact same R321 base')
need(t['exact_forward_inverse'] and u['forward_inverse_exact'] and v['exact_forward_inverse'] and not any(t[k] for k in ['actual_import','actual_runtime','actual_browser','actual_raster','actual_push','new_assets','new_imports','new_uid']) and not any(v[k] for k in ['actual_import','actual_runtime','actual_browser','actual_raster','actual_push','new_assets','new_imports','new_uid']) and u['status']=='source_only_no_runtime','source-only lanes')
need(u['candidate_no_cap_or_worker_geometry_change'] and u['candidate_no_native_selection_query_economy_change'] and u['candidate_old_fallback_and_all_scope_binding_checks_unchanged'] and u['candidate_no_expensive_worker_job_during_active_touch_pending_command_pause_or_modal'] and t['preserved_exact_source_modeatlas_draw_and_authority_functions'] and t['minimum_touch_44_css_unchanged'] and v['actual_font_cmap_missing']=='閒' and v['actual_font_cmap_supported']==['待','命'],'explicit semantics')
changes={}
def patch_exact(k,base,patch,expect,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';q=Path(td)/'delta';p.write_bytes(base);q.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0','--verbose']+(['-R'] if reverse else [])+['-o','-','-i',str(q),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==expect and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact no fuzz/offset forward inverse '+k)
def add(k,src,patch,before,after,lane):
 need(k not in changes and s[k]==before==sha(P/k) and sha(src)==after,'disjoint exact existing source '+k)
 base=(P/k).read_bytes();cand=src.read_bytes();patch_exact(k,base,patch,cand);patch_exact(k,cand,patch,base,True)
 z=D/(k+'.patch');z.write_bytes(patch);changes[k]={'before':before,'after':after,'bytes':len(cand),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':lane}
for k,x in t['changed_source'].items():
 z=T/'r323.patch';need(sha(z)==t['source_patch_sha256'],'exact atlas patch');add(k,T/k,z.read_bytes(),x['before'],x['after'],'R323 real native title schematic recovery')
need(read(T/'candidate-source-files.json',t['candidate_source_ledger_sha256'])==s|{k:x['after'] for k,x in t['changed_source'].items()},'exact independent title ledger')
raw=(A/'r325.patch').read_bytes();need(h(raw)==u['patch_sha256'],'actual art patch')
blocks=[];cur=[]
for line in raw.splitlines(keepends=True):
 if line.startswith(b'--- ') and cur:blocks.append(b''.join(cur));cur=[]
 cur.append(line)
blocks.append(b''.join(cur));need(b''.join(blocks)==raw,'exact patch partitions')
parts={z.splitlines()[1].decode().removeprefix('+++ b/'):z for z in blocks};need(set(parts)==set(u['source_delta'])=={'frontier_r142_six_detailed_keep.gd','frontier_r316_six_worker_wool.gd'} and json.loads((A/'manifest.json').read_text())==u['source_delta'],'exact art source delta')
need(read(A/'candidate-source-files.json',u['source_ledger_sha256'])==s|{k:x['candidate_sha256'] for k,x in u['source_delta'].items()} and read(A/'candidate-full-files.json',u['full_ledger_sha256'])==f|{k:x['candidate_sha256'] for k,x in u['source_delta'].items()},'exact independent art ledgers')
for k,x in u['source_delta'].items():add(k,A/'project'/k,parts[k],x['base_sha256'],x['candidate_sha256'],'R325 bounded earlier art admission')
for k,x in v['changed_source'].items():
 z=H/'r326.patch';need(sha(z)==v['patch_sha256'],'exact supported idle glyph patch');add(k,H/k,z.read_bytes(),x['before'],x['after'],'R326 six native idle glyph supported')
need(set(changes)=={'frontier_r158_native_title_modes.gd','frontier_r142_six_detailed_keep.gd','frontier_r316_six_worker_wool.gd','frontier_r301_six_field_skin.gd'},'four disjoint existing scripts only')
target=s|{k:x['after'] for k,x in changes.items()};full=f|{k:x['after'] for k,x in changes.items()}
need(len(target)==2643 and len(full)==3545 and set(k for k in target if s.get(k)!=target[k])==set(changes),'closed exact delta')
for n,o in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),o)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source'])|set(a['new_source_sidecars']) if k not in changes}
for k in ['frontier_r46_parallel_fronts_view.gd','frontier_r122_cinematic_direct_title.gd','frontier_r306_six_fort_caps.gd','frontier_r301_six_native_hud.gd','frontier_r293_six_woodland.gd','frontier_r296_six_forecourt.gdshader','frontier_r142_six_ground_atlas.gd','frontier_r142_six_ground.gdshader','frontier_r142_six_materials.gd','frontier_team_view.gd','frontier_team_match.gd','frontier_r121_native_match_router.gd','frontier_r118_spacing_records_title.gd','frontier_v9_pocket_console_restore_base.gd','candidate-layout-balanced-r218.json','export_presets.cfg','ui/fonts/field_hk.otf','ui/fonts/field_display_hk.otf','ui/fonts/r316_title_body_hk_fallback.otf','ui/fonts/r316_title_display_hk_fallback.otf','ui/fonts/R316-TITLE-HK-FONT-CREDITS.md']:
 need(k not in changes,'exact critical untouched '+k);critical[k]=s[k]
need(all(s[k]==target[k]==x and sha(P/k)==x for k,x in critical.items()),'all critical exact')
pins={str(p.relative_to(W)):sha(p) for p in [T/'receipt.json',A/'receipt.json',H/'receipt.json']}
uid=sha(P/'.godot/uid_cache.bin');need(uid==f['.godot/uid_cache.bin']=='47806332f93a89b64afe8510cb596c5d8d05392d8237f0ccd1329823d5bad755','exact current UID cache')
o={'schema':'vc-r326-r321-reviewed-six-title-art-hud-source-only/1','final_sealed':True,'source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target),'expected_import_count':len(i),'expected_full_count':len(full),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':[],'new_immutable_raw':{},'new_source_sidecars':[],'new_imports':[],'required_direct_parser_checks':sorted(set(changes)|{'frontier_r122_cinematic_direct_title.gd','frontier_r121_native_match_router.gd','frontier_r301_six_native_hud.gd','frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd'}),'shader_source_requires_actual_import_and_raster':[],'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'native_camera_mount_call_retained':True,'exact_unchanged_uid_cache_sha256':uid,'all_existing_r321_native_event_paid_placement_font_and_geometry_preserved':True,'semantic_compatibility':'R323 recovers original native team/true authenticated static six diagrams with actual measured geometry, unchanged route/start/save; R325 only bounded earlier genuine 2K worker/cap art admission, no expensive worker jobs during active touch/pending/pause/modal, no geometry or native authority change; R326 replaces unsupported idle worker 閒 with actual supported single 待 glyph (待命), same numeric count and rail. No new assets/imports/UID, prior 810 imports exact. Actual R322 classifier mismatch preserved independent; future raster, native interaction, performance unverified.'}
dump(D/'source-receipt.json',o);print('R326_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full))
