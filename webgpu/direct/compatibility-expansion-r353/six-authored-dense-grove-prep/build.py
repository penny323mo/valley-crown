#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,difflib,subprocess
root=Path.cwd();out=root/'vc-r353-six-authored-dense-grove-prep';base=root/'vc-r348-six-mature-beech-proportion-prep/project'
fn='frontier_r293_six_woodland.gd';prior=base/fn
r349=root/'vc-r349-integrated-apron-beech-military-stop-prep/source-receipt.json'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert sha(prior)==json.loads(r349.read_text())['changed_source'][fn]['after']
s=prior.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace('const R348_MATURE_ROOTS=[Vector2(-.41,-.25),Vector2(.43,-.25),Vector2(.02,.50)]',
'''const R348_MATURE_ROOTS=[Vector2(-.41,-.25),Vector2(.43,-.25),Vector2(.02,.50)]
# R353: five genuinely authored, individually transformed beech trees
# over the existing full radius-2 stock, with two younger peripheral
# trees and staggered canopy height. No new assets or native blockers.
# Maximum two near-camera groves stays fixed (57,080 mesh triangles).
const R353_DENSE_TREES:=5
const R353_DENSE_HEIGHTS=[.985,.89,.82,.73,.70]
const R353_DENSE_ROOTS=[Vector2(0.,-.12),Vector2(-.60,-.34),Vector2(.59,-.36),Vector2(.61,.57),Vector2(-.56,.61)]
const R353_TREE_TRIANGLES:=5708''')
replace('func _r348_plan(v,p:Dictionary,old:Mesh,b:AABB,mature:bool)->Dictionary:',
        'func _r348_plan(v,p:Dictionary,old:Mesh,b:AABB,mature:bool,dense:bool=false)->Dictionary:')
replace('for k:int in R293_TREES:\n\t\t# Real source mesh',
        'for k:int in (R353_DENSE_TREES if dense else R293_TREES):\n\t\t# Real source mesh')
replace('# doubled trunk axis, extra vertices, opacity trick or source model.',
        '# doubled trunk axis, opacity trick or new fabricated source.')
replace('var ratio:float=float(R348_MATURE_HEIGHTS[k] if mature else R293_HEIGHTS[k])\n\t\tvar root:Vector2=R348_MATURE_ROOTS[k] if mature else R293_ROOTS[k]',
        'var ratio:float=float(R353_DENSE_HEIGHTS[k] if dense else (R348_MATURE_HEIGHTS[k] if mature else R293_HEIGHTS[k]))\n\t\tvar root:Vector2=R353_DENSE_ROOTS[k] if dense else (R348_MATURE_ROOTS[k] if mature else R293_ROOTS[k])')
replace('return {"transforms":transforms,"union":union,"heights":heights,"mature":mature}',
        'return {"transforms":transforms,"union":union,"heights":heights,"mature":mature,"dense":dense}')
replace('plan=_r348_plan(v,p,old,b,true)\n\tif plan.is_empty():plan=_r348_plan(v,p,old,b,false)',
'''# First attempt authentic five-tree geometry; if ANY source
		# envelope fails the existing actual current cell mask, retain
		# the previous mature three-tree group. Never expand stock mask.
		plan=_r348_plan(v,p,old,b,true,true)
		if plan.is_empty():plan=_r348_plan(v,p,old,b,true)
	if plan.is_empty():plan=_r348_plan(v,p,old,b,false)''')
replace('var actual_nodes:Array=[];var planned_poses:Array=[]\n\tfor k:int in R293_TREES:',
        'var actual_nodes:Array=[];var planned_poses:Array=[]\n\tvar tree_count:int=transforms.size()\n\tif tree_count not in [R293_TREES,R353_DENSE_TREES]:\n\t\tpiece.remove_child(holder);holder.queue_free();return false\n\tfor k:int in tree_count:')
replace('if k==1 and prior.albedo_texture==leaf_textures.beech:prior=beech_shade',
        'if k in [1,3] and prior.albedo_texture==leaf_textures.beech:prior=beech_shade')
replace('if actual_nodes.size()!=9 or piece.layers==0:','if actual_nodes.size()!=tree_count*3 or piece.layers==0:')
replace('"r348_mature":plan.mature,"r348_heights":plan.heights,"r348_planned_local_poses":planned_poses}',
        '"r348_mature":plan.mature,"r348_heights":plan.heights,"r348_planned_local_poses":planned_poses,"r353_dense":plan.dense,"r353_tree_count":tree_count}')
replace('if roles.size()==9 and total==17124 and roles.all(func(r):return r.actual_albedo_bound):\n\t\t\t\tvar pose_ok:bool=row.nodes.size()==9 and row.r348_planned_local_poses.size()==9',
'''var count:int=int(row.r353_tree_count)
			if count in [R293_TREES,R353_DENSE_TREES] and roles.size()==count*3 and total==count*R353_TREE_TRIANGLES and roles.all(func(r):return r.actual_albedo_bound):
				var pose_ok:bool=row.nodes.size()==count*3 and row.r348_planned_local_poses.size()==count*3''')
replace('"actual_tree_count":3,"actual_grove_height":row.height,"old_grove_height":row.old_height,"r348_actual_mature_uniform_source_scale":row.r348_mature and pose_ok,"r348_actual_tree_heights_m":row.r348_heights if pose_ok else [],"r348_same_source_geometry_and_triangle_budget":pose_ok,',
''' "actual_tree_count":count,"actual_grove_height":row.height,"old_grove_height":row.old_height,"r348_actual_mature_uniform_source_scale":row.r348_mature and not row.r353_dense and pose_ok,"r348_actual_tree_heights_m":row.r348_heights if pose_ok and not row.r353_dense else [],"r348_same_source_geometry_and_triangle_budget":pose_ok and count==R293_TREES,"r353_actual_dense_authored_grove":row.r353_dense and pose_ok and count==R353_DENSE_TREES and roles.all(func(r):return r.get("r338_actual_same_mesh_and_source_vertices",false)),"r353_actual_tree_heights_m":row.r348_heights if pose_ok and row.r353_dense else [],"r353_actual_source_triangle_budget":total if pose_ok else null,''')
replace('"max_current_groves":R293_MAX_GROVES,"actual_source_mesh_sha256"',
        '"max_current_groves":R293_MAX_GROVES,"r353_max_authored_trees_per_grove":R353_DENSE_TREES,"r353_max_authored_triangles_two_groves":R293_MAX_GROVES*R353_DENSE_TREES*R353_TREE_TRIANGLES,"actual_source_mesh_sha256"')
(out/fn).write_text(s)
diff=''.join(difflib.unified_diff(prior.read_text().splitlines(True),s.splitlines(True),fromfile='a/'+fn,tofile='b/'+fn))
p=out/'r353-dense-grove.patch';p.write_text(diff)
for reverse in [False,True]:
    cp=subprocess.run(['patch','--dry-run','--batch','--fuzz=0','-p1','-i',str(p)]+(['-R'] if reverse else []),cwd=out if reverse else base,capture_output=True,text=True)
    assert cp.returncode==0,cp.stdout+cp.stderr
g=out/'geometry-result.json'
assert g.is_file()
source=root/'vc-r346-integrated-private-source/project/art/native-r96-forest/tevy-european-beech-lod2-standard.glb'
geometry=json.loads(g.read_text())
assert sha(source)==geometry['actual_original_glb_sha256']
witness=root/'vc-r346-six-live-house-roof-browser-proof'
w=json.loads((witness/'receipt.json').read_text())
rows=w['receipts']['actual_native_house_builder_current']['n']['r293_native_woodland']['actual_current_groves']
assert len(rows)==2 and all(r['actual_tree_count']==3 and r['actual_triangles']==17124 for r in rows)
result={'schema':'vc-r353-six-authored-dense-grove-source/1','state':'SOURCE_ONLY','exact_r349_source_receipt_sha256':sha(r349),'file':fn,'before_sha256':sha(prior),'after_sha256':sha(out/fn),'bytes':(out/fn).stat().st_size,'patch_sha256':sha(p),'geometry_result_sha256':sha(g),'source_asset_sha256':sha(source),'actual_R346_browser_receipt_sha256':sha(witness/'receipt.json'),'actual_R346_opening_raw_sha256':sha(witness/'actual-next-six-opening-1280x720.png'),'actual_R346_foundation_raw_sha256':sha(witness/'actual-next-six-house-paid-foundation-1280x720.png'),'actual_R346_prior_native_groves':[{k:r[k] for k in ('stock','actual_tree_count','actual_triangles','actual_grove_height','old_grove_height')} for r in rows],'actual_opening_fallback':'Actual R346 opening shows sparse pine fallback, later paid-foundation capture shows 3 narrower authentic beeches; native receipts actually report stock1 and4 as 3 trees each. Woodland before/after bracket was not qualified. New density only applies after authentic material stages, does not promise first-frame pine replacement.','source_only_change':['5 genuine same source beech trees instead of 3 on qualified full current 19-cell wood stock; 2 peripheral smaller trees, staggered heights/root/yaw, alternate existing material for 2 trees; no geometry fabrication or new texture.','Exact actual imported full hull fits every current mask; if 5 fails, retains mature 3 then legacy 3. Same staged loader, original resource piece, collision/fog/query/stock ID/mask/pool/owner and no new game objects.','Runtime receipt dynamically validates exact 3/5 counts, expected imported triangles and per-node poses, finished roles and source mesh. Never labels dense as prior unchanged triangle budget.','2 grove cap unchanged, at most 57,080 render triangles (+22,832 maximum vs two prior 3-tree groves), no new texture bytes. Original CC0 LOD2 authentic leaf 2048 square, normal512; bark1024x2048 and normal512x1024, not full 2K.'],'new_uid':False,'static_patch_forward_reverse':'PASS zero fuzz','actual_import':False,'actual_runtime':False,'actual_raster':False,'phone_verified':False,'integration_note':'Exact R349/R352 original woodland file before hash 67be8e7d...; optional separate R349 LOD0 trunk patch has overlapping file and procedure must be rebased with tree-count-aware receipt, not merged blindly.','future_actual_witness':'Capture one actual native post-source woodland at same camera as R346 foundation with stock1/4, 5 trees each if fit passes. Native get receipt proves 15 source mesh roles/28,540 triangles, actual source materials, poses, and unchanged stock occupancy. Distinguish initial fallback raster from authenticated late canopy; no synthetic comparison.'}
(out/'source-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));print('receipt SHA',sha(out/'source-receipt.json'))
