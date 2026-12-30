from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent;P=D.parent/'vc-r105-four-civic-gameplay-private-source/project';base=P/'frontier_r82_native_architecture.gd';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=base.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
rep('const Scope=preload("res://frontier_r51_spacing_scope.gd")','''const Scope=preload("res://frontier_r51_spacing_scope.gd")
const R107StorehouseArt=preload("res://frontier_realm_storehouse_art.gd")
# Exact native GranaryBody original material roles and triangle / UV
# density measured on source and actual .55 world-fit. Source maps shared.
const R107_STOREHOUSE_ROLES={"Timber":[596,1.9943355,"timber",.5],"Boards":[358,1.2640625,"timber",.5],"Door_Wood":[28,1.2940066,"timber",.5],"Tile_Red":[62,.9893162,"clay",.4]}''')
rep('if s.kind not in ["barracks","stable"] or not s.done or s.hp<=0. or s.get("ruined",false):return null','if s.kind not in ["barracks","stable","storehouse"] or not s.done or s.hp<=0. or s.get("ruined",false):return null')
rep('if not is_instance_valid(h) or h.get_parent()!=v.world or not h.is_visible_in_tree() or not h.get_meta("compact_architecture_paid_footprint",false) or h.get_meta("compact_architecture_role","")!=s.kind or not h.get_meta("compact_architecture_refined",false):return null','''if not is_instance_valid(h) or h.get_parent()!=v.world or not h.is_visible_in_tree():return null
	if s.kind=="storehouse":
		# Only actual current completed own native licensed holder and real
		# paid cells. Original query meshes, transforms and simulation unchanged.
		if s.owner!=v.seat:return null
		var granary:=h.get_node_or_null("GranaryBody") as MeshInstance3D
		if not is_instance_valid(granary) or granary.mesh!=R107StorehouseArt.body or not granary.is_visible_in_tree() or not granary.scale.is_equal_approx(Vector3.ONE*R107StorehouseArt.SCALE) or granary.mesh.get_surface_count()!=6:return null
	elif not h.get_meta("compact_architecture_paid_footprint",false) or h.get_meta("compact_architecture_role","")!=s.kind or not h.get_meta("compact_architecture_refined",false):return null''')
rep('func _candidate(v,i:int,h:Node3D)->Array:\n\tvar kind:String=v.sim.sites[i].kind','''func _r107_storehouse_candidate(h:Node3D)->Array:
	var body:=h.get_node_or_null("GranaryBody") as MeshInstance3D
	if body==null or body.mesh!=R107StorehouseArt.body:return []
	var rows:Array=[]
	var seen:Dictionary={}
	for slot:int in body.mesh.get_surface_count():
		var src:=body.mesh.surface_get_material(slot) as StandardMaterial3D
		if src==null or not R107_STOREHOUSE_ROLES.has(src.resource_name):continue
		var pin:Array=R107_STOREHOUSE_ROLES[src.resource_name]
		if seen.has(src.resource_name) or _triangles(body.mesh,slot)!=int(pin[0]):return []
		var old:=body.get_active_material(slot) as StandardMaterial3D
		if old==null or old.albedo_texture==null or old.normal_texture==null or not old.normal_enabled:return []
		if old.albedo_texture!=src.albedo_texture or old.normal_texture!=src.normal_texture or old.albedo_texture.get_size()!=Vector2(512.,512.) or old.normal_texture.get_size()!=Vector2(512.,512.) or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE):return []
		var repeat:=_r93_uv_repeats(body,slot)
		if absf(repeat-float(pin[1]))>.07:return []
		var scale:float=float(pin[3])/repeat
		if not is_finite(scale) or scale<.15 or scale>1.:return []
		# Clay shares the exact original roof texture/normal lineage of stable;
		# existing R82 rotated physical source trio has matching orientation.
		seen[src.resource_name]=true
		rows.append({"mesh":body,"slot":slot,"role":src.resource_name,"band":pin[2],"triangles":pin[0],"old":old,"old_size":512,"old_override":body.get_surface_override_material(slot),"old_mesh":body.mesh,"old_transform":body.transform,"r107_uv_before":repeat,"r107_uv_scale":scale,"r107_target_repeat":pin[3]})
	return rows if seen.size()==R107_STOREHOUSE_ROLES.size() else []

func _candidate(v,i:int,h:Node3D)->Array:
	var kind:String=v.sim.sites[i].kind
	if kind=="storehouse":return _r107_storehouse_candidate(h)''')
rep('var cache_key:String=str(row.old.get_instance_id())+":"+band+(":castle" if i==-1 else ":hall")','''var cache_key:String=str(row.old.get_instance_id())+":"+band+(":castle" if i==-1 else ":hall")
		if row.has("r107_uv_scale"):cache_key+=":granary:"+str(row.r107_uv_scale)''')
rep('if band=="clay":\n\t\t\t\t# Original U span','''if row.has("r107_uv_scale"):
				# Original physical maps: Medieval Wood 2m (0.5 repeats/m),
				# Clay Roof Tiles 02 2.5m (0.4 repeats/m). Current actual UV
				# density measured per material, not atlas-wide rescale.
				var scale:float=row.r107_uv_scale
				m.uv1_scale=Vector3(scale,scale,1.)
				m.normal_scale=.32 if band=="clay" else .26
				m.roughness=1.
			elif band=="clay":
				# Original U span''')
rep('if i==-1:\n\t\t\t\t\tvar expected:float=row.get("r93_uv_scale",0.)','''if row.has("r107_uv_scale"):
					var expected:float=row.r107_uv_scale
					if expected<=0. or not m.uv1_scale.is_equal_approx(Vector3(expected,expected,1.)):
						rows.pop_back();continue
					rows.back()["r107_native_original_uv_repeats"]=row.r107_uv_before
					rows.back()["r107_native_actual_target_repeats"]=float(row.r107_uv_before)*expected
					rows.back()["r107_native_paid_granary_semantic_slot"]=true
				if i==-1:
					var expected:float=row.get("r93_uv_scale",0.)''')
out=D/'frontier_r82_native_architecture.gd';out.write_text(s)
receipt={'schema':'vc-r107-native-paid-source-material-audit/1','base_receipt_sha256':sha(P.parent/'source-receipt.json'),'inventory_sha256':sha(D/'source-material-inventory.json'),'helper_before':sha(base),'helper_after':sha(out),'actual_native_runtime':False,'actual_raster':False,'source_only':True,'new_raw_assets':0,'role_target':'Current completed visible own native GranaryBody 4 exact authored 512 surfaces -> genuine shared 2K diffuse +1K normal/ARM; physical tile UV measured per native actual mesh. Preserve native original six surface mesh/query and fallback on source mismatch. Existing paid barracks/stable/keep routes unchanged.'}
(D/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
