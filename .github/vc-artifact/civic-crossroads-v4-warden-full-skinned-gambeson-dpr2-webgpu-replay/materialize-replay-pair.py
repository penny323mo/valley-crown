from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,sys,struct,zlib,base64
Q,M,A=map(Path,sys.argv[1:]);R=M/'transfer/runtime';P=M/'actual-native-close';assert not P.exists();P.mkdir()
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda p:{'bytes':p.stat().st_size,'sha256':H(p.read_bytes())}
J=lambda p:json.loads(p.read_bytes())
pin=J(Q/'actual-native-replay-pins.json');assert pin['actual_native_only'] and pin['private'] and not pin['public'] and row(A)==pin['artifact']['outer']
with ZipFile(A) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for target,r in pin['members'].items():
  assert '/' not in target and '..' not in target
  b=z.read(r['member']);assert len(b)==r['bytes'] and H(b)==r['sha256'];(P/target).write_bytes(b)
 assert z.read('results/candidate/actual.exit')==b'0\n'
assert not any(x in (P/'actual-native.log').read_bytes() for x in [b'SCRIPT ERROR',b'ERROR:',b'Parse Error',b'HOLD '])
base={'riverwood-authority.mjs':'aa57c92714c5ce4b346e6a624eca234a3a2628e9b3f60942a4383dde70a3d833','bridge-client.mjs':'3353dec2ca2d34146e4ad2da0ba4d0deae2027834127cc3c569957e782cd64f3','dynamic-battle-scene.mjs':'57d5a7188ffa84d4c157a6d3651d77e9eee30da08befb578ea26152017c44fe8','tevy-pilot.mjs':'62aab2c1406c3ab2337b2a5d1d20d9d56df7eb78acd59eb2029827e2d7ebb0fb','current-barracks-pilot.mjs':'b79782ebe9cf2a51354aef9ecef51645fd094086317c814bc8d462d56c0b995f'}
assert all(H((R/k).read_bytes())==v for k,v in base.items())
over={'riverwood-authority.mjs':'c313ef508da80b919e185b541b94363f5be53e0cf33f4284a829ef354c702f1f','bridge-client.mjs':'cb4b0ef9ced270711a0277417cbee40234da2142116c16991858e6848061c530','dynamic-battle-scene.mjs':'6e1b947fc23ed4e0b03d130ef1f20b29ca2d1e6d3f2d251b63be439011fd7ee6','tevy-pilot.mjs':'0774e29f31c2aab4c2a0beaf8e6b59cb7a820bc307605db16a718c385d4df936','current-barracks-pilot.mjs':'2a37135e86e78cd3b5aa77be8d85a61a0be431137fee8742f927c34e513a7923','mature-house-frontage.mjs':'5f0c6ecfef0921d368b7fbc321f74617e7dd5873ba2bd847e5fd7bece1e9d730','mature-house-frontage-geometry.mjs':'b175371e24a1ab0478826b1d09836b1c70996795bb7d6f5b29a2bc2bc187f405','mature-garrison-frontage.mjs':'3413f7d0608e315c87a935345682184306f01170c5d23db6cd67993fb7dac8f0','mature-garrison-geometry.mjs':'5f00d8ae689a2dd925d488959e90f97fb48dad11742bdb9726c4504c97a512b7'}
assert all(H((Q/k).read_bytes())==v for k,v in over.items())
assert pin['actual_native_full_packet_sha256']==H((P/'actual-v4-native-paid-spear-close-packet.json').read_bytes()) and pin['independent_native_audit_sha256']==H((P/'independent-native-close-audit.json').read_bytes())
assert (Q/'actual-native-replay-pin.mjs').read_text()=='export const ACTUAL_NATIVE_REPLAY_PIN=Object.freeze('+json.dumps(pin,sort_keys=True,separators=(',',':'))+');\n'
shutil.copyfile(Q/'actual-native-replay-pins.json',M/'actual-native-replay-pins.json')
manifest={}
for arm in ['old','new']:
 d=M/('replay-'+arm);assert not d.exists();d.mkdir()
 for f in sorted(R.glob('*.mjs')):shutil.copyfile(f,d/f.name)
 for k in list(over)+['actual-native-replay-pin.mjs']:shutil.copyfile(Q/k,d/k)
 manifest[arm]={p.name:row(p) for p in sorted(d.glob('*.mjs'))}
a,b=manifest.values();assert a==b
(M/'pair-runtime-manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
# Reconstruct the exact derivative without platform-specific image/numerical libraries.
assets=M/'transfer/assets';original=(assets/'roles/spear-team0.glb').read_bytes();originalcat=assets/'assembled-catalog.json';old=J(originalcat);verified=J(assets/'verified-assets.json')
import os
rawcat=originalcat.read_bytes();expected_catalog={'bytes':53201,'sha256':'ffdecb37053a377e08ed23732020be38d98503e8fbe5801c3f91cfa0f4092e32'} if os.name=='nt' else {'bytes':51742,'sha256':'852883cb11cad5fb2cc4c1af268d275fd98cb098d16f2e888b73ac68d9e5709f'}
assert row(originalcat)==expected_catalog and H(rawcat)==verified['catalog_sha256'] and H(rawcat.replace(b'\r\n',b'\n'))=='852883cb11cad5fb2cc4c1af268d275fd98cb098d16f2e888b73ac68d9e5709f'
assert H(original)=='10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293' and len(original)==1433152
delta=J(Q/'gambeson-exact-tail-meta.json');assert H((Q/'gambeson-exact-tail-meta.json').read_bytes())=='cfb01ba9c372558f13906d6af805544eb56dfb7176f65ea4c1ecbd2560a93d26'
assert delta['original_role_sha256']==H(original) and delta['source_helmet_sha256']=='6bf2b4d3dc0a4346f74b9b9a13031dd8cf4ab2cc8124e7a150b804a4938871bb' and delta['source_generator_sha256']==H((Q/'build_warden_gambeson.py').read_bytes()) and delta['cpu_receipt_sha256']==H((Q/'actual-cpu-gambeson-source-receipt.json').read_bytes()) and delta['clip_fit_sha256']==H((Q/'actual-sampled-clip-fit.json').read_bytes()) and delta['private'] and not delta['public']
fit=J(Q/'actual-sampled-clip-fit.json');assert fit['sampled_original_triangular_surface_clearance_pass'] and fit['actual_sampled_frames']==105 and fit['actual_source_candidate_sha256']==delta['candidate_sha256'] and not fit['actual_webgpu_visual_pass'] and not fit['public']
oldn=struct.unpack_from('<I',original,12)[0];oldbin=original[28+oldn:];assert oldn==delta['original_json_bytes'] and len(oldbin)==delta['original_binary_bytes']
parts={}
for n,r in delta['transport_parts'].items():
 assert row(Q/n)==r;parts[n]=(Q/n).read_bytes().strip()
j=zlib.decompress(base64.b64decode(parts['candidate-json-zlib.b64'],validate=True));tail=base64.b64decode(parts['candidate-bin-append-01.b64']+parts['candidate-bin-append-02.b64'],validate=True)
assert len(j)==delta['candidate_json_bytes'] and H(j)==delta['candidate_json_sha256'] and len(tail)==delta['candidate_appended_binary_bytes'] and H(tail)==delta['candidate_appended_binary_sha256']
binary=oldbin+tail;c=struct.pack('<4sII',b'glTF',2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary
assert len(c)==delta['candidate_bytes']==1515956 and H(c)==delta['candidate_sha256']=='5cef888219e05610f67e5ef029d81d6fbc5f4f5e39b17b844173ac5f9e969477'
a,b=json.loads(original[20:20+oldn]),json.loads(j)
assert all(a[k]==b[k] for k in ['animations','skins','scenes','textures','samplers']) and all(x==b['nodes'][i] for i,x in enumerate(a['nodes']) if i!=31) and {**b['nodes'][31],'mesh':2}==a['nodes'][31]
assert all(x==b['meshes'][i] for i,x in enumerate(a['meshes']) if i not in (0,1)) and a['meshes'][0]['primitives']==b['meshes'][0]['primitives'][:2]
assert all(x==b['materials'][i] for i,x in enumerate(a['materials']) if i not in (2,4,5))
assert all(x==b['images'][i] for i,x in enumerate(a['images']) if i!=1)
assert a['accessors']==b['accessors'][:len(a['accessors'])] and a['bufferViews']==b['bufferViews'][:len(a['bufferViews'])]
assert b['accessors'][b['meshes'][1]['primitives'][0]['indices']]['count']==1800 and b['accessors'][b['meshes'][0]['primitives'][-1]['indices']]['count']==2100
(M/'candidate-warden-spear.glb').write_bytes(c)
candidate=json.loads(originalcat.read_bytes());source=[r for r in old['roles'] if r['key']=='actor:spear:0'];assert len(source)==1 and source[0]['sha256']==H(original) and source[0]['actual_reusable_audit'] and source[0]['actual_joint_count']==25
for q in source[0]['source_license_pins']:
 f=assets/q['file'];assert f.is_file() and row(f)=={'bytes':q['bytes'],'sha256':q['sha256']}
i=next(i for i,q in enumerate(candidate['roles']) if q['key']=='actor:spear:0');r=candidate['roles'][i]
r.update(file='roles/spear-team0-warden-gambeson-private.glb',bytes=len(c),sha256=H(c),private_original_warden_skinned_gambeson_derivative=True,actual_native_source_sha256=H(original),actual_native_candidate_export_claim=False,actual_cpu_source_receipt_sha256=delta['cpu_receipt_sha256'],actual_sampled_clip_fit_sha256=delta['clip_fit_sha256'])
assert all(candidate[k]==old[k] for k in old if k!='roles') and all(q==old['roles'][i0] for i0,q in enumerate(candidate['roles']) if i0!=i)
cat=M/'candidate-assembled-catalog.json';cat.write_bytes((json.dumps(candidate,sort_keys=True,indent=2)+'\n').encode());assert row(cat)=={'bytes':52209,'sha256':'b784ea7be26dc2d8b472613bde7dc455fe5235e85531344a69dc4a84de80c427'}
proof={'schema':'vc-private-warden-skinned-gambeson-actual-source-reconstruction/1','source_role_sha256':H(original),'candidate_glb':row(M/'candidate-warden-spear.glb'),'original_catalog':row(originalcat),'candidate_catalog':row(cat),'only_exact_role_row_changed':True,'actual_original_rig_nodes_except_retired_mesh_skins_clips_and_prior_binary_exact':True,'actual_sampled_clip_fit_sha256':delta['clip_fit_sha256'],'actual_sampled_clip_fit_pass':True,'actual_original_source_license_pins_retained':source[0]['source_license_pins'],'candidate_native_export_claim':False,'actual_renderer_pass':False,'public':False}
(M/'private-warden-role-materialization.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')