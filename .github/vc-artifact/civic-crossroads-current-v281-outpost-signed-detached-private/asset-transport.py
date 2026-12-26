# Compact exact V281 asset transport: base64 encode on root, decode on hosted.
from pathlib import Path
import base64,json,hashlib,sys
mode,p,out=sys.argv[1:];p=Path(p);out=Path(out);assert not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest()
pins={'catalog.json':(17782,'3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6'),'source-decor.gdshader':(30101,'bc5ba52e0414ef0aec780670fbf87161fb2057ec30ccfd6e2858d539019b23bc'),'stock-40.bin':(38736,'345c6a4ff2835b9bd7f826bc26dac4ddcae8b4adfec3092c7c3231c0f4ca4d88'),'stock-43.bin':(70960,'f127edd144f36a2b7a193708475bc7609102a29565c681c2aa124750661e515f'),'stock-44.bin':(15960,'5e6992c2bb3b4119d30c6eb0ef9fdd27e6d3805b2af85b70840413b566a6f565'),'stock-46.bin':(38736,'345c6a4ff2835b9bd7f826bc26dac4ddcae8b4adfec3092c7c3231c0f4ca4d88'),'stock-47.bin':(70960,'fe5d640f6530574e69a8505c6d6674464e2411559be3ecdced1a57d73a92c3af'),'stock-48.bin':(15960,'0ac6ab6c36e4bc9920e23efb6a4132eb5805ba0632d3b614b4b7ad8e5787cee6')}
assert mode in ('encode','decode');assert {x.name for x in p.iterdir()}=={n+('.base64' if mode=='decode' else '')for n in pins}
payload={}
for n,(size,sha) in pins.items():
 if mode=='encode':b=(p/n).read_bytes()
 else:
  raw=(p/(n+'.base64')).read_bytes();b=base64.b64decode(raw.rstrip(b'\n'),validate=True);assert base64.b64encode(b)+b'\n'==raw
 assert len(b)==size and H(b)==sha
 payload[n+('.base64' if mode=='encode' else '')]=base64.b64encode(b)+b'\n' if mode=='encode' else b
out.mkdir()
for n,b in payload.items():(out/n).write_bytes(b)
print('PASS exact eight static local geometry/source catalog, no hidden map or dynamic sight bytes')
