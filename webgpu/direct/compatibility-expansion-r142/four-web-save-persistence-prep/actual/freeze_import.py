from pathlib import Path
import hashlib,json,sys,re,os
D=Path(__file__).resolve().parent;P=D/'project';B=D.parent/'vc-r139-four-stable-command-armored-private-source';O=D.parent/'vc-r142-four-web-save-persistence-prep'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);old=json.load(open(B/'actual-full-files.json'));bs,bi=split(old)
assert sha(B/'actual-import-receipt.json')=='cf61ebf2d8532a85db02503cea8191cc5a71555db8527141e0026c5acbc00c4c' and scan(B/'project')==old
assert sha(O/'source-receipt.json')=='d8e1d874b6529adc39fd7b7c82b2b4db2e67331c10682ba913240c70bdc535f1'
r=json.load(open(O/'source-receipt.json'));changes=r['changed_source'];assert len(changes)==3
for k,x in changes.items():assert old.get(k)==x['before'] and sha(O/k)==x['after']
expected=old|{k:x['after'] for k,x in changes.items()}
if sys.argv[1]=='pre':
 assert now==old
 for k,x in changes.items():
  t=P/k;tmp=t.with_suffix('.r142-tmp');tmp.write_bytes((O/k).read_bytes());os.replace(tmp,t)
 now=scan(P);assert now==expected
 ns,ni=split(now);assert ns==json.load(open(O/'expected-pre-import-source-files.json'))
 dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r142-four-web-save-persistence-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'overlay_receipt_sha256':sha(O/'source-receipt.json'),'source_count':len(ns),'changed_source':changes,'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 ns,ni=split(now);pre=split(expected)[0];assert all(ns[k]==v for k,v in pre.items()) and ni==bi
 side={k:v for k,v in ns.items() if k not in pre};assert all(k=='frontier_r121_native_save_observer.gd.uid' for k in side)
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r142-four-web-save-persistence-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'new_source_sidecars':side,'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
