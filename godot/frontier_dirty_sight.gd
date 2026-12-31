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

func reset(size:int):
	coverage=PackedInt32Array();coverage.resize(size);coverage.fill(0)
	now=PackedByteArray();now.resize(size);now.fill(0)
	explored=now.duplicate();pixels=now.duplicate()
	stamps.clear();revision=0;changed_indices.clear()

static func stamp_key(src:Array)->Vector4i:
	return Vector4i(src[0].x,src[0].y,src[1],src[2] if src.size()>2 else -1)

func stamp_indices(key:Vector4i,map,home:Array)->PackedInt32Array:
	var indices:=PackedInt32Array()
	if key.z<0:
		for i:int in home[key.w]:indices.append(i)
	else:
		for p:Vector2i in map.area(Vector2i(key.x,key.y),key.z):
			if map.distance(p)<map.radius:indices.append(map.index(p))
	return indices

func apply(sources:Array,map,home:Array)->bool:
	changed_indices.clear()
	var desired:Dictionary={}
	for source:Array in sources:
		var key:=stamp_key(source)
		desired[key]=int(desired.get(key,0))+1
	var touched:Dictionary={}
	# Remove or reduce previous stamps, using exactly their original indices.
	for key:Vector4i in stamps.keys():
		var previous:Dictionary=stamps[key]
		var count:int=desired.get(key,0)
		if count>=previous.count:continue
		var difference:int=count-int(previous.count)
		for i:int in previous.indices:
			coverage[i]+=difference
			touched[i]=true
		if count==0:stamps.erase(key)
		else:previous.count=count
	# Add or increase desired stamps; only new centers allocate indices.
	for key:Vector4i in desired:
		var count:int=desired[key]
		var previous:Dictionary=stamps.get(key,{})
		var old:int=previous.get("count",0)
		if count<=old:continue
		if previous.is_empty():previous={"count":0,"indices":stamp_indices(key,map,home)}
		for i:int in previous.indices:
			coverage[i]+=count-old
			touched[i]=true
		previous.count=count;stamps[key]=previous
	var changed:=false
	for i:int in touched:
		var visible_byte:int=255 if coverage[i]>0 else 0
		if now[i]==visible_byte:continue
		now[i]=visible_byte
		changed_indices.append(i)
		if visible_byte>0:explored[i]=128
		pixels[i]=visible_byte if visible_byte>0 else explored[i]
		changed=true
	if changed:revision+=1
	return changed
