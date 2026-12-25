#!/usr/bin/env python3
"""Actual anonymous origin-tagged HTTP evidence. No network inside parser."""
from pathlib import Path
import hashlib,json,re,sys
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text());a=pin['expected_orphan']
body,headers,receipt=map(Path,sys.argv[1:4])
url=f"https://raw.githubusercontent.com/penny323mo/valley-crown/{a['commit']}/{pin['asset_path']}"
# Curl writes a proxy CONNECT block when present. Final HTTP response
# must be actual 200 with CORS, no prior application 3xx.
blocks=re.split(r'\r?\n\r?\n',headers.read_text(errors='strict'))
responses=[x for x in blocks if re.match(r'^HTTP/\S+ \d{3}',x)]
assert responses
final=responses[-1];status=int(final.splitlines()[0].split()[1]);assert status==200
assert all(not re.match(r'^HTTP/\S+ 3\d\d',x) for x in responses)
hdr={}
for line in final.splitlines()[1:]:
 if ':' in line:
  k,v=line.split(':',1);hdr[k.lower().strip()]=v.strip()
assert hdr.get('access-control-allow-origin')=='*'
assert hdr.get('content-type','').split(';')[0] in ['application/octet-stream','application/x-godot-pack']
b=body.read_bytes();sha=hashlib.sha256(b).hexdigest()
assert len(b)==pin['pack']['bytes'] and sha==pin['pack']['sha256']
assert not receipt.exists()
receipt.write_text(json.dumps({'commit':a['commit'],'url':url,'status':status,'acao':'*','redirects':0,'origin':pin['origin'],'bytes':len(b),'sha256':sha,'content_type':hdr['content-type'],'scope':'actual anonymous raw readback; browser and Pages deployment pending'},indent=2)+'\n')
print(receipt)
