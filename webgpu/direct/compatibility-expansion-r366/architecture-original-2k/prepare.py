from pathlib import Path
import hashlib, json, difflib, struct, math, io
from PIL import Image
root=Path(__file__).resolve().parent
source=root.parent/'vc-r358-integrated-private-source/project'
name='frontier_r345_six_paid_barracks_masonry.gd'
base=source/name
sha=lambda b:hashlib.sha256(b).hexdigest()
old=base.read_text()
assert sha(base.read_bytes())=='d35712a42c039b6d2e8c130034a0fb1ec3794620e000c0580277fce31298b864'
def replace(a,b):
 global old
 assert old.count(a)==1,a
 old=old.replace(a,b)
replace('const TRIANGLES=3252','''const TRIANGLES=3252
# R366: same licensed Tithe Barn pitched roof & doors. Authenticate the
# already loaded R360 keep original photo objects, not a second upload.
const FINISH_PINS={
	"slate":["5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4","4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e","2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193"],
	"timber":["90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56","73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2"]}
# Source GLB triangles, density from original UV/world areas at .145 × 1.10.
const FINISH_ROLES={"Tile_Red":{"band":"slate","triangles":62,"base_density":3.48505,"target_density":.55},"Door_Wood":{"band":"timber","triangles":202,"base_density":4.46950,"target_density":1.59}}''')
replace('var reason:="not_attempted"','''var reason:="not_attempted"
var finish_bound:Dictionary={}
var finish_held:Dictionary={}
var finish_reason:="not_attempted"
var finish_next_probe:int=0''')
replace('func reset()->void:\n\tfor id:int in bound.keys():_restore(id)','''func reset()->void:
	for id:int in finish_bound.keys():_finish_restore(id)
	finish_held.clear();finish_reason="not_attempted";finish_next_probe=0
	for id:int in bound.keys():_restore(id)''')
replace('func tick(v)->void:','''# No source decode, upload, model replacement or duplicate render mesh.
func _finish_maps(v)->Dictionary:
	var owner=v.r142_keep.r351_materials
	if owner==null:return {}
	var roof:Dictionary=owner.roof_textures
	var wood:Dictionary=owner.textures
	var maps:Dictionary={"slate":[roof.get("roof_diff"),roof.get("roof_normal"),roof.get("roof_arm")],"timber":[wood.get("wood_color"),wood.get("wood_normal"),wood.get("wood_arm")]}
	for band:String in maps:
		for i:int in 3:
			if not _map_matches(maps[band][i],FINISH_PINS[band][i]):return {}
	return maps

func _finish_restore(id:int)->void:
	for row:Dictionary in finish_bound[id]:
		var n:MeshInstance3D=row.mesh
		if is_instance_valid(n) and n.mesh==row.original_mesh and n.get_active_material(row.slot)==row.material:
			n.set_surface_override_material(row.slot,row.old_override)
	finish_bound.erase(id)

func _finish_candidate(v,h:Node3D)->Array:
	var n:=h.get_node_or_null("AuthenticStoneDrillHall") as MeshInstance3D
	var key:String=Compact.SRC+"barracks.glb"+"Tithe_Barn"
	if n==null or n.get_parent()!=h or not n.is_visible_in_tree() or n.layers==0 or n.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or n.mesh==null or n.mesh!=Compact.original.get(key) or n.mesh.get_surface_count()!=6:return []
	var sc:Vector3=n.global_transform.basis.get_scale()
	# Both exact compact factory fits are legitimate: hierarchical 1.10
	# and its explicitly allowed fallback .145m when the footprint holds.
	var hierarchy:float=float(h.get_meta("compact_architecture_hierarchy_scale",1.))
	if not (is_equal_approx(hierarchy,1.) or is_equal_approx(hierarchy,1.10)) or not sc.is_equal_approx(Vector3.ONE*.145*hierarchy):return []
	var rows:Array=[]
	var seen:Dictionary={}
	for slot:int in n.mesh.get_surface_count():
		var src:=n.mesh.surface_get_material(slot) as StandardMaterial3D
		if src==null or not FINISH_ROLES.has(src.resource_name):continue
		var role:String=src.resource_name
		var pin:Dictionary=FINISH_ROLES[role]
		var old:=n.get_active_material(slot) as StandardMaterial3D
		if seen.has(role) or old==null or old.resource_name!=role or old.uv1_triplanar or not arch._old_exact(src,old,"roof" if role=="Tile_Red" else "timber") or arch._triangles(n.mesh,slot)!=pin.triangles:return []
		var roof_frequency:float=float(h.get_meta("compact_architecture_roof_frequency",0.))
		if role=="Tile_Red" and not is_equal_approx(roof_frequency,.30):return []
		var expected_scale:Vector3=Vector3(.30,.30,1.) if role=="Tile_Red" else Vector3.ONE
		if not old.uv1_scale.is_equal_approx(expected_scale):return []
		var density:float=arch._r93_uv_repeats(n,slot)
		if not is_finite(density) or absf(density-float(pin.base_density)*1.10/hierarchy)>.04:return []
		var row:=_snapshot(n,slot,role,pin.band,pin.triangles,false)
		row["original_density"]=density;row["target_density"]=pin.target_density
		rows.append(row);seen[role]=true
	return rows if seen.size()==2 else []

func _finish_make(row:Dictionary,maps:Dictionary)->StandardMaterial3D:
	var old:StandardMaterial3D=row.old
	var m:=old.duplicate() as StandardMaterial3D
	if m==null:return null
	var t:Array=maps[row.band]
	m.albedo_texture=t[0];m.normal_texture=t[1];m.roughness_texture=t[2];m.ao_texture=t[2]
	m.normal_enabled=true;m.ao_enabled=true
	m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic=0.;m.metallic_texture=null;m.roughness=1.
	var frequency:float=float(row.target_density)/float(row.original_density)
	m.uv1_scale=Vector3(frequency,frequency,1.)
	m.normal_scale=.48 if row.band=="slate" else .35
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

func _finish_same(row:Dictionary,maps:Dictionary)->bool:
	var n:MeshInstance3D=row.mesh
	var m:StandardMaterial3D=row.material
	if not is_instance_valid(n) or n.mesh!=row.original_mesh or not n.transform.is_equal_approx(row.local_pose) or not n.global_transform.is_equal_approx(row.world_pose) or n.layers!=row.layers or n.cast_shadow!=row.shadow or n.get_active_material(row.slot)!=m:return false
	var t:Array=maps[row.band]
	var frequency:float=float(row.target_density)/float(row.original_density)
	return m.albedo_texture==t[0] and m.normal_texture==t[1] and m.roughness_texture==t[2] and m.ao_texture==t[2] and m.normal_enabled and m.ao_enabled and not m.uv1_triplanar and m.uv1_scale.is_equal_approx(Vector3(frequency,frequency,1.)) and m.albedo_color==row.old.albedo_color and m.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and m.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED

func _finish_tick(v,frame:int)->void:
	if v.sim.ticks<finish_next_probe:return
	finish_next_probe=v.sim.ticks+10
	var maps:Dictionary=_finish_maps(v)
	if maps.is_empty():
		finish_reason="waiting for both authenticated original 2K slate and timber trios"
		return
	finish_reason=""
	for id:int in finish_bound.keys():
		var h:Node3D=_holder(v,id,false)
		if h==null:
			# Site may be temporarily hidden by fog; retain exact material
			# until still-present owned model is again eligible.
			if not v.facilities.has(id) or not is_instance_valid(finish_bound[id][0].mesh):
				_finish_restore(id)
			continue
		if not finish_bound[id].all(func(row):return _finish_same(row,maps)):
			_finish_restore(id);finish_held[id]="native roof or door changed; restored previous material"
	# Independent from masonry: one current completed own paid hall maximum
	# this frame, with original compact source identity and exact footprint.
	for id:int in v.facilities:
		if finish_bound.has(id) or finish_held.has(id):continue
		var h:Node3D=_holder(v,id)
		if h==null:continue
		last_frame=frame
		var rows:Array=_finish_candidate(v,h)
		if rows.is_empty():
			finish_held[id]="exact original roof/door role, UV density or prior 512 donor held"
			return
		for row:Dictionary in rows:
			row["material"]=_finish_make(row,maps)
			if row.material==null:finish_held[id]="original 2K preparation held";return
		for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.material)
		if not rows.all(func(row):return _finish_same(row,maps)):
			for row:Dictionary in rows:row.mesh.set_surface_override_material(row.slot,row.old_override)
			finish_held[id]="atomic original 2K roof/door assignment held"
			return
		finish_bound[id]=rows
		return

func _finish_receipt(v)->Dictionary:
	var actual:Array=[]
	var errors:Array=[]
	var maps:Dictionary=_finish_maps(v) if _scope(v) and model_id==v.sim.get_instance_id() else {}
	if not maps.is_empty():
		for id:int in finish_bound:
			if _holder(v,id)==null:continue
			var rows:Array=finish_bound[id]
			if rows.size()!=2 or not rows.all(func(row):return _finish_same(row,maps) and row.mesh.is_visible_in_tree()):continue
			var roles:Array=[]
			for row:Dictionary in rows:
				roles.append({"role":row.role,"triangles":row.triangles,"prior_color_normal_pixels":[512,512],"current_original_color_normal_arm_pixels":[2048,2048,2048],"actual_source_sha256":FINISH_PINS[row.band],"source_uv_repeats_per_world_metre":row.original_density,"target_repeats_per_world_metre":row.target_density,"same_mesh_pose_layers_shadow":true})
			actual.append({"site":id,"roles":roles,"triangles":264})
	if _scope(v):
		for id:int in finish_held:
			if _holder(v,id)!=null:errors.append({"site":id,"reason":finish_held[id]})
	return {"schema":"vc-r366-six-paid-barracks-original-roof-door/1","actual_current_bound_halls":actual,"current_held_sites":errors,"reason":finish_reason,"new_texture_uploads":0,"collision_gameplay_authority_changed":false,"full_hall_2k_claim":false,"actual_raster_verified":false,"phone_verified":false}

func tick(v)->void:''')
# Only after prior R345 scheduler when it hasn't made a change. This avoids
# engine stalls from simultaneous assigns; no engine timing proof claimed.
replace('\tnext_probe=v.sim.ticks+10\n\nfunc receipt(v)->Dictionary:', '\tnext_probe=v.sim.ticks+10\n\t_finish_tick(v,frame)\n\nfunc receipt(v)->Dictionary:')
replace('"actual_raster_verified":false,"phone_verified":false}\n', '"actual_raster_verified":false,"phone_verified":false}\n') if False else None
replace('"current_bound_halls":actual,"current_held_sites":errors,','"current_bound_halls":actual,"current_held_sites":errors,"r366_original_roof_door":_finish_receipt(v),')
# Exact base hash, donor shape and genuine original source bytes.
p=source/'art/settlement/barracks.glb'; b=p.read_bytes()
assert sha(b)=='9ca9d9bcae9351937a7b13a0ea2ed5a0255fdd22712eb1e0a24b1b396f624fcf'
l=struct.unpack_from('<I',b,12)[0]
g=json.loads(b[20:20+l]); buf=b[28+l:]
def read(n):
 a=g['accessors'][n]; v=g['bufferViews'][a['bufferView']]; fmt={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]; cnt={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; size=struct.calcsize('<'+fmt*cnt); stride=v.get('byteStride',size); off=v.get('byteOffset',0)+a.get('byteOffset',0)
 return [struct.unpack_from('<'+fmt*cnt,buf,off+i*stride) for i in range(a['count'])]
roles={}
for x in g['meshes'][0]['primitives']:
 mat=g['materials'][x['material']]; role=mat['name']
 if role not in ('Tile_Red','Door_Wood'):continue
 pos=read(x['attributes']['POSITION']); uv=read(x['attributes']['TEXCOORD_0']); ids=[r[0] for r in read(x['indices'])]; A=U=0.; deg=0
 for k in range(0,len(ids),3):
  i,j,q=ids[k:k+3]
  a=[pos[j][t]-pos[i][t] for t in range(3)]; c=[pos[q][t]-pos[i][t] for t in range(3)]
  ar=math.sqrt(sum((a[(t+1)%3]*c[(t+2)%3]-a[(t+2)%3]*c[(t+1)%3])**2 for t in range(3)))/2
  uu=abs((uv[j][0]-uv[i][0])*(uv[q][1]-uv[i][1])-(uv[q][0]-uv[i][0])*(uv[j][1]-uv[i][1]))/2
  A+=ar;U+=uu;deg+=uu<1e-10
 density=math.sqrt(U/A)/(.145*1.10)
 expect={'Tile_Red':(62,3.48505,.55),'Door_Wood':(202,4.46950,1.59)}[role]
 assert len(ids)//3==expect[0] and abs(density-expect[1])<.00001 and deg==0
 roles[role]={'triangles':len(ids)//3,'uv_degenerate_faces':deg,'unaltered_uv_density_at_exact_world_scale':density,'fallback_unaltered_uv_density_at_world_scale_point145':density*1.10,'new_sampling_target_repeats_per_metre':expect[2],'material_uv_scale':expect[2]/density}
assert len(roles)==2
pins={
'roof_slates_02_diff_2k.jpg.bin':'5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4',
'roof_slates_02_nor_gl_2k.jpg.bin':'4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e',
'roof_slates_02_arm_2k.jpg.bin':'2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193',
'medieval_wood_diff_2k.jpg.bin':'90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413',
'medieval_wood_nor_gl_2k.jpg.bin':'499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56',
'medieval_wood_arm_2k.jpg.bin':'73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2'}
actual={}
for f,pin in pins.items():
 p=source/'art/native-r80-paid-halls'/f
 if not p.exists():p=root.parent/'vc-r359-keep-original-slate-prep/raw-originals'/f
 b=p.read_bytes(); im=Image.open(io.BytesIO(b)); assert sha(b)==pin and im.size==(2048,2048)
 actual[f]={'sha256':pin,'width':im.width,'height':im.height,'bytes':len(b)}
out=root/name; out.write_text(old)
patch=root/'source.patch';patch.write_text(''.join(difflib.unified_diff(base.read_text().splitlines(True),old.splitlines(True),fromfile='a/'+name,tofile='b/'+name)))
receipt={'schema':'vc-r366-barracks-architecture-original-roof-door-source/1','status':'SOURCE_ONLY','exact_parent_source':str(base),'base_sha256':sha(base.read_bytes()),'candidate_sha256':sha(out.read_bytes()),'patch_sha256':sha(patch.read_bytes()),'changed_paths':[name],'source_glb_sha256':'9ca9d9bcae9351937a7b13a0ea2ed5a0255fdd22712eb1e0a24b1b396f624fcf','source_credit':g['asset']['copyright'],'roles':roles,'verified_original_2k_map_files':actual,'new_binary_files':0,'new_runtime_uploads':0,'mechanics_or_geometry_changed':False,'actual_runtime':False,'actual_raster':False,'physical_phone':False,'limitations':'Existing R345 masonry path remains unchanged. R366 role bind requires all six already-loaded exact R360 original photo maps and inherited current 6P compact owned paid complete hall guard, no fake fallback. No parser/import/export/browser run in this isolated source prep. Source density and UV non-degeneracy proven offline; only runtime can establish actual quality.'}
(root/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
