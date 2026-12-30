import pathlib,hashlib,json
O=pathlib.Path(__file__).parent;P=O.parent/'vc-r177-integrated-helmet-berry-progressive-private-source';N=O.parent/'vc-r169-native-parallel-production-actual'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='e9b9e7578104202bc7bb4188fd5b716a9a26e5e0f98011015fd0e14330b63e7b'
assert sha(P/'actual-import-receipt.json')=='d9e21091cbb4374edfa18b736796aef799b09ba6ac68f5c58417669a3cab014b'
assert sha(N/'native.log')=='ed03477b4659c62ecfb6493f03059254a7ad8256fcfb959bf45d23fe7461fc24'
f=P/'project/frontier_r51_spacing_view.gd';assert sha(f)=='e4f3aa2f333dbf1e323cede8a119fc3268747310716b10e3d866d496a57653fc'
s=f.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('var r82_native_architecture=R82NativeArchitecture.new()','''var r82_native_architecture=R82NativeArchitecture.new()
const R184Portal=preload("res://frontier_r184_native_barracks_portal.gd")
var r184_portal=R184Portal.new()''')
sub('result["native_architecture_hd"]=r82_native_architecture.receipt(self)','''result["native_architecture_hd"]=r82_native_architecture.receipt(self)
		result["native_barracks_entry_portal"]=r184_portal.receipt(self)''')
sub('r82_native_architecture.tick(self)','''r82_native_architecture.tick(self)
	r184_portal.tick(self)''')
sub('r82_native_architecture.reset()','''r184_portal.reset()
	r82_native_architecture.reset()''')
(O/f.name).write_text(s)
g=P/'project/art/fort';geometry={}
for name,tag in [('fort.gltf','wall_thin_gate_01'),('fort_curtain_bastion.gltf','modular_fort_01_wall_thick_end_01')]:
 d=json.loads((g/name).read_text())
 node=next(n for n in d['nodes'] if n.get('name')==tag)
 m=d['meshes'][node['mesh']]
 geometry[tag]={'source_sha256':sha(g/name),'source_geometry_roles':[{'name':d['materials'][q['material']].get('name'),'triangles':d['accessors'][q['indices']]['count']//3,'min':d['accessors'][q['attributes']['POSITION']]['min'],'max':d['accessors'][q['attributes']['POSITION']]['max']} for q in m['primitives']]}
assert [r['triangles'] for r in geometry['wall_thin_gate_01']['source_geometry_roles']]==[384,984]
assert [r['triangles'] for r in geometry['modular_fort_01_wall_thick_end_01']['source_geometry_roles']]==[128,314]
files=['art/fort/modular_fort_01.bin','art/fort/FORT_CURTAIN_BASTION_PROVENANCE.json','art/REALM-FORT-PROVENANCE.json','art/native-r70-hd/SOURCE-CREDITS.json','art/native-r82-architecture/SOURCE-CREDITS.md','art/native-r82-architecture/SOURCE-MAPS.json','art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin','art/native-r70-hd/modular_fort_01_wall_nor_gl_derived_1k.png.bin','art/native-r70-hd/modular_fort_01_wall_arm_derived_1k.png.bin','art/native-r82-architecture/medieval_blocks_03_diff_2k.jpg.bin','art/native-r82-architecture/medieval_blocks_03_nor_gl_r82_1k.jpg.bin','art/native-r82-architecture/medieval_blocks_03_arm_r82_1k.jpg.bin','art/strongholds/forecourt/wall_diff_512.res','art/strongholds/forecourt/wall_nor_gl_512.res','art/strongholds/forecourt/wall_arm_512.res']
raw=next(l for l in (N/'native.log').read_text().splitlines() if l.startswith('R169_NATIVE_PARALLEL_PRODUCTION_PROOF '))
r=json.loads(raw.split(' ',1)[1])
e={'schema':'vc-r184-native-barracks-entry-source-evidence/1','actual_prior_native_log_sha256':sha(N/'native.log'),'actual_prior_paid_site0':r['first_paid_site'],'actual_prior_paid_site1':r['second_paid_site'],'actual_prior_full_fixture_pass':r['pass'],'actual_prior_failure_scope':r['failures'],'actual_prior_raster':r['actual_raster'],'source_geometry':geometry,'source_original_geometry_and_material_provenance':{x:sha(P/'project'/x) for x in files},'source_license':'Poly Haven Modular Fort 01 by Rico Cilliers, CC0 geometry and authentic wall photography; existing separate Poly Haven Medieval Blocks 03 CC0 dressed stone source. Diffuse exact original 2K, normal/ARM matched original-source 1K derivative, no enlarging or new assets.'}
(O/'source-evidence.json').write_text(json.dumps(e,indent=2,sort_keys=True)+'\n')
receipt={'schema':'vc-r184-native-barracks-entry-source-overlay/1','status':'source-only; prior native two actual paid barracks, not current material/raster proof','base_actual_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'view':{'before':sha(f),'after':sha(O/f.name)},'new_source':{'frontier_r184_native_barracks_portal.gd':sha(O/'frontier_r184_native_barracks_portal.gd')},'guard_pins':{x:sha(P/'project'/x) for x in ['frontier_compact_production_architecture.gd','frontier_r82_native_architecture.gd','frontier_r70_native_four_hd.gd','frontier_realm_stone_forecourt.gd','frontier_r51_spacing_scope.gd','frontier_team_view.gd']},'source_evidence_sha256':sha(O/'source-evidence.json'),'scope':'exact actual completed own current paid native barracks, original real guard portal 1368 triangles plus two flanking piers 442 each, six distinct roles2252 total, same exact Compact gate/pier source meshes, pose, original geometry/paid footprint/query/stages/rally/fog. Replace old512 diffuse/normal/ARM with already loaded shared original fort wall and dressed ashlar 2048 diffuse/1024 normal/ARM per actual source semantic role, world triplanar .75/.67 native repeat for legible mortar, retain original color/team tint. No new geometry or texture bytes, one material bind/frame, cap2 currently visible detailed compounds, cache12, atomic rollback. Actual native/raster/phone not verified.'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(O/'source-overlay-receipt.json'),receipt['new_source'],receipt['view'],receipt['source_evidence_sha256'])
