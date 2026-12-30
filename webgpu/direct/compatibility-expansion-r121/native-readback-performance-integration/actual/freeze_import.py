from pathlib import Path
import hashlib,json,sys,re
D=Path(__file__).resolve().parent;P=D/'project';B=D.parent/'vc-r120-four-fixed-worker-native-scope-private-source'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);ns,ni=split(now);old=json.loads((B/'actual-full-files.json').read_text());bs,bi=split(old)
assert sha(B/'actual-import-receipt.json')=='fc633e6a6ea43bda363ee2ce0ef7b94ecf403145d0c34a7f198ffdc46a1cf75e'
assert scan(B/'project')==old,'base untouched'
assert ns==json.loads((D/'materialized-overlay/expected-source-files.json').read_text()),'exact six new source files only'
assert ni==bi,'all inherited imports unchanged'
changed={k:{'before':bs[k],'after':v} for k,v in ns.items() if bs[k]!=v}
assert len(changed)==6
if sys.argv[1]=='pre':
 dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r121-four-passive-performance-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'overlay_receipt_sha256':sha(D/'materialized-overlay/source-overlay-receipt.json'),'source_count':len(ns),'changed_source':changed,'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r121-four-passive-performance-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'Godot4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
