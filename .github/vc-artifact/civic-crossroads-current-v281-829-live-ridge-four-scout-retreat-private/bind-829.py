# Exact private 811+V281 native ridge candidate package, actual official donor.
# No remote/public or prior package overwrite. Full closure verification.
from pathlib import Path
import hashlib,json,sys,zipfile,shutil
P,M,A,Z,S,V,R,O=map(Path,sys.argv[1:]);assert not O.exists()
H=lambda b:hashlib.sha256(b).hexdigest()
B=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
D=lambda b:{'bytes':len(b),'sha256':H(b)}
J=lambda p:json.loads(p.read_bytes())
paths=lambda p:{f.relative_to(p).as_posix() for f in p.rglob('*') if f.is_file()}
base=J(M);assert H(M.read_bytes())=='74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873' and base['file_count']==811 and not base['public'] and not base['publish']
assert paths(P)==set(base['files']) and all(D((P/k).read_bytes())==v for k,v in base['files'].items())
assert H(A.read_bytes())=='fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8';a=J(A)
assert H(Z.read_bytes())=='bc62ab7ed17add32b82a925c86f59368f5df9bf50d04f2e1a200a9bcc36f9146'
assert a['pack']=={'bytes':57964884,'sha256':'391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0'} and a['entry_count']==1761 and a['exact_other_old_entries']==1759 and set(a['changed_old_non_scene'])=={'frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v26_current_outpost_stock_presentation.gdc'} and a['scene_count']==46 and a['uid_count']==849 and a['all_22_notice_bytes_unchanged'] and a['all_prior_46_scene_raw_exact'] and a['old_uid_raw_records_exact'] and a['candidate_notice_exact_bounded_semantics'] and not a['publish'] and not a['release_ready'] and a['native_and_headless_scope_proof_sha256']=='ee2a72e6086d579635c814eaeed3fdc200f6beba20ffaa915e64a7b729d136e4'
z=zipfile.ZipFile(Z);assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
pck=z.read('index.pck');assert D(pck)==a['pack']
for n in ('index.wasm','index.js','index.audio.worklet.js','index.audio.position.worklet.js'):assert D(z.read(n))==base['files'][n],n
delta={'index.pck':pck}
pins={
 'runtime/dynamic-battle-scene.mjs':'ea6e80957fe9017ae0279559d5dc2e3486777a0dcf398b188eb43b276f5a47a4',
 'runtime/current-woods-pilot.mjs':'6af00186f9bd4b17bca4055816a920c3ae5adedf2c27c5064b77371d96a162f5',
 'runtime/current-native-ridge-live.mjs':'21d8569db07015b49f98baf7920698740baa6e644ee5b3cecc84782981a4b081',
 'runtime/current-native-ridge-physical-fog-edge.mjs':'18308adc3d83a34e98faaa9029b7d766d0f63ec6f45116ed29dd446652c5a852',
 'runtime/physical-fog-distance.mjs':'1156593e6fb29274e15d193d9ad175a100c5e2b8113d23f5e646f923ce89cf7d',
 'runtime/current-outpost-stock-pilot.mjs':'c571dbca3a624927a5f349e7a8655031fe449b78f7c6fa68e1b9b31aa6848ca1',
 'runtime/current-outpost-stock-authority.mjs':'b8202f3adb765c9db6175e50816fa31aee298e0d06af74100fe7308b2e96b041',
 'runtime/hosted-integrate.mjs':'56051a831495362a41f0024ae57d7696e30f6df0c53cd9f6832ac23a393131e7',
 'vc-launch.js':'3fda488958edf958f6e65bcc249ab443b378200513901c5241d1625c8bce891c'}
for n,h in pins.items():
 b=(S/n).read_bytes();assert H(b)==h,n;delta[n]=b
cat=(V/'catalog.json').read_bytes();assert H(cat)=='3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6'
c=json.loads(cat);assert c['actual_native_source_only'] and c['actual_6_source_geometry_verified'] and not c['actual_webgpu_qualified'] and not c['public']
delta['assets/outpost-stock/catalog.json']=cat
for r in [c['source_decor_shader']]+[n['geometry'] for n in c['rows'].values()]:
 f=V/r['file'];b=f.read_bytes();assert D(b)=={'bytes':r['bytes'],'sha256':r['sha256']};delta['assets/outpost-stock/'+r['file']]=b
assert len([n for n in delta if n.startswith('assets/outpost-stock/')])==8
for n,h,size in [('photo-ore-cluster_boulder_01_diff_1k.jpg','46fe73926a2cdd7f386e142c40cea3e7a6a064dccc53d4018e9b1cc238378cb4',57554),('photo-ore-cluster_boulder_01_nor_gl_1k.jpg','ffca4388e2fa119f68ab54016132ddc123bd72847f9075eb3d0a91245572c539',65066),('photo-ore-cluster_boulder_01_arm_1k.jpg','145704e511e01c93c8762dd0291f4c6e553afa42ed21cc5b2f3e6274cf8b72fc',33394),('meadow_photo.jpg','2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2',176486)]:
 f=R/'rebuild/art'/('civic' if n=='meadow_photo.jpg' else 'landscape')/n;b=f.read_bytes();assert D(b)=={'bytes':size,'sha256':h};delta['assets/native-ridge/'+n]=b
proof=dict(schema='vc-private-native-ridge-four-detached-source-gate/1',actual_native_official_artifact_id=17934212451,actual_native_official_outer_sha256='9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397',actual_native_official_reference_sha256=H(Z.read_bytes()),actual_native_official_audit_sha256=H(A.read_bytes()),actual_native_official_pack=a['pack'],actual_frozen_native_packet_sha256='0aba126bbbf30c15090d667f5fd6332c033323dec02c0bfef54f66f21abd6ba9',actual_detached_webgpu_artifact_id=17934291752,actual_detached_webgpu_outer_sha256='1bfc8460a7da9114622e18cc9b23e70b9a2d2b4ac910eb4758aff19bb63bd826',actual_detached_webgpu_receipt_sha256='1a385095931b3f5d32c5cf9d05b0eaa75980cfe9911aee3fa7d8bf1075b380fe',actual_native_rows=68,actual_native_triangles=272,actual_gpu_current_source_frozen_qualified=True,actual_live_pending=True,actual_source_license='Rico Cilliers / Poly Haven Boulder01 CC0; retained original LANDSCAPE-CREDITS and native meadow source',private=True,public=False,publish=False)
delta['assets/native-ridge/ACTUAL-DETACHED-RIDGE-PROOF.json']=B(proof)
v=J(P/'assets/verified-assets.json');assert H((P/'assets/verified-assets.json').read_bytes())=='5156174493025b857e9580cb169b048b7dfe9ea7402d8b88c99593540907323f'
for n,b in delta.items():
 if n.startswith('assets/'):assert n[7:] not in v['files'];v['files'][n[7:]]=D(b)
v.update(actual_current_native_ridge_frozen_webgpu_qualified=True,actual_current_native_ridge_live_pending=True,actual_current_native_outpost_stock_live_pending=True,actual_current_native_ridge_frozen_proof_sha256=H(delta['assets/native-ridge/ACTUAL-DETACHED-RIDGE-PROOF.json']))
delta['assets/verified-assets.json']=B(v)
s=(P/'index.html').read_bytes();needle=b'"index.pck":57954456';assert s.count(needle)==1;delta['index.html']=s.replace(needle,b'"index.pck":57964884',1)
s=(P/'vc-static-config.js').read_bytes().decode('utf8');lead='(()=>{const q=';end=s.index(';for(const p of Object.values(q.assets))');cfg=json.loads(s[len(lead):end]);assert not cfg['public'] and cfg['backend']=='webgpu' and cfg['namespace']=='vc-three-v1' and cfg['pck_sha256']==base['files']['index.pck']['sha256'];cfg['pck_sha256']=a['pack']['sha256']
for n,b in delta.items():
 if n.startswith('assets/'):cfg['assets'][n[7:]]=D(b)
cfg.update(private_actual_outpost_stock_opt_in=True,private_actual_native_ridge_art_opt_in=True);delta['vc-static-config.js']=(lead+json.dumps(cfg,separators=(',',':'),ensure_ascii=False)+s[end:]).encode()
files=dict(base['files']);files.update({k:D(b) for k,b in delta.items()});assert len(files)==829 and len(set(files)-set(base['files']))==18
O.mkdir();Q=O/'package';Q.mkdir()
for n,p in files.items():
 f=Q/n;f.parent.mkdir(parents=True,exist_ok=True)
 if n in delta:f.write_bytes(delta[n])
 else:shutil.copyfile(P/n,f)
 assert D(f.read_bytes())==p,n
assert paths(Q)==set(files);m=dict(base);m.update(schema='vc-private-actual-native-v281-ridge-four-live-829-static/1',file_count=len(files),payload_bytes=sum(x['bytes'] for x in files.values()),files=files,actual_prior_811_manifest_sha256=H(M.read_bytes()),actual_current_native_ridge_official_pack=a['pack'],actual_current_native_ridge_official_audit_sha256=H(A.read_bytes()),actual_current_native_ridge_native_reference_sha256=H(Z.read_bytes()),actual_current_native_ridge_frozen_proof_sha256=H(delta['assets/native-ridge/ACTUAL-DETACHED-RIDGE-PROOF.json']),actual_current_native_ridge_live_pending=True,actual_current_native_outpost_stock_live_pending=True,actual_current_live_scope='private four player current native ridge scout/retreat candidate only',actual_new_source_changed=sorted(delta),actual_new_source_added=sorted(set(files)-set(base['files'])),public=False,publish=False)
f=O/'actual-v281-ridge-four-candidate-manifest.json';f.write_bytes(B(m));print('package',H(f.read_bytes()),len(files),m['payload_bytes'],'private candidate only')
