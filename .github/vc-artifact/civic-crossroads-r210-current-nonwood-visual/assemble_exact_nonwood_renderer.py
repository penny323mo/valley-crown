from pathlib import Path
import hashlib,json,sys,re
ROOT,Q,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();P=json.loads((Q/'exact-prior-renderer-module-binding.json').read_bytes());assert not P['public'] and P['schema']=='vc-r210-exact-renderer-module-bindings/1' and not O.exists();O.mkdir()
for count,files in P['branches'].items():
 d=O/count;d.mkdir();m={}
 for k,r in files.items():
  assert re.fullmatch(r'[a-z0-9_-]+\.mjs',k);f=Q/r['candidate_file'] if 'candidate_file'in r else ROOT/r['repo_path'];b=f.read_bytes();assert H(b)==r['sha256'];assert 'git_blob'not in r or G(b)==r['git_blob'];(d/k).write_bytes(b);m[k]=H(b)
 for k in m:
  for dep in re.findall(r"['\"]\./([\w.-]+\.mjs)['\"]",(d/k).read_text()):assert dep in m,(count,k,dep)
 (d/'manifest.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
