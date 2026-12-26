# Exact detached stage V2 source materialization. No native boot or input.
from pathlib import Path
import json,hashlib,zipfile,sys,io
Q,F,P,T,V,O=map(Path,sys.argv[1:7]);arm=sys.argv[7];assert arm in ['four','warehouse'] and not O.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
pins={'four':(979293,'645cd7d628ec7a01d4ca8ef33ceebe1606395e1a2801291f7bf9a0039f823c9c','06ecf3e5c2ee81b5e6ffd8a14d8ac8cbd91e907f877648f4360c2dee765198d8','3ae607fd187d59bff5640e732cfbff99c0e0e4ffa121c2fdd02e52b384bd67d8',51048,['housing','barracks','stable','market']),'warehouse':(598122,'f450653ebb76bc6841f1e87b4200e78d9d133b4c21fe34fb15776eefe165c259','5a9cddc81f8d78c84dc64846bdecaf9cc3dbcfa2d39af7afa0a7253137b1feba','688342ff2db90673c2d02ec208969c7412f0b42e743b51080cacf929b72a71c8',16428,['storehouse'])}
pt=pins[arm];pb=P.read_bytes();tb=T.read_bytes();v=V.read_bytes()
assert R(pb)=={'bytes':pt[0],'sha256':pt[1]} and R(tb)=={'bytes':1147205,'sha256':'5a1da45fd0546e71de72847ac845e64bfbec4feab0cbef23bf7a0cefdf46f7d9'} and R(v)=={'bytes':368205,'sha256':'2753c2cc050604490c541916c08ea2d233190e072a63e7f7771bbe4c45417c80'}
O.mkdir();pack=O/'candidate';pack.mkdir();stage=O/'stage';stage.mkdir();tex=stage/'stage-texture-assets';tex.mkdir()
pinned_packets={}
with zipfile.ZipFile(io.BytesIO(pb)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 b=z.read('native/receipt.json');a=z.read('native/independent-native-scope.json');assert H(b)==pt[2] and H(a)==pt[3];j=json.loads(b);audit=json.loads(a)
 assert j['checks']==pt[4] and not j['failures'] and j['actual_storage_unchanged'] and j['actual_bridge_source_sha256']=='62e12b40e0753f2edabedc021b97088ce24c046f72d00eb23c7518b19ba5200a' and audit['actual_complete']
 all_native=j['actual_full_current_packets'];assert len(all_native)==(20 if arm=='four' else 10)
 for m in all_native:
  k=m['kind'];phase=m['phase'];key=k+'-phase'+str(phase)
  name=m['file'];assert name=='actual-full-current-'+key+'.json' and phase in range(5) and m['actual_native_camera_center_in_view'] and m['actual_native_camera_unchanged'] and m['actual_native_camera_viewport']==[0,0,1168,540]
  raw=z.read('native/'+name);assert R(raw)=={'bytes':m['bytes'],'sha256':m['sha256']}
  q=json.loads(raw);assert q['view']['logical_rect']==[0,0,1168,540] and q['sequence']==m['sequence'] and q['tick']==m['tick'] and q['session']==m['session'] and q['lineage']==3 and q['seat']==0 and q['active']
  own=[x for x in q['sites'] if x['id']==m['id'] and x['kind']==k and x['owner']==0];assert len(own)==1 and own[0]['done']==(phase==4)
  if phase<4:assert own[0]['construction_art_pose']['native_halted']==False and own[0]['construction_art_pose']['construction_progress']=={'schema':'vc-current-native-construction-progress/1','basis':'actual_paid_work_milestone','phase':phase,'phase_count':4}
  else:assert 'construction_art_pose' not in own[0]
  source=[x for x in j['stage_rows'] if x['kind']==k and x['id']==m['id'] and x['role']=='own' and x['phase']==phase and x['tick']==m['tick']];assert len(source)==1
  rr=z.read('native/'+source[0]['file']);assert H(rr)==source[0]['sha256'] and json.loads(rr)['site_wire']==own[0]
  if k in pt[5]:
   assert key not in pinned_packets;(pack/name).write_bytes(raw);pinned_packets[key]=m
 assert list(pinned_packets)==[k+'-phase'+str(p) for k in pt[5] for p in range(5)]
 (O/'actual-source-receipt.json').write_bytes(b);(O/'actual-source-independent-scope.json').write_bytes(a)
with zipfile.ZipFile(io.BytesIO(tb)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));a=z.read('independent-native-stage-textures.json');r=z.read('receipt.json');assert a==(F/'independent-native-stage-textures.json').read_bytes() and H(a)=='70f22b4a2d2abc100fec6da6f0fac1cfd168bf1f2d62df7a9f7e2bed08990c69' and H(r)=='f9e0a8c911f38c3af8b25c0952e107917dc0075e93ad714e20ae4780ff1cbd02'
 audit=json.loads(a);manifest=(F/'actual-stage-texture-manifest.json').read_bytes();assert R(manifest)=={'bytes':2200,'sha256':'f3d2d938c504f608dec4a46fe5ceadb49063b487186837983dabefec7eab723c'};m=json.loads(manifest)
 assert audit['actual_all_three_exact_rgba8'] and not audit['public']
 for k,f in [('soil','soil'),('timber','boards'),('stone','ashlar')]:
  b=z.read(k+'.png');raw=z.read(k+'.rgba');q=m['textures'][f];assert R(b)=={w:q[w] for w in ['bytes','sha256']} and H(raw)==q['decoded_rgba_sha256'] and len(raw)==512*512*4
  (tex/q['file']).write_bytes(b)
 (tex/'manifest.json').write_bytes(manifest)
for folder,n,sha in [(Q,'dynamic-battle-scene.mjs','f6e836836aea4046f6755dec8446e57653b07491e383de530e48b531a36c8a45'),(F,'native-construction-stage-contract.mjs','45e440d7214659c6930c0e9c0a653a3aa3baa94e89a7e3848984cc6ccfde24fa'),(F,'current-native-construction-stage.mjs','97a81ca3b81568d7e231e307875c97844ebf15ca67cf625da537f95a946c0d03'),(Q,'native-construction-source-art-contract.mjs','59b95d0293ea729baef87bd08e23f4f674a5f9fdb67cfd592e0eee7378e1975a'),(Q,'current-construction-progress-geometry.mjs','538ec5fcda4432cada9ddef818d8f3cff20c7eb36f1673017df61a63e7e05e14'),(Q,'current-native-construction-source-art.mjs','0d2b789db61d4496879ac7ea31cb5a9ff381baa559dee2eba936f8e544cb3d38')]:
 b=(folder/n).read_bytes();assert H(b)==sha;(stage/n).write_bytes(b)
(stage/'actual-stage-prototypes-v2.json').write_bytes(v)
result={'schema':'vc-actual-native-stage-v3-full-detached-materialization/1','arm':arm,'packets':pinned_packets,'actual_source_current_packets_exact':True,'actual_all_native_packet_count':len(all_native),'actual_native_receipt_sha256':pt[2],'actual_native_independent_scope_sha256':pt[3],'actual_material_texture_exact':True,'actual_five_prototype_manifest_sha256':H(v),'files':{p.relative_to(O).as_posix():R(p.read_bytes()) for p in sorted(O.rglob('*'))if p.is_file()},'public':False}
(O/'materialization.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode());print(H((O/'materialization.json').read_bytes()))
