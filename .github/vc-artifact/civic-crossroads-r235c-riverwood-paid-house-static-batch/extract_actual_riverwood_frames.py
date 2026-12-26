from pathlib import Path
import hashlib,json,sys,zipfile,struct
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());p=J(Q/'native-actual-pin.json');data=Z.read_bytes();assert len(data)==p['outer_bytes'] and H(data)==p['outer_sha256'];assert not O.exists();O.mkdir();prefix='results/actual-4/'
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None
 raw=z.read(prefix+'receipt.json');assert H(raw)==p['receipt_sha256'];r=json.loads(raw);assert r['stage']=='actual_terminal' and not r['failures'] and r['actual_product_menu'] is False and r['actual_bridge_host_input'] is False
 assert z.read(prefix+'actual.exit').strip()==b'0';(O/'receipt.json').write_bytes(raw)
 for label,row in p['frames'].items():
  b=z.read(prefix+label+'-packet.json');png=z.read(prefix+label+'-native.png');assert H(b)==row['packet_sha256'] and H(png)==row['png_sha256'] and struct.unpack('>II',png[16:24])==(844,390);s=json.loads(b);assert s['lineage']==4 and s['riverwood_current']['input_disabled_private_capture'] is True and s['input_allowed'] is False
  (O/(label+'-packet.json')).write_bytes(b);(O/(label+'-native.png')).write_bytes(png)
