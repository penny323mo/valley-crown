import sys,zipfile,json,hashlib
from pathlib import Path
P,Z,O=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();p=J(P);b=Z.read_bytes();assert len(b)==p['outer_bytes'] and H(b)==p['outer_sha256']
O.mkdir(exist_ok=False)
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for name,r in p['actual_member_pins'].items():
  raw=z.read(name);assert len(raw)==r['bytes'] and H(raw)==r['sha256'];f=O/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
r=J(O/'actual/receipt.json');n=J(O/'native/actual-native-proof.json');s=J(O/'native/actual-native-packet.json')
assert r['actual_game_renderer_pass'] and r['actual_paid_completed_barracks_present'] and r['actual_backend']=='webgl2' and not r['errors'] and n['same_prior_control_and_model_marks'] and n['actual_controlled_paid_model_not_raw_ui']
assert r['source_packet_sha256']==n['packet_sha256']==p['actual_member_pins']['native/actual-native-packet.json']['sha256'] and s['tick']==601 and s['session']==1 and s['sequence']==7
