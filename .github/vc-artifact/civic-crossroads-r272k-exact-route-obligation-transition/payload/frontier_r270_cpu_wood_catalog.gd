extends RefCounted
## Immutable local licensed photo grove typed arrays. Native geometry capture
## separate; CPU path selects exact mature variant by original fit algorithm.
var entries:Dictionary={}
var last_selected:Dictionary={}
func seal(key:String,arrays:Array)->bool:
 if arrays.size()!=2:return false
 for r:Dictionary in arrays:
  if r.size()!=3 or not r.get("vertices") is PackedVector3Array or not r.get("normals") is PackedVector3Array or not r.get("indices") is PackedInt32Array or r.vertices.size()!=r.normals.size():return false
  var n:int=r.indices.size() if not r.indices.is_empty() else r.vertices.size()
  if n%3!=0 or n<=0:return false
  for i:int in r.indices:
   if i<0 or i>=r.vertices.size():return false
 var b:=var_to_bytes(arrays);var roundtrip:Variant=bytes_to_var(b)
 if not roundtrip is Array or var_to_bytes(roundtrip)!=b:return false
 if entries.has(key) and entries[key]!=b:return false
 entries[key]=b
 return true
func arrays(key:String)->Array:
 if not entries.has(key):return []
 var b:PackedByteArray=entries[key];var rows:Variant=bytes_to_var(b)
 return rows if rows is Array and var_to_bytes(rows)==b else []
func fits(v,center:Vector2i,a:Array)->bool:
 if not v.sim.map.stock_mask.has(center) or a.is_empty():return false
 var mask:Array=v.sim.map.stock_mask[center];var at:Vector3=v.where(center)
 for r:Dictionary in a:
  var vertices:PackedVector3Array=r.vertices;var indices:PackedInt32Array=r.indices
  for p:Vector3 in vertices:
   if v.cell_at(at+p) not in mask:return false
  var n:int=vertices.size() if indices.is_empty() else indices.size()
  for i:int in range(0,n,3):
   var p:Vector3=vertices[i if indices.is_empty() else indices[i]]
   var q:Vector3=vertices[i+1 if indices.is_empty() else indices[i+1]]
   var s:Vector3=vertices[i+2 if indices.is_empty() else indices[i+2]]
   for sample:Vector3 in [(p+q)*.5,(p+s)*.5,(q+s)*.5,(p+q+s)/3.]:
    if v.cell_at(at+sample) not in mask:return false
 return true
func source(v,stock:Dictionary)->Dictionary:
 # Explicit admitted Timber4 mature route; no unknown donor fallback.
 var key:int=posmod(hash(stock.pos),4)
 for amount:float in [1.,.90,.82]:
  var variant:="%d:%.2f"%[key,amount]
  var a:=arrays(variant)
  if a.is_empty():return {}
  if fits(v,stock.pos,a):
   # Original parent pocket console uses Volume.derive then exact
   # Pine.fits_stock for the fully current actual mature source.
   # Original later canopy variants retain identical first bark surface.
   var volume_key:=variant+":volume"
   var volume:=arrays(volume_key)
   if volume.is_empty():return {}
   if fits(v,stock.pos,volume):return {"key":volume_key,"arrays":volume}
   return {"key":variant,"arrays":a}
 var variant:="%d:base"%key
 var a:=arrays(variant)
 return {"key":variant,"arrays":a} if not a.is_empty() else {}
func contact_row(v,stock:Dictionary)->Dictionary:
 if not v.civic_current(stock.pos) or stock.kind!=1 or not v.sim.map.stock_mask.has(stock.pos) or not v.full(v.sim.map.stock_mask[stock.pos]) or stock.left<=0:return {}
 if stock.owner<0 or stock.id not in v.sim.players[stock.owner].stocks:return {}
 var src:=source(v,stock)
 if src.is_empty():return {}
 last_selected[stock.id]=src.key
 var pose:=Transform3D(Basis.IDENTITY,v.where(stock.pos))
 var bark:Dictionary=src.arrays[0]
 return {"id":"wood:"+str(stock.id),"kind":"wood","center":v.where(stock.pos),"inverse":pose.affine_inverse(),"cells":v.sim.map.stock_mask[stock.pos],"parts":[{"cpu_surfaces":[{"vertices":bark.vertices,"normals":bark.normals}],"transform":pose,"stock":true}]}
