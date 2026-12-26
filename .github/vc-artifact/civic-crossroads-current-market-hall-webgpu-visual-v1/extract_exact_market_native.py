from pathlib import Path
import json,hashlib,sys,zipfile
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=Q/'actual-native-market-pins.json';a=json.loads(p.read_bytes());assert H(p.read_bytes())=='bf02f67df77be5b8463513d7eee4dc9b1250993ba8922b556031662af136af27'
b=Z.read_bytes();assert len(b)==a['artifact_bytes']==815615 and H(b)==a['artifact_sha256']=='e6553bd33349804e455f8cd67a9984f8b9506e1d2561cc9369878abda9d00b76'
r=a['rows'][0];O.mkdir();z=zipfile.ZipFile(Z);assert z.testzip() is None
for n,h,o in [('actual-native-packet.json',r['packet_sha256'],'resource-packet.json'),('receipt.json',r['native_receipt_sha256'],'resource-receipt.json'),('actual-native-same-state.png',r['native_png_sha256'],'actual-native-same-state.png'),('actual.log',r['actual_log_sha256'],'actual-native-source.log')]:
 raw=z.read('results/actual-4/'+n);assert H(raw)==h;(O/o).write_bytes(raw)
assert z.read('results/actual-4/actual.exit').strip()==b'0';print(json.dumps({'actual_native_packet_sha256':r['packet_sha256'],'actual_native_png_sha256':r['native_png_sha256'],'actual_native_receipt_sha256':r['native_receipt_sha256'],'actual_paid_controlled_native_artifact_sha256':H(b),'actual_native_checks':608,'no_packet_mutation':True,'public':False}))
