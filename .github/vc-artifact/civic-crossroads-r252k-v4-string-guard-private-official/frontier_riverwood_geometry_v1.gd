extends RefCounted
## Exact candidate geometry from genuine independently audited R203 and R203c receipts.
## Signed int16 LE pairs, source-bound; no generated resource or unseen export.
const G2=preload("res://frontier_riverwood_geometry_2p_v1.gd")
const G4=preload("res://frontier_riverwood_geometry_4p_v1.gd")
const G6=preload("res://frontier_riverwood_geometry_6p_v1.gd")
const LAYOUTS:={2:G2.DATA,4:G4.DATA,6:G6.DATA}
static func cells(row:Dictionary)->Array[Vector2i]:
 var b:=Marshalls.base64_to_raw(row.base64)
 var out:Array[Vector2i]=[]
 var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(b)
 if b.size()!=row.count*4 or h.finish().hex_encode()!=row.sha256:return out
 var seen:Dictionary={}
 for i:int in row.count:
  var c:=Vector2i(b.decode_s16(i*4),b.decode_s16(i*4+2))
  if seen.has(c):return []
  seen[c]=true;out.append(c)
 return out
