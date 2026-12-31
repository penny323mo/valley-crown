from pathlib import Path
import re,hashlib,difflib,json,sys
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent;P=W/'vc-r354-integrated-private-source/project';n='frontier_r293_six_woodland.gd';original=(P/n).read_text();s=original
src=json.loads((P.parent/'actual-source-files.json').read_text());assert hashlib.sha256(original.encode()).hexdigest()==src[n]
def once(a,b):
 global s
 assert s.count(a)==1,a[:200];s=s.replace(a,b)
once('var r293_stage:="compressed"','var r293_stage:="species_auth"')
once('var r293_source_hull:PackedVector2Array=PackedVector2Array()\n','''var r293_source_hull:PackedVector2Array=PackedVector2Array()
# R357: exact imported small source authentication is grouped by bytes,
# then real 2K leaf first. One temporary authentic five-tree grove can
# appear with retained original bark; all high-res bark/normal work keeps
# the existing one-operation/frame policy and byte budget. No final art
# claim until every exact high source and R338 material is current.
const R357_AUTH_MAX_FILES:=4
const R357_AUTH_MAX_BYTES:=393216
const R357_BEHIND_FRAME_SOURCE_RAW_BUDGET:=36350636
const R357_EARLY_MAX_GROVES:=1
var r357_auth_group_sizes:Array[int]=[]
var r357_auth_group_bytes:Array[int]=[]
var r357_early_ready:=false
var r357_early_attempted:=false
var r357_early_hold:=""
var r357_original_rows:Array[Dictionary]=[]
var r357_early_mount_tick:int=-1
var r357_first_final_tick:int=-1
var r357_promoted_count:int=0
''')
# Exact byte pins from actual imported R354, preserve old SHA set/order.
start=s.index('const R299_WEB_PACKED_AUTH:');end=s.index('var r299_auth_index:',start);part=s[start:end]
pat=r'\{"path":"res://([^\"]+)","sha":"([a-f0-9]+)"\}'
rows=re.findall(pat,part);assert len(rows)==10
sys.path.insert(0,str(W/'vc-r114-main-source-repo/webgpu/direct/compatibility-expansion-r52/spacing-web-export'))
from inspect_spacing_pck import Pack
pack_path=Path('/tmp/vc-r346-native-export-artifacts/output/frontier-r346-native-playable-private.pck')
with pack_path.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()=='c268a485cd888c894f5e5d6407e3983bcb99c662d66a5d18ee5d1661f5f76e40'
pack=Pack(pack_path)
for f,sha in rows:
 data=pack.read(f);assert hashlib.sha256(data).hexdigest()==sha
 part=part.replace('{"path":"res://'+f+'","sha":"'+sha+'"}','{"path":"res://'+f+'","sha":"'+sha+'","bytes":'+str(len(data))+'}')
s=s[:start]+part+s[end:]
old='''func _r299_auth_source_step()->bool:
	# One authenticated file per staged frame; only exact packed paths.
	if not OS.has_feature("web"):
		r299_native_raw_verified=FileAccess.file_exists(TREES.beech.path) and FileAccess.get_sha256(TREES.beech.path)==TREES.beech.sha
		return r299_native_raw_verified
	if r299_auth_index>=R299_WEB_PACKED_AUTH.size():return false
	var pin:Dictionary=R299_WEB_PACKED_AUTH[r299_auth_index]
	if not FileAccess.file_exists(pin.path) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
	r299_verified_packed[pin.path]=pin.sha
	r299_auth_index+=1
	return true'''
new='''func _r299_auth_source_step()->bool:
	# Same ten exact Web source hashes, bounded to at most four files and
	# 384 KiB per actual process frame. This changes scheduling, not trust.
	# Native's one authentic GLB SHA remains unchanged.
	if not OS.has_feature("web"):
		r299_native_raw_verified=FileAccess.file_exists(TREES.beech.path) and FileAccess.get_sha256(TREES.beech.path)==TREES.beech.sha
		return r299_native_raw_verified
	if r299_auth_index>=R299_WEB_PACKED_AUTH.size():return false
	var count:=0;var group_bytes:=0
	while r299_auth_index<R299_WEB_PACKED_AUTH.size() and count<R357_AUTH_MAX_FILES:
		var pin:Dictionary=R299_WEB_PACKED_AUTH[r299_auth_index]
		var size:int=pin.bytes
		if size<=0 or size>R357_AUTH_MAX_BYTES:return false
		if group_bytes+size>R357_AUTH_MAX_BYTES:break
		var stream:=FileAccess.open(pin.path,FileAccess.READ)
		if stream==null or stream.get_length()!=size:return false
		stream=null
		if FileAccess.get_sha256(pin.path)!=pin.sha:return false
		r299_verified_packed[pin.path]=pin.sha;r299_auth_index+=1;count+=1;group_bytes+=size
	if count<=0:return false
	r357_auth_group_sizes.append(count);r357_auth_group_bytes.append(group_bytes)
	return true'''
once(old,new)
once('r293_index=0;r293_stage="compressed";r293_ready=false;r293_error="";r293_source_hull.clear()','r293_index=0;r293_stage="species_auth";r293_ready=false;r293_error="";r293_source_hull.clear()\n\tr357_auth_group_sizes.clear();r357_auth_group_bytes.clear();r357_early_ready=false;r357_early_attempted=false;r357_early_hold=""\n\tr357_original_rows.clear();r357_early_mount_tick=-1;r357_first_final_tick=-1;r357_promoted_count=0')
once('''func _r293_hold(message:String):
	r293_error=message
	_r113_clear_unmounted_source()''','''func _r293_hold(message:String):
	r293_error=message
	# A source failure must never leave the deliberately unfinished bark
	# as finished landscape. Restore exact original native fallback first.
	for id:int in r293_bound.keys():
		if r293_bound[id].get("r357_early",false):_r293_restore(id)
	r357_early_ready=false;r357_original_rows.clear()
	_r113_clear_unmounted_source()

func _r357_work_allowed(v)->bool:
	return _r293_scope(v) and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.touch.positions.is_empty() and v.pending.is_empty()

func _r357_prepare_early_species()->bool:
	# Same authored packed scene, original transforms and vertex arrays.
	# Material provenance is deliberately staged: leaf 2048 is already
	# genuine qualified R82; bark remains the exact imported 128x256 band
	# only until authentic later atlas and normal decoding have completed.
	if not _r299_source_authenticated() or not forest_coverage_verified.has("beech") or not leaf_textures.has("beech") or leaf_textures.beech.get_size()!=Vector2(2048,2048):return false
	var path:String=TREES.beech.path
	if not ResourceLoader.exists(path,"PackedScene"):return false
	var pack:=ResourceLoader.load(path,"PackedScene") as PackedScene
	if pack==null:return false
	var tree:=pack.instantiate();var original_rows:Array=[]
	var walked:bool=_walk(tree,Transform3D.IDENTITY,original_rows);tree.free()
	if not walked or original_rows.size()!=TREES.beech.surfaces:return false
	var geometry_guard=R338Beech.new()
	var total:=0;var first:=true;var bounds:=AABB();var alpha_count:=0;var staged:Array[Dictionary]=[]
	for row:Dictionary in original_rows:
		if not geometry_guard._source(self,row):return false
		var src:=row.material as StandardMaterial3D
		if src==null:return false
		var qualified:StandardMaterial3D=src
		if src.resource_name==TREES.beech.leaf_role:
			qualified=_qualified_leaf("beech",src)
			if qualified==null or qualified.albedo_texture!=leaf_textures.beech:return false
			alpha_count+=1
		else:
			var bark:Dictionary=BARKS.beech;var np:Dictionary=R208_BARK_NORMALS.beech
			if src.resource_name not in bark.roles or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or src.albedo_texture==null or src.albedo_texture.get_size()!=Vector2(bark.old_width,bark.old_height) or not src.normal_enabled or src.normal_texture==null or src.normal_texture.resource_path!=np.old_path or src.normal_texture.get_size()!=Vector2(np.old_width,np.old_height):return false
		var item:Dictionary=row.duplicate();item.material=qualified
		staged.append(item);r357_original_rows.append(row)
		total+=int(row.triangles)
		for corner:Vector3 in _corners(row.mesh.get_aabb()):
			var q:Vector3=row.transform*corner
			if first:bounds=AABB(q,Vector3.ZERO);first=false
			else:bounds=bounds.expand(q)
	if geometry_guard.source_rows.size()!=3 or total!=TREES.beech.triangles or alpha_count!=1 or bounds.size.y<10. or minf(bounds.size.x,bounds.size.z)<3.:return false
	species["beech"]={"rows":staged,"bounds":bounds}
	return _r293_prepare_source_hull()

func _r357_finish_species_materials()->bool:
	# Retain exactly the early imported source Mesh resources and transforms.
	# Do not re-import the scene or create a second high-resolution leaf map.
	if not r357_early_ready or r357_original_rows.size()!=3 or not species.has("beech") or not bark_textures.has("beech") or not r208_bark_normals.has("beech"):return false
	var rows:Array=species.beech.rows
	if rows.size()!=3:return false
	var staged:Array[Dictionary]=[]
	for i:int in rows.size():
		var row:Dictionary=rows[i];var src:Dictionary=r357_original_rows[i]
		if row.mesh!=src.mesh or row.transform!=src.transform or row.slot!=src.slot:return false
		var m:StandardMaterial3D=row.material
		if src.material.resource_name==TREES.beech.leaf_role:
			if m.albedo_texture!=leaf_textures.beech:return false
		else:
			m=_r107_qualified_bark("beech",src.material)
			if m==null or m.albedo_texture!=bark_textures.beech or m.normal_texture!=r208_bark_normals.beech:return false
		var next:Dictionary=row.duplicate();next.material=m;staged.append(next)
	species.beech.rows=staged
	return true

func _r357_raw_budget_ok(pin:Dictionary)->bool:
	# The exact same raw RGBA8 mip allocations as R354: <=36,350,636 bytes
	# across the three textures, with at most one pending decompressed source.
	# This is a source-byte cap, not a measured phone RSS/VRAM assertion.
	if not forest_load_raw.is_empty():return false
	var bytes:int=int(pin.raw_bytes)
	if leaf_textures.has("beech"):bytes+=int(TREES.beech.raw_bytes)
	if bark_textures.has("beech"):bytes+=int(BARKS.beech.raw_bytes)
	if r208_bark_normals.has("beech"):bytes+=int(R208_BARK_NORMALS.beech.raw_bytes)
	return bytes>0 and bytes<=R357_BEHIND_FRAME_SOURCE_RAW_BUDGET''')
once('''		if ok and _r299_source_authenticated():r293_stage="species"
	elif r293_stage=="species":
		ok=_r299_source_authenticated() and _r113_load_one_species("beech")
		if not ok:label="species_material:"+forest_error
		if ok:
			ok=_r293_prepare_source_hull()
			if not ok:label="species_source_hull"
		if ok:r293_ready=true''','''		if ok and _r299_source_authenticated():r293_stage="compressed"
	elif r293_stage=="species_early":
		ok=_r357_prepare_early_species()
		if ok:r357_early_ready=true;r293_stage="compressed"
		else:label="species_early_authored_source"
	elif r293_stage=="species":
		ok=_r299_source_authenticated() and _r357_finish_species_materials()
		if not ok:label="species_final_authored_materials:"+forest_error
		if ok:r293_ready=true''')
once('''				forest_load_compressed=FileAccess.get_file_as_bytes(path)
				ok=forest_load_compressed.size()==pin.mip_bytes and _r113_hash_matches(forest_load_compressed,pin.mip_sha)''','''				ok=_r357_raw_budget_ok(pin)
				if ok:
					forest_load_compressed=FileAccess.get_file_as_bytes(path)
					ok=forest_load_compressed.size()==pin.mip_bytes and _r113_hash_matches(forest_load_compressed,pin.mip_sha)''')
once('''					r293_stage="species_auth" if r293_index==R293_LOAD_ORDER.size() else "compressed"''','''					r293_stage="species" if r293_index==R293_LOAD_ORDER.size() else "species_early" if r293_index==1 else "compressed"''')
once('func _r293_mount(v,id:int,piece:MeshInstance3D)->bool:','func _r293_mount(v,id:int,piece:MeshInstance3D,early:bool=false)->bool:')
once('''	if r338_beech.ready and _r299_source_authenticated() and old.get_aabb().end.y>=3.5:
''','''	if (r338_beech.ready or (early and r357_early_ready)) and _r299_source_authenticated() and old.get_aabb().end.y>=3.5:
''')
once('''		if plan.is_empty():plan=_r348_plan(v,p,old,b,true)
	if plan.is_empty():plan=_r348_plan(v,p,old,b,false)''','''		if plan.is_empty() and not early:plan=_r348_plan(v,p,old,b,true)
	# A provisional admission is genuine dense geometry only, not a
	# temporary three-tree variant falsely labelled as the mature grove.
	if early and (plan.is_empty() or not plan.dense):return false
	if plan.is_empty():plan=_r348_plan(v,p,old,b,false)''')
once('var actual_nodes:Array=[];var planned_poses:Array=[]','var actual_nodes:Array=[];var planned_poses:Array=[];var provisional_materials:Array[Material]=[]')
once('''			mi.set_surface_override_material(row.slot,r338_beech.pick(prior))''','''			var selected:Material=r338_beech.pick(prior)
			mi.set_surface_override_material(row.slot,selected)
			if early:provisional_materials.append(selected)''')
once('''	if actual_nodes.size()!=tree_count*3 or piece.layers==0:''','''	if actual_nodes.size()!=tree_count*3 or piece.layers==0 or (early and provisional_materials.size()!=actual_nodes.size()):''')
once('''"r353_dense":plan.dense,"r353_tree_count":tree_count}
	return true

func refresh(v):''','''"r353_dense":plan.dense,"r353_tree_count":tree_count,"r357_early":early,"r357_provisional_materials":provisional_materials}
	if early:r357_early_mount_tick=v.sim.ticks
	elif r357_first_final_tick<0:r357_first_final_tick=v.sim.ticks
	return true

func _r357_promote(v,id:int)->bool:
	# One existing grove; atomically switch verified final material slots.
	# Never replace a current native resource, pose, render layer or mesh.
	if not r338_beech.ready or not r293_bound.has(id):return false
	var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
	if not row.get("r357_early",false) or piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0 or not is_instance_valid(row.holder) or not row.holder.is_visible_in_tree():return false
	var source:Array=species.beech.rows
	if source.size()!=3 or row.nodes.size()!=R353_DENSE_TREES*3 or row.r357_provisional_materials.size()!=row.nodes.size() or row.r348_planned_local_poses.size()!=row.nodes.size():return false
	var staged:Array[Material]=[]
	for i:int in row.nodes.size():
		var n:MeshInstance3D=row.nodes[i];var src:Dictionary=source[posmod(i,3)]
		if not is_instance_valid(n) or not n.is_visible_in_tree() or n.mesh!=src.mesh or n.layers!=row.layers or n.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not n.transform.is_equal_approx(row.r348_planned_local_poses[i]) or n.get_active_material(0)!=row.r357_provisional_materials[i]:return false
		var prior:StandardMaterial3D=src.material
		var k:int=floori(float(i)/3.0)
		if k in [1,3] and prior.albedo_texture==leaf_textures.beech:prior=beech_shade
		var current:Material=r338_beech.pick(prior)
		if current==prior:return false
		staged.append(current)
	for i:int in row.nodes.size():row.nodes[i].set_surface_override_material(0,staged[i])
	var valid:=true
	for i:int in row.nodes.size():
		var n:MeshInstance3D=row.nodes[i];var finish:Dictionary=r338_beech.current(self,n,0)
		if n.get_active_material(0)!=staged[i] or not n.transform.is_equal_approx(row.r348_planned_local_poses[i]) or not finish.get("r338_actual_same_mesh_and_source_vertices",false) or not finish.get("actual_albedo_bound",false):valid=false;break
	if not valid:
		for i:int in row.nodes.size():row.nodes[i].set_surface_override_material(0,row.r357_provisional_materials[i])
		return false
	row.r357_early=false;row.r357_provisional_materials.clear();r293_bound[id]=row
	r357_promoted_count+=1
	if r357_first_final_tick<0:r357_first_final_tick=v.sim.ticks
	return true

func _r357_provisional_receipt(v)->Array[Dictionary]:
	var rows:Array[Dictionary]=[]
	if not _r293_scope(v) or not r357_early_ready or not _r299_source_authenticated():return rows
	for id:int in r293_bound:
		var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
		if not row.get("r357_early",false) or piece!=row.piece or piece==null or piece.mesh!=row.old_mesh or piece.layers!=0 or not is_instance_valid(row.holder) or not row.holder.is_visible_in_tree() or row.nodes.size()!=R353_DENSE_TREES*3 or row.r357_provisional_materials.size()!=row.nodes.size() or row.r348_planned_local_poses.size()!=row.nodes.size():continue
		var valid:=true;var leaf_count:=0;var bark_count:=0;var triangles:=0
		for i:int in row.nodes.size():
			var node:MeshInstance3D=row.nodes[i]
			if not is_instance_valid(node) or not node.is_visible_in_tree() or node.mesh!=species.beech.rows[posmod(i,3)].mesh or not node.transform.is_equal_approx(row.r348_planned_local_poses[i]) or node.get_active_material(0)!=row.r357_provisional_materials[i] or node.layers!=row.layers or node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:valid=false;break
			var m:=node.get_active_material(0) as StandardMaterial3D
			if m==null or m.albedo_texture==null or m.normal_texture==null:valid=false;break
			var role:String=node.mesh.surface_get_material(0).resource_name
			if role==TREES.beech.leaf_role and m.albedo_texture==leaf_textures.beech and m.albedo_texture.get_size()==Vector2(2048,2048) and m.normal_texture.get_size()==Vector2(512,512):leaf_count+=1
			elif role in BARKS.beech.roles and m.albedo_texture.get_size()==Vector2(128,256) and m.normal_texture.get_size()==Vector2(128,256):bark_count+=1
			else:valid=false;break
			triangles+=int((node.mesh as ArrayMesh).surface_get_array_index_len(0)/3)
		if valid and leaf_count==5 and bark_count==10 and triangles==R353_DENSE_TREES*R353_TREE_TRIANGLES:
			rows.append({"stock":id,"actual_authored_tree_count":5,"actual_authored_triangles":triangles,"actual_genuine_leaf_color_pixels":[2048,2048],"actual_original_leaf_normal_pixels":[512,512],"temporary_authored_bark_color_normal_pixels":[128,256],"actual_leaf_parts":leaf_count,"temporary_bark_parts":bark_count,"actual_full_footprint_current":true,"actual_native_resource_mesh_and_query_retained":true,"finished_materials":false,"actual_raster_verified":false})
	return rows

func refresh(v):''')
# Preserve original scope/current restore and candidate nearest stock order;
# only change scheduling after exact pine fallback preparation.
a=s.index('\tif r332_pine.step(self,v):return\n');b=s.index('\nfunc receipt(v)->Dictionary:',a)
old=s[a:b]
assert old.count('if not _r293_load(v):return')==1
s=s[:a]+'''\tif r332_pine.step(self,v):return
	if not _r357_work_allowed(v):return
	var ids:Array=[]
	for id:int in v.resource_views:
		if r293_bound.has(id) or r293_rejected.has(id):continue
		var piece:=_r293_stock(v,id)
		if piece!=null and piece.layers!=0:ids.append(id)
	if ids.is_empty() and r293_bound.is_empty():return
	var centre:Vector2=v.get_viewport().get_visible_rect().get_center()
	ids.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(centre)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(centre))
	# One optional near-camera genuine five-tree opening before bark/normal
	# finish. No extra source upload or geometry copy; no repeated attempt.
	if r357_early_ready and not r293_ready and not r357_early_attempted and not ids.is_empty() and r293_bound.size()<R357_EARLY_MAX_GROVES:
		var early_started:int=_r113_begin_work()
		if early_started<0:return
		r357_early_attempted=true
		var early_id:int=ids[0];var early_ok:bool=_r293_mount(v,early_id,_r293_stock(v,early_id),true)
		if not early_ok:r357_early_hold="exact dense provisional stock fit held; original pine retained"
		_r113_record_work(v,"six_beech_early_authored_mount",early_started,early_ok)
		return
	# Continue the preexisting full source pipeline with the provisional
	# grove alive. It must not block stage advancement merely by existing.
	if not _r293_load(v):return
	if not r338_beech.attempted:
		var finish_started:int=_r113_begin_work()
		if finish_started<0:return
		var prepared:bool=r338_beech.prepare(self)
		_r113_record_work(v,"six_beech_authored_depth_material",finish_started,prepared)
		if not prepared:
			# Exact original prior R354 final small authored fallback still
			# available; never leave the temporary 128px bark masquerading.
			for early_id:int in r293_bound.keys():
				if r293_bound[early_id].get("r357_early",false):_r293_restore(early_id)
		return
	for early_id:int in r293_bound.keys():
		if not r293_bound[early_id].get("r357_early",false):continue
		var promote_started:int=_r113_begin_work()
		if promote_started<0:return
		var promoted:bool=_r357_promote(v,early_id)
		if not promoted:
			r357_early_hold="exact same-grove full material promotion held"
			_r293_restore(early_id);r293_rejected[early_id]=r357_early_hold
		_r113_record_work(v,"six_beech_same_grove_full_material_promotion",promote_started,promoted)
		return
	if r293_bound.size()>=R293_MAX_GROVES or ids.is_empty():return
	var started:int=_r113_begin_work()
	if started<0:return
	var id:int=ids[0];var ok:bool=_r293_mount(v,id,_r293_stock(v,id))
	if not ok:r293_rejected[id]="exact stock full current axial fit held"
	_r113_record_work(v,"six_beech_mount",started,ok)
'''+s[b:]
# Existing mature receipt never treats provisional art as final.
once('''			var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
			if piece!=row.piece''','''			var row:Dictionary=r293_bound[id];var piece:=_r293_stock(v,id)
			if row.get("r357_early",false):continue
			if piece!=row.piece''')
once('''return {"schema":R293_PROFILE,"r338_native_beech_depth"''','''return {"schema":R293_PROFILE,"r357_progressive_native_beech":{"actual_auth_groups_file_counts":r357_auth_group_sizes.duplicate(),"actual_auth_groups_bytes":r357_auth_group_bytes.duplicate(),"source_auth_group_max_files":R357_AUTH_MAX_FILES,"source_auth_group_max_bytes":R357_AUTH_MAX_BYTES,"actual_provisional_current_groves":_r357_provisional_receipt(v),"actual_provisional_mount_tick":r357_early_mount_tick if r357_early_mount_tick>=0 else null,"actual_first_final_mount_tick":r357_first_final_tick if r357_first_final_tick>=0 else null,"actual_in_place_full_promotion_count":r357_promoted_count,"provisional_cap":R357_EARLY_MAX_GROVES,"provisional_is_final_quality":false,"actual_operation_trace":forest_work_trace.duplicate(true),"source_Rgba_mips_byte_cap":R357_BEHIND_FRAME_SOURCE_RAW_BUDGET,"platform_memory_or_phone_FPS_claim":false,"early_hold":r357_early_hold,"actual_raster_verified":false},"r338_native_beech_depth"''')
D.joinpath(n).write_text(s)
D.joinpath(n+'.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),fromfile='a/'+n,tofile='b/'+n)))
