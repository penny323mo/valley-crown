from pathlib import Path
import sys,json,hashlib
H=lambda b:hashlib.sha256(b).hexdigest()
P=lambda b:{'bytes':len(b),'sha256':H(b)}
root,mf,d,out=map(Path,sys.argv[1:])
b=mf.read_bytes();assert H(b)=='725e82eb669e1f0390ca1060a57ee4b25b959395eb8c2e0f48624aad5f8a447f';m=json.loads(b)
rb=(d/'manifest.json').read_bytes();assert H(rb)=='cced277faad7e8bd991bc563cfb7bb04b80d43f38d3e2617b38f09d62b4cf713';r=json.loads(rb)
def inv(root):return {p.relative_to(root).as_posix():P(p.read_bytes())for p in root.rglob('*')if p.is_file()}
assert inv(root)==m['files'] and set(m['files'])==set(r['files']) and {n for n,p in m['files'].items()if p!=r['files'][n]}=={'vc-launch.js'}
q=(d/'vc-launch.js').read_bytes();assert P(q)==r['files']['vc-launch.js'];(root/'vc-launch.js').write_bytes(q)
assert inv(root)==r['files'];out.write_bytes(rb)
