from pathlib import Path
import hashlib,json,sys,re,os
D=Path(__file__).resolve().parent;P=D/'project';W=D.parent;B=W/'vc-r131-four-coherent-ground-depth-command-private-source';O=W/'vc-r134-authoritative-ridge-candidate';C=W/'vc-r134-authoritative-ridge-projection-numeric-correction'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);old=json.load(open(B/'actual-full-files.json'));bs,bi=split(old)
assert sha(B/'actual-import-receipt.json')=='ba2cd62de85157ad1c8773adc88c18b44c72f573ab88124e27a39eafff727471' and scan(B/'project')==old
assert sha(O/'overlay-receipt.json')=='dbbae703f481e68cab011d60a3cf19376e0c54e598a4f3529d27137a06e09a8e' and sha(C/'receipt.json')=='70f5e881496c22b824ee1dce096a0efc53877b5669dfcc58d86b3d1c2566f0b7'
r=json.load(open(O/'overlay-receipt.json'));c=json.load(open(C/'receipt.json'));K='frontier_r134_existing_r50_ridges.gd';changes={}
for k,z in r['new_source_sha256'].items():
 assert sha(O/k)==z
 src=C/k if k==K else O/k;after=c['new_helper_sha256'] if k==K else z;assert sha(src)==after
 changes[k]={'before':old.get(k),'after':after,'source':str(src)}
for k,z in r['base_source_sha256'].items():assert bs[k]==z
expected=old|{k:x['after'] for k,x in changes.items()}
if sys.argv[1]=='pre':
 assert now==old
 for k,x in changes.items():
  p=P/k;tmp=p.with_suffix('.r134-tmp');tmp.write_bytes(Path(x['source']).read_bytes());os.replace(tmp,p)
 now=scan(P);assert now==expected
 ns,ni=split(now);dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r134-four-authoritative-ridge-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'overlay_receipt_sha256':sha(O/'overlay-receipt.json'),'projection_correction_receipt_sha256':sha(C/'receipt.json'),'source_count':len(ns),'changed_source':changes,'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 ns,ni=split(now);pre=split(expected)[0];assert all(ns[k]==v for k,v in pre.items()) and ni==bi;side={k:v for k,v in ns.items() if k not in pre};assert all(k.endswith(('.gd.uid','.gdshader.uid')) and k[:-4] in pre for k in side)
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r134-four-authoritative-ridge-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'new_source_sidecars':side,'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
