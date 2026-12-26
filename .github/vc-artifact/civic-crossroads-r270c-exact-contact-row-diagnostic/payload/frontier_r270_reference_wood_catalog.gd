extends RefCounted
## Reference fixture ONLY. Builds exact original local CC0 geometry source
## in private native reference process, not in CPU-only presentation path.
const Pine=preload("res://frontier_recovery_pine_grove.gd")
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
   a=source_arrays(m.mesh);m.free()
   if not result.seal("%d:%.2f"%[key,amount],a):return null
 return result
