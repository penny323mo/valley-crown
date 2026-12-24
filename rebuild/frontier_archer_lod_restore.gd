extends RefCounted
## Actual imported donor LOD indices only. No runtime ImporterMesh dependency.
## Exact source topology checks prevent use on any other skin or vertex order.
const Data=preload("res://frontier_archer_lod_data.gd")
const EXPECTED_SHA="07762832df37b57452e878fb9759849ef2806943e82a9e9d59e034b9035bb66e"
const SOURCE="res://art/frontier_units/archer-role-art.glb"
static var cache:Dictionary={}
static func digest(indices:PackedInt32Array)->String:
	var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(indices.to_byte_array());return h.finish().hex_encode()
static func exact(source:ArrayMesh)->Array:
	if cache.has(source.get_instance_id()):return cache[source.get_instance_id()]
	if Data.SOURCE_SHA!=EXPECTED_SHA or Data.MESH_PATH.get_slice("::",0)!=SOURCE or source.resource_path.get_slice("::",0)!=SOURCE:return []
	if source.get_surface_count()!=2 or Data.VERTEX_COUNTS.size()!=2 or Data.INDEX_COUNTS.size()!=2 or Data.INDEX_SHA.size()!=2:return []
	var rows:Array=Data.rows()
	if rows.size()!=2:return []
	var total:=0
	for slot in 2:
		var indices:PackedInt32Array=source.surface_get_arrays(slot)[Mesh.ARRAY_INDEX]
		var n:=source.surface_get_array_len(slot)
		if n!=int(Data.VERTEX_COUNTS[slot]) or indices.size()!=int(Data.INDEX_COUNTS[slot]) or digest(indices)!=Data.INDEX_SHA[slot]:return []
		for threshold in rows[slot]:
			var level:PackedInt32Array=rows[slot][threshold]
			if float(threshold)<=0. or level.is_empty() or level.size()%3!=0:return []
			for index in level:
				if index<0 or index>=n:return []
			total+=1
	if total<=0 or total!=Data.TOTAL:return []
	cache[source.get_instance_id()]=rows
	return rows
