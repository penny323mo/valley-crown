from pathlib import Path
import hashlib,json
SRC=Path('/workspace/scratch/539b1a9434de/vc-r105-four-civic-gameplay-private-source/project')
OUT=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p,h):
 b=p.read_bytes();assert sha(b)==h,(p,sha(b));return b.decode()
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
civic='frontier_r102_private_civic_precinct.gd'
keep='frontier_r78_native_detailed_keep.gd'
civic_old='4d5bfd7a049d5d5fb2af77bbc39bb47091558a603ae69c082ca008c1601b93d5'
keep_old='24118de9a8fc10e6f7cc6bfb28bfd9390f12a00e414fd95e744ee90dd384d248'
s=pin(SRC/civic,civic_old)
s=rep(s,'const HOLD_REASON="Cedar photo diffuse is genuine 2K; matching high-resolution shingle normal/ARM and actual visual/phone qualification are outstanding."', '''const HOLD_REASON="R105 actual native Web raster rejected: disconnected low hall/tower silhouette lost town-centre hierarchy. Archived alternate only; current 4P preserves authored R78 keep. Paid building integration and matched shingle PBR not yet qualified."
const R106_NORMAL_MATCH_REPLACEMENT_ALLOWED:=false''')
s=rep(s,'func tick(v):\n if not _eligible(v):','''func tick(v):
 # Product visual gate: actual compositor evidence explicitly rejected the
 # low hall/tower pairing. Do not decode the held maps or hide the old keep.
 if not R106_NORMAL_MATCH_REPLACEMENT_ALLOWED:
  if is_instance_valid(group):reset()
  reason=HOLD_REASON
  return
 if not _eligible(v):''')
s=rep(s,'"reason":reason,"actual_raster_verified"', '"reason":reason,"normal_match_replacement_allowed":R106_NORMAL_MATCH_REPLACEMENT_ALLOWED,"actual_raster_verified"')
(OUT/civic).write_text(s)
t=pin(SRC/keep,keep_old)
t=rep(t,'const HD=preload("res://frontier_r70_native_four_hd.gd")','''const HD=preload("res://frontier_r70_native_four_hd.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Forecourt=preload("res://frontier_realm_stone_forecourt.gd")
const CURTAIN_COLOURS=[Color(.78,.81,.80),Color(.91,.92,.88)]''')
t=rep(t,'var actual_roles:Dictionary={}', '''var actual_roles:Dictionary={}
var curtain_rows:Array[Dictionary]=[]
var curtain_reason:=""''')
t=rep(t,'func reset():\n\tif is_instance_valid(original)', '''func reset():
	for row:Dictionary in curtain_rows:
		if is_instance_valid(row.mesh) and row.mesh.get_active_material(row.slot)==row.material:
			row.mesh.set_surface_override_material(row.slot,row.prior)
	curtain_rows.clear();curtain_reason=""
	if is_instance_valid(original)''')
anchor='func bind(v)->bool:'
t=rep(t,anchor,'''# Only the actual current own Warden curtain gets an instance-local
# material override. Keep its exact five-module mesh, geometry, query,
# visibility, no-shadow policy, trim partition and original fallback.
func _bind_curtain(holder:Node3D,diffuse:Texture2D,normal:Texture2D,arm:Texture2D)->void:
	curtain_reason="actual current curtain unavailable"
	var m:=holder.get_node_or_null(Curtain.NODE_NAME) as MeshInstance3D
	if not is_instance_valid(m) or m.mesh==null or m.mesh!=Curtain.merged or m.mesh.get_surface_count()!=2 or Curtain.triangle_count(m.mesh)!=2534 or not m.is_visible_in_tree():return
	if m.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return
	if diffuse.get_width()!=2048 or normal.get_width()!=1024 or arm.get_width()!=1024:return
	var staged:Array[Dictionary]=[]
	for i in range(2):
		var src:=m.get_active_material(i) as StandardMaterial3D
		if src==null or src!=m.mesh.surface_get_material(i) or src.albedo_texture==null or src.normal_texture==null or src.ao_texture==null:return
		if src.albedo_texture.resource_path!=Forecourt.WALL_DIFF or src.normal_texture.resource_path!=Forecourt.WALL_NORMAL or src.ao_texture.resource_path!=Forecourt.WALL_ARM or src.roughness_texture!=src.ao_texture:return
		if not src.uv1_triplanar or not src.uv1_world_triplanar:return
		if not src.albedo_color.is_equal_approx(Color(1.01,.995,.94) if i==0 else Color(1.15,1.11,1.03)):return
		var clone:=src.duplicate() as StandardMaterial3D
		if clone==null:return
		clone.albedo_texture=diffuse;clone.normal_texture=normal
		clone.ao_texture=arm;clone.roughness_texture=arm
		clone.albedo_color=CURTAIN_COLOURS[i]
		clone.uv1_scale=Vector3.ONE*.68
		clone.normal_scale=.27 if i==0 else .18
		clone.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		staged.append({"mesh":m,"slot":i,"material":clone,"prior":m.get_surface_override_material(i)})
	for row:Dictionary in staged:m.set_surface_override_material(row.slot,row.material)
	for row:Dictionary in staged:
		if m.get_active_material(row.slot)!=row.material:
			for prior:Dictionary in staged:m.set_surface_override_material(prior.slot,prior.prior)
			return
	curtain_rows=staged;curtain_reason=""

func _curtain_receipt(v,current:bool)->Array:
	var out:Array=[]
	if not current:return out
	for row:Dictionary in curtain_rows:
		var n:MeshInstance3D=row.mesh;var m:StandardMaterial3D=row.material
		if not is_instance_valid(n) or not n.is_visible_in_tree() or n.layers==0 or n.mesh!=Curtain.merged or n.get_active_material(row.slot)!=m or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return []
		if m.albedo_texture!=v.r70_native_hd.textures.get("fort_wall_diff") or m.normal_texture!=v.r70_native_hd.textures.get("fort_wall_normal") or m.ao_texture!=v.r70_native_hd.textures.get("fort_wall_arm") or m.roughness_texture!=m.ao_texture:return []
		if not m.albedo_color.is_equal_approx(CURTAIN_COLOURS[row.slot]) or not m.uv1_triplanar or not m.uv1_world_triplanar:return []
		out.append({"slot":row.slot,"role":"wall" if row.slot==0 else "cap","diffuse_pixels":m.albedo_texture.get_width(),"normal_pixels":m.normal_texture.get_width(),"arm_pixels":m.ao_texture.get_width(),"tint":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b],"world_uv_scale":m.uv1_scale.x,"normal_scale":m.normal_scale,"mesh_triangles":2534})
	return out

'''+anchor)
t=rep(t,'model_id=v.sim.get_instance_id();reason=""\n\treturn true','''model_id=v.sim.get_instance_id();reason=""
	_bind_curtain(holder,diffuse,normal,arm)
	return true''')
t=rep(t,'"binding_error":reason,"actual_raster_verified"', '"binding_error":reason,"actual_curtain_masonry":_curtain_receipt(v,current),"curtain_binding_error":curtain_reason,"actual_raster_verified"')
(OUT/keep).write_text(t)
evidence=Path('/workspace/scratch/539b1a9434de/vc-r105-native-only-browser-proof')
rows=[{'path':n,'source_sha256':h,'candidate_sha256':sha((OUT/n).read_bytes())} for n,h in [(civic,civic_old),(keep,keep_old)]]
report={'schema':'vc-r106-civic-silhouette-curtain-source/1','source_base':str(SRC),'base_preimport_receipt_sha256':'842201a80fbe630b7a3a720dad0f67a89cf170547e6b1b822fbd9d370a186a1b','changed':rows,'additional_source_pin':{'frontier_realm_curtain_compound.gd':sha((SRC/'frontier_realm_curtain_compound.gd').read_bytes())},'actual_before_after':{n:sha((evidence/n).read_bytes()) for n in ['01-before-r100-actual-grove-ground.png','02-after-r105-actual-grove-ground.png','receipt.json']},'source_only':True,'native_runtime_verified':False,'actual_raster_verified':False,'quality_hold':'R105 disconnected hall and tower rejected; candidate requires actual current native two curtain surface and mature silhouette raster. No phone/public result.','no_model_query_geometry_or_roof_change':True,'archived_alternate_unmounted':True}
(OUT/'source-receipt.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
