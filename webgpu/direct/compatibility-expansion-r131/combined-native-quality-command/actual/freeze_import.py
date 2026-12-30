from pathlib import Path
import hashlib,json,sys,re,os
D=Path(__file__).resolve().parent;P=D/'project';B=D.parent/'vc-r127-four-native-quality-hud-private-source';O=Path('/tmp/vc-r131-prep/combined-native-quality-command/overlay-final')
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);old=json.load(open(B/'actual-full-files.json'));bs,bi=split(old)
assert sha(B/'actual-import-receipt.json')=='b1b5caaafb45bfe142d856a50a436042042673ad7b97f351fa452ceb877cd8df' and scan(B/'project')==old
assert sha(O/'source-overlay-receipt.json')=='62ab110f420fa23287b4305850e72db3970313b7f498f09513be0ff9ee3431f8'
r=json.load(open(O/'source-overlay-receipt.json'));changes=r['changed_source'];assert len(changes)==9
for k,x in changes.items():assert old.get(k)==x['before'] and sha(O/'project'/k)==x['after']
expected=old|{k:x['after'] for k,x in changes.items()}
if sys.argv[1]=='pre':
 assert now==old
 for k,x in changes.items():
  t=P/k;tmp=t.with_suffix('.r131-tmp');tmp.write_bytes((O/'project'/k).read_bytes());os.replace(tmp,t)
 now=scan(P);assert now==expected
 ns,ni=split(now);assert ns==json.load(open(O/'expected-pre-import-source-files.json'))
 dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r131-four-coherent-ground-depth-command-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'overlay_receipt_sha256':sha(O/'source-overlay-receipt.json'),'source_count':len(ns),'changed_source':changes,'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 ns,ni=split(now);pre=split(expected)[0];assert all(ns[k]==v for k,v in pre.items()) and ni==bi
 side={k:v for k,v in ns.items() if k not in pre};assert all(k=='frontier_r123_native_command_trace.gd.uid' for k in side)
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r131-four-coherent-ground-depth-command-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'new_source_sidecars':side,'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
