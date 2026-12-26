from pathlib import Path
import json,hashlib,sys,re
P,Q,O=map(Path,sys.argv[1:]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();J=lambda f:json.loads(f.read_bytes())
prior=J(P/'receipt.json');new=J(Q/'receipt.json')
assert H(P/'receipt.json')=='283d9bc5c0cd00e0959ee5e87df41dc8cbfdd1f7c030ea1dbd2b1c4a6cbaa603' and H(P/'actual-native-packet.json')=='4d23c0945c12cbf75dea34be9fbc24c8908bcc9738de4020035a735824256bcd'
assert (Q/'actual.exit').read_text().strip()=='0' and new['checks']==prior['checks']==570 and not new['failures'];assert not re.search(r'(?m)^(?:ERROR:|SCRIPT ERROR:|Parse Error:|Shader compilation)',(Q/'actual.log').read_text())
for k in ['paid_facts','market_facts','advanced_facts','native_role_geometry']:assert prior[k]==new[k],k
def normalize(s):
 import copy
 x=copy.deepcopy(s);x.pop('session',None);x.pop('sequence',None)
 for a in x['actors']:
  if 'visual'in a:a['visual'].pop('phase',None)
 for k in ['lifecycle_commands','commands']:
  for row in x['hud'].get(k,[]):row.pop('token',None)
 return x
a=J(P/'actual-native-packet.json');b=J(Q/'actual-native-packet.json');assert a['tick']==b['tick']==3100 and normalize(a)==normalize(b)
assert all('visual' not in x for x in b['actors'] if x['kind']=='siege_crew') and all(x['visual']['clip'] in ['Idle','Walk','Run','Attack'] for x in b['actors'] if x['kind']=='armour')
q={'schema':'vc-actual-static-native-role-no-rig-wire-guard-pair/1','actual_model_receipt_exact':True,'actual_same_paid_model_and_fog_camera_pose_normalized':True,'only_normalization':'session,sequence,opaque button tokens, actual non-deterministic native AnimationPlayer.phase; clips and actor world position unchanged','prior_receipt_sha256':H(P/'receipt.json'),'new_receipt_sha256':H(Q/'receipt.json'),'prior_packet_sha256':H(P/'actual-native-packet.json'),'new_packet_sha256':H(Q/'actual-native-packet.json'),'new_actual_log_sha256':H(Q/'actual.log'),'strict_no_errors':True,'actual_static_ram_no_visual_field':True,'actual_rig_armour_clip_preserved':True,'actual_prior_engine_12_static_bridge_errors_removed':True,'public':False}
O.write_text(json.dumps(q,indent=2)+'\n');print(H(O))
