from pathlib import Path
import hashlib,json,sys,re,os
D=Path(__file__).resolve().parent;P=D/'project';W=D.parent;B=W/'vc-r124-four-cinematic-ore-forge-private-source';G=W/'vc-r125-ground-source-forward';C=W/'vc-r125-ore-query-meta-correction'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);old=json.load(open(B/'actual-full-files.json'));bs,bi=split(old)
assert sha(B/'actual-import-receipt.json')=='0698bdb3fb4093e758e7fd97cb40fe239a4878ede4210a398e9c923f5808698b' and scan(B/'project')==old
assert sha(G/'overlay-receipt.json')=='ed0604f03bf9b819629f35ffe0230851b32ae14fded9c651637272665165e030'
assert sha(C/'source-receipt.json')=='74de905e37999e75c718f756892c074e7c4aa11e4f320d56518af1ba3754a3c2' and sha(C/'helper-source-receipt.json')=='a0ae6c41127ec8126be0bcd59e9f13e19316b97ee3b7ea737fa9cc846d2fbefc'
changes=json.load(open(G/'overlay-receipt.json'))['changes']
for k,a,z in [('frontier_realm_resource_inspection.gd','ae3eaefd','8bf116a7968cb58ba84a51bbe7371c0cc2529a725d1c9399bccd5392ceb9a041'),('frontier_r122_native_ore_detail.gd','71c275da','ae241f66f64a929548243dc00436614cfcf14d920ecdd23b3985e237f8e5bcdf')]:
 assert bs[k].startswith(a) and sha(C/k)==z
 changes.append({'target':k,'source':str((C/k).relative_to(W)),'before':bs[k],'after':z})
assert len(changes)==9
for x in changes:assert old[x['target']]==x['before'] and sha(W/x['source'])==x['after']
expected=old|{x['target']:x['after'] for x in changes}
if sys.argv[1]=='pre':
 assert now==old
 for x in changes:
  t=P/x['target'];tmp=t.with_suffix('.r125-tmp');tmp.write_bytes((W/x['source']).read_bytes());os.replace(tmp,t)
 now=scan(P);assert now==expected
 ns,ni=split(now);dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r125-four-ground-ore-meta-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'ground_receipt_sha256':sha(G/'overlay-receipt.json'),'query_receipt_sha256':sha(C/'source-receipt.json'),'ore_helper_receipt_sha256':sha(C/'helper-source-receipt.json'),'source_count':len(ns),'changed_source':{x['target']:{'before':x['before'],'after':x['after']} for x in changes},'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 ns,ni=split(now);assert ns==split(expected)[0] and ni==bi,'exact 788 imports unchanged'
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r125-four-ground-ore-meta-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'new_source_sidecars':{},'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
