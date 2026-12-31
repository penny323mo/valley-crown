extends RefCounted
## Exact static mesh render preparation. Source geometry/skin/UVs remain
## unchanged. Native ImporterMesh is used only by the offline extractor.
const Data=preload("res://frontier_town_lod_data.gd")
const DONOR_SHA="f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c"
const STONE_GROUP=[8,12,15,18,21]
const DARK_GROUP=[9,13,16,19,22]
const MODES=["off","lod","lod_shadow","lod_batch"]
static func groups(mode:String, count:int)->Array:
	var result:Array=[]
	for i in count:
		if mode=="lod_batch" and i in STONE_GROUP:
			if i==STONE_GROUP[0]:result.append(STONE_GROUP.duplicate())
		elif mode=="lod_batch" and i in DARK_GROUP:
			if i==DARK_GROUP[0]:result.append(DARK_GROUP.duplicate())
		else:result.append([i])
	return result
static func exact_lods(source:Mesh)->Array:
	if Data.SOURCE_SHA!=DONOR_SHA:return []
	var rows:Array=Data.rows()
	if rows.size()!=source.get_surface_count():return []
	var total:=0
	for i in rows.size():
		var n:int=source.surface_get_array_len(i)
		for k in rows[i]:
			var indices:PackedInt32Array=rows[i][k]
			if float(k)<=0. or indices.is_empty() or indices.size()%3!=0:return []
			for idx in indices:
				if idx<0 or idx>=n:return []
			total+=1
	return rows if total==24 else []
static func matching_layout(rows:Array, group:Array)->bool:
	var first:Array=rows[group[0]]
	for index in group:
		var row:Array=rows[index]
		for slot in Mesh.ARRAY_MAX:
			if typeof(row[slot])!=typeof(first[slot]):return false
	return true
static func merged_arrays(rows:Array, group:Array)->Array:
	if not matching_layout(rows,group):return []
	var first:Array=rows[group[0]]
	var combined:Array=first.duplicate(true)
	if group.size()==1:return combined
	var offset:int=combined[Mesh.ARRAY_VERTEX].size()
	for i in range(1,group.size()):
		var next:Array=rows[group[i]]
		for slot in Mesh.ARRAY_MAX:
			if combined[slot]==null:continue
			if slot==Mesh.ARRAY_INDEX:
				var local:PackedInt32Array=next[slot].duplicate()
				for j in local.size():local[j]+=offset
				var joined_indices:PackedInt32Array=combined[slot]
				joined_indices.append_array(local);combined[slot]=joined_indices
			else:
				var joined:Variant=combined[slot]
				joined.append_array(next[slot]);combined[slot]=joined
		offset+=next[Mesh.ARRAY_VERTEX].size()
	return combined
static func combined_lod(rows:Array,lods:Array,group:Array)->Dictionary:
	if group.size()==1:return lods[group[0]]
	var keys:Array=[]
	for index in group:
		for k in lods[index]:
			if k not in keys:keys.append(k)
	keys.sort()
	var out:Dictionary={}
	for threshold in keys:
		var indices:=PackedInt32Array()
		var offset:=0
		for index in group:
			var use:PackedInt32Array=rows[index][Mesh.ARRAY_INDEX]
			var chosen:float=-1.
			for k in lods[index]:
				if float(k)<=float(threshold) and float(k)>chosen:
					chosen=float(k);use=lods[index][k]
			var shifted:=use.duplicate()
			for j in shifted.size():shifted[j]+=offset
			indices.append_array(shifted)
			offset+=rows[index][Mesh.ARRAY_VERTEX].size()
		out[threshold]=indices
	return out
static func append_one(out:ArrayMesh,shadow:ArrayMesh,arrays:Array,material:Material,lods:Dictionary):
	var i:=out.get_surface_count()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],lods)
	out.surface_set_material(i,material)
	if shadow!=null:
		var positions_only:Array=[]
		positions_only.resize(Mesh.ARRAY_MAX)
		positions_only[Mesh.ARRAY_VERTEX]=arrays[Mesh.ARRAY_VERTEX]
		positions_only[Mesh.ARRAY_INDEX]=arrays[Mesh.ARRAY_INDEX]
		shadow.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,positions_only,[],lods)
static func build(source:Mesh,fitted:Array,mode:String)->ArrayMesh:
	if mode not in MODES or fitted.size()!=source.get_surface_count():return null
	var lods:Array=exact_lods(source) if mode!="off" else []
	if mode!="off" and lods.is_empty():return null
	var out:=ArrayMesh.new()
	var shadow:ArrayMesh=ArrayMesh.new() if mode=="lod_shadow" or mode=="lod_batch" else null
	for group in groups(mode,fitted.size()):
		var arrays:=merged_arrays(fitted,group)
		if arrays.is_empty():return null
		var selected:Dictionary=combined_lod(fitted,lods,group) if mode!="off" else {}
		append_one(out,shadow,arrays,source.surface_get_material(group[0]),selected)
	if out.get_surface_count()!=groups(mode,fitted.size()).size():return null
	if shadow!=null:
		if shadow.get_surface_count()!=out.get_surface_count():return null
		out.shadow_mesh=shadow
	return out
