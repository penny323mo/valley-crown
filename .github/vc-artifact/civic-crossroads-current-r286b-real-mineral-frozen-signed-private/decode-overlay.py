import sys,json,hashlib,base64
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
d,o=map(Path,sys.argv[1:]);o.mkdir();a=o/'atlas';a.mkdir()
pins=json.loads((d/'source-pins.json').read_bytes())
for n,p in pins.items():
 b=(d/n).read_bytes();assert len(b)==p['bytes'] and H(b)==p['sha256'];(o/n).write_bytes(b)
for n,p in json.loads((d/'atlas-chunk-manifest.json').read_bytes()).items():
 parts=[]
 for c in p['chunks']:
  b=(d/c['name']).read_bytes();assert len(b)==c['bytes'] and H(b)==c['sha256'];parts.append(base64.b64decode(b.strip(),validate=True))
 b=b''.join(parts);assert len(b)==p['bytes'] and H(b)==p['sha256'];(a/n).write_bytes(b)
for n in ['source-pins.json','atlas-receipt.json']:(o/n).write_bytes((d/n).read_bytes())
assert H((o/'atlas-receipt.json').read_bytes())=='89553f3f68ff0887e80f8263d087c6adcf9e69e5852ad34bfecd3106aa570284'
