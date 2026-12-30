from pathlib import Path
import hashlib,json
B=Path('/workspace/scratch/539b1a9434de/vc-r125-four-ground-ore-meta-private-source')
W=B.parent/'vc-r125-opening-ore-ground-web'
R=Path('/tmp/vc-r126-prep/native-foliage-real-quality')
O=Path(__file__).parent/'overlay-final'
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p,sha):
 assert p.is_file() and not p.is_symlink(),p
 b=p.read_bytes();assert H(b)==sha,(str(p),H(b),sha);return b
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def encode(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
PINS={
 'source-receipt.json':'b365c6596dafc33f7d9a72a5a69e8ce4905b844a462548ea31ccd45d05d529d4',
 'actual-import-receipt.json':'0117accd33fa238453fca611cfe4460a20cb52a2cdc527620e8e93eddfd1f964',
 'actual-source-files.json':'a18bc7e14c923c10fd3ff5804af1d5d8f6dbd62559a2314a3fe1534566742f86',
 'actual-import-files.json':'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b',
 'actual-full-files.json':'96d42a6690517bd8a650bc32bd2fc2d5fedf10d5650bad032f315510cd5e638f',
 'actual-ground-native-receipt.json':'68f1c7050231ab761f5ecc00d51b927a0fda75e61935a0c39a42207958327179',
 'exact-source-dedup-ledger.json':'3007d0fd173f9fcc21da5595d5c16e7f7d757e678bc1d1c59a7b6c6ca5ceac27'}
records={n:json.loads(read(B/n,h)) for n,h in PINS.items()}
src=records['actual-source-files.json'];imp=records['actual-import-files.json'];full=records['actual-full-files.json'];r=records['actual-import-receipt.json']
assert r['actual_import_exit']==0 and r['source_receipt_sha256']==PINS['source-receipt.json'] and r['source_files_sha256']==PINS['actual-source-files.json'] and r['import_files_sha256']==PINS['actual-import-files.json'] and r['full_files_sha256']==PINS['actual-full-files.json'] and len(src)==2403 and len(imp)==788
assert all(full[k]==v for k,v in src.items()) and all(full[k]==v for k,v in imp.items())
strict=read(R/'strict/source-receipt.json','6da3d41a076cf073872ce061f6a9653fbb6b5de46ebe89f2eff11d5d2fa7ddb7')
prior=read(R/'source-receipt.json','7a9b067d0b1ea09679cedce0c621ea1578c075f13209adfad4a102d34baffd91')
audit=read(R/'actual-leaf-source-audit.json','3245d325d184940c1c8d09b81758fa701ca8caa2414dcadf2b05514cc2ea80ce')
cfg=read(B/'project/project.godot',src['project.godot']);assert H(cfg)=='2ffbdb43878d530ebecd59cd1e59020f5ea2ddacf4c6cb01d5b8720f7d534d42'
n='frontier_r82_native_environment.gd';actual=read(B/'project'/n,src[n]);assert H(actual)=='b983ace5066956edae59e8e5a77ebc0ff49ce24f4720d1121073f7d7ac1ba968'
old=read(B.parent/'vc-r124-four-cinematic-ore-forge-private-source/project'/n,'b7617e9f39e71dc425c426c229d3e7bb92b261f4d68dbad2bdb4fd7e8861e863').decode()
new_ground_line=next(x for x in actual.decode().splitlines() if x.startswith('const GROUND_SHAS='))
old_ground_line=next(x for x in old.splitlines() if x.startswith('const GROUND_SHAS='))
ground_field='"ground_photo_response_profile":"vc-r125-original-photo-forward/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "",'
anchor='"normal_source_pixels":[2048,2048] if current_ground else [],'
# Prove actual R125 changed only these expected two anchors from R124 env.
assert one(one(old,old_ground_line,new_ground_line),anchor,ground_field+anchor).encode()==actual
r126=read(R/'strict'/n,'e33ea36991e53a8a7f075421a1069fc8e7654f32006f5a9ecc3acc932a974d8a').decode()
env=one(one(r126,old_ground_line,new_ground_line),anchor,ground_field+anchor).encode()
assert one(one(env.decode(),new_ground_line,old_ground_line),ground_field,'').encode()==r126.encode()
# All actual R125 ground support and meta-fix sources remain byte-identical.
guard_names=list(records['source-receipt.json']['changed_source'])
for g in guard_names:
 assert src[g]==records['source-receipt.json']['changed_source'][g]['after']
 read(B/'project'/g,src[g])
for name in ['frontier_r53_spacing_artist_bridge.gd','frontier_r83_startup_transition_bridge.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r78_native_detailed_keep.gd','frontier_r95_native_lead_roof.gd','frontier_r82_native_architecture.gd','frontier_r121_paid_forge_art.gd','frontier_r122_cinematic_direct_title.gd','art/native-r96-forest/beech-leaf-rgba8-full-mips.bin','art/native-r96-forest/spruce-leaf-rgba8-full-mips.bin','art/native-r96-forest/beech-bark-high-source-mips.bin','art/native-r96-forest/spruce-bark-high-source-mips.bin','art/native-r96-forest/tevy-european-beech-lod2-standard.glb','art/native-r96-forest/tevy-norway-spruce-lod1-standard.glb']:
 read(B/'project'/name,src[name]);guard_names.append(name)
v='frontier_r51_spacing_view.gd';read(B/'project'/v,src[v]);assert src[v]=='3a4d1fbf899627acd0426046bcd8df8451837e0cf9b8adaefcc077f5cefebe7e'
view=read(R/'strict'/v,'9dcb96f949c4b3128320a5dea1d561aac1d7b6368ceb0ffa94957e982b9aa76b')
boot=read(W/'native-only-boot.template.mjs','776123e2b870028ff07fcc248440ed4761a6c0bc51abe259153f1400b8c38e60')
host=read(W/'host.template.mjs','e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2')
assert b'ValleyCrownR125NativeOnlyReadback' in boot and b'ValleyCrownR125NativeScope' in boot and b'vc-r125-private-native-only-stage/1' in boot and b'nativeReadbackOnly:true' in boot
boot_new=one(boot.decode(),"args:['--main-pack',p.path]","args:['--main-pack',p.path,'--','--r126-native-quality-private']").encode()
witness=read(R/'strict/webgl-ssaa-readonly-witness-init.js','d2d589b0573b571fd5779649c6d2cad3ab3a180f5a7fad64a6c984135117a794')
assert not O.exists();O.mkdir();(O/'project').mkdir();(O/'web').mkdir();(O/'optional-browser-witness').mkdir()
patches={n:env,v:view}
for k,b in patches.items():(O/'project'/k).write_bytes(b)
(O/'web/native-only-boot.template.mjs').write_bytes(boot_new)
# Paired host retained unchanged, not an extra new implementation.
(O/'web/host.template.mjs').write_bytes(host)
(O/'optional-browser-witness/webgl-ssaa-readonly-witness-init.js').write_bytes(witness)
expected=src|{k:H(b) for k,b in patches.items()}
(O/'expected-source-files.json').write_bytes(encode(expected))
receipt={'schema':'vc-r126-r125-merged-private-real-quality-source-overlay/1','actual_R125_base_manifest_pins':PINS,'actual_R125_guard_files_rehashed':{k:src[k] for k in sorted(set(guard_names)|{n,v,'project.godot'})},'actual_R125_source_manifest_entry_count':len(src),'actual_R125_import_manifest_entry_count':len(imp),'actual_R125_full_manifest_entry_count':len(full),'actual_R125_all_manifest_bytes_verified':True,'actual_R125_all_project_bytes_rehashed':False,'verification_scope':'actual receipt+manifest exact pins, every changed file and relevant guard rehashed; untouched full tree not rehashed during concurrent actual R125 browser','expected_source_manifest_sha256':H((O/'expected-source-files.json').read_bytes()),'expected_import_manifest_sha256':PINS['actual-import-files.json'],'changed_source':{k:{'before':src[k],'after':H(b)} for k,b in patches.items()},'web':{'native-only-boot.template.mjs':{'before':H(boot),'after':H(boot_new)},'host.template.mjs':{'before':H(host),'after':H(host),'unchanged':True}},'optional_gl_witness_sha256':H(witness),'actual_leaf_source_audit_sha256':H(audit),'prior_R126_overlay_receipt_sha256':H(strict),'prior_R126_source_receipt_sha256':H(prior),'ground_profile_preserved':'vc-r125-original-photo-forward/1','ground_shader_pins_preserved':json.loads(new_ground_line.split('=',1)[1]),'project_godot_unchanged':True,'native_controls_projection_unchanged':True,'source_only':True,'actual_import':False,'actual_native_runtime':False,'actual_export':False,'actual_browser':False,'actual_raster':False,'public':False}
(O/'source-overlay-receipt.json').write_bytes(encode(receipt))
print(H((O/'source-overlay-receipt.json').read_bytes()),O)
