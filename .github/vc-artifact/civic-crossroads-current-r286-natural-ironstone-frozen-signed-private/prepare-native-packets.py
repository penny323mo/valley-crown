import sys,base64,gzip,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
d,o=map(Path,sys.argv[1:]);o.mkdir()
pins={'normal.json':(1255939,'7d3806ea8628bdcb94ded5d38b434daa55217039836af58ce493e536fca09b85'),'close.json':(535029,'dd187afc8f906ab63b9f9e9ec6e4173bd55945123e87597f46b08047857fd92e'),'receipt.json':(44727,'afcd67ced29608a234df5f8b88d448905bba058ee573c9d4187a93b74301df3b')}
for n,(size,h) in pins.items():
 b=gzip.decompress(base64.b64decode((d/(n+'.gz.b64')).read_bytes().strip(),validate=True));assert len(b)==size and H(b)==h;(o/n).write_bytes(b)
r=json.loads((o/'receipt.json').read_bytes());assert r['checks']==177 and not r['failures'] and r['actual_ironstone_native_camera_witness'] is True and r['native_only'] is True and not r['webgpu_rendered']
for n,z,seq in [('normal',29,3),('close',12,6)]:
 s=json.loads((o/(n+'.json')).read_bytes());assert s['tick']==751 and s['sequence']==seq and s['view']['orthographic_size']==z and s['seat']==0 and s['lineage']==3 and not s['terrain']['hex'];a=[v for v in s['nonwood_stock_art_current']['rows'] if v['id']==2];assert len(a)==1 and a[0]['kind']==2 and a[0]['owner']==0 and a[0]['left']==24 and a[0]['cell']==[58,-9] and len(a[0]['cells'])==9
