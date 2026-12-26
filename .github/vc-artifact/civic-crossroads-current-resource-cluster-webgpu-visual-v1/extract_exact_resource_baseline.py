from pathlib import Path
import json,hashlib,sys,zipfile
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=Q/'independent-actual-webgpu-contact-audit.json';a=json.loads(p.read_bytes());assert H(p.read_bytes())=='f749e6512f8b58d8783e8527a76ee3b435e20ac603dfd92fb115e6817eb64b70'
b=Z.read_bytes();assert len(b)==1276696 and H(b)==a['outer_artifact']['sha256']=='d13f828273b85a833cdf6668e5703c222054b72ab0c81fca66e5c7ae733017e9'
O.mkdir();z=zipfile.ZipFile(Z);assert z.testzip() is None
for n,h,o in [('native/resource-packet.json',a['actual_packet_sha256'],'resource-packet.json'),('native/resource-receipt.json','1c5456e44b2c821191f1e180b32f5f275674afe4fdde1d73fd839a0bc1b1af2d','resource-receipt.json'),('contact-pair/new/receipt.json',a['actual_new_receipt_sha256'],'prior-r224-new-receipt.json'),('contact-pair/new/actual-three-frozen-native-count.png',a['actual_original_images']['new'],'prior-r224-new-original.png')]:
 raw=z.read(n);assert H(raw)==h;(O/o).write_bytes(raw)
print(json.dumps({'actual_native_packet_sha256':a['actual_packet_sha256'],'actual_prior_original_sha256':a['actual_original_images']['new'],'actual_r224_archive_sha256':H(b),'no_packet_mutation':True,'public':False}))
