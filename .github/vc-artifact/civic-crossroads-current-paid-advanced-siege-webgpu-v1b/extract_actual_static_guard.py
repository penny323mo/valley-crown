from pathlib import Path
import sys,json,zipfile,hashlib
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();m=Q/'independent-actual-static-ram-wire-guard.json';assert H(m.read_bytes())=='96a97f734ea6e99dd3b5cc6388af9f3451af4abb52124ccebd2117c32f448d87'
p=json.loads(m.read_bytes());assert p['strict_no_errors'] and p['actual_model_facts_exact'] and p['actual_packet_equal_normalized'] and p['actual_native_checks']==570 and p['actual_final_tick']==3100 and not p['public']
raw=Z.read_bytes();assert len(raw)==p['outer_bytes'] and H(raw)==p['outer_sha256'];O.mkdir()
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None
 for n in ['actual-native-packet.json','receipt.json','actual-native-same-state.png','actual.exit','actual.log']:
  k='results/actual-4/'+n;b=z.read(k);r=p['actual_files'][k];assert len(b)==r['bytes'] and H(b)==r['sha256'];(O/n).write_bytes(b)
print(json.dumps({'actual_source_archive_sha256':H(raw),'actual_source_packet_sha256':p['actual_files']['results/actual-4/actual-native-packet.json']['sha256'],'actual_static_no_rig_guard_native_pass':True,'public':False}))
