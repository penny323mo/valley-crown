from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[1]
out=root/'vc-r115-worker-clothing-overlay'
p=root/'vc-r113-worker-clothing-source'
plan=json.loads((p/'clothing-source-plan.json').read_text())
pr=root/'vc-r114-four-authored-market-private-source/project'
src=pr/'frontier_r83_native_worker_detail.gd'; preset=pr/'export_presets.cfg'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(src)==plan['current_helper_sha256']=='b5f3769cd68b741921555e06d3b23bb4c49db5e474c668047c034159ba1fe31a'
assert H(preset)=='6f4e6342c72858212a6158516239cf76e0c4f71441675fc53f6e0c6d2c1903ae'
pins={};add=[]
for k,m in plan['mapped_assets'].items():
 f=root/m['path']; assert H(f)==m['sha'] and f.stat().st_size==m['bytes']
 name=f.name+'.bin'
 pins[k]={'file':name,'sha':m['sha'],'bytes':m['bytes'],'size':m['size'],'png':f.suffix=='.png'}
 add.append(dict(source=str(f.relative_to(root)),target='art/native-r115-worker-clothing/'+name,sha256=m['sha'],bytes=m['bytes']))
roles={'Leather_Brown':{'triangles':1128,'band':'leather','repeat':plan['roles']['Leather_Brown']['source_rest_uv_repeats_per_m'],'target_repeat':2.5,'aux':'rough','scale':plan['roles']['Leather_Brown']['uv_uniform_multiplier']},'Wool_Brown':{'triangles':1476,'band':'wool','repeat':plan['roles']['Wool_Brown']['source_rest_uv_repeats_per_m'],'target_repeat':1/plan['roles']['Wool_Brown']['physical_tile_m'],'aux':'arm','scale':plan['roles']['Wool_Brown']['uv_uniform_multiplier']}}
s=src.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def gd(obj):
 return json.dumps(obj,separators=(',',':'))
rep('const ROLES=', 'const R115_FOLDER="res://art/native-r115-worker-clothing/"\nconst R115_PINS='+gd(pins)+'\nconst R115_ROLES='+gd(roles)+'\nconst R115_MIN_PROJECTED=24.\nconst ROLES=')
rep('var body_mesh_checks:Dictionary={}', 'var body_mesh_checks:Dictionary={}\nvar r115_textures:Dictionary={}\nvar r115_materials:Dictionary={}\nvar r115_repeats:Dictionary={}\nvar r115_failures:Dictionary={}')
rep('bound.clear();cloth_materials.clear();cloth_textures.clear();body_mesh_checks.clear()', 'bound.clear();cloth_materials.clear();cloth_textures.clear();body_mesh_checks.clear()\n\tr115_textures.clear();r115_materials.clear();r115_repeats.clear();r115_failures.clear()')
helper='''# Optional clothing art runs ONLY AFTER the original current worker
# detail body has already mounted. One exact raw upload per process frame;
# failure of a role leaves the original authored texture in place.
func _r115_load(key:String)->bool:
	var pin:Dictionary=R115_PINS[key]
	var path:String=R115_FOLDER+pin.file
	var raw:=FileAccess.get_file_as_bytes(path)
	if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
	var im:=Image.new()
	var decoded:Error=im.load_png_from_buffer(raw) if pin.png else im.load_jpg_from_buffer(raw)
	var expected:=Vector2i(pin.size[0],pin.size[1])
	if decoded!=OK or im.get_size()!=expected or im.generate_mipmaps(key.ends_with("_normal"))!=OK:return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or Vector2i(tex.get_width(),tex.get_height())!=expected:return false
	tex.resource_name="R115 actual photographic clothing "+key+" "+str(pin.sha)
	r115_textures[key]=tex
	return true

func _r115_rest_repeat(slot:int)->float:
	# Actual authored detail rest-model coordinates (human metres), not
	# tactical world miniature scale or stretched deformed animation pose.
	var a:Array=detail_mesh.surface_get_arrays(slot)
	var p=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX]
	if p==null or uv==null or ix==null or uv.size()!=p.size() or ix.size()%3!=0:return -1.
	var area:float=0.;var tiles:float=0.
	for k:int in range(0,ix.size(),3):
		var i:int=ix[k];var j:int=ix[k+1];var l:int=ix[k+2]
		var e:Vector3=p[j]-p[i];var f:Vector3=p[l]-p[i]
		var q:Vector2=uv[j]-uv[i];var r:Vector2=uv[l]-uv[i]
		area+=e.cross(f).length()*.5
		tiles+=absf(q.cross(r))*.5
	return sqrt(tiles/area) if area>.0000001 and tiles>0. else -1.

func _r115_material(role:String,slot:int)->StandardMaterial3D:
	if r115_materials.has(role):return r115_materials[role]
	var spec:Dictionary=R115_ROLES[role]
	var band:String=spec.band
	var original:=detail_mesh.surface_get_material(slot) as StandardMaterial3D
	if original==null or original.resource_name!=role or _triangles(detail_mesh,slot)!=spec.triangles or original.albedo_texture==null or original.albedo_texture.get_size()!=Vector2(256,256) or original.uv1_triplanar or not original.uv1_scale.is_equal_approx(Vector3.ONE):return null
	var actual:float=_r115_rest_repeat(slot)
	if actual<=0. or absf(actual-float(spec.repeat))>.03:return null
	var scale:float=float(spec.target_repeat)/actual
	if absf(scale-float(spec.scale))>.002:return null
	var m:=original.duplicate() as StandardMaterial3D
	if m==null:return null
	m.albedo_texture=r115_textures[band+"_diff"]
	m.normal_texture=r115_textures[band+"_normal"]
	m.roughness_texture=r115_textures[band+"_"+spec.aux]
	m.normal_enabled=true;m.normal_scale=.32 if band=="leather" else .38
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED if band=="leather" else BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	# Leather photo is itself brown. Wool neutral luminance preserves
	# the actual original trouser material's dye, not the faction tunic/cap.
	if band=="leather":
		m.albedo_color=Color.WHITE;m.ao_enabled=false;m.ao_texture=null
	else:
		m.ao_texture=m.roughness_texture;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED;m.ao_enabled=true
	m.uv1_scale=Vector3(scale,scale,1.)
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	r115_materials[role]=m
	r115_repeats[role]=actual
	return m

func _r115_current_body(row:Dictionary,b:MeshInstance3D)->bool:
	return is_instance_valid(b) and b.mesh==detail_mesh and b.skin==row.skin and b.skeleton==row.skeleton and b.transform==row.pose and b.get_active_material(9)==row.tools and row.actor.get_meta("rig_anim")==row.anim

func _r115_step(chosen:Array,frame:int)->bool:
	var eligible:Array=[]
	for a:Dictionary in chosen:
		if not bound.has(a.id):continue
		var row:Dictionary=bound[a.id]
		var b:MeshInstance3D=row.body
		if a.body!=b or not _r115_current_body(row,b):continue
		if not row.has("r115_clothing"):row["r115_clothing"]={}
		if a.height<R115_MIN_PROJECTED:
			# Retire this optional presentation only below its own threshold;
			# original donor mesh and existing R102 dress colors remain.
			for slot:int in row.r115_clothing.keys():
				if b.get_active_material(slot)==row.r115_clothing[slot]:b.set_surface_override_material(slot,null)
			row.r115_clothing.clear()
		else:eligible.append(a)
	if eligible.is_empty():return false
	for role:String in R115_ROLES:
		if r115_failures.has(role):continue
		var spec:Dictionary=R115_ROLES[role]
		var band:String=spec.band
		for suffix:String in ["diff","normal",String(spec.aux)]:
			var key:String=band+"_"+suffix
			if r115_textures.has(key):continue
			last_load_frame=frame
			if not _r115_load(key):
				r115_failures[role]="exact source bytes/decode/mips held: "+key
				for old:String in ["diff","normal",String(spec.aux)]:r115_textures.erase(band+"_"+old)
			return true
		var slot:int=body_material_slots.find(role)
		if slot<0:r115_failures[role]="role not present";continue
		var m:=_r115_material(role,slot)
		if m==null:r115_failures[role]="exact role/UV/material source held";continue
		for a:Dictionary in eligible:
			var row:Dictionary=bound[a.id]
			var b:MeshInstance3D=row.body
			if row.r115_clothing.has(slot):continue
			if not _r115_current_body(row,b) or b.get_active_material(slot)!=detail_mesh.surface_get_material(slot):continue
			last_load_frame=frame
			b.set_surface_override_material(slot,m)
			if not _r115_current_body(row,b) or b.get_active_material(slot)!=m:
				b.set_surface_override_material(slot,null)
				r115_failures[role]="actual optional assignment held"
			else:row.r115_clothing[slot]=m
			return true
	return false

func _r115_receipt(row:Dictionary,b:MeshInstance3D,height:float)->Array:
	var live:Array=[]
	if height<R115_MIN_PROJECTED or not row.has("r115_clothing") or not _r115_current_body(row,b):return live
	for slot:int in row.r115_clothing:
		var role:String=body_material_slots[slot]
		if not R115_ROLES.has(role):continue
		var spec:Dictionary=R115_ROLES[role]
		var band:String=spec.band
		var m:StandardMaterial3D=row.r115_clothing[slot]
		if b.get_active_material(slot)!=m or m.albedo_texture!=r115_textures.get(band+"_diff") or m.normal_texture!=r115_textures.get(band+"_normal") or m.roughness_texture!=r115_textures.get(band+"_"+spec.aux) or not m.normal_enabled:continue
		var maps:Dictionary={}
		for suffix:String in ["diff","normal",String(spec.aux)]:
			var key:String=band+"_"+suffix
			var tex:Texture2D=r115_textures[key]
			var pin:Dictionary=R115_PINS[key]
			if tex.get_width()!=pin.size[0] or tex.get_height()!=pin.size[1]:continue
			maps[suffix]={"pixels":[tex.get_width(),tex.get_height()],"sha256":pin.sha}
		if maps.size()!=3 or not r115_repeats.has(role) or absf(float(r115_repeats[role])*m.uv1_scale.x-float(spec.target_repeat))>.01:continue
		live.append({"role":role,"slot":slot,"triangles":spec.triangles,"actual_maps":maps,"same_native_source_mesh_skin_animations_tools":true,"original_rest_uv_repeats":r115_repeats[role],"actual_uv_scale":m.uv1_scale.x,"physical_target_repeat":spec.target_repeat,"actual_visible_projected_height":height})
	return live

'''
rep('func _current(v,id:int,hold:bool=false)->Dictionary:',helper+'func _current(v,id:int,hold:bool=false)->Dictionary:')
rep('\tnext_probe=v.sim.ticks+13\n\nfunc receipt(v)->Dictionary:', '\tif _r115_step(chosen,frame):return\n\tnext_probe=v.sim.ticks+13\n\nfunc receipt(v)->Dictionary:')
rep('"r102_actual_dye_roles":dye})','"r102_actual_dye_roles":dye,"r115_actual_current_optional_clothing":_r115_receipt(r,b,current.height)})')
rep('"bounded_detail":MAX_DETAIL,"error":error,','"bounded_detail":MAX_DETAIL,"error":error,"r115_optional_source_errors":r115_failures.duplicate(),"r115_min_projected_height":R115_MIN_PROJECTED,')
new=out/src.name;new.write_text(s)
ps=preset.read_text();line=[i for i in ps.splitlines() if i.startswith('include_filter=')];assert len(line)==1
po=out/preset.name;po.write_text(ps.replace(line[0],line[0][:-1]+',art/native-r115-worker-clothing/*.bin,art/native-r115-worker-clothing/SOURCE-CREDITS.md,art/native-r115-worker-clothing/SOURCE-RECEIPT.json"'))
credit=out/'SOURCE-CREDITS.md';credit.write_text('''# Optional native worker clothing source (R115)
Original worker artist Vinish.Dev, Viking Farmer, CC BY 4.0; existing notices remain.
Poly Haven Brown Leather, Rob Tuytel, CC0 1.0, https://polyhaven.com/a/brown_leather.
Poly Haven Caban, colormass photography and Rico Cilliers processing, CC0 1.0, https://polyhaven.com/a/caban.
License: https://polyhaven.com/license .
Only exact original Leather_Brown and Wool_Brown semantic mesh roles. Leather color original 2K, matching normal/roughness exact downsampled 1K. Wool color original photographed 2048×2043 luminance-neutralized at same size; original published 1024×1021 GL normal and ARM. No interpolation enlargement or generated texture detail. Original leg wrap bands, hair, face, tool, cap/tunic and skin preserved. Source only, actual raster quality held.
''')
for f,t in [(credit,'SOURCE-CREDITS.md'),(p/'clothing-source-plan.json','SOURCE-RECEIPT.json')]:
 add.append(dict(source=str(f.relative_to(root)),target='art/native-r115-worker-clothing/'+t,sha256=H(f),bytes=f.stat().st_size))
receipt={'schema':'vc-r115-optional-native-worker-clothing-overlay/1','source_only':True,'quality_hold':True,'source_plan_sha256':H(p/'clothing-source-plan.json'),'replacements':[{'source':str(new.relative_to(root)),'target':src.name,'old':H(src),'new':H(new)},{'source':str(po.relative_to(root)),'target':preset.name,'old':H(preset),'new':H(po)}],'additions':add,'expected':{'roles':roles,'pins':pins,'min_projected_height':24,'bounded_max_detail':4,'optional_shared_maps':6,'one_map_per_process_frame':True,'only_post_native_detail':True,'actual_readback':'current_onscreen_worker_rows[].r115_actual_current_optional_clothing[]','fallback':'original role on individual source/assignment error; old donor and cap/tunic unaffected','no_claim':'actual runtime, raster, phone/public not tested'}}
q=out/'overlay-receipt.json';q.write_text(json.dumps(receipt,indent=2)+'\n')
print('helper',H(new),'preset',H(po),'receipt',H(q))
