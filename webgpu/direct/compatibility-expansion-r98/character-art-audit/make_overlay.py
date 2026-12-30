import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
base=root.parent/'vc-r96-four-visual-product-source/project'
src=base/'frontier_r83_native_worker_detail.gd'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assets={}
for role,name in [('diff','brown_leather_albedo_2k.jpg'),('normal','brown_leather_nor_gl_2k.jpg'),('rough','brown_leather_rough_2k.jpg')]:
 p=root/name
 assets[role]={'name':name+'.bin','sha':sha(p),'bytes':p.stat().st_size,'size':[2048,2048]}
s=src.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
entry=',\n\t'.join('"'+k+'":{"name":"'+v['name']+'","sha":"'+v['sha']+'","bytes":'+str(v['bytes'])+'}' for k,v in assets.items())
rep('const ROLES=', 'const LEATHER_MAPS={\n\t'+entry+'}\nconst ROLES=')
rep('var cloth_materials:Dictionary={}','var cloth_materials:Dictionary={}\nvar leather_textures:Dictionary={}\nvar leather_material:StandardMaterial3D\nvar leather_failure:bool=false')
rep('bound.clear();cloth_materials.clear();cloth_textures.clear();body_mesh_checks.clear()','bound.clear();cloth_materials.clear();cloth_textures.clear();body_mesh_checks.clear()\n\tleather_textures.clear();leather_material=null;leather_failure=false')
rep('func _actual_body(actor:Node3D)', '''# Optional actual CC0 leather photographs; one allocation per process frame,
# old authored material remains exact if anything is missing or mismatched.
func _load_leather(role:String)->bool:
	var p:Dictionary=LEATHER_MAPS[role]
	var path:String=FOLDER+p.name
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=p.bytes or FileAccess.get_sha256(path)!=p.sha:return false
	var im:=Image.new()
	if im.load_jpg_from_buffer(raw)!=OK or im.get_size()!=Vector2i(2048,2048):return false
	if im.generate_mipmaps(role=="normal")!=OK:return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_size()!=Vector2(2048.,2048.):return false
	tex.resource_name="R98 actual CC0 brown leather "+role+" "+str(p.sha)
	leather_textures[role]=tex
	return true

func _leather(slot:int)->StandardMaterial3D:
	if body_material_slots[slot]!="Leather_Brown" or leather_failure or leather_textures.size()!=3:return null
	if leather_material!=null:return leather_material
	var m:=detail_mesh.surface_get_material(slot).duplicate() as StandardMaterial3D
	if m==null:return null
	# Original donor grayscale map was tinted brown; source photo already
	# has real brown color. Never multiply by old brown tint again.
	m.albedo_color=Color.WHITE
	m.albedo_texture=leather_textures.diff
	m.normal_texture=leather_textures.normal
	m.normal_enabled=true;m.normal_scale=.32
	m.roughness_texture=leather_textures.rough
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.roughness=1.;m.metallic=0.;m.metallic_texture=null
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	leather_material=m
	return m

func _actual_body(actor:Node3D)''')
rep('if replacements.size()!=2 or row.tools==null:return false','''if replacements.size()!=2 or row.tools==null:return false
	var leather_slot:int=body_material_slots.find("Leather_Brown")
	var actual_leather:StandardMaterial3D=null
	if leather_slot>=0:actual_leather=_leather(leather_slot)
	row["r98_leather_slot"]=leather_slot if actual_leather!=null else -1
	row["r98_leather"]=actual_leather''')
rep('body.set_surface_override_material(9,row.tools)','''body.set_surface_override_material(9,row.tools)
	if actual_leather!=null:body.set_surface_override_material(leather_slot,actual_leather)''')
rep('if detail_mesh==null:\n\t\tlast_load_frame=frame','''if not leather_failure:
		for role:String in ["diff","normal","rough"]:
			if not leather_textures.has(role):
				last_load_frame=frame
				if not _load_leather(role):leather_failure=true;leather_textures.clear()
				return
	if detail_mesh==null:
		last_load_frame=frame''')
rep('var animator:AnimationPlayer=r.anim','''var actual_leather:Dictionary={}
			var slot:int=r.get("r98_leather_slot",-1)
			var m:StandardMaterial3D=r.get("r98_leather")
			if slot>=0 and m!=null and b.get_active_material(slot)==m and m.albedo_texture==leather_textures.diff and m.normal_texture==leather_textures.normal and m.roughness_texture==leather_textures.rough:
				actual_leather={"role":"Leather_Brown","actual_source_dimensions":[2048,2048],"actual_maps":LEATHER_MAPS.duplicate(true),"same_authored_uv_material_role":true}
			var animator:AnimationPlayer=r.anim''')
rep('"projected_height":current.height})','"projected_height":current.height,"r98_actual_leather":actual_leather})')
out=root/'frontier_r83_native_worker_detail.gd'
out.write_text(s)
credit=root/'R98-LEATHER-SOURCE-CREDITS.md'
credit.write_text('''# R98 original photographic leather (private candidate)
Poly Haven Brown Leather, Rob Tuytel, CC0 1.0, https://polyhaven.com/a/brown_leather and https://polyhaven.com/license . Exact directly acquired official original 2K albedo, OpenGL normal and roughness JPEGs, verified against official file API https://api.polyhaven.com/files/brown_leather by byte size and MD5; SHA-256 in R98 source receipt. No image enlargement. Used only the existing original Vinish donor Leather_Brown 1128-triangle semantic surface; original positions, normals, tangent, UV, skin, inverse binds, tool and work animations untouched. Worker albedo is authentic brown source without double brown tint. New source not proof of actual rendered improvement, particularly at ~20px projected actor height. Native older material remains fallback.
''')
r={'schema':'vc-r98-native-worker-leather-source/1','before':sha(src),'after':sha(out),'source_assets':assets,'asset_target_folder':'art/native-r83-workers/','credit':credit.name,'credit_sha256':sha(credit),'source_api_sha256':sha(root/'brown-leather-api.json'),'source_audit_sha256':sha(root/'source-audit.json'),'archer_candidate_sha256':sha(root/'source-viking-archer.glb'),'actual_runtime':False,'actual_raster':False,'scope':'single actual Leather_Brown surface only, existing max 4 current worker detail instances. Source-only. No direct archer replacement.'}
(root/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
