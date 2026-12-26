"""Actual frozen native packet and its independently actual qualifying R218 artifact."""
from pathlib import Path
import json,hashlib,sys,zipfile
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
a=J(Q/'actual-r218-gpu-pair-audit.json');assert H((Q/'actual-r218-gpu-pair-audit.json').read_bytes())=='bac2e69498f20aeb2f4cfab579a8cc20799697d3014baa459e64ccfad14c6364'
b=Z.read_bytes();assert len(b)==2570836 and H(b)==a['outer_artifact']['sha256']=='4b825e24dc9ee903e2032183c79ee96520620b7755cb20ec07acbbd7f287a996'
O.mkdir();z=zipfile.ZipFile(Z);assert z.testzip() is None
for n,h in [('native/resource-packet.json',a['resource']['packet']),('native/resource-receipt.json',a['resource']['native_receipt']),('resource-pair/new/receipt.json',a['resource']['new_receipt'])]:
 raw=z.read(n);assert H(raw)==h;n=Path(n).name if n.startswith('native/') else 'prior-r218-resource-new-receipt.json';(O/n).write_bytes(raw)
print(json.dumps({'actual_native_packet_sha256':a['resource']['packet'],'native_receipt_sha256':a['resource']['native_receipt'],'actual_r218_archive_sha256':H(b),'no_packet_mutation':True,'public':False}))
