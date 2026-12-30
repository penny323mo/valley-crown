import pathlib,hashlib,json,math,numpy as np
O=pathlib.Path(__file__).parent;P=O.parent/'vc-r177-integrated-helmet-berry-progressive-private-source';R=O.parent/'vc-r150-native-chainmail-ridge-browser-proof'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='e9b9e7578104202bc7bb4188fd5b716a9a26e5e0f98011015fd0e14330b63e7b'
assert sha(P/'actual-import-receipt.json')=='d9e21091cbb4374edfa18b736796aef799b09ba6ac68f5c58417669a3cab014b'
f=P/'project/frontier_r51_spacing_view.gd';assert sha(f)=='e4f3aa2f333dbf1e323cede8a119fc3268747310716b10e3d866d496a57653fc'
s=f.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('var r171_berry=R171Berry.new()','''var r171_berry=R171Berry.new()
const R178Meadow=preload("res://frontier_r178_native_meadow_understory.gd")
var r178_meadow=R178Meadow.new()''')
sub('result["native_current_satellite_berry"]=r171_berry.receipt(self)','''result["native_current_satellite_berry"]=r171_berry.receipt(self)
		result["native_current_meadow_understory"]=r178_meadow.receipt(self)''')
sub('r171_berry.tick(self)','''r171_berry.tick(self)
	r178_meadow.tick(self)''')
sub('r171_berry.reset()','''r171_berry.reset()
	r178_meadow.reset()''')
(O/f.name).write_text(s)
a=json.load(open(R/'receipt.json'))['opening_capture_pre']['readback']['native']
v=a['view'];basis=np.array(v['basis']);h=v['logical_rect'][3];sz=v['orthographic_size'];m=float(h/sz)
# Exact source shrub bounds from R171 offline GLB source evidence, y extent .620 m.
# Actual prior camera projection estimates only, not current new GPU.
heights=[.62*.42,.62*.60]
e={'schema':'vc-r178-authored-meadow-source-evidence/1','actual_previous_opening_png_sha256':sha(R/'actual-r150-opening-native-battlefield-960x540.png'),'actual_previous_receipt_sha256':sha(R/'receipt.json'),'actual_previous_opening_focus':v['focus'],'actual_previous_opening_basis':v['basis'],'actual_previous_opening_orthographic_size':sz,'actual_previous_opening_logical_viewport':v['logical_rect'],'estimated_new_cluster_height_world_m':heights,'estimated_new_cluster_vertical_projection_logical_px':[abs(float(basis[1,1]))*m*x for x in heights],'estimated_source_canopy_width_logical_px':[1.36*.42*m,1.36*.60*m],'not_new_gpu_raster_or_actual_placed_count':True,'licensed_original_unchanged_source':{x:sha(P/'project'/x) for x in ['art/LANDSCAPE-CREDITS.md','art/landscape/authentic-berry-shrub.glb','art/landscape/authentic-berry-shrub_branch-01.png','art/landscape/authentic-berry-shrub_branch-02.png','art/landscape/authentic-berry-shrub_branch-01.png.import','art/landscape/authentic-berry-shrub_branch-02.png.import']},'source_role':'Shapespark CC0 Bush-01 actual three specimen foliage 384 triangles, 2x original 512² source maps; no added fruits or fake upscaling.'}
(O/'source-evidence.json').write_text(json.dumps(e,indent=2,sort_keys=True)+'\n')
receipt={'schema':'vc-r178-native-meadow-understory-source-overlay/1','status':'source-only, actual prior opening evidence; candidate not run','base_actual_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'view':{'before':sha(f),'after':sha(O/f.name)},'new_source':{'frontier_r178_native_meadow_understory.gd':sha(O/'frontier_r178_native_meadow_understory.gd')},'guard_pins':{x:sha(P/'project'/x) for x in ['frontier_realm_photo_berry.gd','frontier_r51_spacing_scope.gd','frontier_r89_native_courtyard.gd','frontier_spacious_civic_atlas.gd','frontier_r53_spacing_district_contact.gd','frontier_r53_spacing_gate_forecourt.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_map_layout.gd']},'source_evidence_sha256':sha(O/'source-evidence.json'),'scope':'one exact current 4P native collision-free MultiMesh, genuine original 384tri photographic shrub leaf geometry and 2x unchanged original 512² PNGs, no red fruit/resource signal; 0.26-0.37m tall. Actual current mask and original legal CPU atlas, all 3x3 mature road/wheel pixels, original static/dynamic blockers, stock, paid and apron authority, authored yard/keep/entry/flag clearance; physical and actual orthographic projected support whole-cell audit; dynamic visible actor cell exclusion, no new gameplay/physics/query nodes, shadows off. At most24 clusters/9216 triangles/two source surfaces, max sparse lattice radius25, 16tick rescan or significant camera change, per refresh retire invalid current visible support; immutable road cache only cap4096, no new raw bytes, no generated random noise or asset downloads. User building pending hides all. Actual candidate count/raster/phone unverified.'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(O/'source-overlay-receipt.json'),receipt['new_source'],receipt['view'],receipt['source_evidence_sha256'])
