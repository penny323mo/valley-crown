from pathlib import Path
import json,hashlib,zipfile,sys,io,shutil
P,M,A,Z,O=map(Path,sys.argv[1:6]);H=lambda b:hashlib.sha256(b).hexdigest();D=lambda b:{'bytes':len(b),'sha256':H(b)};B=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
base=json.loads(M.read_bytes());assert H(M.read_bytes())=='a732bde5ec3c565d38181db9acb3a5424ed57c15cc57f42f72b3b7687ea9672d' and base['file_count']==829 and not base['public'] and not base['publish']
assert {f.relative_to(P).as_posix() for f in P.rglob('*') if f.is_file()}==set(base['files']) and all(D((P/k).read_bytes())==v for k,v in base['files'].items())
pins={'runtime/dynamic-battle-scene.mjs':'c5f19104a1822e77b8184a74e7f479b6094ed228db144c790a504bd06f22d897','runtime/current-flag-physical-source.mjs':'33551a69b051927de1c62a86a0f92a127214172e54ce5ced3ad238b119b55736','vc-launch.js':'84c21610e09e63be520f42af4ab970f9e64cd73328912162ec74887e1457166e','vc-static-config.js':'832b27bb409809ff73f5127d98cc1d0fd9a7fc7274786c95c1bdf6b60fa34889'};delta={}
for n,h in pins.items():
 b=(A/n).read_bytes();assert H(b)==h,n;delta[n]=b
z=Z.read_bytes();assert len(z)==1294665 and H(z)=='e7838c645ac827ec712ad495f2ba78ca00a1ec1fc46060d12852c4770ebf1884'
with zipfile.ZipFile(io.BytesIO(z)) as q:
 assert q.testzip() is None and len(q.namelist())==len(set(q.namelist()))==58
 prefix='integrated-727-source-art-single-windows/actual/'
 rb=q.read(prefix+'receipt.json');assert H(rb)=='ace1a8882ea38bed3dc08533599d7a478aabfebb6a0cb5ef58c9d4555d5f48dd';r=json.loads(rb)
 for n,h in [('A0','2bb1f9a66ac1265311a5ee6e8601e1f4d3a7af02066e6abc6fb3ec5351e918e7'),('A1','2bb1f9a66ac1265311a5ee6e8601e1f4d3a7af02066e6abc6fb3ec5351e918e7'),('B','d8af61eae6ffcd93b7167f42a431f993080836a034c3803e1cd09a6b49493c76')]:assert H(q.read(prefix+'actual-native-flag-'+n+'.png'))==h
assert r['complete'] and r['errors']==r['denied']==[] and not r['public'] and not r['actual_live'] and r['actual_native_tick']==418 and r['actual_native_packet_sha256']=='220679e1f419a89a9f2e5fceaf5e680f486271a087cbb556ff6080231254f0a4' and r['actual_current_renderer_829_manifest_sha256']==H(M.read_bytes())
assert r['source']=={'runtime/dynamic-battle-scene-flag-physical.mjs':pins['runtime/dynamic-battle-scene.mjs'],'runtime/current-flag-physical-source.mjs':pins['runtime/current-flag-physical-source.mjs']}
assert len(r['checks'])==1;f=r['checks'][0];p=f['actualSourcePhysicalCurrentSupport'];assert f['actualExactNativeAndOtherSources'] and f['actualBaselineRepeatExact'] and f['changed']==248 and f['significant']==233 and f['outside']==0 and f['actualDraws']==[170,172] and p['actualNoHiddenGeometry'] and p['actualNoFallback'] and p['actualCurrentNativeMarkerRetained'] and p['sourceTriangles']==174 and p['sourceOriginalTriangles']==150 and p['sourceClippedTriangles']==16 and p['sourceWithheldTriangles']==8 and p['actualRenderedTriangles']==196
assert r['arms']['A0']['raw']['missing']==r['arms']['A1']['raw']['missing']==[{'id':'flag:1','kind':'flag:outer:team:1','reason':'actual full geometry footprint not currently visible'}] and r['arms']['B']['raw']['status']=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and r['arms']['B']['raw']['missing']==[]
assert all(x['device']['actual_backend']=='webgpu' and x['device']['actual_gpu_queue_completed'] and not x['device']['device_lost'] and x['device']['uncaptured_errors']==[] for x in r['arms'].values())
files=dict(base['files']);files.update({k:D(v) for k,v in delta.items()});assert len(files)==830 and len(set(files)-set(base['files']))==1
m=dict(base);m.update(schema='vc-private-actual-v281-ridge-current-flag-physical-830-live/1',file_count=len(files),payload_bytes=sum(x['bytes'] for x in files.values()),files=files,actual_prior_829_manifest_sha256=H(M.read_bytes()),actual_current_flag_physical_source_cpu_only=False,actual_current_flag_physical_gpu_pending=False,actual_current_flag_physical_gpu_qualified=True,actual_current_flag_physical_live_pending=True,actual_current_flag_physical_frozen_artifact_id=17943847434,actual_current_flag_physical_frozen_outer_sha256=H(z),actual_current_flag_physical_frozen_receipt_sha256=H(rb),actual_new_source_changed=sorted(delta),actual_new_source_added=sorted(set(files)-set(base['files'])),public=False,publish=False)
mb=B(m);print('actual live package',len(files),m['payload_bytes'],H(mb))
if str(O)!='/dev/null':
 O.mkdir(parents=True,exist_ok=False);Q=O/'package';Q.mkdir()
 for n,p in files.items():
  f=Q/n;f.parent.mkdir(parents=True,exist_ok=True)
  if n in delta:f.write_bytes(delta[n])
  else:shutil.copyfile(P/n,f)
  assert D(f.read_bytes())==p,n
 assert {f.relative_to(Q).as_posix() for f in Q.rglob('*') if f.is_file()}==set(files)
 (O/'actual-830-current-flag-physical-live-manifest.json').write_bytes(mb)
 (O/'actual-frozen-flag-proof-receipt.json').write_bytes(rb)
