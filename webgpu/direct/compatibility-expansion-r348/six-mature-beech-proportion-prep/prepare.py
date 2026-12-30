#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,difflib,tempfile,subprocess
import geometry_check as geom
root=Path(__file__).resolve().parent
base=root.parent/'vc-r342-integrated-private-source'
src=base/'project';out=root/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
name='frontier_r293_six_woodland.gd';prior=src/name;candidate=out/name
a=prior.read_text();b=candidate.read_text()
for x,y,n in [(a,b,'r348.patch'),(b,a,'r348-inverse.patch')]:
 (root/n).write_text(''.join(difflib.unified_diff(x.splitlines(keepends=True),y.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name)))
with tempfile.TemporaryDirectory(dir=root) as d:
 t=Path(d);(t/name).write_bytes(prior.read_bytes())
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r348.patch')],cwd=t,check=True,capture_output=True)
 assert sha(t/name)==sha(candidate)
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r348-inverse.patch')],cwd=t,check=True,capture_output=True)
 assert sha(t/name)==sha(prior)
meta=src/'art/native-r96-forest/european-beech-CC0.json';m=json.loads(meta.read_text())
official=root.parent/'vc-r107-official-tree-sources/european-beech-v1-lod0.glb'
assert sha(official)==m['files'][0]['sha256'] and official.stat().st_size==m['files'][0]['bytes']
raw,_=geom.glb(official)
lod0=[dict(node=n['name'],roles=[dict(role=raw['materials'][p['material']]['name'],triangles=raw['accessors'][p['indices']]['count']//3,vertices=raw['accessors'][p['attributes']['POSITION']]['count']) for p in raw['meshes'][n['mesh']]['primitives']]) for n in raw['nodes']]
assert sum(r['triangles'] for n in lod0 for r in n['roles'])==38648
receipt=root.parent/'vc-r342-six-house-roof-browser-proof/receipt.json'
screenshot=root.parent/'vc-r342-six-house-roof-browser-proof/actual-next-six-armed-house-1280x720.png'
raw_receipt=json.loads(receipt.read_text())['receipts']['actual_native_house_armed']['n']['r293_native_woodland']
observed=[{k:r[k] for k in ['stock','actual_grove_height','old_grove_height','actual_tree_count','actual_triangles','r338_actual_finished_bark_parts','r338_actual_finished_leaf_parts']} for r in raw_receipt['actual_current_groves']]
assert len(observed)==2 and all(row['actual_triangles']==17124 for row in observed)
old=observed[0]['old_grove_height']
prior_heights=[3.35*x for x in [.99,.82,.72]]
mature_heights=[min(old,3.76)*x for x in [.985,.89,.82]]
old_roots=[(-.42,-.27),(.43,-.24),(.02,.49)]
mature_roots=[(-.41,-.25),(.43,-.25),(.02,.50)]
proof=[]
for key in range(4):
 before=geom.test(prior_heights,old_roots,key);after=geom.test(mature_heights,mature_roots,key)
 assert before['valid'] and after['valid'] and after['minimum_separation_m']>.1
 proof.append(dict(hash_rotation_key=key,before=before,after=after,projected_convex_hull_area_change_percent=100*(after['convex_envelope_area_m2']/before['convex_envelope_area_m2']-1)))
result={
 'schema':'vc-r348-six-native-mature-beech-proportion-source-only/1',
 'base_actual_import_receipt_sha256':sha(base/'actual-import-receipt.json'),'base_source_ledger_sha256':sha(base/'actual-source-files.json'),'base_full_ledger_sha256':sha(base/'actual-full-files.json'),
 'same_exact_R346_base_file_sha256':sha(root.parent/'vc-r346-integrated-private-source/project'/name),
 'prior_actual_browser_receipt_sha256':sha(receipt),'prior_actual_armed_screenshot_sha256':sha(screenshot),'prior_actual_current_groves':observed,
 'source_inventory':{'current_original_licensed_source_lod2':{'converted_glb_sha256':sha(geom.SOURCE),'parts':geom.parts,'original_publisher_sha256':m['files'][2]['sha256'],'license':m['license']},'official_original_lod0_actual_existing_file':{'path':str(official.relative_to(root.parent)),'sha256':sha(official),'bytes':official.stat().st_size,'parts':lod0,'triangle_count':38648},'official_lod1_metadata_only_not_integrated':m['files'][1],'license_metadata_sha256':sha(meta)},
 'candidate':'Raise actual three beech trees from unnecessary 3.35m cap on original 3.758m grove to bounded 3.76m/old-height cap and uniform ratios .985/.89/.82, very slightly reorder roots for denser but still separated canopy. All real source triangles/UV/maps/model unchanged; exact R338 material-authenticated native geometry only, strict original radius-2 nineteen-cell fully visible wood-stock hull SAT per authored tree, original old grove height limit. If candidate fails current native stock fit, fall back once to prior exact smaller profile. No LOD0 included here; separate source asset candidate requires integration/import first.',
 'offline_geometry_math_not_raster':{'source_world_bounds':[geom.lo,geom.hi],'authored_convex_hull_vertex_count':len(geom.poly),'prior_tree_heights_m':prior_heights,'candidate_tree_heights_m':mature_heights,'prior_roots':old_roots,'candidate_roots':mature_roots,'all_four_source_rotation_checks':proof,'triangles_per_visible_grove':17124,'max_current_groves':2,'no_new_asset_bytes':True,'no_pixel_improvement_claim':True},
 'changed_paths':[dict(path=name,prior_sha256=sha(prior),candidate_sha256=sha(candidate),prior_bytes=prior.stat().st_size,candidate_bytes=candidate.stat().st_size)],
 'source_patch_sha256':sha(root/'r348.patch'),'source_inverse_patch_sha256':sha(root/'r348-inverse.patch'),'exact_patch_forward_reverse_byte_replay':True,
 'actual_candidate_parser_import_runtime':False,'actual_candidate_raster_verified':False,'actual_phone_verified':False,'source_only':True,'remote_write':False,
 'remaining_limitations':['Existing authored leaf alpha and 2048² color vs512² leaf normal unchanged; tree bark 1024×2048 and normal512×1024 unchanged. No fake HD.','No genuine new stock collision, shape or gameplay capacity. No proof of actual improved screen silhouette until native matching same-camera screenshot.'],
 'required_future_checks':['One integrated actual parser/import/native capture on exact source.','R293 actual stock receipt for 3 same original donor roles/tree and 17124 triangles with R348 actual pose/height fields, compare existing screenshot without placement UI.','Verify strict current visible stock fit, existing query and wood harvesting unchanged. No expensive extra matrix.']
}
assert result['same_exact_R346_base_file_sha256']==sha(prior)
(root/'source-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(sha(root/'source-receipt.json'))
