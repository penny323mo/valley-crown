import sys,json,hashlib
from pathlib import Path
cat,out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest()
cb=cat.read_bytes()
assert H(cb)=='c9a7e7e18105b6a54bcaca7c1a476d8e5caf285624ac2d861fb401451d589571' and hashlib.sha1(b'blob '+str(len(cb)).encode()+b'\0'+cb).hexdigest()=='2c0c083618179873055a5511024e630908a67a7b'
ids=['primary','civic','crossroads','new2','new6','variantTimber2','variantTimber6'];rows=[x for x in json.loads(cb)['anchors']['844x390']if x['id'] in ids]
assert sorted(x['id'] for x in rows)==sorted(ids)
b=(json.dumps({'scope':'actual earlier genuine 844 count labels only, source unchanged and live exact guard required','anchors':rows},sort_keys=True,separators=(',',':'))+'\n').encode()
assert H(b)=='d2e86b167beb2f855faa164d9eef459132ac20fa1f3d5423fe5a824c8ed5f940'
assert not out.exists()
out.write_bytes(b)
