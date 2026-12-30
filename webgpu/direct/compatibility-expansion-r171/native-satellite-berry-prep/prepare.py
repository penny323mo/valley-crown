import hashlib,pathlib,json,struct,numpy as np
from PIL import Image
O=pathlib.Path(__file__).parent
P=O.parent/'vc-r160-four-integrated-slate-private-source'
R=O.parent/'vc-r150-native-chainmail-ridge-browser-proof'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='a90f6a6649376ab692d856fee2993f0a86b72a709134a67650b6b16cb8249757'
assert sha(P/'actual-import-receipt.json')=='b39d6cb41ea86568fab4181e5464b6b4ebb512cb3ac8b396792b1b20ba40695b'
f=P/'project/frontier_r51_spacing_view.gd'; assert sha(f)=='5fd58d1314def46ca18467d950d2e752f6147fb3e2e9c5b2393fa045a76890e3'
s=f.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('var r122_ore=R122Ore.new()','''var r122_ore=R122Ore.new()
const R171Berry=preload("res://frontier_r171_native_satellite_berry.gd")
var r171_berry=R171Berry.new()''')
sub('result["native_original_ore_detail"]=r122_ore.receipt(self)','''result["native_original_ore_detail"]=r122_ore.receipt(self)
		result["native_current_satellite_berry"]=r171_berry.receipt(self)''')
sub('r122_ore.tick(self)','''r122_ore.tick(self)
	r171_berry.tick(self)''')
sub('r122_ore.reset()','''r122_ore.reset()
	r171_berry.reset()''')
(O/f.name).write_text(s)
A=P/'project/art/landscape';glb=A/'authentic-berry-shrub.glb';assert sha(glb)=='c25bee09daf2fc5750118519026ae720fa4c1dfa9e06bb96ece86d8ef176ba76'
b=glb.read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n])
geometry=[{'material':d['materials'][q['material']]['name'],'triangles':d['accessors'][q['indices']]['count']//3,'min':d['accessors'][q['attributes']['POSITION']]['min'],'max':d['accessors'][q['attributes']['POSITION']]['max']} for q in d['meshes'][0]['primitives']]
assert [x['triangles'] for x in geometry]==[264,120]
maps={}
for f2 in A.glob('authentic-berry-shrub*.png'):
 im=np.asarray(Image.open(f2).convert('RGBA'));assert im.shape[:2]==(512,512)
 maps[f2.name]={'sha256':sha(f2),'exact_dimensions':[512,512],'alpha_fraction_original_13':float((im[:,:,3]>=int(.13*255)).mean()),'alpha_fraction_candidate_26':float((im[:,:,3]>=int(.26*255)).mean()),'import_pin':sha(f2.with_suffix(f2.suffix+'.import'))}
assert maps['authentic-berry-shrub_branch-01.png']['sha256']=='e47b7aaab2f1dea22b54647cf393238a6570d67fb556e00bd295edd39be071c1'
assert maps['authentic-berry-shrub_branch-02.png']['sha256']=='679389a72b5897c5c444d3afb87442c465632c2e52866ef07406c09a31d396a1'
a=json.load(open(R/'receipt.json'))['ridge_capture_pre']['readback']['native']
v=a['view'];stock=next(x for x in a['stocks'] if x['id']==66);q=np.array(stock['world'])-v['focus'];basis=np.array(v['basis']);h=v['logical_rect'][3];sz=v['orthographic_size']
pixel=[480+float(q@basis[0])*h/sz,270-float(q@basis[1])*h/sz]
evidence={'schema':'vc-r171-source-native-berry-evidence/1','actual_previous_ridge_png_sha256':sha(R/'actual-r150-ridge-native-battlefield-960x540.png'),'actual_previous_receipt_sha256':sha(R/'receipt.json'),'actual_previous_visible_stock':stock,'actual_camera_basis':v['basis'],'actual_camera_focus':v['focus'],'actual_camera_orthographic_size':sz,'actual_derived_logical_stock_projection':pixel,'source_donor_sha256':sha(glb),'source_geometry':geometry,'source_leaf_maps':maps,'source_credit_sha256':sha(P/'project/art/LANDSCAPE-CREDITS.md'),'source_license':'Shapespark plant-models CC0 Bush-01, existing project credits; 512² original source maps, no enlargement. Fruit geometry original game-authored, not photo.'}
(O/'source-evidence.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
receipt={'schema':'vc-r171-native-satellite-berry-source-overlay/1','status':'source-only; actual R150 old screenshot source identified, new runtime/candidate raster not run','base_actual_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'view':{'before':sha(f),'after':sha(O/f.name)},'new_source':{'frontier_r171_native_satellite_berry.gd':sha(O/'frontier_r171_native_satellite_berry.gd')},'guard_pins':{x:sha(P/'project'/x) for x in ['frontier_realm_photo_berry.gd','frontier_team_view.gd','frontier_v26_current_outpost_stock_presentation.gd','frontier_realm_resource_inspection.gd','frontier_satellite_field_art.gd','frontier_r51_spacing_scope.gd']},'source_evidence_sha256':sha(O/'source-evidence.json'),'scope':'exact 4P actual typed 3x3 satellite source, positive food/current complete mask, current owner/source/outpost/stock identity, existing native marker retained as logical/query object; separate authored foliage visual outside original resource_views, original rendering layers/shadow restored on any loss. True existing 384tri donor, original actual 512 source images never enlarged, 1200 smooth game-authored berry triangles, max2 visible donors/one bind actual frame, no new binary/asset/texture/shadow. Actual projection fit via original camera ground query; immutable fit cache only exact same camera ratio, donor transform and mask, current sight rechecked every refresh. No separate source or model permission changes. Additive view hooks can be reapplied after R161 or other view changes by exact anchors, preserve all existing source lines.'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(O/'source-overlay-receipt.json'),receipt['new_source'],receipt['view'],receipt['source_evidence_sha256'])
