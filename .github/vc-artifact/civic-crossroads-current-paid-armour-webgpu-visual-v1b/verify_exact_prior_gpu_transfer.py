"""Original actual successfully materialized R209g asset/source transfer.
R209g gameplay run later held; only materialize job PASS is asserted here."""
from pathlib import Path
import json,hashlib,zipfile,sys,shutil
Z,T=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();assert Z.stat().st_size==87800093 and H(Z.read_bytes())=='d92bce79e81340867744a1bceeaa51a7f909fd42726d13912e55f9b95b983f38' and not T.exists()
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None;files=[i for i in z.infolist()if not i.is_dir()];assert len(files)==len({x.filename for x in files});m=z.read('transfer-manifest.json');q=json.loads(m);assert q['schema']=='vc-r209g-exact-private-live-transfer-v1' and not q['public']and not q['gameplay'] and set(x.filename for x in files)==set(q['files'])|{'transfer-manifest.json'}
 T.mkdir()
 for f in files:
  n=f.filename;assert not n.startswith('/') and '\\' not in n and ':' not in n and '..' not in n.split('/');b=z.read(n)
  if n!='transfer-manifest.json':assert len(b)==q['files'][n]['bytes'] and H(b)==q['files'][n]['sha256']
  p=T/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert H((T/'site/index.pck').read_bytes())==q['actual_pck_sha256']
print('exact authenticated prior actual materialize artifact',len(files),'manifest',H(m))
