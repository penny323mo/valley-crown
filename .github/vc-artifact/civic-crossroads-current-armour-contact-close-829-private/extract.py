import pathlib,sys,io,zipfile,hashlib,json,base64,math,struct
o_path=pathlib.Path(sys.argv[1]);meta=json.loads((o_path/'historical-armour-meta.json').read_bytes());job=json.loads((o_path/'historical-armour-job.json').read_bytes());assert meta['id']==17940134158 and meta['workflow_run']['id']==52022809138 and meta['workflow_run']['head_sha']=='97b6044bbe6f2524a32a7eb1e6c1dd799f68949f' and meta['size_in_bytes']==886916 and meta['digest']=='sha256:76aa32b442a7a7ba91e322c6823049ee3df9561239c3610f36ab0ce4fd00be45' and not meta['expired'] and job['id']==160850856075 and job['run_id']==52022809138 and job['conclusion']=='failure'
b=(o_path/'historical-armour.zip').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest();assert len(b)==886916 and H(b)=='76aa32b442a7a7ba91e322c6823049ee3df9561239c3610f36ab0ce4fd00be45'
z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;p='results/actual-4/'
r0=z.read(p+'receipt.json');o0=z.read(p+'contact-camera-observer.json');aa=z.read(p+'contact-camera-observed-before.json');bb=z.read(p+'contact-camera-observed-after.json');im=z.read(p+'contact-camera-observed-after.png')
assert (H(r0),H(o0),H(aa),H(bb),H(im))==('ac2d85fb9188f5dfe6bcb332297afbaca97689655b6d39e4466c07910fecabed','5012ffe61f8310f668a44d9470be2bd71bf3ef6e5eaf5be7245e55b32102370f','4fa6226ab75f975cfd8ffe8f4baa4f17028097c7c2278cc368fc930347292de5','82debb96a30ab67d333437c95ec4ef26ebd5d040b2ea98a0674bd4786525caad','dfd20b66f8134f3ff3174de25b1a58514a0b3ef62875da0f9cb6ddd282663045')
assert im[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',im[16:24])==(844,390) and len(bb)==539322
r,o,a,c=map(json.loads,[r0,o0,aa,bb]);assert r['checks']==72 and r['failures']==['actual unchanged native current model/fog, true native close camera'] and z.read(p+'actual.exit')==b'1\n'
assert a['tick']==c['tick']==1007 and a['session']==c['session']==1 and c['view']['orthographic_size']==12 and o['actual_center_error']<.001
assert set(k for k in a if a[k]!=c[k])=={'actors','native_ridge_art_current','sequence','terrain_art_current','view'}
assert a['hud']==c['hud'] and o['actual_authority_changed_keys'].keys()=={'actors'} and [q['id'] for q in o['actual_actor_model_diffs']]==[6,15]
def native_actor(a):return {k:v for k,v in a.items() if k not in ['visual','actual_armour_source']}
am={a['id']:native_actor(a) for a in a['actors']};cm={a['id']:native_actor(a) for a in c['actors']};assert set(am)==set(cm)
for id in am:
 if id not in [6,15]:assert am[id]==cm[id]
 else:
  assert set(k for k in am[id] if am[id][k]!=cm[id][k])=={'world'}
  assert sum(x!=y for x,y in zip(am[id]['world'],cm[id]['world']))==1 and max(abs(x-y) for x,y in zip(am[id]['world'],cm[id]['world']))<1.2e-7
assert all(q['accepted'] for q in o['actual_authorized_camera_actions']) and [q['request_id'] for q in o['actual_authorized_camera_actions']]==[1,2,3,4,5]
t=c['terrain'];cur=base64.b64decode(t['current_b64']);exp=base64.b64decode(t['explored_b64']);known=base64.b64decode(t['known_terrain_b64']);rows=[q for q in c['actors'] if q.get('actual_armour_source')];assert [q['id'] for q in rows]==[37,38,39]
v=c['view'];w,h=v['logical_rect'][2:];role=[]
for q in rows:
 x,y=q['cell'];i=(y+128)*257+x+128;assert [cur[i],exp[i],known[i]]==[255,128,1] and q['actual_armour_source']['team']==q['team'] and q['actual_armour_source']['clip']==q['visual']['clip']=='Idle'
 if q['team']==1:assert not any(k in q for k in ['hp','mode','cargo_amount','goal','path'])
 d=[q['world'][k]-v['position'][k] for k in range(3)];dot=lambda a:sum(x*y for x,y in zip(a,d));px=844*(.5+dot(v['basis'][0])/(12*w/h));py=390*(.5-dot(v['basis'][1])/12)
 role.append({'id':q['id'],'team':q['team'],'source':q['actual_armour_source'],'phase':q['visual']['phase'],'actual_base_css':[px,py],'inside_camera':0<=px<844 and 0<=py<390})
assert [q['id'] for q in role if q['inside_camera']]==[37,39]
assert c['outpost_stock_presentation']['valid'] and c['native_ridge_art_current']['eligible'] and c['settlement_authority']['eligible'] and c['ash_settlement_authority']['eligible']
(o_path/'historical-armour-native-contact-camera-observed-after.json').write_bytes(bb)
(o_path/'historical-armour-native-contact-camera-observed-after.png').write_bytes(im)
(o_path/'historical-armour-native-receipt.json').write_bytes(r0)
(o_path/'historical-armour-native-contact-camera-observer.json').write_bytes(o0)
print(json.dumps({'schema':'vc-native-current-armour-contact-close-independent-after-packet/1','actual_original_camera_gate':'HOLD tiny unrelated visual float position','actual_original_camera_state_bit_parity':False,'actual_current_after_packet_sha256':H(bb),'actual_current_after_packet_bytes':len(bb),'actual_original_native_png_sha256':H(im),'actual_same_native_model_cells_fog_bank_sources':True,'actual_non_target_visual_world_float_drift_max_m':1.1920928955078125e-7,'actual_camera_center_error_logical_px':o['actual_center_error'],'actual_camera_size':12,'actual_camera_same_after_packet_AB_permitted_scope':True,'actual_role_rows':role,'actual_native_only':True,'actual_browser_pending':True,'public':False},indent=2))
