"""Exact genuine studio PNGs and all original license files. No image generation."""
from pathlib import Path
import json,hashlib,zipfile,io,sys
q,z,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();p=J(q/'portrait-actual-pins.json')
assert p['actual_studio_source_render'] and not p['public'] and not p['actual_gameplay_screenshot']
assert H((q/'portrait-actual-members.json').read_bytes())==p['members_sha256'] and H((q/'portrait-independent-side-actual-portrait-audit.json').read_bytes())==p['independent_audit_sha256']
b=z.read_bytes();assert len(b)==p['outer_bytes'] and H(b)==p['outer_sha256']
rows=J(q/'portrait-actual-members.json')
with zipfile.ZipFile(io.BytesIO(b)) as f:
 assert f.testzip() is None and len(f.namelist())==len(set(f.namelist()))
 assert set(f.namelist())=={x['file']for x in rows}
 for x in rows:
  v=f.read(x['file']);assert len(v)==x['bytes'] and H(v)==x['sha256'],x['file']
 m=f.read('portraits/command-portraits.json');assert len(m)==p['manifest_bytes'] and H(m)==p['manifest_sha256']
 n=json.loads(m);assert n['schema']=='vc-actual-command-portraits-v1' and n['actual_source_render'] and not n['public'] and not n['gameplay_screenshot'] and n['size']==[256,256] and len(n['entries'])==7
 refs={}
 for e in n['entries'].values():
  assert e['actual_source_render'] and e['backend']=='webgl2'
  for a in e['license_refs']:refs[a['file']]=a
 assert len(refs)==16
 paths={ 'portraits/command-portraits.json':{'bytes':len(m),'sha256':H(m)} }
 paths|={'portraits/'+v['file']:{'bytes':v['bytes'],'sha256':v['sha256']}for v in list(n['entries'].values())+list(refs.values())}
 for k,r in paths.items():
  dst=o/k;assert not dst.exists() and '..' not in Path(k).parts
  v=f.read(k);assert len(v)==r['bytes'] and H(v)==r['sha256'];dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(v)
 verified=o/'verified-assets.json';v=J(verified);assert not set(paths)&set(v['files'])
 v['files'].update(paths);v['actual_command_portrait_manifest_sha256']=p['manifest_sha256'];v['actual_command_portrait_studio_asset_count']=7;v['actual_command_portrait_license_count']=16
 verified.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
