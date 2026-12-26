from pathlib import Path
import json,hashlib,sys,zipfile
Q,R,P,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();O.mkdir(exist_ok=False)
np=json.loads((Q/'native-artifact-pins.json').read_bytes());assert np['artifact_id']==17896261662 and np['actual_terminal_native_success'] and np['actual_native_total_checks']==950
assert R.stat().st_size==np['outer_bytes'] and H(R.read_bytes())==np['artifact_sha256'];z=zipfile.ZipFile(R);assert z.testzip() is None;r=next(x for x in np['rows']if x['count']==4);raw=z.read(r['packet_member']);rece=z.read(r['receipt_member']);assert H(raw)==r['packet_sha256'] and H(rece)==r['native_receipt_sha256'] and z.read(r['exit_member']).strip()==b'0';(O/'resource-packet.json').write_bytes(raw);(O/'resource-receipt.json').write_bytes(rece)
pp=json.loads((Q/'actual-native-paid-pin.json').read_bytes());assert P.stat().st_size==pp['outer_bytes'] and H(P.read_bytes())==pp['outer_sha256'];z=zipfile.ZipFile(P);assert z.testzip() is None
for n in ['actual-native-packet.json','actual-native-same-state.png','receipt.json']:
 k='results/actual-4/'+n;b=z.read(k);assert H(b)==pp['members'][k]['sha256'];(O/n).write_bytes(b)
assert Z.stat().st_size==1658514 and H(Z.read_bytes())=='64d615dba77b0f8c3a76b9c5bb32bac34761d0c31e6e57f00e25676d292bfea8';z=zipfile.ZipFile(Z);assert z.testzip() is None;b=z.read('actual/actual-paid-village-three-same-state.png');assert H(b)=='6535c8badbdbb39cb7052253cdcaf4c94a11e82cbadb10ae6fb784791de12808';(O/'actual-r212-old-original.png').write_bytes(b)
