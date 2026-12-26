from pathlib import Path
import json,hashlib,zipfile,sys
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=Q/'independent-armour-native-stage-pin.json';a=json.loads(p.read_bytes());assert H(p.read_bytes())=='5d8de37011a69a3a2647652589d359cc04c3648ec7cd763e2539e4035cdd8cae'
b=Z.read_bytes();assert len(b)==a['outer_bytes']==1239902 and H(b)==a['outer_sha256'];z=zipfile.ZipFile(Z);assert z.testzip() is None;O.mkdir()
for n,r in a['files'].items():
 raw=z.read('results/actual-4/'+n);assert H(raw)==r['sha256'] and len(raw)==r['bytes'];(O/n).write_bytes(raw)
(O/p.name).write_bytes(p.read_bytes())
print(json.dumps({'actual_native_armour_packet_sha256':a['files']['actual-armour-packet.json']['sha256'],'actual_source_native_stage_png_sha256':a['files']['actual-armour-native.png']['sha256'],'actual_archive_sha256':H(b),'actual_strict_clean_armour_stage':True,'public':False}))
