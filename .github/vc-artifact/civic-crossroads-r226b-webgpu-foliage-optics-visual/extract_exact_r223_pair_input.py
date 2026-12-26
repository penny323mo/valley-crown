from pathlib import Path
import json,hashlib,sys,zipfile
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
a=J(Q/'actual-r223-gpu-court-audit.json');assert H((Q/'actual-r223-gpu-court-audit.json').read_bytes())=='3820b2ab2e231fac4559d31b9fb95a90065d668e1d2ae3eb7f8d389667b35710'
b=Z.read_bytes();assert len(b)==866079 and H(b)==a['outer_artifact']['sha256']=='d2cae493f9b97504d826177db001a67a7e6505aec7b49634ca1e092a068df3e7'
O.mkdir();z=zipfile.ZipFile(Z);assert z.testzip() is None
for n,h,out in [('native/resource-packet.json',a['actual_packet_sha256'],'resource-packet.json'),('native/resource-receipt.json','1c5456e44b2c821191f1e180b32f5f275674afe4fdde1d73fd839a0bc1b1af2d','resource-receipt.json'),('court-pair/new/receipt.json',a['actual_new_receipt_sha256'],'prior-r223-new-receipt.json'),('court-pair/new/actual-three-frozen-native-count.png',a['actual_original_images']['new'],'prior-r223-new-original.png')]:
 raw=z.read(n);assert H(raw)==h;(O/out).write_bytes(raw)
print(json.dumps({'actual_native_packet_sha256':a['actual_packet_sha256'],'actual_prior_original_sha256':a['actual_original_images']['new'],'actual_r223_archive_sha256':H(b),'no_packet_mutation':True,'public':False}))
