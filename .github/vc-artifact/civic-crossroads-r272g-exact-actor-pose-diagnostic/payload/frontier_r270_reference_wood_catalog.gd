extends RefCounted
## Reference fixture ONLY. Builds exact original local CC0 geometry source
## in private native reference process, not in CPU-only presentation path.
const Pine=preload("res://frontier_recovery_pine_grove.gd")
const Volume=preload("res://frontier_v9_woodland_volume.gd")
const Wood=preload("res://frontier_r270_cpu_wood_catalog.gd")
static func source_arrays(mesh:Mesh)->Array:
 if mesh==null or mesh.get_surface_count()!=2:return []
 var out:Array=[]
 for i:int in 2:
  var a:Array=mesh.surface_get_arrays(i)
  var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
  out.append({"vertices":a[Mesh.ARRAY_VERTEX],"normals":a[Mesh.ARRAY_NORMAL],"indices":indices})
 return out
static func build():
 var result=Wood.new()
 for key:int in 4:
  var base:MeshInstance3D=Pine.make(key,Vector3.ZERO)
  if base==null:return null
  var a:=source_arrays(base.mesh);base.free()
  if not result.seal("%d:base"%key,a):return null
  for amount:float in [1.,.90,.82]:
   var m:MeshInstance3D=Pine.make_mature(key,Vector3.ZERO,amount)
   if m==null:return null
   a=source_arrays(m.mesh)
   if not result.seal("%d:%.2f"%[key,amount],a):m.free();return null
   # Actual product's V9 recovered woodland volume transforms real bark
   # HEIGHT1.22 and normals in native ArrayMesh; capture exact decoded
   # arrays from that original source, not a manually scaled replica.
   # R043 shell and DistrictForest preserve volume first surface exactly.
   var volume:Dictionary=Volume.derive(m.mesh)
   m.free()
   if volume.is_empty() or volume.get("folds",0)<=0:return null
   var actual:Array=source_arrays(volume.mesh)
   if not result.seal("%d:%.2f:volume"%[key,amount],actual):return null
 return result
