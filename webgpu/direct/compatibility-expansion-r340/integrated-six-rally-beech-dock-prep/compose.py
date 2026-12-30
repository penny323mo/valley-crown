#!/usr/bin/env python3
"""Extend sealed R339 with exact independent R338 compact HUD on actual R336."""
from pathlib import Path
import hashlib,json,subprocess,re,tempfile
from materialize import uid_rows
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r336-integrated-private-source';P=B/'project';R=W/'vc-r339-integrated-six-rally-beech-depth-prep';Q=W/'vc-r338-r218-compact-battle-dock-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
b=read(B/'actual-import-receipt.json','09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8')
bs=read(B/'source-receipt.json','30a623054dee42424487ce180eb234ae7e3cf355b2dad6dd779f123a4d4a0212')
r=read(R/'source-receipt.json','843e96025243d955df7bf488df4a9c3424695c0d1f55166fc726c13b776ee159')
q=read(Q/'source-receipt.json','13aebdf3d0c9b7b31a1798eb727e7976bf5581a19254aff5a30fbced2da6369c')
need(b['actual_import_exit']==0 and b['source_receipt_sha256']==sha(B/'source-receipt.json') and r['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and b['no_import_rerun'] and b['shared_mutable_inode_count']==0 and not b['changed_imports'] and r['source_only'] and q['source_only'],'actual base and both source-only overlays')
s=read(B/'actual-source-files.json',b['source_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256'])
need(len(s)==2647 and len(i)==810 and len(f)==3549 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact base source/import/full closure')
ps=read(B/'pre-import-source-files.json',bs['source_files_sha256']);pf=read(B/'pre-import-full-files.json',bs['full_files_sha256'])
puid='frontier_r332_six_pine_alpha.gd.uid';need(s==ps|{puid:b['new_source_sidecars'][puid]} and set(b['new_source_sidecars'])=={puid} and sha(P/puid)==s[puid] and i==read(B/'pre-import-import-files.json',bs['import_files_sha256']),'actual prior pre/post source difference genuine single helper UID only')
meta={k:{'before':pf[k],'after':f[k]} for k in pf if pf[k]!=f[k]};need(meta==b['actual_metadata_only_changes'] and set(meta)=={'.godot/editor/filesystem_cache10','.godot/uid_cache.bin'} and set(f)==set(pf)|{puid},'actual prior pre/post full difference only genuine helper UID and exact editor metadata')
mp=B/'actual-uid-path-map-files.json';um=read(mp,b['actual_uid_semantic_map_sha256']);pm=read(B/'pre-import-uid-path-map-files.json','a363bcfaca9b9fa415a3512cb5046b922af58e8ccddd51234ab2defd5fc1bd80')
need(len(um)==1193 and um==pm|b['actual_new_uid_cache_rows'] and set(b['actual_new_uid_cache_rows'])=={'res://frontier_r332_six_pine_alpha.gd'} and b['actual_uid_added']==1 and b['actual_uid_removed']==b['actual_uid_changed']==0 and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==b['actual_post_uid_cache_sha256'],'old1193 actual UID path/ids exact')
rs=read(R/'expected-source-files.json',r['expected_source_files_sha256']);rf=read(R/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256']);ri=read(R/'expected-import-files.json',r['expected_import_files_sha256'])
need(ri==i and rs==s|{k:v['after'] for k,v in r['changed_source'].items()} and rf==f|{k:v['after'] for k,v in r['changed_source'].items()},'exact R339 lane ledger')
need(q['base_materialized_preimport_source_receipt_sha256']==sha(B/'source-receipt.json') and q['base_materialized_preimport_source_files_sha256']==bs['source_files_sha256'] and q['base_materialized_preimport_full_files_sha256']==bs['full_files_sha256'] and q['base_materialized_preimport_import_files_sha256']==bs['import_files_sha256'],'R338 dock preimport source exact rebase through verified actual prior helper UID metadata only')
ks={'frontier_r301_six_field_skin.gd','frontier_r301_six_native_hud.gd'}
need(set(q['forward_existing_source_changes'])==ks and len(r['changed_source'])==4 and not ks&set(r['changed_source']) and all(s[k]==v==sha(P/k) for k,v in q['critical_actual_pins'].items()),'disjoint exact four plus two actual pins')
def patch_exact(k,source,patch,want,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/reverse no fuzz/offset '+k)
changes=dict(r['changed_source'])
for k,v in changes.items():
 need(s.get(k)==v['before'] and sha(W/v['from'])==v['after'] and sha(W/v['patch'])==v['patch_sha256'],'exact R339 source '+k)
 old=(P/k).read_bytes() if v['before'] else b''
 if v['before']:need(sha(P/k)==v['before'],'exact prior existing '+k)
 else:need(not (P/k).exists(),'new previously absent '+k)
 new=(W/v['from']).read_bytes();d=(W/v['patch']).read_bytes();patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
for k in sorted(ks):
 v=q['forward_existing_source_changes'][k];src=Q/k;d=Q/(k+'.patch')
 need(s[k]==sha(P/k)==v['old'] and sha(src)==v['new'] and sha(d)==q['patches'][k] and q['inverse_existing_source_changes'][k]=={'old':v['new'],'new':v['old']},'exact R338 dock source and inverse pins '+k)
 old=(P/k).read_bytes();new=src.read_bytes();patch_exact(k,old,d.read_bytes(),new);patch_exact(k,new,d.read_bytes(),old,True)
 z=D/(k+'.patch');z.write_bytes(d.read_bytes());changes[k]={'before':v['old'],'after':v['new'],'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':'R338 compact native six command dock, actual original controls and measured safe fit'}
qs=read(Q/'expected-pre-import-source-files.json',q['expected_preimport_source_files_sha256']);qf=read(Q/'expected-pre-import-full-files.json',q['expected_preimport_full_files_sha256'])
need(qs==ps|{k:changes[k]['after'] for k in ks} and qf==pf|{k:changes[k]['after'] for k in ks},'exact R338 dock original preimport lane ledger')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2649 and len(full)==3551 and len(i)==810 and len(changes)==6,'exact six combined paths and no new raw/import changes')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
critical={k:s[k] for k in set(r['unchanged_critical_source_pins'])|set(q['critical_actual_pins']) if k not in changes}
need(all(target[k]==v==sha(P/k) for k,v in critical.items()),'all original critical native source pins exact')
need(all(target[k]==v for k,v in r['shader_export_exact_source_pins'].items()) and all(target[k]==v==sha(P/k) for k,v in r['explicit_new_raw_export_files'].items()),'all shader and original pine raw pins exact')
r.update({'schema':'vc-r340-r336-reviewed-rally-beech-depth-dock-source-only/1','base_r339_source_receipt_sha256':sha(R/'source-receipt.json'),'changed_source':changes,'source_component_receipt_pins':r['source_component_receipt_pins']|{str(p.relative_to(W)):sha(p) for p in [R/'source-receipt.json',Q/'source-receipt.json']},'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+2,'expected_import_count':len(i),'expected_full_count':len(full)+2,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'required_direct_parser_checks':sorted(set(r['required_direct_parser_checks'])|ks),'unchanged_critical_source_pins':critical,'actual_new_r340_uid_raw_bytes_not_known':True,'semantic_compatibility':r['semantic_compatibility']+' R338 separately compacts actual command dock only, preserving genuine native labels, original costs/icons/actions/pressed callbacks/disabled states, original measured CSS safe-fit planner, physical targets never below44CSS and no claimed new runtime fit. Current R330 prior actual approx16.4% viewport command panel, future R340 actual rectangle/target measurements and same-camera proof required. No changed paid rules, shader, native query or save, no fake action.'})
r.pop('actual_new_r339_uid_raw_bytes_not_known',None)
dump(D/'source-receipt.json',r);print('R340_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),len(r['required_direct_parser_checks']))
