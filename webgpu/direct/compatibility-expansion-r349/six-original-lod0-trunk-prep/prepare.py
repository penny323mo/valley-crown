#!/usr/bin/env python3
from pathlib import Path
import sys,math,json,struct,hashlib,difflib,tempfile,subprocess
root=Path(__file__).resolve().parent
prop=root.parent/'vc-r348-six-mature-beech-proportion-prep'
sys.path.insert(0,str(prop))
import geometry_check as geom
base=root.parent/'vc-r342-integrated-private-source'
src=base/'project';out=root/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def localprior(name):
 p=prop/'project'/name
 return p if p.exists() else src/name
fwd='';rev='';rows=[]
for p in sorted(out.glob('*.gd')):
 prior=localprior(p.name);old=prior.read_text() if prior.exists() else ''
 new=p.read_text()
 fwd+=''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+p.name if prior.exists() else '/dev/null',tofile='b/'+p.name))
 rev+=''.join(difflib.unified_diff(new.splitlines(keepends=True),old.splitlines(keepends=True),fromfile='a/'+p.name,tofile='b/'+p.name if prior.exists() else '/dev/null'))
 rows.append(dict(path=p.name,prior_sha256=sha(prior) if prior.exists() else None,candidate_sha256=sha(p),prior_bytes=prior.stat().st_size if prior.exists() else 0,candidate_bytes=p.stat().st_size))
(root/'r349.patch').write_text(fwd);(root/'r349-inverse.patch').write_text(rev)
with tempfile.TemporaryDirectory(dir=root) as temp:
 t=Path(temp)
 for r in rows:
  if r['prior_sha256']:(t/r['path']).write_bytes(localprior(r['path']).read_bytes())
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r349.patch')],cwd=t,check=True,capture_output=True)
 assert all(sha(t/r['path'])==r['candidate_sha256'] for r in rows)
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r349-inverse.patch')],cwd=t,check=True,capture_output=True)
 assert all((sha(t/r['path'])==r['prior_sha256']) if r['prior_sha256'] else not (t/r['path']).exists() for r in rows)
extraction=json.loads((root/'extraction-receipt.json').read_text())
path='art/native-r96-forest/r349-authored-beech-lod0-trunk.glb';p=out/path
assert sha(p)==extraction['output_sha256'] and p.stat().st_size==extraction['output_bytes'] and p.stat().st_size<250000
j,b=geom.glb(p)
assert 'images' not in j and 'textures' not in j and len(j['meshes'])==1 and len(j['nodes'])==1
prim=j['meshes'][0]['primitives'][0]
assert j['accessors'][prim['indices']]['count']==5988
assert j['accessors'][prim['attributes']['POSITION']]['count']==1288
# Source output attribute view SHA exact; indices/UV/colour decoded element
# recheck independent of JS. COLOR fourth byte is padding only, not RGBA data.
for attr in extraction['attribute_proof']:
 role=attr['role'];a=j['accessors'][prim['indices'] if role=='INDICES' else prim['attributes'][role]]
 v=j['bufferViews'][a['bufferView']];raw=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
 assert hashlib.sha256(raw).hexdigest()==attr['output_view_sha256']
 if role in ['INDICES','TEXCOORD_0','_WIND']:
  assert hashlib.sha256(raw).hexdigest()==attr['source_element_sha256']
 if role=='COLOR_0':
  rgb=bytes(c for i in range(a['count']) for c in raw[4*i:4*i+3])
  rgba=bytes(c for i in range(a['count']) for c in (*raw[4*i:4*i+3],255))
  assert hashlib.sha256(rgb).hexdigest()==attr['source_element_sha256']
  assert hashlib.sha256(rgba).hexdigest()=='1abcb1e6fded8a15bfc52b201c25722adfe2af51050d8abf0a5d177d2473a385'
high,parts=geom.vertices(p);assert len(high)==1288 and parts[0]['triangles']==1996
high_lo=[min(x[k] for x in high) for k in range(3)];high_hi=[max(x[k] for x in high) for k in range(3)]
old_trunk=next(r for r in geom.parts if r['node']=='trunk_lod2')
old_lo,old_hi=old_trunk['bounds']
old_height=3.75808954238892;dominant=old_height*.985
scale=dominant/(geom.hi[1]-geom.lo[1])
high_poly=geom.hull([(x-geom.center[0],z-geom.center[2]) for x,y,z in high])
bounds_proof=[]
for k in range(4):
 placement_angle=k*1.17;root_xy=geom.rot((-.41,-.25),k*.61)
 hull=[tuple(x*scale+y for x,y in zip(geom.rot(q,placement_angle,True),root_xy)) for q in high_poly]
 minimum=min(geom.separation(hull,o) for o in geom.outside)
 assert minimum>.01
 bounds_proof.append(dict(hash_rotation_key=k,exact_high_trunk_convex_hull_minimum_outside_stock_separation_m=minimum))
bottom=(high_lo[1]-geom.lo[1])*scale;top=(high_hi[1]-geom.lo[1])*scale
assert bottom>=-.001 and top<=old_height+.001
color=root.parent/'vc-r107-native-2k-foliage-overlay/art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json'
normal=root.parent/'vc-r208-authentic-bark-normal-prep/art/native-r96-forest/R208-BARK-NORMAL-ORIGINAL-CC0.json'
c=json.loads(color.read_text())['assets']['beech'];n=json.loads(normal.read_text())['sources']['beech']
assert c['official_source_sha256']==extraction['original_source_sha256'] and n['exact_original_lod0_sha256']==extraction['original_source_sha256']
assert n['exact_original_ktx2_sha256']==extraction['source_images']['beech_bark_normal']['source_ktx2_sha256']
binary=dict(destination=path,local_source=str(p.relative_to(root.parent)),sha256=sha(p),bytes=p.stat().st_size,original_source_sha256=extraction['original_source_sha256'],license='CC0-1.0',source_page=extraction['source_page'],exact_extraction_receipt_sha256=sha(root/'extraction-receipt.json'),new_texture_bytes=0)
(root/'binary-source-assets.json').write_text(json.dumps([binary],indent=2)+'\n')
proof={
 'schema':'vc-r349-native-six-original-lod0-hero-trunk-candidate-source-only/1',
 'base_actual_R342_import_receipt_sha256':sha(base/'actual-import-receipt.json'),'required_R348_source_candidate_receipt_sha256':sha(prop/'source-receipt.json'),'required_R348_overlay_not_yet_actual_imported':True,
 'exact_extraction_receipt_sha256':sha(root/'extraction-receipt.json'),'binary_asset':binary,'binary_asset_ledger_sha256':sha(root/'binary-source-assets.json'),
 'license_metadata_path':'art/native-r96-forest/european-beech-CC0.json','license_metadata_sha256':sha(src/'art/native-r96-forest/european-beech-CC0.json'),
 'original_2k_dimension_note':'Existing original LOD0 Tevy bark uses actual 1024x2048 color and 512x1024 normal (not full square 2K). No extra baked maps, original source colors/UV preserved. R338 PBR object shared, no impostor HD or duplicate texture upload.',
 'source_material_provenance':{'R107_color_ledger_sha256':sha(color),'R208_normal_ledger_sha256':sha(normal),'same_original_LOD0_color_source':c['official_source_sha256'],'same_original_LOD0_normal_source_KTX2_sha256':n['exact_original_ktx2_sha256'],'same_real_source_material_role':'beech_bark','source_color_dimensions':c['bark']['new_pixels'],'source_normal_dimensions':n['actual_original_decoded_dimensions']},
 'offline_geometry_not_raster':{'prior_Lod2_trunk_triangles':308,'hero_original_LOD0_trunk_triangles':1996,'old_grove_total_triangles':17124,'new_grove_total_triangles':18812,'triangle_budget_increase_percent':100*(18812/17124-1),'max_groves':2,'max_added_triangles_total':3376,'remaining_true_source_Lod2_meshes_per_grove':8,'original_high_trunk_source_local_bounds':parts[0]['bounds'],'original_old_trunk_source_world_bounds':old_trunk['bounds'],'dominant_prior_and_new_trunk_world_xz_width_m':[[scale*(old_hi[k]-old_lo[k]) for k in [0,2]],[scale*(high_hi[k]-high_lo[k]) for k in [0,2]]],'candidate_native_root_vertical_interval_m':[bottom,top],'actual_source_tree_height_limit_m':old_height,'all_rotation_candidate_source_hull_SAT':bounds_proof},
 'candidate_native_runtime':'Optional explicit --r349-original-beech-trunk-private only; exact existing R218 current 19-cell stock + mature uniform profile from R348. Prepare one mesh import with raw SHA, actual imported node/role, authored color bytes, mesh indices/vertex arrays/UV/tangent/bounds/transform. First tree only, no new shadow or resource piece. Existing native strict stock SAT extended to additional donor hull, not replacing existing whole LOD2 hull. If any guard fails retain source LOD2 trunk. Existing 2 other LOD2 trunks, all 3 branch and leaf meshes preserved; increased render budget limited to 1688 triangles/grove. Web explicitly holds until actual new packed native import/remap pins; cannot claim existing Web engine contains this asset or use guessed pins.',
 'changed_paths':rows,'source_patch_sha256':sha(root/'r349.patch'),'source_inverse_patch_sha256':sha(root/'r349-inverse.patch'),'exact_patch_forward_reverse_byte_replay':True,'new_source_binary_bytes':p.stat().st_size,'new_asset_import_uid_and_packed_scene_required':True,'new_helper_uid_required':True,
 'actual_candidate_parser_import_export_runtime':False,'actual_candidate_raster_verified':False,'phone_verified':False,'remote_write':False,
 'required_future_checks':['Actual isolated R348+R349 native import, generated real script and GLB import UID/packed scene, inspect exact imported source scene and role arrays; do not weaken source checks if actual importer differs.','One native private six real mounted beech grove with optional flag; exact current 18812 triangles, one 1996-tri source hero trunk, 8 other original source mesh parts, same texture objects and source stock fit.','Actual exact packed scene/import remap pins from separately audited private Web export before enabling any Web rendering. Capture true before/after same-camera original-pixel grove with no placement UI; explicitly disclose leaf/bark existing lower normal texture resolution.']
}
(root/'source-receipt.json').write_text(json.dumps(proof,indent=2)+'\n')
print(sha(root/'source-receipt.json'))
