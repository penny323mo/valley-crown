from pathlib import Path
import hashlib,json
D=Path(__file__).parent
S=Path('/workspace/scratch/539b1a9434de/vc-r108-four-hd-materials-private-source/project')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def patch_view(t):
 def ins(a,b):
  nonlocal t
  assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b,1)
 ins('var r106_cobblestone=R106Cobble.new()','var r106_cobblestone=R106Cobble.new()\nconst R110ContextDressing=preload("res://frontier_r110_native_context_dressing.gd")\nvar r110_context_dressing=R110ContextDressing.new()')
 ins('\t\tresult["native_original_cobblestone"]=r106_cobblestone.receipt(self)','\t\tresult["native_original_cobblestone"]=r106_cobblestone.receipt(self)\n\t\tresult["native_context_dressing"]=r110_context_dressing.receipt(self)')
 ins('\tr90_compact_aim.tick(self)','\tr110_context_dressing.tick(self)\n\tr90_compact_aim.tick(self)')
 ins('func _r53_release_landscape():','func _r53_release_landscape():\n\tr110_context_dressing.reset()')
 return t
helper=D/'frontier_r110_native_context_dressing.gd';v=S/'frontier_r51_spacing_view.gd';out=D/v.name
out.write_text(patch_view(v.read_text()))
pins=['art/native-r96-forest/tevy-european-beech-lod2-standard.glb','art/native-r96-forest/beech-leaf-rgba8-full-mips.bin','art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json','art/landscape/photo-ore-cluster.glb','art/landscape/photo-ore-cluster_boulder_01_diff_1k.jpg','art/landscape/photo-ore-cluster_boulder_01_nor_gl_1k.jpg','art/landscape/photo-ore-cluster_boulder_01_arm_1k.jpg','art/LANDSCAPE-CREDITS.md','frontier_r82_native_environment.gd','frontier_r51_spacing_scope.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
r={'schema':'vc-r110-native-context-dressing-source/1','base_view_sha256':sha(v),'candidate_view_sha256':sha(out),'new_helper_sha256':sha(helper),'source_pins':{k:sha(S/k) for k in pins},'extra_triangles_cap':11940,'changes':'only 2 native beech leaf skirts,2 tiny neutral fieldstone props; no shader/map/model or stock write','actual_source_inspection':'GLB beech leaf3930tri/normalized authored alpha geometry; scanned rock2040tri, original512 source texture. Exact R108 already actual leaf2048 bind; new dressing source not run.','source_only':True,'actual_runtime':False,'actual_raster_verified':False,'public':False,'notes':'Apply patch_view to NEW integrated exact view if other overlays changed the file; do not copy stale whole file. Source asset pins and current material/geometry/visibility checks are mandatory. No new import art; one eventual real current capture required; 512 rock source honest at .42m micro scale.'}
(D/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
