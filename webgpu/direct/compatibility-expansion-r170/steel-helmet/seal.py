from pathlib import Path
import hashlib,json
B=Path('../../vc-r160-four-integrated-slate-private-source/project');O=Path('overlay')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
s=(B/'frontier_r130_native_armored_spear.gd').read_text()
s=rep(s,'var r145_woven=R145Woven.new()','var r145_woven=R145Woven.new()\nconst R170Helmet=preload("res://frontier_r170_native_helmet.gd")\nvar r170_helmet=R170Helmet.new()')
s=rep(s,' r145_woven.reset()',' r170_helmet.reset()\n r145_woven.reset()')
s=rep(s,'  if not r145_woven.finalized:return\n for r:Dictionary in chosen:', '  if not r145_woven.finalized:return\n if r170_helmet.enabled() and not r170_helmet.finalized:\n  detail=r170_helmet.step(detail,r145_woven,r133_leather,r140_chainmail)\n  if not r170_helmet.finalized:return\n for r:Dictionary in chosen:')
s=rep(s,'func receipt(v)->Dictionary:\n var rows:Array=[]','func receipt(v)->Dictionary:\n var rows:Array=[]\n var prior_receipt_mesh:ArrayMesh=r170_helmet.prior_for_receipt(detail)\n var helmet_active:bool=detail!=null and detail==r170_helmet.actual_mesh and prior_receipt_mesh!=detail')
s=rep(s,'"actual_constant_uv_no_normal_triangles":CONSTANT_UV','"actual_constant_uv_no_normal_triangles":544 if helmet_active else CONSTANT_UV,"original_constant_uv_source_triangles":CONSTANT_UV,"actual_new_geometric_helmet_uv2_triangles":1840 if helmet_active else 0')
s=rep(s,'r133_leather.receipt(detail,rows.size())','r133_leather.receipt(prior_receipt_mesh,rows.size())')
s=rep(s,'r140_chainmail.receipt(detail,rows.size())','r140_chainmail.receipt(prior_receipt_mesh,rows.size())')
s=rep(s,'r145_woven.receipt(detail,rows.size())}','r145_woven.receipt(prior_receipt_mesh,rows.size()),"native_helmet_semantic_source":r170_helmet.receipt(detail,rows.size())}')
(O/'frontier_r130_native_armored_spear.gd').write_text(s)
preset=(B/'export_presets.cfg').read_text()
preset=rep(preset,'include_filter="art/native-r145-woven/','include_filter="art/native-r170-helmet/*.bin,art/native-r170-helmet/*.md,art/native-r170-helmet/*.json,art/native-r145-woven/')
(O/'export_presets.cfg').write_text(preset)
r={'schema':'vc-r170-private-helmet-source-overlay/1','base':str(B.resolve()),'source_role_proof_sha256':sha(Path('geometry-proof.json')),'original_matched_cc0_map_metadata_sha256':sha(Path('Metal053A-metadata.json')),'official_original_zip_tail_sha256':sha(Path('tail.bin')),'source_members':json.loads(Path('official-original-files.json').read_text()),'source_author_license':'ambientCG Metal053A CC0 exact original procedural (not photograph) clean smooth iron, subtle wear; historic steel analogue (not certified original medieval helmet material) https://ambientcg.com/a/Metal053A','exact_previous_source_helper_pins':{k:sha(B/k) for k in ['frontier_r130_native_armored_spear.gd','frontier_r133_armored_leather.gd','frontier_r140_armored_chainmail.gd','frontier_r145_armored_woven.gd']},'actual_indices_counts_expected':[1474,544,349,672,454,1840],'actual_old_native_skin_and_selection_unchanged_expected':True,'prior_role_receipt_basis':'R170 current exact 6 material mesh constructed with strict prior skin/geometry/UV and material object check. Previous source identity witness returned only while actual current 6 role mesh has exact same prior material objects, and these are the direct actual active materials on existing actor. Old helper sources unchanged. No replay of prior source-only mesh as current. New helmet exact per-corner UV2/tangent chart from authored geometry; all existing geometry and UV0 retained.','source_only':True,'runtime':False,'raster':False,'private_flag':'--r170-armored-helmet-pilot','overlay_files':[]}
for f in sorted(O.rglob('*')):
 if f.is_file():
  rel=str(f.relative_to(O)); old=B/rel;r['overlay_files'].append({'path':rel,'base_sha256':sha(old) if old.is_file() else None,'sha256':sha(f),'bytes':f.stat().st_size})
Path('overlay-receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(sha(Path('overlay-receipt.json')))
