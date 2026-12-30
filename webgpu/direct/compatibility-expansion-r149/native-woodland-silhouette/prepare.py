import pathlib,json,hashlib
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r143-four-chainmail-ridge-private-source')
O=pathlib.Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441'
assert sha(P/'actual-import-receipt.json')=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4'
f=P/'project/frontier_r82_native_environment.gd';assert sha(f)=='146e670dd7991076737bf608a09a3569271a271d4638143c48b5a4b22e2d77f1'
s=f.read_text()
def sub(a,b,n=1):
 global s
 assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
sub('const FOREST_QUALITY_HOLD="r126_source_leaf_wrap_lighting_private_pending_matched_real_raster_and_pan"','const FOREST_QUALITY_HOLD="r149_authored_mature_crown_composition_pending_matched_real_raster_and_pan"')
sub('const FOREST_PROFILE="vc-r126-native-original-leaf-wrap-lighting-private/1"','const FOREST_PROFILE="vc-r149-native-authored-mature-crown-composition-private/1"')
sub('const MIN_PROJECTED_HEIGHT=38.0','''# Use native projected logical height, never an inferred GPU mip.
# Enter only where cards read coherently; retain briefly on pinch zoom,
# then restore exact old native fog/photo representation. No input change.
const MIN_PROJECTED_HEIGHT=42.0
const R149_RETAIN_PROJECTED_HEIGHT=34.0
const R149_GROVE_ROOTS=[Vector2(-.30,-.32),Vector2(.46,-.42),Vector2(.38,.39),Vector2(-.45,.47),Vector2(.08,-.05)]
const R149_GROVE_HEIGHTS=[.99,.66,.87,.72,1.0]
const R149_GROVE_WIDTHS=[1.25,1.18,1.20,1.18,.99]''')
sub('''		var roots:Array[Vector2]=[Vector2(-.54,-.50),Vector2(.50,-.51),Vector2(.51,.52),Vector2(-.49,.53),Vector2(.00,-.06)]
		var heights:Array[float]=[.92,.80,.86,.73,1.0]
		var widths:Array[float]=[1.06,1.13,1.06,1.15,.99]''','''		# Authentic source geometry, broad mature leading beech and irregular
		# younger crowns rather than five near-identical silhouettes. Root
		# positions are fixed composition, not map scatter. Runtime complete
		# stock AABB/visibility gate below still rejects unsafe fits.
		var roots:Array=R149_GROVE_ROOTS
		var heights:Array=R149_GROVE_HEIGHTS
		var widths:Array=R149_GROVE_WIDTHS''')
# Array Variant numeric conversions explicit for parser safety.
sub('height*heights[k]/b.size.y','height*float(heights[k])/b.size.y')
sub('Vector3(widths[k]*scale_by,scale_by,widths[k]*scale_by)','Vector3(float(widths[k])*scale_by,scale_by,float(widths[k])*scale_by)')
sub('var xy:Vector2=roots[k].rotated(float(key)*.61)','var root_xy:Vector2=roots[k]\n\t\tvar xy:Vector2=root_xy.rotated(float(key)*.61)')
sub('func _canopy_resolvable(v,pile:Dictionary,m:Mesh)->bool:','func _canopy_resolvable(v,pile:Dictionary,m:Mesh,retain:bool=false)->bool:')
sub('return a.distance_to(b)>=MIN_PROJECTED_HEIGHT','return a.distance_to(b)>=(R149_RETAIN_PROJECTED_HEIGHT if retain else MIN_PROJECTED_HEIGHT)')
sub('_canopy_resolvable(v,pile,row.mesh):continue','_canopy_resolvable(v,pile,row.mesh,true):continue')
sub('_canopy_resolvable(v,pile,r.mesh) and _within_stock','_canopy_resolvable(v,pile,r.mesh,true) and _within_stock')
# Honest actual receipt: source config and actual admitted current mesh readback distinct.
sub('"actual_native_projected_height_logical_px":actual_projected_height,','"actual_native_projected_height_logical_px":actual_projected_height,"actual_r149_mature_composition_bound":true,')
sub('"authored_forest_profile":FOREST_PROFILE,','"authored_forest_profile":FOREST_PROFILE,"r149_woodland_composition":{"schema":"vc-r149-native-authored-mature-crown-composition-private/1","configured_root_offsets":R149_GROVE_ROOTS,"configured_relative_heights":R149_GROVE_HEIGHTS,"configured_horizontal_scales":R149_GROVE_WIDTHS,"projected_enter_logical_px":MIN_PROJECTED_HEIGHT,"projected_retain_logical_px":R149_RETAIN_PROJECTED_HEIGHT,"actual_current_complete_groves":rows.size(),"actual_added_triangles_per_grove":0,"new_texture_bytes":0,"actual_gpu_lod_measured":false,"actual_raster_verified":false},')
out=O/'frontier_r82_native_environment.gd';out.write_text(s)
A=P/'project/art/native-r96-forest'
assets=['tevy-european-beech-lod2-standard.glb','tevy-norway-spruce-lod1-standard.glb','beech-leaf-rgba8-full-mips.bin','spruce-leaf-rgba8-full-mips.bin','beech-bark-high-source-mips.bin','spruce-bark-high-source-mips.bin','TEVY-CC0-SOURCE-CREDITS.json','R107-OFFICIAL-2K-ATLAS-PROVENANCE.json','european-beech-CC0.json','european-beech-CONVERSION-RECEIPT.json','norway-spruce-CONVERSION-RECEIPT.json']
receipt={'schema':'vc-r149-native-woodland-silhouette-source-overlay/1','status':'source-only and offline source-vertex bounds; no native/raster/phone/public','base_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'replace':{'path':f.name,'base_sha256':sha(f),'candidate_sha256':sha(out)},'source_vertex_bounds_sha256':sha(O/'source-vertex-bounds.json'),'exact_unchanged_authored_assets_and_provenance':{a:sha(A/a) for a in assets},'budget':{'triangles_per_grove':37114,'max_current_groves':2,'max_installed_triangles':74228,'surfaces_per_grove':6,'max_cached_variants':4,'new_texture_bytes':0,'new_lights':0,'new_shaders':0,'heavy_native_ops_per_process_frame':1},'scope':'fixed artistic source tree canopy placement only, actual same original CC0 meshes/UV/texture/material; current native AABB current-stock whole-mask gate retained, no new scatter/roads/collision/fog/input; projected logical hysteresis avoids immediate LOD toggles; no fake raster or GPU LOD claim'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(out),sha(O/'source-overlay-receipt.json'))
