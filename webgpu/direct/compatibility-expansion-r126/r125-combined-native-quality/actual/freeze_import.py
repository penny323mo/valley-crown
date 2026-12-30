from pathlib import Path
import hashlib,json,sys,re,os
D=Path(__file__).resolve().parent;P=D/'project';W=D.parent;B=W/'vc-r125-four-ground-ore-meta-private-source';F=Path('/tmp/vc-r126-prep/r125-combined-native-quality/overlay-final');H=W/'vc-r126-native-battle-hud-prep'
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def scan(p):return {f.relative_to(p).as_posix():sha(f) for f in p.rglob('*') if f.is_file()}
def dump(f,x):f.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def split(x):return ({k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')})
now=scan(P);old=json.load(open(B/'actual-full-files.json'));bs,bi=split(old)
assert sha(B/'actual-import-receipt.json')=='0117accd33fa238453fca611cfe4460a20cb52a2cdc527620e8e93eddfd1f964' and scan(B/'project')==old
assert sha(F/'source-overlay-receipt.json')=='d08c9931ae18d7ffba1adc458c0d077d4b8e933aebef439a795b330f76f55d84' and sha(H/'source-receipt.json')=='a0479596b9575cf04e93f8a0d934513379f60c0488cff0bbb0b51f764d668362'
f=json.load(open(F/'source-overlay-receipt.json'));h=json.load(open(H/'source-receipt.json'));c={}
for k,row in f['changed_source'].items():
 assert bs[k]==row['before'] and sha(F/'project'/k)==row['after'];c[k]=(F/'project'/k,row['after'])
for k in ('frontier_r70_native_battle_hud_layout.gd','frontier_team_minimap.gd','frontier_r66_command_art_hud.gd','frontier_r126_native_field_skin.gd'):
 assert (k not in bs if k=='frontier_r126_native_field_skin.gd' else bs[k]==h['input_pins'][k]) and sha(H/k)==h['output_pins'][k]
 c[k]=(H/k,h['output_pins'][k])
assert len(c)==6
expected=old|{k:v[1] for k,v in c.items()}
if sys.argv[1]=='pre':
 assert now==old
 for k,(src,z) in c.items():
  t=P/k;tmp=t.with_suffix('.r126-tmp');tmp.write_bytes(src.read_bytes());os.replace(tmp,t)
 now=scan(P);assert now==expected
 ns,ni=split(now);dump(D/'pre-import-full-files.json',now);dump(D/'pre-import-source-files.json',ns);dump(D/'pre-import-import-files.json',ni)
 dump(D/'source-receipt.json',{'schema':'vc-r126-four-native-quality-hud-private-source/1','base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'foliage_quality_receipt_sha256':sha(F/'source-overlay-receipt.json'),'native_hud_receipt_sha256':sha(H/'source-receipt.json'),'source_count':len(ns),'changed_source':{k:{'before':bs.get(k),'after':v[1]} for k,v in c.items()},'exact_full_hashes_sha256':sha(D/'pre-import-full-files.json'),'exact_source_hashes_sha256':sha(D/'pre-import-source-files.json'),'exact_import_hashes_sha256':sha(D/'pre-import-import-files.json'),'actual_import':False,'actual_raster':False,'public':False})
 print('source',sha(D/'source-receipt.json'))
else:
 log=(D/'actual-import.log').read_text();assert (D/'actual-import.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log),'actual clean target import'
 ns,ni=split(now);pre=split(expected)[0];assert all(ns[k]==v for k,v in pre.items()) and ni==bi,'exact original/current source and 788 imports unchanged';side={k:v for k,v in ns.items() if k not in pre};assert all(k.endswith('.uid') for k in side)
 dump(D/'actual-full-files.json',now);dump(D/'actual-source-files.json',ns);dump(D/'actual-import-files.json',ni)
 dump(D/'actual-import-receipt.json',{'schema':'vc-r126-four-native-quality-hud-actual-import/1','source_receipt_sha256':sha(D/'source-receipt.json'),'full_files_sha256':sha(D/'actual-full-files.json'),'source_files_sha256':sha(D/'actual-source-files.json'),'import_files_sha256':sha(D/'actual-import-files.json'),'actual_import_exit':0,'godot_version':'4.6.3.stable.official.7d41c59c4','actual_import_log_sha256':sha(D/'actual-import.log'),'source_count':len(ns),'import_count':len(ni),'changed_imports':{},'new_source_sidecars':side,'actual_raster':False,'public':False})
 print('actual imported',len(now),len(ns),len(ni),'receipt',sha(D/'actual-import-receipt.json'))
