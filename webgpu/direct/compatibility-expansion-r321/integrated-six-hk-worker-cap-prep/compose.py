#!/usr/bin/env python3
"""Exact R320 parser correction from frozen actual R314, no prior failed mutation."""
from pathlib import Path
import copy,hashlib,json,subprocess,tempfile,difflib,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r314-integrated-private-source';P=B/'project';F=W/'vc-r320-integrated-private-source';R=W/'vc-r320-integrated-six-hk-worker-cap-prep';Q=D/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base=read(B/'actual-import-receipt.json','4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2')
read(B/'source-receipt.json','cffc78a3b72d3d3075cc14d28d70bc096c0b241feafa801ad0624ca7f2557e29')
prior=read(R/'source-receipt.json','febc4836f7f436e4c84be4da6e1f7517383c030e33e1c66aff7d1b2c399e6ba6')
fail=read(F/'source-receipt.json','6b3adf6a9c7435aca5ba620bbb3e65ed9aefd1936000023a3d1f23f196bef7c6')
need(fail['candidate_overlay_receipt_sha256']==sha(R/'source-receipt.json') and fail['actual_materialization'] and not fail['actual_import'] and not (F/'actual-import-receipt.json').exists(),'exact preserved failed materialization')
log=F/'check-frontier_r306_six_fort_caps.gd.log';status=F/'check-frontier_r306_six_fort_caps.gd.exit'
need(sha(log)=='a77fa701e9667b24ec86e26053c10283d881a0fdcb11cc1847c318985b221800' and status.read_text().strip()=='1' and 'Used space character for indentation instead of tab as used before in the file.' in log.read_text(),'exact actual cap parser HOLD only')
source=read(B/'actual-source-files.json',base['source_files_sha256']);imports=read(B/'actual-import-files.json',base['import_files_sha256']);full=read(B/'actual-full-files.json',base['full_files_sha256'])
old_candidate=read(R/'expected-source-files.json',prior['expected_source_files_sha256']);old_full=read(R/'expected-pre-import-full-files.json',prior['expected_pre_import_full_files_sha256'])
need(old_candidate==read(F/'pre-import-source-files.json',prior['expected_source_files_sha256']) and old_full==read(F/'pre-import-full-files.json',prior['expected_pre_import_full_files_sha256']),'exact failed source ledger')
changes=copy.deepcopy(prior['changed_source'])
for k,v in changes.items():
 need(sha(W/v['from'])==v['after']==old_candidate[k] and sha(F/'project'/k)==v['after'],'exact frozen failed candidate bytes '+k)
 if v['before'] is not None:need(sha(P/k)==source[k]==v['before'],'exact actual R314 source '+k)
def patch_exact(k,a,delta,expected,reverse=False):
 with tempfile.TemporaryDirectory(dir=D) as td:
  path=Path(td)/'input';p=Path(td)/'patch';path.write_bytes(a);p.write_bytes(delta)
  x=subprocess.run(['patch','--batch','--fuzz=0','--verbose']+(['-R'] if reverse else [])+['-o','-','-i',str(p),str(path)],capture_output=True)
  need(x.returncode==0 and x.stdout==expected and re.search(rb'\b(?:offset|with fuzz)\b',x.stderr) is None,'exact corrected forward/inverse '+k)
def update(k,cand,lane):
 v=changes[k];old=(W/v['from']).read_bytes();real=(P/k).read_bytes()
 need(h(old)==v['after'] and h(real)==v['before'],'exact frozen base/candidate '+k)
 p=Q/k;p.write_bytes(cand)
 for name,src in [('actual-base',real),('failed-candidate',old)]:
  delta=''.join(difflib.unified_diff(src.decode().splitlines(keepends=True),cand.decode().splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)).encode()
  f=D/(name+'-'+k+'.patch');f.write_bytes(delta)
  patch_exact(k,src,delta,cand);patch_exact(k,cand,delta,src,True)
  if name=='actual-base':
   changes[k]={'before':v['before'],'after':h(cand),'bytes':len(cand),'from':str(p.relative_to(W)),'patch':str(f.relative_to(W)),'patch_sha256':sha(f),'exact_forward_inverse':True,'lane':v['lane']+' + '+lane}
  else:corrections[k]={'failed_candidate_sha256':h(old),'corrected_sha256':h(cand),'delta_patch':str(f.relative_to(W)),'delta_patch_sha256':sha(f),'exact_forward_inverse':True}
corrections={}
k='frontier_r306_six_fort_caps.gd';old=(W/changes[k]['from']).read_text();rows=old.splitlines(keepends=True)
space_lines=[i+1 for i,l in enumerate(rows) if l.startswith(' ')]
need(space_lines==[15,16,17,18,84,85,86,87,88],'exact new R317 mixed indentation scope')
# Each leading ASCII space was one intended tab in the added R317 lines;
# all content, native mesh guards, strings and source geometry unchanged.
rows=[re.sub(r'^ +',lambda m:'\t'*len(m.group(0)),l) if l.startswith(' ') else l for l in rows]
new=''.join(rows);need(not re.search(r'(?m)^ ',new) and all(a.lstrip(' \t')==b.lstrip(' \t') for a,b in zip(old.splitlines(),new.splitlines())),'indentation-only full-file static scan')
update(k,new.encode(),'R321 actual indentation HOLD correction only')
k='frontier_r122_cinematic_direct_title.gd';old=(W/changes[k]['from']).read_text()
anchor='func r158_mode_receipt()->Dictionary:return r158_modes.receipt()'
need(old.count(anchor)==1,'exact title readback anchor')
new=old.replace(anchor,'''func r158_mode_receipt()->Dictionary:
	var result:Dictionary=r158_modes.receipt()
	# Native read-only metadata from actual title-local FontFile binding.
	# No new gameplay callback or synthetic glyph verification.
	var actual_font:Variant=get_meta("r316_title_locale",{})
	result["r316_title_locale"]=actual_font.duplicate(true) if actual_font is Dictionary else {}
	return result''')
update(k,new.encode(),'R321 passive actual title font metadata readback only')
need(set(corrections)=={'frontier_r306_six_fort_caps.gd','frontier_r122_cinematic_direct_title.gd'} and set(changes)==set(prior['changed_source']),'same nine reviewed paths only')
for k in changes:
 if k not in corrections:need(changes[k]==prior['changed_source'][k],'all unchanged frozen lane payloads preserved')
target=source|{k:v['after'] for k,v in changes.items()};total=full|{k:v['after'] for k,v in changes.items()}
need(set(k for k in target if target[k]!=old_candidate[k])==set(corrections) and len(target)==2640 and len(total)==3536 and len(imports)==806,'exact two correction changes; counts unchanged')
for n,o in [('expected-source-files',target),('expected-import-files',imports),('expected-pre-import-full-files',total)]:dump(D/(n+'.json'),o)
r=copy.deepcopy(prior)
r.update(schema='vc-r321-r314-reviewed-six-hk-worker-cap-placement-source-only/1',changed_source=changes,expected_source_files_sha256=sha(D/'expected-source-files.json'),expected_import_files_sha256=sha(D/'expected-import-files.json'),expected_pre_import_full_files_sha256=sha(D/'expected-pre-import-full-files.json'),actual_failed_R320_materialization_receipt_sha256=sha(F/'source-receipt.json'),actual_failed_R320_parser_log_sha256=sha(log),actual_failed_R320_parser_exit=int(status.read_text()),actual_failed_R320_cap_indentation_lines=space_lines,corrected_source_delta_from_failed_R320=corrections,correction_only_distinct_source=True,semantic_compatibility=prior['semantic_compatibility']+' R321 corrects only actual cap parse indentation (all added lines), preserving complete non-whitespace cap source. R122 adds read-only actual title locale metadata to existing passive mode receipt; no changes to controls, callbacks, fonts, geometry, gameplay or route. R320 failed materialization untouched.')
r['source_component_receipt_pins'][str((R/'source-receipt.json').relative_to(W))]=sha(R/'source-receipt.json')
r['source_component_receipt_pins'][str((F/'source-receipt.json').relative_to(W))]=sha(F/'source-receipt.json')
dump(D/'source-receipt.json',r)
print('R321_SOURCE_ONLY',sha(D/'source-receipt.json'),corrections)
