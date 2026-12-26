from pathlib import Path
import hashlib,json,sys,shutil
S,Q,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());assert not O.exists();d=J(Q/'source-delta.json');m=J(S/'manifest.json');assert m==d['actual_r218_base_modules']
O.mkdir();files={}
for name,old in m.items():
 b=(S/name).read_bytes();assert H(b)==old
 if name in d['modified']:
  row=d['modified'][name];assert row['source_sha256']==old;b=(Q/name).read_bytes();assert H(b)==row['candidate_sha256']
 (O/name).write_bytes(b);files[name]=H(b)
for name,digest in d['added'].items():
 assert name not in files;b=(Q/name).read_bytes();assert H(b)==digest;(O/name).write_bytes(b);files[name]=digest
for name in ('battle-console.css','actual-r191-icon.png'):shutil.copyfile(S/name,O/name)
(O/'manifest.json').write_text(json.dumps(files,sort_keys=True,indent=2)+'\n')
print(json.dumps({'source':'actual exact R218 prior renderer','modified':d['modified'],'added':d['added'],'actual_bound_source_files':files,'native_frozen_riverwood_only':True,'public':False}))
