import pathlib,sys,zipfile,io,json,hashlib,base64,math
b=pathlib.Path(sys.argv[1]).read_bytes();H=lambda b:hashlib.sha256(b).hexdigest();assert len(b)==520326 and H(b)=='25c188562c6daea4baaa73f6c6d5a5b688caa046b24318c3603d23378e349733'
z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;p='results/actual-4/'
r0=z.read(p+'receipt.json');r=json.loads(r0);assert H(r0)=='c43f90c68bfa87e2eeecddccc4fc08912b08a33d9ed27c3fdf9537386d33b614' and r['checks']==65 and not r['failures'] and z.read(p+'actual.exit')==b'0\n'
orders=[q for q in r['advanced_facts']['actual_armour_train_and_complete'] if q['kind']=='train_armour'];assert len(orders)==4 and all(q['post_bank']==[q['pre_bank'][0]-55,q['pre_bank'][1]-18,q['pre_bank'][2]-32] and q['accepted'] for q in orders)
frames=[]
for label,size,digest,expected in [('paid-before-contact',277251,'953fb0bd98b4e10656032b272b734bcd25bef1fa01e8756acbedc54529007c66',[37,38]),('current-contact-both-factions',278251,'83e218a3daca5e1c65b97ec62f3b64c0bc6ba64617c3862947bde1d497e65caa',[37,38,39])]:
 raw=z.read(p+label+'.json');assert len(raw)==size and H(raw)==digest;s=json.loads(raw)
 assert s['active'] and s['lineage']==3 and s['seat']==0 and s['terrain']['radius']==128 and s['terrain']['width']==257 and not s['terrain']['hex']
 terrain=s['terrain'];cur=base64.b64decode(terrain['current_b64']);exp=base64.b64decode(terrain['explored_b64']);known=base64.b64decode(terrain['known_terrain_b64'])
 src=[a for a in s['actors'] if 'actual_armour_source' in a];assert [a['id'] for a in src]==expected
 assert all(a['kind']=='armour' for a in src) and not any(a['id'] in [39,40] for a in s['actors'] if label=='paid-before-contact')
 assert not any(a['id']==40 for a in src)
 rows=[]
 for a in src:
  k=a['actual_armour_source'];v=a['visual'];x,y=a['cell'];i=(y+128)*257+x+128
  assert cur[i]>0 and exp[i]>0 and known[i] in [1,2,3] and a['id']==k['id'] and a['team']==k['team'] and k['schema']=='vc-current-donor-polearm-source-v1'
  assert k['triangles']==6199 and k['skin_binds']==17 and k['native_skeleton_bones']==17 and math.isclose(k['root_scale'],.78,abs_tol=1e-6) and math.isclose(k['metallic'],.48,abs_tol=1e-6) and k['actual_source_path']=='res://art/frontier_donor/man-at-arms.glb'
  assert k['texture_variant']==('warden-atlas' if k['team']==0 else 'original-atlas') and k['clip']==v['clip'] and 0<=v['phase']<=k['duration'] and k['loop_mode']==1 and v['playing'] and v['speed']==1
  if k['team']==1:assert not any(f in a for f in ['hp','mode','cargo_amount','path','goal'])
  rows.append({'id':a['id'],'team':a['team'],'actual_cell':a['cell'],'actual_current_bytes':[cur[i],exp[i],known[i]],'actual_source':k,'actual_visual':v})
 f=next(t for t in r['actual_native_identity'] if t['label']==label);assert f['actual_same_default_off_authority'] and f['packet_sha256']==digest and f['source_rows']==src
 frames.append({'label':label,'tick':s['tick'],'sequence':s['sequence'],'packet_sha256':digest,'rows':rows})
print(json.dumps({'actual_native_checks':r['checks'],'actual_source_frames':frames,'actual_paid_fee_each':[55,18,32],'actual_moves':r['actual_role_moves'],'actual_storage_unchanged':True,'actual_browser_verified':False,'public':False},indent=2))
