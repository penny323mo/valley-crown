from pathlib import Path
import hashlib,json,sys,re,os
D=Path(__file__).resolve().parent;P=D/'project';B=D.parent/'vc-r126-four-native-quality-hud-private-source';C=Path('/tmp/vc-r127-prep/native-quality-indent-correction')
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);old=json.load(open(B/'actual-hold-full-files.json'));bs,bi=split(old);k='frontier_r51_spacing_view.gd'
assert sha(B/'actual-import-hold-receipt.json')=='81331a79a1fa5c60669d4d2db08bf28084bc01c1ca192f6089395c5f18ad9eb5' and scan(B/'project')==old
assert sha(C/k)=='0aa836a2443feac5b48b09aadcd24939e13af78b02965950e76f4a9fd241c9b5' and sha(C/'source-receipt.json')=='0d2f81d749cd99eb0e142ee6d32738b78daea8a0661b547aef7e8d9f5bf14d04'
expected=old|{k:sha(C/k)}
if sys.argv[1]=='pre':
 assert now==old
 t=P/k;tmp=t.with_suffix('.r127-tmp');tmp.write_bytes((C/k).read_bytes());os.replace(tmp,t);now=scan(P);assert now==expected
 ns,ni=split(now);dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r127-four-native-quality-hud-private-source/1','base_import_hold_receipt_sha256':sha(B/'actual-import-hold-receipt.json'),'indent_correction_receipt_sha256':sha(C/'source-receipt.json'),'source_count':len(ns),'changed_source':{k:{'before':bs[k],'after':ns[k]}},'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 ns,ni=split(now);assert ns==split(expected)[0] and ni==bi,'exact source and 788 imports unchanged'
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r127-four-native-quality-hud-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'new_source_sidecars':{},'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
