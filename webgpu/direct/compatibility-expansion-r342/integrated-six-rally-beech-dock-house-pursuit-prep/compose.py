#!/usr/bin/env python3
"""Exact source-only composition of reviewed R340 + R341 house and native pursuit, optional exact additive HUD diagnostic rebase. No Godot execution."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,re,difflib,sys
from materialize import uid_rows
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r336-integrated-private-source';P=B/'project';R=W/'vc-r340-integrated-six-rally-beech-dock-prep';A=W/'vc-r341-six-paid-house-thatch-prep';G=W/'vc-r341-six-current-visible-unit-pursuit-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,x=None):
 if x:need(sha(p)==x,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def path_bytes(p):return p.read_bytes() if p.is_file() else b''
def patch_exact(k,source,patch,want,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/reverse no fuzz/offset '+k)
def make_patch(k,old,new,existing):
 return ''.join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),'a/'+k if existing else '/dev/null','b/'+k)).encode()
b=read(B/'actual-import-receipt.json','09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8')
bs=read(B/'source-receipt.json','30a623054dee42424487ce180eb234ae7e3cf355b2dad6dd779f123a4d4a0212')
r=read(R/'source-receipt.json','8529f89b0823fc633a4647c3a741aabf4831192b15cea472a0ff53a1bbac2979')
a=read(A/'source-receipt.json','22c87e9edbce645ab4c786c9094add04a8db9fc0c5dad08d3c207e9a885fc1b8')
g=read(G/'source-receipt.json','df32823ff4fbdcf79d0c61bf88cb8aa966896f6e3b52a3c95a4eaf12dc079b7d')
need(b['actual_import_exit']==0 and b['source_receipt_sha256']==sha(B/'source-receipt.json') and b['no_import_rerun'] and b['shared_mutable_inode_count']==0 and not b['changed_imports'] and r['source_only'] and r['final_sealed'] and g['source_only'] and not a['actual_parser_import_export_runtime'],'actual base and three source-only lanes')
need(r['base_actual_import_receipt_sha256']==a['base_actual_import_receipt_sha256']==g['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json'),'same actual R336')
s=read(B/'actual-source-files.json',b['source_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256'])
need(len(s)==2647 and len(i)==810 and len(f)==3549 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact base source/import/full closure')
need(a['base_source_ledger_sha256']==g['base_actual_source_files_sha256']==b['source_files_sha256'] and a['base_full_ledger_sha256']==g['base_actual_full_files_sha256']==b['full_files_sha256'] and g['base_actual_import_files_sha256']==b['import_files_sha256'],'exact three lane base ledgers')
um=read(B/'actual-uid-path-map-files.json',b['actual_uid_semantic_map_sha256']);need(len(um)==1193 and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==b['actual_post_uid_cache_sha256'],'actual 1193 UID path/id map and raw cache exact')
changes=dict(r['changed_source'])
need(len(changes)==6 and read(R/'expected-source-files.json',r['expected_source_files_sha256'])==s|{k:v['after'] for k,v in changes.items()} and read(R/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256'])==f|{k:v['after'] for k,v in changes.items()} and read(R/'expected-import-files.json',r['expected_import_files_sha256'])==i,'exact R340 lane ledger')
for k,v in changes.items():
 need(s.get(k)==v['before'] and sha(W/v['from'])==v['after'] and sha(W/v['patch'])==v['patch_sha256'],'exact R340 source '+k)
 old=path_bytes(P/k);new=(W/v['from']).read_bytes();d=(W/v['patch']).read_bytes()
 need((v['before'] is None and not (P/k).exists()) or sha(P/k)==v['before'],'actual original '+k)
 patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
# Independently verify all prior R340 component receipts remain byte-exact.
need(all(sha(W/k)==v for k,v in r['source_component_receipt_pins'].items()),'R340 lane component receipts unchanged')
ar={v['path']:v for v in a['changed_paths']}; gr=g['forward_existing_source_changes']
need(set(ar)=={'frontier_r341_six_house_thatch.gd','frontier_v15_civic_crossroads_product_preview_view.gd'} and set(gr)=={'frontier_v45_civic_parallel_fronts_match_candidate.gd'} and not(set(ar)&set(gr) or set(ar)&set(changes) or set(gr)&set(changes)),'three additional independently disjoint paths')
need(sha(A/'r341.patch')==a['source_patch_sha256'] and sha(A/'r341-inverse.patch')==a['source_inverse_patch_sha256'],'roof exact lane forward/inverse')
need(sha(G/'r341-forward.patch')==g['source_patch_sha256'] and sha(G/'r341-inverse.patch')==g['inverse_patch_sha256'],'pursuit exact lane forward/inverse')
for k,v in sorted(ar.items()):
 src=A/'project'/k;old=path_bytes(P/k);new=src.read_bytes()
 need(s.get(k)==v['prior_sha256'] and sha(src)==v['candidate_sha256'] and len(new)==v['candidate_bytes'],'exact roof source '+k)
 need((v['prior_sha256'] is None and not (P/k).exists()) or sha(P/k)==v['prior_sha256'],'actual roof prior '+k)
 d=make_patch(k,old,new,v['prior_sha256'] is not None);patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
 z=D/(k+'.patch');z.write_bytes(d)
 changes[k]={'before':v['prior_sha256'],'after':v['candidate_sha256'],'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':'R341 exact own completed visible six photographic thatch roof'}
k=next(iter(gr));v=gr[k];src=G/'project'/k;old=(P/k).read_bytes();new=src.read_bytes()
need(s[k]==sha(P/k)==v['old'] and sha(src)==v['new'] and g['inverse_existing_source_changes'][k]=={'old':v['new'],'new':v['old']},'pursuit exact source and inverse pins')
d=(G/'r341-forward.patch').read_bytes();patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
z=D/(k+'.patch');z.write_bytes(d)
changes[k]={'before':v['old'],'after':v['new'],'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':'R341 exact current-visible native six unit pursuit'}
need(read(A/'candidate-source-files.json',a['candidate_source_ledger_sha256'])==s|{k:changes[k]['after'] for k in ar} and read(A/'candidate-full-files.json',a['candidate_full_ledger_sha256'])==f|{k:changes[k]['after'] for k in ar},'roof lane full/source exact')
need(read(G/'expected-source-files.json',g['expected_preimport_source_files_sha256'])==s|{k:changes[k]['after'] for k in gr} and read(G/'expected-full-files.json',g['expected_preimport_full_files_sha256'])==f|{k:changes[k]['after'] for k in gr},'pursuit lane full/source exact')
# Verify original real roof scene, all 3 original payloads, credits and source provenance are retained exactly.
roof_originals={'art/settlement/realm-warden-tevy-paid-house-private512-r94-draw.scn':a['exact_house_scene_sha256'],'art/native-r110-thatch/SOURCE-CREDITS.md':a['source_credits_sha256'],'art/native-r110-thatch/SOURCE-RECEIPT.json':a['source_receipt_sha256']}
roof_originals.update({x['asset']:x['sha256'] for x in a['source_assets']})
need(all(s[k]==v==sha(P/k) for k,v in roof_originals.items()),'genuine original roof assets and license pins exact')
critical={k:s[k] for k in set(r['unchanged_critical_source_pins'])|set(g['actual_base_source_and_critical_pins'])|set(roof_originals)|{'frontier_r82_native_architecture.gd','frontier_realm_warden_house_art.gd','frontier_stronghold_town_art.gd','frontier_v15_civic_crossroads_product_preview_view.gd'} if k not in changes}
need(all(s[k]==v==sha(P/k) for k,v in critical.items()),'all unchanged critical gameplay/asset source pins exact')
# Optional additional source discussed separately; no guessed merge.
diag_receipt=None
roof_readback=None
if len(sys.argv)>1:
 need(len(sys.argv)==3,'usage: compose.py [exact diagnostic lane directory exact receipt SHA]')
 X=Path(sys.argv[1]).resolve();need(X.is_relative_to(W),'exact local lane only');diag_receipt=read(X/'native-observer-source-receipt.json',sys.argv[2])
 k='frontier_r301_six_native_hud.gd'
 need(diag_receipt['schema']=='vc-r341-six-native-hud-worker-shortcut-observer-prep/1' and diag_receipt['source_only'] and diag_receipt['pending_R340_overlay_sha256']==sha(R/'source-receipt.json') and diag_receipt['base_actual_R336_import_sha256']==sha(B/'actual-import-receipt.json'),'exact R340 diagnostic rebase')
 need(diag_receipt['actual_callback_snapshot_observation_only'] and diag_receipt['actual_worker_button_original_signal_connection_unchanged'] and diag_receipt['native_cargo0_gate_unchanged'] and diag_receipt['native_satellite_loaded_build_rejection_unchanged'] and not diag_receipt['actual_import'] and not diag_receipt['actual_runtime'] and not diag_receipt['actual_worker_shortcut_pressed_in_R341'] and diag_receipt['actual_new_uid_expected']==0,'strict diagnostic-only source scope')
 need(all(s[n]==h==sha(P/n) for n,h in diag_receipt['native_source_pins'].items()),'original exact native diagnostic source pins')
 v=diag_receipt['alternative_patch_variants']['exact-r340-compact-rebase'];src=X/v['new_path'];mid=(W/changes[k]['from']).read_bytes();new=src.read_bytes();dp=X/v['patch_path']
 need(v['exact_forward_inverse'] and W/v['base_path']==W/changes[k]['from'] and v['base_sha256']==changes[k]['after'] and sha(src)==v['new_sha256'] and sha(dp)==v['patch_sha256'],'exact additive diagnostic after R340')
 # Verify exact additive scope independently: remove the one observer
 # function plus its comment header and the one dictionary return key,
 # which must round-trip down to the exact R340 source bytes.
 text=new.decode();marker='# R341 additive readback of the existing native pressed-only worker\n';a0=text.index(marker);a1=text.index('func receipt(v)->Dictionary:',a0)
 need(text.count(marker)==1 and text[a0:a1].count('func ')==1 and 'func _r341_worker_shortcut_observation(v)->Dictionary:' in text[a0:a1],'only one additive observer')
 body=text[a0:a1];need(all(y not in body for y in ['.connect(','.disconnect(','_select_current_worker(','.emit(','.pressed.emit','set_process','set_global_position','_pay(']),'no altered signal, call, pay, selection or layout code')
 reduced=(text[:a0]+text[a1:]).replace('"r341_native_worker_shortcut":_r341_worker_shortcut_observation(v),','',1).encode()
 need(reduced==mid,'stripping observer+one receipt key must reproduce exact R340 source')
 d=dp.read_bytes();patch_exact(k,mid,d,new);patch_exact(k,new,d,mid,True)
 # Second exact independent additive readback, specifically guarded by
 # the already-reviewed R341 V15 roof accessor. One dictionary key only.
 roof_readback=read(X/'roof-readback-source-receipt.json','9e157f8f2e439d608248c467ab26a6516754ba0a82445f215bd144bbe9341cfc')
 need(roof_readback['schema']=='vc-r341-current-house-roof-readback-additive-over-hud-observer/1' and roof_readback['source_only'] and roof_readback['actual_current_only_readback_no_new_order_or_layout'] and roof_readback['actual_no_new_uid'] and not roof_readback['actual_runtime'] and not roof_readback['actual_raster'] and roof_readback['exact_forward_inverse'],'roof accessor read-only actual scope')
 need(roof_readback['exact_prior_native_observer_receipt_sha256']==sha(X/'native-observer-source-receipt.json') and roof_readback['base_r340_observer_source_sha256']==sha(src) and roof_readback['exact_roof_lane_source_receipt_sha256']==sha(A/'source-receipt.json') and roof_readback['exact_roof_accessor_source_sha256']==changes['frontier_v15_civic_crossroads_product_preview_view.gd']['after'],'exact intermediate and actual candidate accessor pin')
 rsrc=X/roof_readback['path'];rpatch=X/'roof-readback-additive-over-r340-observer.patch';rnew=rsrc.read_bytes()
 need(sha(rsrc)==roof_readback['candidate_source_sha256'] and sha(rpatch)==roof_readback['patch_sha256'],'final chained roof readback source/patch')
 added=b'"r341_native_house_thatch":v.r341_house_thatch_receipt() if v.has_method("r341_house_thatch_receipt") else {},'
 need(rnew.count(added)==1 and rnew.replace(added,b'',1)==new,'stripping one guarded roof readback key reproduces exact observer bytes')
 d=rpatch.read_bytes();patch_exact(k,new,d,rnew);patch_exact(k,rnew,d,new,True)
 src=rsrc;new=rnew
 old=(P/k).read_bytes();d=make_patch(k,old,new,True);patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
 z=D/(k+'.patch');z.write_bytes(d);changes[k]={'before':s[k],'after':sha(src),'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':'R338 compact dock then exact R341 diagnostic and guarded roof receipt chain'}
 critical.update({n:h for n,h in diag_receipt['native_source_pins'].items() if n not in changes})
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
new_paths=sorted(k for k,v in changes.items() if v['before'] is None)
need(len(changes)==9 and len(target)==2650 and len(full)==3552 and len(i)==810 and len(new_paths)==3,'exact 9 paths, 3 new code files, no imported caches/assets')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
need(all(target[k]==v for k,v in r['shader_export_exact_source_pins'].items()) and all(target[k]==v==sha(P/k) for k,v in r['explicit_new_raw_export_files'].items()),'old shader and original pine raw pins exact')
pins={**r['source_component_receipt_pins'],**{str(p.relative_to(W)):sha(p) for p in [R/'source-receipt.json',A/'source-receipt.json',G/'source-receipt.json']}}
if diag_receipt:pins[str((X/'native-observer-source-receipt.json').relative_to(W))]=sha(X/'native-observer-source-receipt.json')
if roof_readback:pins[str((X/'roof-readback-source-receipt.json').relative_to(W))]=sha(X/'roof-readback-source-receipt.json')
r.update({'schema':'vc-r342-r336-reviewed-rally-beech-dock-house-pursuit-source-only/1','base_r340_source_receipt_sha256':sha(R/'source-receipt.json'),'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+len(new_paths),'expected_import_count':len(i),'expected_full_count':len(full)+len(new_paths),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':new_paths,'new_source_sidecars':[k+'.uid' for k in new_paths],'expected_new_uid_cache_paths':['res://'+k for k in new_paths],'required_direct_parser_checks':sorted(set(r['required_direct_parser_checks'])|set(ar)|set(gr)),'unchanged_critical_source_pins':critical,'actual_new_r342_uid_raw_bytes_not_known':True,'r341_roof_original_asset_pins':roof_originals,'r341_native_pursuit_source_only':True,'r341_hud_diagnostic_rebased':diag_receipt is not None,'r341_roof_readback_exact_guarded_single_key_rebased':roof_readback is not None,'semantic_compatibility':r['semantic_compatibility']+' R341 house only original 284-triangle current own completed six Warden roof role gains exact licensed original2048 diffuse/normal/ARM, original UV/geometry/query/pose/shadow unchanged, optional deferred, no other routes. R341 exact native current-visible unit pursuit only, current visibly legal target/goal/traversable prefix; invalid pursuit stops through inherited native idle/clear; actual damage/cooldown/death/signals/AI/fees preserved and no hidden target tracking. No native runtime or raster proof yet.'})
r.pop('actual_new_r340_uid_raw_bytes_not_known',None)
dump(D/'source-receipt.json',r);print('R342_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),len(r['required_direct_parser_checks']))
