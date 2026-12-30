from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
base=D.parent/'vc-r100-four-visual-forward-fix-source/project/frontier_r83_native_worker_detail.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=base.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
# Tonal contrast is a visual readability change, not new geometry or a
# material resolution claim. Existing exact 2K linen retained.
rep('m.albedo_color=(Color("#78908e") if team==0 else Color("#967c60")) if role=="Wool_Cream" else (Color("#46565e") if team==0 else Color("#6f5746"))','''# R102 mature dye hierarchy: deep woad / madder on the large authored
	# tunic, a warm neutral cap in Warden, dark chestnut cap in Riders.
	# Original material UVs, skin, cloth geometry and verified linen unchanged.
	m.albedo_color=(Color("#526e7c") if team==0 else Color("#925b49")) if role=="Wool_Cream" else (Color("#b19870") if team==0 else Color("#604636"))''')
rep('var animator:AnimationPlayer=r.anim','''var dye:Dictionary={}
			for i in r.cloth:
				var m:StandardMaterial3D=r.cloth[i]
				dye[str(body_material_slots[i])]=m.albedo_color.to_html(false)
			var animator:AnimationPlayer=r.anim''')
rep('"projected_height":current.height})','"projected_height":current.height,"r102_actual_dye_roles":dye})')
palette=D/'frontier_r83_native_worker_detail.palette.gd';palette.write_text(s)
# Separate deliberate private pilot source. Do not use until imported native
# material, skin signature and animated contact/actual raster are qualified.
rep('const ROLES=', '''const R102_APRON_PILOT:=true
const R102_APRON_ASSET="res://art/native-r102-worker/r102-vinish-apron-rest-fit.glb"
const ROLES=''')
rep('var detail_mesh:ArrayMesh','var detail_mesh:ArrayMesh\nvar apron_mesh:ArrayMesh\nvar apron_error:String=""\nvar apron_attempted:bool=false')
rep('donor_mesh=null;detail_mesh=null;native_mesh=null;donor_binds.clear();body_material_slots.clear()','donor_mesh=null;detail_mesh=null;native_mesh=null;donor_binds.clear();body_material_slots.clear()\n\tapron_mesh=null;apron_error="";apron_attempted=false')
rep('func _prepare_detail(body:MeshInstance3D)->bool:', '''func _load_r102_apron()->bool:
	if not ResourceLoader.exists(R102_APRON_ASSET,"PackedScene"):return false
	var pack:=load(R102_APRON_ASSET) as PackedScene
	if pack==null:return false
	var tree:=pack.instantiate() as Node3D
	if tree==null:return false
	var candidate:MeshInstance3D
	for m:MeshInstance3D in tree.find_children("*","MeshInstance3D",true,false):
		if m.skin==null or not m.mesh is ArrayMesh or m.mesh.get_surface_count()!=1:continue
		if candidate!=null:tree.free();return false
		candidate=m
	if candidate==null:tree.free();return false
	var binds:=_skin_signature(candidate)
	if binds.size()!=donor_binds.size() or binds.size()!=17:tree.free();return false
	for i:int in binds.size():
		if binds[i].name!=donor_binds[i].name or not binds[i].pose.is_equal_approx(donor_binds[i].pose):
			tree.free();return false
	var mat:=candidate.mesh.surface_get_material(0) as StandardMaterial3D
	var arrays:Array=candidate.mesh.surface_get_arrays(0)
	if mat==null or mat.resource_name!="Leather_Tan" or mat.albedo_texture==null or _triangles(candidate.mesh,0)!=884 or arrays[Mesh.ARRAY_VERTEX].size()!=625:
		tree.free();return false
	for bone:int in arrays[Mesh.ARRAY_BONES]:
		if bone<0 or bone>=17:tree.free();return false
	apron_mesh=candidate.mesh
	tree.free()
	return true

func _prepare_detail(body:MeshInstance3D)->bool:''')
# Append exact imported derivative surface only after untouched core 10
# surfaces. The native tools remain actual index9, original body unchanged.
rep('result.surface_set_material(9,body.mesh.surface_get_material(1))\n\tnative_mesh=', '''result.surface_set_material(9,body.mesh.surface_get_material(1))
	if apron_mesh!=null:
		var arrays:Array=apron_mesh.surface_get_arrays(0)
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		if result.get_surface_count()!=11 or _triangles(result,10)!=884 or not _same_arrays(result,10,arrays):return false
		result.surface_set_material(10,apron_mesh.surface_get_material(0))
	native_mesh=''')
rep('if detail_mesh==null:\n\t\tlast_load_frame=frame','''if R102_APRON_PILOT and not apron_attempted:
		last_load_frame=frame;apron_attempted=true
		if not _load_r102_apron():apron_error="authored fitted apron exact import or native bind hold"
		return
	if detail_mesh==null:
		last_load_frame=frame''')
rep('"r102_actual_dye_roles":dye})','''"r102_actual_dye_roles":dye,"r102_private_apron":{"actual_bound":apron_mesh!=null and b.mesh.get_surface_count()==11 and b.get_active_material(10)==apron_mesh.surface_get_material(0),"authored_triangles":884 if apron_mesh!=null and b.mesh.get_surface_count()==11 else 0,"private_pilot_only":true,"animation_fit_verified":false}})''')
# Material is raw source texture, exact donor provenance. Original fallback
# remains if imported exact model missing.
rep('"actual_phone_verified":false}','"actual_phone_verified":false,"r102_apron_error":apron_error,"r102_apron_private_pilot":R102_APRON_PILOT}')
pilot=D/'frontier_r83_native_worker_detail.apron-private-pilot.gd';pilot.write_text(s)
credit=D/'SOURCE-CREDITS.md';credit.write_text('''# R102 private native worker art
Vinish.Dev Viking Farmer and Viking Blacksmith from https://vinish.dev/free-3d-models/vikings , CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Original blacksmith source https://vinish-models.pages.dev/vikings/viking-blacksmith.glb; exact source SHA1fe72db85bb126cb9c908663a6f9b98f5870a7fd9d8179da536c6462cc027cc8. Valley & Crown extracted the 884-triangle Leather_Tan apron and transformed rest positions onto the same source family's proportionally equivalent farmer joints. Exact original indices, UVs, skin weights, original leather maps retained; normals/tangents adapted to garment fitting. Not a direct full character swap. Actual animation clipping has not been qualified; private pilot only. Palette-only patch adjusts existing actual two native linen material tints, no new raster or generated skins. Existing original farmer and linen notices retained.
''')
r={'schema':'vc-r102-native-worker-art-source/1','base_helper_sha256':sha(base),'palette_only_sha256':sha(palette),'private_apron_pilot_helper_sha256':sha(pilot),'private_apron_asset_sha256':sha(D/'r102-vinish-apron-rest-fit.glb'),'private_apron_rest_fit_receipt_sha256':sha(D/'apron-rest-fit-receipt.json'),'credit_sha256':sha(credit),'actual_r100_screenshot_sha256':sha(D.parent/'vc-r100-native-only-browser-proof/actual-r100-native-composed-woodland-battle.png'),'actual_runtime':False,'actual_import':False,'actual_raster':False,'private_apron_admission':False}
(D/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
