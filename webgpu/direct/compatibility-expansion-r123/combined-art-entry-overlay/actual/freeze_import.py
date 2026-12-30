from pathlib import Path
import hashlib,json,sys,re
D=Path(__file__).resolve().parent;P=D/'project';B=D.parent/'vc-r121-four-passive-performance-private-source';O=D.parent/'vc-r123-combined-art-entry-overlay'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);ns,ni=split(now);old=json.loads((B/'actual-full-files.json').read_text());bs,bi=split(old);overlay=json.load(open(O/'overlay-receipt.json'))
assert sha(O/'overlay-receipt.json')=='c1c94fc319ab44495331dce089d2cdf280c405c464bf51ec6e78f538a760eca1'
assert sha(B/'actual-import-receipt.json')=='1adbbb838cc9f0d2860efb7cd0e0b00cb5be1fa32ae23a20962fd6f93029441a'
assert scan(B/'project')==old,'base untouched'
if sys.argv[1]=='pre':
 assert now==json.load(open(O/'expected-full-files.json')) and ns==json.load(open(O/'expected-source-files.json')) and ni==bi
 changed={k:{'before':bs.get(k),'after':v} for k,v in ns.items() if bs.get(k)!=v}
 assert len(changed)==21
 dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r123-four-cinematic-ore-forge-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'overlay_receipt_sha256':sha(O/'overlay-receipt.json'),'source_count':len(ns),'changed_source':changed,'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 pre=json.load(open(D/'pre-import-source-files.json'));assert set(pre)<=set(ns) and all(ns[k]==v for k,v in pre.items()),'original/new exact source preserved'
 assert set(bi)<=set(ni) and all(ni[k]==v for k,v in bi.items()),'prior exact imports retained'
 sidecars={k:v for k,v in ns.items() if k not in pre};assert all(k.endswith(('.uid','.import')) for k in sidecars)
 added={k:v for k,v in ni.items() if k not in bi}
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r123-four-cinematic-ore-forge-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{k:{'before':None,'after':v} for k,v in added.items()},'new_source_sidecars':sidecars,'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
