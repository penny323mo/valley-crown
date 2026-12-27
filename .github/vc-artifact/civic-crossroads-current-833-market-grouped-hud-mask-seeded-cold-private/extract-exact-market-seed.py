import sys,zipfile,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
p,o=map(Path,sys.argv[1:]);b=p.read_bytes();assert len(b)==4360754 and H(b)=='03cad98a2574cac9c3299721aaf0b7eaa93c5e6224a5e7c44b1195cabd9a67c5'
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 q=z.read('integrated-727-source-art-single-windows/actual/actual-market-complete-v3-4p.transport.json');assert len(q)==40936 and H(q)=='b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6'
 r=z.read('integrated-727-source-art-single-windows/actual/receipt.json');assert len(r)==41035578 and H(r)=='6bffd8181430ade0825fb0e124c9f5cc92c9f5b0229e3ddd7b3f9df294558c8a';a=json.loads(r);assert a['complete'] and not a['errors']
o.write_bytes(q)
