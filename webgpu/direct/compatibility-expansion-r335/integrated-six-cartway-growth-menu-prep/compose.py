#!/usr/bin/env python3
"""Exact three disjoint source-only lanes R330/R331/R334 on actual R329."""
from pathlib import Path
import hashlib,json,subprocess,re,tempfile
from materialize import uid_rows
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r329-integrated-private-source';P=B/'project';R=W/'vc-r329-integrated-six-current-route-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00')
b=read(B/'source-receipt.json','6eecfb62cba0acbdc3b2964d72d3486f158af7a131ecd981dcbe10c4c7744bb8')
prev=read(R/'source-receipt.json','da6502ba09e89633026badbd355418f0abc406736f3f4ef720d75a0a0c3d17fc')
need(a['actual_import_exit']==0 and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json') and a['source_receipt_sha256']==sha(B/'source-receipt.json') and a['no_import_rerun'] and not a['changed_imports'] and not a['new_source_sidecars'] and a['shared_mutable_inode_count']==0 and a['actual_uid_path_to_id_map_exact'],'exact actual R329 base')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2643 and len(i)==810 and len(f)==3545 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact actual ledger split')
need(s==read(R/'expected-source-files.json',prev['expected_source_files_sha256']) and i==read(R/'expected-import-files.json',prev['expected_import_files_sha256']),'no prior source/import delta')
mp=B/'actual-uid-path-map-files.json';um=read(mp,a['actual_uid_semantic_map_sha256'])
need(len(um)==1192 and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==a['actual_post_uid_cache_sha256'],'exact base UID map and raw bytes')
q30=W/'vc-r330-r218-managed-farm-growth-prep';q31=W/'vc-r331-six-authored-cartway-prep';q34=W/'vc-r334-native-route-return-menu-prep'
r30=read(q30/'source-receipt.json','a23d1317c26c2417d09422da31cd489f2c2bd72fa6be5a774445289f4b7079ff')
r31=read(q31/'receipt.json','cad665a8eba291a9dd311b2140b8cc7df5c97914fd959a59e966f59941f09705')
r34=read(q34/'receipt.json','8a92cf35379bb86100e479eb165bcb8e3fc007a463c6e493b9a0289c619e9214')
need(r30['actual_base_import_receipt_sha256']==r31['actual_base_import_receipt_sha256']==r34['actual_r329_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and r30['source_only'] and r31['status']=='source_only_no_runtime' and r34['exact_forward_inverse'] and not r34['actual_runtime'],'three exact base lanes only')
need(r30['actual_base_source_files_sha256']==a['source_files_sha256'] and r30['actual_base_import_files_sha256']==a['import_files_sha256'] and r30['actual_base_full_files_sha256']==a['full_files_sha256'] and all(sha(P/k)==v for k,v in r30['critical_actual_source_pins'].items()),'R330 base and paid gate pins')
g='frontier_r135_parallel_growth.gd';m='frontier_v9_pocket_console_restore_base.gd';terrain={'frontier_r142_six_ground.gdshader','frontier_r142_six_ground_atlas.gd','frontier_r142_six_materials.gd'}
need(set(r30['forward_existing_source_changes'])=={g} and set(r31['source_delta'])==terrain and r34['path']=='rebuild/'+m and len({g,m}|terrain)==5,'exact disjoint changed paths')
need(sha(q30/'managed-farm-growth.patch')==r30['patch_sha256'] and sha(q31/'r331.patch')==r31['patch_sha256'] and sha(q34/'r334-forward.patch')==r34['forward_sha256'] and sha(q34/'r334-inverse.patch')==r34['inverse_sha256'],'all sealed patch pins')
def patch_exact(k,source,patch,want,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/inverse no fuzz/offset '+k)
changes={}
def add(k,src,d,oldsha,newsha,lane,inv=None):
 need(s[k]==sha(P/k)==oldsha and sha(src)==newsha,'exact actual lane source '+k)
 old=(P/k).read_bytes();new=src.read_bytes();patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
 if inv is not None:patch_exact(k,new,inv,old)
 z=D/(k+'.patch');z.write_bytes(d)
 changes[k]={'before':oldsha,'after':newsha,'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':lane}
v=r30['forward_existing_source_changes'][g];add(g,q30/g,(q30/'managed-farm-growth.patch').read_bytes(),v['old'],v['new'],'R330 actual managed paid-farm capacity accounting')
v=r34;add(m,q34/m,(q34/'r334-forward.patch').read_bytes(),v['before_sha256'],v['after_sha256'],'R334 exact typed native return menu', (q34/'r334-inverse.patch').read_bytes())
d31=(q31/'r331.patch').read_bytes();part=re.split(rb'(?m)(?=^--- a/)',d31);need(part[0]==b'' and len(part)==4,'exact combined cartway patch segments')
for d in part[1:]:
 k=d.splitlines()[0][6:].decode();v=r31['source_delta'][k];add(k,q31/'project'/k,d,v['base_sha256'],v['candidate_sha256'],'R331 exact current legal native cartway channels')
need(set(changes)=={g,m}|terrain,'five existing source only')
for Q,rs,rf,ks in [(q30,'expected-source-files.json','expected-full-files.json',{g}),(q31,'candidate-source-files.json','candidate-full-files.json',terrain)]:
 r=r30 if Q==q30 else r31
 s1=read(Q/rs,r['expected_source_files_sha256'] if Q==q30 else r['source_ledger_sha256']);f1=read(Q/rf,r['expected_full_files_sha256'] if Q==q30 else r['full_ledger_sha256'])
 need(s1==s|{k:changes[k]['after'] for k in ks} and f1==f|{k:changes[k]['after'] for k in ks},'exact lane ledger '+Q.name)
need(all(s[k]==v==sha(P/k) for k,v in r34['unchanged_source_pins'].items()),'R334 exact unaffected route and console callers')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2643 and len(full)==3545 and len(i)==810 and set(k for k in target if s[k]!=target[k])==set(changes),'closed exact combined source/import/full')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
critical={k:s[k] for k in set(prev['unchanged_critical_source_pins'])|set(prev['changed_source'])|set(r30['critical_actual_source_pins'])|set(r34['unchanged_source_pins']) if k not in changes}
need(all(s[k]==target[k]==v and sha(P/k)==v for k,v in critical.items()),'critical baseline native router/freshness/paid fees/source unchanged')
need('const SHADER_SHA="'+changes['frontier_r142_six_ground.gdshader']['after']+'"' in (q31/'project'/'frontier_r142_six_materials.gd').read_text(),'exact actual changed shader binding pin')
pins={str(p.relative_to(W)):sha(p) for p in [q30/'source-receipt.json',q31/'receipt.json',q34/'receipt.json']}
checks=sorted((set(changes)-{'frontier_r142_six_ground.gdshader'})|set(prev['required_direct_parser_checks'])|{'frontier_r46_parallel_fronts_ai.gd','frontier_r62_duel_art_view.gd'})
o={'schema':'vc-r335-r329-reviewed-cartway-growth-menu-source-only/1','final_sealed':True,'source_only':True,'public':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_export':False,'base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target),'expected_import_count':len(i),'expected_full_count':len(full),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':[],'new_immutable_raw':{},'new_source_sidecars':[],'new_imports':[],'required_direct_parser_checks':checks,'shader_source_requires_actual_import_and_raster':['frontier_r142_six_ground.gdshader'],'shader_export_exact_source_pins':{k:changes[k]['after'] for k in sorted(terrain)},'unchanged_critical_source_pins':critical,'exact_r218_raw_manifest':prev['exact_r218_raw_manifest'],'default_native_admitted':prev['default_native_admitted'],'default_private_web_admitted':prev['default_private_web_admitted'],'six_web_only_argument':prev['six_web_only_argument'],'r291_exact_source_dispatch_block_retained':True,'native_camera_mount_call_retained':True,'exact_base_uid_cache_sha256':a['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':sha(mp),'expected_unchanged_existing_uid_count':1192,'allow_only_actual_uid_row_order_serialization_change_and_editor_metadata':True,'actual_new_r335_uid_raw_bytes_not_known':True,'semantic_compatibility':'R330 counts actual qualifying paid estate crop workers toward food material slots only; no bank, cost, fee, native AI command, capacity, recruitment or saved wire modification; R331 only original R218 current-visible legally covered cartway/footpath masks, RG retained and existing original true 2K photos reused, no geometry or new source assets. R334 exact active native typed 2/4/6 original leave confirmation and correct shared-title return, no unsupported map/save unlock or fake buttons. Original R329 route current freshness publication, dispatch paid proof, placement and actual native authority unchanged. Old shader SHA not accepted for R335 export; exact updated shader/binder/atlas pins required and native raster behavior still not verified. Host cache lane excluded. Actual runtime and new paid/in-game art/UI behavior not yet proved.'}
dump(D/'source-receipt.json',o);print('R335_SOURCE_ONLY',sha(D/'source-receipt.json'),sorted(changes),len(target),len(i),len(full),len(checks))
