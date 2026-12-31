extends RefCounted
## Exact incremental union of authorized public sight sources. No simulation
## decisions, hidden state, actor IDs, or culling approximation. All deltas
## finalize together before current or explored bytes can become visible.
var coverage:=PackedInt32Array()
var now:=PackedByteArray()
var explored:=PackedByteArray()
var pixels:=PackedByteArray()
var stamps:Dictionary={}
var revision:=0
# Exact current union changes, consumed only by same-revision presentation.
var changed_indices:=PackedInt32Array()
# Synchronous scratch, not cached visibility: exact first-touch order.
# Clear flagged indices before return, including unchanged final union.
var touched_marks:=PackedByteArray()

func reset(size:int):
	coverage=PackedInt32Array();coverage.resize(size);coverage.fill(0)
	now=PackedByteArray();now.resize(size);now.fill(0)
	explored=now.duplicate();pixels=now.duplicate()
	stamps.clear();revision=0;changed_indices.clear()
	touched_marks.resize(size);touched_marks.fill(0)

static func stamp_key(src:Array)->Vector4i:
	return Vector4i(src[0].x,src[0].y,src[1],src[2] if src.size()>2 else -1)

func stamp_indices(key:Vector4i,map,home:Array)->PackedInt32Array:
	return _stamp_indices_exact(key,map,home,{})

func _stamp_indices_exact(key:Vector4i,map,home:Array,offsets:Dictionary)->PackedInt32Array:
	var indices:=PackedInt32Array()
	if key.z<0:
		for i:int in home[key.w]:indices.append(i)
	else:
		# map.area enumerates the same relative row-major square/hex offsets
		# for every center. Cache only within this synchronous apply, no
		# map/style/scene lifetime assumptions and same exact edge clipping.
		if not offsets.has(key.z):offsets[key.z]=map.area(Vector2i.ZERO,key.z)
		var center:=Vector2i(key.x,key.y)
		for offset:Vector2i in offsets[key.z]:
			var p:=center+offset
			if map.distance(p)<map.radius:indices.append(map.index(p))
	return indices

func apply(sources:Array,map,home:Array)->bool:
	changed_indices.clear()
	var desired:Dictionary={}
	for source:Array in sources:
		var key:=stamp_key(source)
		desired[key]=int(desired.get(key,0))+1
	var touched:=PackedInt32Array()
	var offsets:Dictionary={}
	# Remove or reduce previous stamps, using exactly their original indices.
	for key:Vector4i in stamps.keys():
		var previous:Dictionary=stamps[key]
		var count:int=desired.get(key,0)
		if count>=previous.count:continue
		var difference:int=count-int(previous.count)
		for i:int in previous.indices:
			coverage[i]+=difference
			if touched_marks[i]==0:
				touched_marks[i]=1;touched.append(i)
		if count==0:stamps.erase(key)
		else:previous.count=count
	# Add or increase desired stamps; only new centers allocate indices.
	for key:Vector4i in desired:
		var count:int=desired[key]
		var previous:Dictionary=stamps.get(key,{})
		var old:int=previous.get("count",0)
		if count<=old:continue
		if previous.is_empty():previous={"count":0,"indices":_stamp_indices_exact(key,map,home,offsets)}
		for i:int in previous.indices:
			coverage[i]+=count-old
			if touched_marks[i]==0:
				touched_marks[i]=1;touched.append(i)
		previous.count=count;stamps[key]=previous
	var changed:=false
	for i:int in touched:
		touched_marks[i]=0
		var visible_byte:int=255 if coverage[i]>0 else 0
		if now[i]==visible_byte:continue
		now[i]=visible_byte
		changed_indices.append(i)
		if visible_byte>0:explored[i]=128
		pixels[i]=visible_byte if visible_byte>0 else explored[i]
		changed=true
	if changed:revision+=1
	return changed
