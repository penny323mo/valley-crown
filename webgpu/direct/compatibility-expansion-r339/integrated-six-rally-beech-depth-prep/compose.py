#!/usr/bin/env python3
"""Combine exact R337 genuine rally and R338 beech depth on actual imported R336."""
from pathlib import Path
import hashlib,json,subprocess,re,tempfile
from materialize import uid_rows
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r336-integrated-private-source';P=B/'project';R=W/'vc-r336-integrated-six-cartway-pine-growth-menu-prep';A=W/'vc-r337-r218-native-direct-rally-prep';C=W/'vc-r338-six-authored-beech-depth-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
b=read(B/'actual-import-receipt.json','09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8')
bs=read(B/'source-receipt.json','30a623054dee42424487ce180eb234ae7e3cf355b2dad6dd779f123a4d4a0212')
r=read(R/'source-receipt.json','bf7abdea125aefc68ccad73d0e7f4e639765b3e85f0a5fbfe45acb8e2afae822')
a=read(A/'source-receipt.json','ddd1c125782fa9c1aad47f6f71f08207d8b7cc2ed7e6cf96fcfeb6a0539d6605')
c=read(C/'receipt.json','ec482c9a3268aef8285dfa43a522885a35624c678774a6573e94b6f8c7e8bebe')
need(b['actual_import_exit']==0 and b['source_receipt_sha256']==sha(B/'source-receipt.json') and bs['candidate_overlay_receipt_sha256']==b['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json') and b['no_import_rerun'] and not b['changed_imports'] and b['shared_mutable_inode_count']==0,'exact actual imported R336')
s=read(B/'actual-source-files.json',b['source_files_sha256']);i=read(B/'actual-import-files.json',b['import_files_sha256']);f=read(B/'actual-full-files.json',b['full_files_sha256'])
need(len(s)==2647 and len(i)==810 and len(f)==3549 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact actual source/import/full ledger')
pre=read(B/'pre-import-source-files.json',r['expected_source_files_sha256']);pre_full=read(B/'pre-import-full-files.json',r['expected_pre_import_full_files_sha256'])
puid='frontier_r332_six_pine_alpha.gd.uid';need(s==pre|{puid:b['new_source_sidecars'][puid]} and set(b['new_source_sidecars'])=={puid} and s[puid]==sha(P/puid) and i==read(R/'expected-import-files.json',r['expected_import_files_sha256']),'actual sole prior helper UID sidecar and exact old imports')
meta={k:{'before':pre_full[k],'after':f[k]} for k in pre_full if pre_full[k]!=f[k]};need(meta==b['actual_metadata_only_changes'] and set(meta)=={'.godot/editor/filesystem_cache10','.godot/uid_cache.bin'} and set(f)==set(pre_full)|{puid},'actual prior metadata only and one helper sidecar')
mp=B/'actual-uid-path-map-files.json';um=read(mp,b['actual_uid_semantic_map_sha256']);oldmap=read(B/'pre-import-uid-path-map-files.json',r['exact_unchanged_uid_semantic_map_sha256'])
need(len(um)==1193 and um==oldmap|b['actual_new_uid_cache_rows'] and len(oldmap)==1192 and b['actual_uid_added']==1 and b['actual_uid_removed']==b['actual_uid_changed']==0 and set(b['actual_new_uid_cache_rows'])=={'res://frontier_r332_six_pine_alpha.gd'} and uid_rows((P/'.godot/uid_cache.bin').read_bytes())==um and sha(P/'.godot/uid_cache.bin')==f['.godot/uid_cache.bin']==b['actual_post_uid_cache_sha256'],'actual 1193 genuine UID path→ID rows')
g='frontier_r46_parallel_fronts_view.gd';wood='frontier_r293_six_woodland.gd';helper='frontier_r338_six_beech_depth.gd';shader='frontier_r338_beech_crown.gdshader'
need(a['base_materialized_preimport_source_receipt_sha256']==sha(B/'source-receipt.json') and a['base_materialized_preimport_source_files_sha256']==r['expected_source_files_sha256'] and a['base_materialized_preimport_full_files_sha256']==r['expected_pre_import_full_files_sha256'] and a['base_materialized_preimport_import_files_sha256']==r['expected_import_files_sha256'] and a['source_only'] and c['actual_base_import_sha256']==sha(B/'actual-import-receipt.json') and c['status']=='source_only_no_runtime','R337 exact preimport rebased only through actual metadata+UID, R338 exact imported base')
need(set(a['forward_existing_source_changes'])=={g} and set(c['source_delta'])=={wood,helper,shader} and all(s[k]==v==sha(P/k) for k,v in a['critical_exact_source_pins'].items()) and not set(a['forward_existing_source_changes'])&set(c['source_delta']),'exact disjoint source paths and original critical native fees/dispatch/geometry')
need(sha(A/'r337-direct-rally.patch')==a['source_patch_sha256'] and sha(C/'r338.patch')==c['patch_sha256'],'exact source patch pins')
def patch_exact(k,source,patch,want,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/reverse no fuzz/offset '+k)
changes={}
def add(k,src,d,oldsha,newsha,lane):
 need(s.get(k)==oldsha and sha(src)==newsha,'exact current lane source '+k)
 old=(P/k).read_bytes() if oldsha else b''
 if oldsha:need(sha(P/k)==oldsha,'actual old '+k)
 else:need(not (P/k).exists(),'new source existed '+k)
 new=src.read_bytes();patch_exact(k,old,d,new);patch_exact(k,new,d,old,True)
 z=D/(k+'.patch');z.write_bytes(d)
 changes[k]={'before':oldsha,'after':newsha,'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':lane}
v=a['forward_existing_source_changes'][g];add(g,A/g,(A/'r337-direct-rally.patch').read_bytes(),v['old'],v['new'],'R337 genuine native direct production rally no-target native path')
parts=re.split(rb'(?m)(?=^--- )',(C/'r338.patch').read_bytes());need(parts[0]==b'' and len(parts)==4,'exact R338 three textual segments')
for part in parts[1:]:
 k=part.splitlines()[1][6:].decode();v=c['source_delta'][k];add(k,C/'project'/k,part,v['base_sha256'],v['candidate_sha256'],'R338 authored beech actual source material depth')
need(set(changes)=={g,wood,helper,shader},'exact combined four source paths')
asrc=read(A/'expected-pre-import-source-files.json',a['expected_preimport_source_files_sha256']);afull=read(A/'expected-pre-import-full-files.json',a['expected_preimport_full_files_sha256'])
csrc=read(C/'candidate-source-files.json',c['source_ledger_sha256']);cfull=read(C/'candidate-full-files.json',c['full_ledger_sha256'])
need(asrc==pre|{g:changes[g]['after']} and afull==pre_full|{g:changes[g]['after']} and csrc==s|{k:changes[k]['after'] for k in [wood,helper,shader]} and cfull==f|{k:changes[k]['after'] for k in [wood,helper,shader]},'exact independent lane ledgers')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2649 and len(full)==3551 and len(i)==810,'exact two new source paths, no raw/import change')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
critical={k:s[k] for k in set(r['unchanged_critical_source_pins'])|set(r['changed_source'])|set(a['critical_exact_source_pins']) if k not in changes}
need(all(target[k]==v==sha(P/k) for k,v in critical.items()),'all current old critical sources')
shader_pins=r['shader_export_exact_source_pins']|{shader:target[shader],helper:target[helper]}
need(all(target[k]==v for k,v in shader_pins.items()) and 'const SHADER_SHA="'+target[shader]+'"' in (C/'project'/helper).read_text(),'exact old cartway and new beech shader and binder locks')
pins={str(p.relative_to(W)):sha(p) for p in [R/'source-receipt.json',A/'source-receipt.json',C/'receipt.json']}
r.update({'schema':'vc-r339-r336-reviewed-rally-beech-depth-source-only/1','base':str(P),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_files_sha256':b['source_files_sha256'],'base_import_files_sha256':b['import_files_sha256'],'base_full_files_sha256':b['full_files_sha256'],'changed_source':changes,'source_component_receipt_pins':pins,'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+2,'expected_import_count':len(i),'expected_full_count':len(full)+2,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':sorted([helper,shader]),'new_immutable_raw':{},'new_source_sidecars':sorted([helper+'.uid',shader+'.uid']),'new_imports':[],'expected_new_uid_cache_paths':sorted(['res://'+helper,'res://'+shader]),'required_direct_parser_checks':sorted(set(r['required_direct_parser_checks'])|{helper}),'shader_source_requires_actual_import_and_raster':sorted(set(r['shader_source_requires_actual_import_and_raster'])|{shader}),'shader_export_exact_source_pins':shader_pins,'unchanged_critical_source_pins':critical,'exact_base_uid_cache_sha256':b['actual_post_uid_cache_sha256'],'exact_unchanged_uid_semantic_map_sha256':sha(mp),'expected_unchanged_existing_uid_count':1193,'actual_new_r339_uid_raw_bytes_not_known':True,'semantic_compatibility':'Actual R336 imported base retains original R330 paid crop accounting, R331 cartway source, R332 pine fallback and R334 native leave menu. Only R337 exact R218 native no-target blank-ground rally through original paid authority; original explicit rally, native train fee/FIFO/caps and dispatch/placement source unchanged except exact new override. R338 true authored donor 2048 leaf, actual 512 leaf normal and 1024x2048 bark with 512x1024 normal; use exact existing vertex source luminance as bounded lighting proxy, not AO map or full 2K claim, original fog/stock/geometry and R332 pine unchanged. Existing raw export BIN/JSON exact and shader locks required. No actual R339 import/runtime/raster evidence.'})
r.pop('actual_new_r336_uid_raw_bytes_not_known',None);r.pop('actual_new_r335_uid_raw_bytes_not_known',None);r.pop('base_r335_source_receipt_sha256',None)
dump(D/'source-receipt.json',r);print('R339_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),len(r['required_direct_parser_checks']))
