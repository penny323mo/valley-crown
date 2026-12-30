#!/usr/bin/env python3
"""Extend exact sealed R335 with independent R332 pine fallback source; no runtime."""
from pathlib import Path
import hashlib,json,subprocess,re,tempfile,fnmatch
import numpy as np,zstandard
from PIL import Image
from materialize import uid_rows
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r329-integrated-private-source';P=B/'project';R=W/'vc-r335-integrated-six-cartway-growth-menu-prep';Q=W/'vc-r332-six-pine-alpha-aware-fallback-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
a=read(B/'actual-import-receipt.json','37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00')
r=read(R/'source-receipt.json','3b2a078faeb24ab5c2658a803c8898f65cb5d8abe7e2c7ff77ef463500024dba')
q=read(Q/'receipt.json','0cafbaef124ee1fff5dd7e44e9c575a9b2d807ec839879a5d7a8cf5a5d12a066')
need(r['base_actual_import_receipt_sha256']==q['actual_base_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and a['actual_import_exit']==0 and r['source_only'] and q['status']=='source_only_no_runtime' and q['forward_inverse_patch_plus_binary_exact'],'actual exact R329 base and both sealed source-only overlays')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2643 and len(i)==810 and len(f)==3545 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'actual source/import/full ledgers')
rs=read(R/'expected-source-files.json',r['expected_source_files_sha256']);rf=read(R/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256']);ri=read(R/'expected-import-files.json',r['expected_import_files_sha256']);need(ri==i,'old imports exact')
need(rs==s|{k:v['after'] for k,v in r['changed_source'].items()} and rf==f|{k:v['after'] for k,v in r['changed_source'].items()},'exact original R335 five path ledger')
qchanges=q['source_delta'];helper='frontier_r332_six_pine_alpha.gd';wood='frontier_r293_six_woodland.gd';raw='art/native-r82-environment/r332-pine-4k-crop-alpha-aware-full-mips.bin';prov='art/native-r82-environment/R332-PINE-ALPHA-MIP-PROVENANCE.json'
need(set(qchanges)=={helper,wood,raw,prov} and not set(qchanges)&set(r['changed_source']) and len(r['changed_source'])==5,'disjoint exact five plus four')
qs=read(Q/'candidate-source-files.json',q['candidate_source_ledger_sha256']);qf=read(Q/'candidate-full-files.json',q['candidate_full_ledger_sha256']);need(qs==s|{k:v['candidate_sha256'] for k,v in qchanges.items()} and qf==f|{k:v['candidate_sha256'] for k,v in qchanges.items()},'exact independent R332 source/full ledger')
need(sha(Q/'r332.patch')==q['patch_sha256'],'exact R332 original combined patch')
def patch_exact(k,source,patch,want,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  p=Path(td)/'input';z=Path(td)/'patch';p.write_bytes(source);z.write_bytes(patch)
  x=subprocess.run(['patch','--batch','--fuzz=0']+(['-R'] if reverse else [])+['-o','-','-i',str(z),str(p)],capture_output=True)
  need(x.returncode==0 and x.stdout==want and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact forward/inverse no fuzz/offset '+k)
changes=dict(r['changed_source'])
for k,v in changes.items():
 need(s[k]==sha(P/k)==v['before'] and sha(W/v['from'])==v['after'] and sha(W/v['patch'])==v['patch_sha256'],'R335 exact existing original pins '+k)
 patch_exact(k,(P/k).read_bytes(),(W/v['patch']).read_bytes(),(W/v['from']).read_bytes());patch_exact(k,(W/v['from']).read_bytes(),(W/v['patch']).read_bytes(),(P/k).read_bytes(),True)
d=(Q/'r332.patch').read_bytes();parts=re.split(rb'(?m)(?=^--- )',d);need(parts[0]==b'' and len(parts)==4,'exact three textual patch parts')
for part in parts[1:]:
 k=part.splitlines()[1][6:].decode();v=qchanges[k];src=Q/'project'/k
 need(s.get(k)==v['base_sha256'] and sha(src)==v['candidate_sha256'],'exact R332 lane bytes '+k)
 old=(P/k).read_bytes() if v['base_sha256'] else b''
 if v['base_sha256']:need(sha(P/k)==v['base_sha256'],'prior unchanged exact '+k)
 else:need(not (P/k).exists(),'new path previously exists '+k)
 new=src.read_bytes();patch_exact(k,old,part,new);patch_exact(k,new,part,old,True)
 z=D/(Path(k).name+'.patch');z.write_bytes(part);changes[k]={'before':v['base_sha256'],'after':v['candidate_sha256'],'bytes':len(new),'from':str(src.relative_to(W)),'patch':str(z.relative_to(W)),'patch_sha256':sha(z),'exact_forward_inverse':True,'lane':'R332 alpha-aware actual native pine fallback'}
# Exact no-regeneration binary/provenance review. Read-only original PNG and frozen derivative.
binary=read(Q/'binary-source-assets.json','6eaed84c71f61d4032063baf03e7158dd6d3e64aad208ad4936c289045c35189');need(binary==q['binary_source_assets'] and set(binary)=={raw},'single exact derivative binary')
v=qchanges[raw];src=Q/'project'/raw;z=src.read_bytes();proof=read(Q/'project'/prov,qchanges[prov]['candidate_sha256'])
need(proof==q['alpha_mip_evidence'] and h(z)==v['candidate_sha256']==binary[raw]['sha256']==proof['compressed_sha256'] and len(z)==binary[raw]['bytes']==proof['compressed_bytes']==1593316 and s.get(raw) is None and not (P/raw).exists(),'exact new raw compressed bytes and provenance')
rawbytes=zstandard.ZstdDecompressor().decompress(z,max_output_size=7614332)
need(len(rawbytes)==proof['raw_bytes']==7614332 and h(rawbytes)==proof['raw_sha256'],'exact deterministic derived mip bytes')
original=P/proof['original']['path'];need(sha(original)==proof['original']['sha256']==s[proof['original']['path']],'exact original old source hash')
a0=np.array(Image.open(original).convert('RGBA'));need(a0.shape==(1708,836,4) and h(a0.tobytes())==proof['source_top_sha256'],'exact original top RGBA')
top=np.frombuffer(rawbytes[:836*1708*4],dtype=np.uint8).reshape((1708,836,4));zero=a0[:,:,3]==0
need(np.array_equal(top[:,:,3],a0[:,:,3]) and np.array_equal(top[~zero],a0[~zero]) and h(top.tobytes())==proof['candidate_top_sha256'] and h(top[:,:,3].tobytes())==proof['top_alpha_sha256'],'all original alpha and visible top RGBA exact')
need(sum(x['dimensions'][0]*x['dimensions'][1]*4 for x in proof['per_level_metrics'])==len(rawbytes) and len(proof['per_level_metrics'])==11,'exact original dimensions and all lower mip levels')
recipe=Q/'prepare_texture.py';need(sha(recipe)=='fd8b3d76803a5a7d0a04300d570cf4e6579c744c8eaab948c44d5b179160ec8e','original deterministic recipe pin')
changes[raw]={'before':None,'after':h(z),'bytes':len(z),'from':str(src.relative_to(W)),'patch':None,'patch_sha256':None,'exact_forward_inverse':True,'lane':'R332 exact added immutable compressed binary; inverse removes only candidate path; actual source and provenance separately pinned'}
need(set(changes)==set(r['changed_source'])|set(qchanges),'closed exact overlay')
target=s|{k:v['after'] for k,v in changes.items()};full=f|{k:v['after'] for k,v in changes.items()}
need(len(target)==2646 and len(full)==3548 and len(i)==810,'exact preimport three new source files')
for n,x in [('expected-source-files',target),('expected-import-files',i),('expected-pre-import-full-files',full)]:dump(D/(n+'.json'),x)
critical={k:v for k,v in r['unchanged_critical_source_pins'].items() if k not in changes}
need(all(s[k]==target[k]==v and sha(P/k)==v for k,v in critical.items()),'exact remaining authority/route/source pins')
cfg=(P/'export_presets.cfg').read_text();filters=re.search(r'(?m)^include_filter="([^"]*)"',cfg).group(1).split(',')
need(old_cfg:=('art/native-r82-environment/*.bin' in filters and 'art/native-r82-environment/*.json' in filters and all(any(fnmatch.fnmatch(k,x) for x in filters) for k in [raw,prov])),'both exact new raw assets admitted by original unchanged filters')
r.update({'schema':'vc-r336-r329-reviewed-cartway-pine-growth-menu-source-only/1','base_r335_source_receipt_sha256':sha(R/'source-receipt.json'),'changed_source':changes,'source_component_receipt_pins':r['source_component_receipt_pins']|{str(p.relative_to(W)):sha(p) for p in [R/'source-receipt.json',Q/'receipt.json',Q/'binary-source-assets.json',recipe]},'expected_pre_import_source_count':len(target),'expected_pre_import_full_count':len(full),'expected_source_count':len(target)+1,'expected_import_count':len(i),'expected_full_count':len(full)+1,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'new_source_paths':sorted([raw,prov,helper]),'new_immutable_raw':binary,'new_source_sidecars':[helper+'.uid'],'new_imports':[],'expected_new_uid_cache_paths':['res://'+helper],'required_direct_parser_checks':sorted(set(r['required_direct_parser_checks'])|{helper,wood}),'unchanged_critical_source_pins':critical,'explicit_new_raw_export_files':{k:target[k] for k in [raw,prov]},'r332_exact_derivative':{'original_source':proof['original'],'recipe_path':str(recipe.relative_to(W)),'recipe_sha256':sha(recipe),'compressed_bytes':len(z),'compressed_sha256':h(z),'raw_bytes':len(rawbytes),'raw_sha256':h(rawbytes),'top_visible_rgba_and_alpha_exact':True,'actual_lower_mips':10,'no_regeneration_performed':True,'original_filter_matches':[x for x in filters if x in ['art/native-r82-environment/*.bin','art/native-r82-environment/*.json']],'new_runtime_raster_verified':False},'semantic_compatibility':r['semantic_compatibility']+' R332 preserves every source alpha byte and every visible top RGBA pixel of original 836×1708 native crop; bounded real original-material fallback max two current own visible pine stock nodes with exact source/derivative and original mesh/layers, only optional material override. No new import or new HD claim. Authored beech and native fog/geometry unchanged. Native actual binding/raster not yet verified. Original raw export include filters already explicitly match both new paths.'})
dump(D/'source-receipt.json',r);print('R336_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(target),len(i),len(full),len(r['required_direct_parser_checks']))
