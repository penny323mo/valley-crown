#!/usr/bin/env python3
"""Exact independent R298/R299/R301 source-only overlay. No materialization."""
from pathlib import Path
import hashlib,json,difflib,subprocess,tempfile
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r294-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):
 need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','97874b234a436e5bd4def83e13eadc613378664ec658cd13fe32acae89bf673f');b=read(B/'source-receipt.json','4dcf075e67f47e901a9f8f67d866d0e2c9bcbe690121301ddf0e13dd719c1d57');prev=read(W/'vc-r294-integrated-six-dispatch-woodland-prep/source-receipt.json','84be1b54f5553c46cfacff1e90c4877c388a403756ec6be82cb08dd2c3151a90')
need(a['actual_import_exit']==0 and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(W/'vc-r294-integrated-six-dispatch-woodland-prep/source-receipt.json') and a['changed_imports']=={} and a['shared_mutable_inode_count']==0,'exact prior R294 actual closure')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2630 and len(i)==806 and len(f)==3526 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact prior ledgers')
ps=read(W/'vc-r294-integrated-six-dispatch-woodland-prep/expected-source-files.json',prev['expected_source_files_sha256'])
need(s==ps|a['new_source_sidecars'] and set(a['new_source_sidecars'])==set(prev['new_source_sidecars']) and all(sha(P/k)==v for k,v in a['new_source_sidecars'].items()) and i==read(W/'vc-r294-integrated-six-dispatch-woodland-prep/expected-import-files.json',prev['expected_import_files_sha256']),'actual old generated UID and imports retained')
R=W/'vc-r298-six-current-selected-readback-prep';F=W/'vc-r299-six-woodland-packed-source-auth-prep';H=W/'vc-r301-six-native-hud-prep'
r=read(R/'source-receipt.json','c6690932857c0dc6f459d697f22b95536af1222f1e8e94ae4ce75985835faea5');forest=read(F/'receipt.json','c9a5cf569d701b1018f08a3915d00274293b1519691a36344ec107476d78b439');hud=read(H/'receipt.json','2016afdacf46eab4bc19c589c1283815ace8d18196e313849f650f5f57b0ea68')
need(r['base_actual_r294_import_receipt_sha256']==forest['actual_r294_import_receipt_sha256']==hud['base_actual_r294_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'all exact actual base')
need(all(not x['actual_import'] and not x['actual_runtime'] and not x['actual_raster'] for x in (r,forest,hud)),'source-only lanes')
need(r['actual_native_selection_persisted'] and not r['native_authority_input_changed'] and forest['actual_raw_glb_packed'] is False and forest['actual_runtime_import_auth_not_yet_proven'] and forest['actual_native_raw_auth_preserved'] and not hud['actual_core_rules_or_input_handling_changed'],'exact reviewed scope, no actual movement or art claim')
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
 for q in rows:
  k=q.splitlines()[1].decode().removeprefix('+++ b/');need(k not in out,'overlap '+k);out[k]=q
 return out
changes={}
def add(k,p,patch,before,after,lane):
 need(k not in changes and s.get(k)==before and k.endswith('.gd'),'disjoint existing/new code path '+k)
 base=(P/k).read_bytes() if before is not None else b'';cand=p.read_bytes()
 need((h(base) if before is not None else None)==before and h(cand)==after,'exact source bytes '+k)
 need(patch_bytes(base,patch)==cand and patch_bytes(cand,patch,True)==base,'zero fuzz forward inverse '+k)
 q=D/(k+'.patch');q.write_bytes(patch)
 changes[k]={'before':before,'after':after,'bytes':len(cand),'from':str(p.relative_to(W)),'patch':str(q.relative_to(W)),'patch_sha256':sha(q),'exact_forward_inverse':True,'lane':lane}
row=r['source_change'];k=row['path']; rp=R/(k+'.patch');need(sha(rp)==row['patch_sha256'],'R298 patch exact');add(k,R/k,rp.read_bytes(),row['before'],row['after'],'R298 router readback')
k=Path(forest['source_path']).name;fp=F/'r299-forward.patch';finv=F/'r299-inverse.patch';need(sha(fp)==forest['forward_sha256'] and sha(finv)==forest['inverse_sha256'],'R299 both patch pins')
add(k,F/k,fp.read_bytes(),forest['before_sha256'],forest['after_sha256'],'R299 packed Woodland source authentication');need(patch_bytes((F/k).read_bytes(),finv.read_bytes())==(P/k).read_bytes(),'exact explicit R299 inverse')
for k,v in forest['actual_original_import_binary_hashes_equal_packed'].items():need(i[k]==sha(P/k)==v,'exact retained imported forest dependency '+k)
need(s[forest['original_authored_glb_path']]==sha(P/forest['original_authored_glb_path'])==forest['original_authored_glb_sha256'],'exact original native raw GLB')
manifest=hud['actual_source_files'];need(manifest==json.loads((H/'manifest.json').read_text()),'exact HUD manifest map')
raw=(H/'r301.patch').read_bytes();need(h(raw)==hud['source_patch_sha256'],'HUD exact patch')
bp=blocks(raw);need(set(bp)==set(manifest)=={'frontier_r46_parallel_fronts_view.gd','frontier_r301_six_native_hud.gd','frontier_r301_six_field_skin.gd'},'explicit HUD path set')
need(read(H/'candidate-source-files.json',hud['candidate_source_ledger_sha256'])==s|{k:v['candidate_sha256'] for k,v in manifest.items()} and read(H/'candidate-full-files.json',hud['candidate_full_ledger_sha256'])==f|{k:v['candidate_sha256'] for k,v in manifest.items()},'exact standalone HUD ledgers')
for k,v in manifest.items():add(k,H/'project'/k,bp[k],v['base_sha256'],v['candidate_sha256'],'R301 native HUD')
for row in hud['licensed_existing_portrait_assets']:
 k=row.get('path',row.get('source_credit_file'));need(s[k]==sha(P/k)==row['sha256'] and ('actual_decoded_pixels' not in row or row['actual_decoded_pixels']==[512,512]),'existing authentic portrait or source credit '+k)
for k,v in hud['unchanged_native_source_dependencies'].items():need(s[k]==sha(P/k)==v and k not in changes,'native HUD shared dependency unchanged '+k)
view='frontier_r46_parallel_fronts_view.gd';old=(P/view).read_text();new=(H/'project'/view).read_text()
def r291(t):return t[t.index('# R291: record actual native unhandled touch entry'):t.index('# Only explicit direct native scene test')]
need(r291(old)==r291(new) and new.count('func _unhandled_input(event:InputEvent):')==1,'exact R291 native dispatch block retained even with HUD')
need('r142_keep.r263_tick(self)' in old and 'r142_keep.r263_tick(self)' in new and 'r142_ground.bind(self)' in new and 'r293_woodland.refresh(self)' in new and 'r293_woodland.reset()' in new,'existing castle, terrain and woodland hooks preserved')
need(old.count('r86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)')==new.count('r86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)')==1,'exact source native camera mount call retained')
need(len(changes)==5,'exact five source paths')
newpaths=[k for k,x in changes.items() if x['before'] is None];uid=[k+'.uid' for k in newpaths];need(len(newpaths)==len(uid)==2 and all(k not in s for k in uid),'two new source and expected UIDs')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2632 and len(full)==3528 and set(k for k in target if s.get(k)!=target[k])==set(changes),'closed exact source-only delta')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source'])|set(hud['unchanged_native_source_dependencies'])|set(a['new_source_sidecars']) if k not in changes}
for k in ('frontier_r142_six_detailed_keep.gd','frontier_r296_six_forecourt.gdshader','frontier_r142_six_ground_atlas.gd','frontier_r142_six_ground.gdshader','frontier_r142_six_materials.gd','frontier_team_view.gd','frontier_team_match.gd','candidate-layout-balanced-r218.json','export_presets.cfg'):critical[k]=s[k]
need(all(s[k]==target[k]==v for k,v in critical.items()),'native critical source retained')
pins={str(p.relative_to(W)):sha(p) for p in [R/'source-receipt.json',F/'receipt.json',H/'receipt.json']}
o={'schema':'vc-r302-r294-reviewed-six-hud-selection-woodland-source-only/1','final_sealed':True,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'source_only':True,'public':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(uid),'expected_import_count':len(i),'expected_full_count':len(full)+len(uid),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':newpaths,'new_immutable_raw':{},'new_source_sidecars':uid,'new_imports':[],'required_direct_parser_checks':sorted(set(changes)|{'frontier_r51_spacing_view.gd'}),'shader_source_requires_actual_import_and_raster':[],'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'actual_prior_r297_native_spear_selection_persisted':True,'actual_new_movement_unverified':True,'native_camera_mount_call_retained':True,'actual_same_camera_projection_unverified':True,'scope':'Exact existing native R294 routes, three independent lanes R298 selected readback correction, R299 packed source scene/dependency authentication, R301 native HUD. Native model and original R291 dispatch code retained exactly, R296 real masonry/forecourt and R289 terrain unchanged. HUD may change layout/input-exclusion geometry, so subsequent before/after crop requires independently matched actual camera projection and scale; no actual runtime or visual claim.'}
dump(D/'source-receipt.json',o);print('R302_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full),'expected post',o['expected_source_count'],o['expected_full_count'])
