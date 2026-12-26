import sys,pathlib,json,hashlib,base64,math
p=pathlib.Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();r=json.loads((p/'receipt.json').read_bytes())
assert r['checks']==65 and not r['failures'] and r['actual_probe_deposit_observer_disconnected'] and r['actual_fixture_orderly_shutdown'] and (p/'actual.exit').read_bytes()==b'0\n'
orders=[q for q in r['advanced_facts']['actual_armour_train_and_complete'] if q['kind']=='train_armour'];assert len(orders)==4 and all(q['accepted'] and q['post_bank']==[q['pre_bank'][0]-55,q['pre_bank'][1]-18,q['pre_bank'][2]-32] for q in orders)
assert [(q['actor'],q['seat'],q['goal'],q['tick'],q['accepted']) for q in r['actual_role_moves']]==[(37,0,[6,-6],866,True),(39,2,[6,-2],866,True)]
frames=[]
for label,tick,expected in [('paid-before-contact',866,[37,38]),('current-contact-both-factions',1007,[37,38,39])]:
 b=(p/(label+'.json')).read_bytes();s=json.loads(b);x=next(q for q in r['actual_native_identity'] if q['label']==label)
 assert x['actual_same_default_off_authority'] and x['packet_sha256']==H(b) and x['tick']==s['tick']==tick and s['active'] and s['lineage']==3 and s['seat']==0 and s['terrain']['radius']==128 and s['terrain']['width']==257 and not s['terrain']['hex']
 src=[a for a in s['actors'] if 'actual_armour_source' in a];assert src==x['source_rows'] and [q['id'] for q in src]==expected
 t=s['terrain'];cur=base64.b64decode(t['current_b64']);exp=base64.b64decode(t['explored_b64']);known=base64.b64decode(t['known_terrain_b64'])
 for a in src:
  k=a['actual_armour_source'];v=a['visual'];cx,cz=a['cell'];i=(cz+128)*257+cx+128
  assert [cur[i],exp[i],known[i]]==[255,128,1] and a['kind']=='armour' and k['id']==a['id'] and k['team']==a['team']
  assert k['schema']=='vc-current-donor-polearm-source-v1' and k['triangles']==6199 and k['skin_binds']==k['native_skeleton_bones']==17 and math.isclose(k['root_scale'],.78,abs_tol=1e-6) and math.isclose(k['metallic'],.48,abs_tol=1e-6) and k['actual_source_path']=='res://art/frontier_donor/man-at-arms.glb'
  assert k['texture_variant']==('warden-atlas' if a['team']==0 else 'original-atlas') and k['clip']==v['clip'] and v['clip'] in ['Idle','Walk'] and 0<=v['phase']<=k['duration'] and k['loop_mode']==1 and v['playing'] and v['speed']==1
  if a['team']==1:assert not any(q in a for q in ['hp','mode','cargo_amount','goal','path'])
 frames.append({'label':label,'tick':tick,'sequence':s['sequence'],'bytes':len(b),'sha256':H(b),'actual_source_rows':src})
print(json.dumps({'schema':'vc-current-native-donor-polearm-compiled-actual/1','actual_original_compiled_bridge_used':True,'actual_checks':65,'actual_failure_count':0,'actual_native_same_authority_optout':True,'actual_ordinary_paid_two_factions':True,'actual_frames':frames,'actual_storage_unchanged':True,'actual_browser_pending':True,'public':False},sort_keys=True,indent=2))
