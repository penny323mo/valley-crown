from pathlib import Path
import json,hashlib,zipfile,sys
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=Q/'independent-actual-native-close-camera-HOLD.json';m=json.loads(p.read_bytes());assert H(p.read_bytes())=='289cdf47b7339dc5c50ec58e95af6d7ddbe5e5dfdaaf89d6459a0ca4225f44ce' and m['actual_native_camera_verified'] and m['actual_same_native_authority'] and not m['actual_native_stage_strict_clean'] and m['actual_terminal_fixture_cleanup_hold'] and not m['public']
b=Z.read_bytes();assert len(b)==m['outer_bytes']==1816921 and H(b)==m['outer_sha256'];O.mkdir()
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None
 for t in m['stages']:
  name=t['name'];assert name in ['paid-armour','paid-market']
  for ext in ['json','png']:
   n=name+'.'+ext;k='results/actual-4/'+n;raw=z.read(k);assert len(raw)==m['files'][k]['bytes'] and H(raw)==m['files'][k]['sha256'];(O/n).write_bytes(raw)
print(json.dumps({'actual_original_close_packet_stages':[{'name':x['name'],'packet_sha256':x['packet_sha256'],'native_png_sha256':x['original_native_png_sha256']}for x in m['stages']],'actual_native_camera_scope_verified':True,'actual_native_terminal_fixture_cleanup_hold':True,'actual_strict_native_admission':False,'public':False}))
