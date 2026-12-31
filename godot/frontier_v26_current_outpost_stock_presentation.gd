extends RefCounted
## Private current-only exact native finite outpost stock presentation.
## No new geometry, stock, source position, flag ID or hidden cell disclosure.
const SCHEMA:="vc-r281-current-outpost-stock-presentation/1"
# Only used by the exact original unmasked outpost marker path. Its source
# creates a woodland or stock-art node once; source refresh only changes
# visibility. Do not use this for dynamic mesh writers (including region
# updates which may not emit Resource.changed), terrain, or arbitrary meshes.
# Cache local immutable arrays only. World transform and both current fog
# checks stay in the original loop on every observation.
class NativeSurfaceCache:
 extends RefCounted
 const MAX_MESHES:int=128
 const MAX_SURFACES:int=256
 const MAX_BYTES:int=16777216
 var scope_view:WeakRef
 var scope_model:WeakRef
 var scope_map:WeakRef
 var entries:Dictionary={}
 var used_bytes:int=0
 var surfaces:int=0
 var hits:int=0
 var misses:int=0
 var invalidations:int=0
 var resets:int=0
 func _same(ref:WeakRef,o:Object)->bool:
  return ref!=null and ref.get_ref()==o
 func bind_scope(view)->void:
  if _same(scope_view,view) and _same(scope_model,view.sim) and _same(scope_map,view.sim.map):return
  reset()
  scope_view=weakref(view)
  scope_model=weakref(view.sim)
  scope_map=weakref(view.sim.map)
 func reset()->void:
  for id:Variant in entries.keys():
   _drop(id)
  scope_view=null
  scope_model=null
  scope_map=null
  resets+=1
 func _drop(id:int)->void:
  if not entries.has(id):return
  var item:Dictionary=entries[id]
  var mesh:Mesh=item.ref.get_ref()
  if is_instance_valid(mesh) and mesh.changed.is_connected(item.callback):
   mesh.changed.disconnect(item.callback)
  used_bytes-=int(item.bytes)
  surfaces-=item.rows.size()
  entries.erase(id)
 func _changed(id:int)->void:
  invalidations+=1
  _drop(id)
 func _prune_dead()->void:
  for id:Variant in entries.keys():
   if entries[id].ref.get_ref()==null:_drop(id)
 func evidence()->Dictionary:
  return {"hits":hits,"misses":misses,"invalidations":invalidations,"resets":resets,"mesh_count":entries.size(),"surface_count":surfaces,"local_array_bytes_upper_bound":used_bytes}
 func arrays(mesh:Mesh,si:int)->Array:
  # Only exact native source ArrayMeshes, not generic procedural mesh getters.
  if not mesh is ArrayMesh:return mesh.surface_get_arrays(si)
  var id:int=mesh.get_instance_id()
  var signature:Array=[mesh.get_rid(),mesh.resource_path,mesh.get_class(),mesh.get_surface_count()]
  var shape:Array=[mesh.surface_get_primitive_type(si),mesh.surface_get_format(si),mesh.surface_get_array_len(si),mesh.surface_get_array_index_len(si)]
  if entries.has(id):
   var old:Dictionary=entries[id]
   if old.ref.get_ref()!=mesh or old.signature!=signature:
    _drop(id)
   elif old.rows.has(si):
    var row:Dictionary=old.rows[si]
    if row.shape==shape:
     hits+=1
     return row.arrays
    _drop(id)
  misses+=1
  # Install invalidation before obtaining the actual arrays. If the resource
  # changes synchronously during the read, its entry disappears; don't store.
  if not entries.has(id):
   _prune_dead()
   if entries.size()>=MAX_MESHES: return mesh.surface_get_arrays(si)
   var cb:Callable=_changed.bind(id)
   if mesh.changed.connect(cb)!=OK:return mesh.surface_get_arrays(si)
   entries[id]={"ref":weakref(mesh),"signature":signature,"rows":{},"bytes":0,"callback":cb}
  var a:Array=mesh.surface_get_arrays(si)
  if not entries.has(id) or entries[id].ref.get_ref()!=mesh:return a
  if a.size()!=Mesh.ARRAY_MAX or not a[Mesh.ARRAY_VERTEX] is PackedVector3Array:return a
  var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
  var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] is PackedInt32Array else PackedInt32Array()
  if pts.is_empty():return a
  var size:int=pts.size()*24+ix.size()*4
  if surfaces>=MAX_SURFACES or size>MAX_BYTES-used_bytes:return a
  var local:Array=[]
  local.resize(Mesh.ARRAY_MAX)
  local[Mesh.ARRAY_VERTEX]=pts.duplicate()
  local[Mesh.ARRAY_INDEX]=ix.duplicate() if a[Mesh.ARRAY_INDEX] is PackedInt32Array else null
  var item:Dictionary=entries[id]
  item.rows[si]={"shape":shape,"arrays":local}
  item.bytes+=size
  used_bytes+=size
  surfaces+=1
  return a

static func capture(v,raw_stocks:Array,cache:NativeSurfaceCache=null)->Dictionary:
 var g=v.sim
 if cache!=null:cache.bind_scope(v)
 var rows:Array=[]
 var valid:bool=true
 if g.players.size()!=4 or g.map.hex or g.map.radius!=128 or g.map.width!=257 or v.seat!=0:
  return {"schema":SCHEMA,"eligible":false,"valid":false,"rows":[],"public":false}
 for raw:Dictionary in raw_stocks:
  if int(raw.kind) not in [0,1,2]:continue
  var id:int=int(raw.id)
  if id<0 or id>=g.stock.size():valid=false;break
  var p:Dictionary=g.stock[id]
  if int(p.get("source",-1))<0:continue
  var source:int=int(p.source)
  if source>=g.outposts.size() or p.has("farm_site") or p.has("woodlot_site") or int(p.id)!=id or int(p.kind)!=int(raw.kind) or int(p.left)<=0 or int(p.left)!=int(raw.left) or int(p.owner)!=int(raw.owner) or [p.pos.x,p.pos.y]!=raw.cell or [v.where(p.pos).x,v.where(p.pos).y,v.where(p.pos).z]!=raw.world or not v.visible_now(p.pos) or not g._visible(v.seat,p.pos):
   valid=false;break
  var outpost:Dictionary=g.outposts[source]
  if not outpost.stocks.has(id) or int(g.flag_stock_cells.get(p.pos,-1))!=id or int(outpost.owner)!=int(p.owner):
   valid=false;break
  # A true positive finite satellite field is not an unmasked attachment.
  # Its exact currently visible source continues through the existing
  # stock_art_current or nonwood current full-mask geometry authorities.
  # Never export field masks here, and never accept a random masked source.
  if g.map.stock_mask.has(p.pos):
   if not _exact_masked_satellite(g,p,id,source):valid=false;break
   continue
  if not v.resource_views.has(id) or v.resource_views[id].size()!=1:
   valid=false;break
  var marker:Node3D=v.resource_views[id][0] as Node3D
  if not is_instance_valid(marker) or marker.position.distance_to(v.where(p.pos))>.0001 or marker.scale.distance_to(Vector3.ONE*(.40 if int(p.kind)==1 else 1.))>.0001:
   valid=false;break
  var native_visible:bool=marker.visible and marker.is_visible_in_tree()
  if native_visible!=(int(p.owner)>=0):
   valid=false;break
  var cells:Array=[]
  var support_count:int=0
  var full:bool=false
  if native_visible:
   var support:Dictionary=marker_support(v,marker,cache)
   if support.is_empty():
    valid=false;break
   support_count=support.size()
   for c:Vector2i in support:
    if v.visible_now(c) and g._visible(v.seat,c):cells.append([c.x,c.y])
   cells.sort_custom(func(a,b):return a[1]<b[1] or (a[1]==b[1] and a[0]<b[0]))
   full=cells.size()==support_count
  rows.append({"id":id,"kind":int(p.kind),"owner":int(p.owner),"left":int(p.left),"cell":[p.pos.x,p.pos.y],"native_root_scale":[marker.scale.x,marker.scale.y,marker.scale.z],"native_marker_visible":native_visible,"role":"native_outpost_stock_attachment","state":("native_owned_current_full" if full else "native_owned_current_partial") if native_visible else "native_neutral_hidden","actual_support_full_current":full,"actual_support_cell_count":support_count,"actual_current_support_cells":cells})
 return {"schema":SCHEMA,"eligible":true,"valid":valid,"rows":rows if valid else [],"public":false}

# Distinguish only the actual immutable typed satellite record from an
# unexpected masked legacy attachment. No new gameplay data in the packet.
static func _exact_masked_satellite(g,p:Dictionary,id:int,source:int)->bool:
 if source<=0 or not g.satellite_enabled() or not g.satellite_fields.has(id):return false
 var f:Dictionary=g.satellite_fields[id]
 if not f.has("center") or not f.has("radius") or not f.has("kind") or not f.has("amount") or not f.has("proposed_outer_flag"):return false
 if f.center!=p.pos or int(f.kind)!=int(p.kind) or int(f.proposed_outer_flag)!=source or int(f.radius)!=1 or int(f.amount)<int(p.left):return false
 var mask:Variant=g.map.stock_mask.get(p.pos)
 if not mask is Array or mask.size()!=9 or mask!=g.map.area(p.pos,int(f.radius)):return false
 var seen:Dictionary={}
 for c:Variant in mask:
  if not c is Vector2i or g.map.distance(c)>=g.map.radius or seen.has(c):return false
  var i:int=g.map.index(c)
  if g.map.static_solid[i]!=0 or g.map.solid[i]!=1 or int(g.map.stock_cover.get(i,0))!=1:return false
  seen[c]=true
 return true

# Actual source marker mesh physical support; conservative triangle AABB.
# No hidden cell coordinates are emitted. Marker geometry itself is immutable.
static func marker_support(v,marker:Node3D,cache:NativeSurfaceCache=null)->Dictionary:
 var cells:Dictionary={}
 var queue:Array=[marker]
 var m:float=.85
 while not queue.is_empty():
  var n:Node=queue.pop_front()
  queue.append_array(n.get_children())
  if not n is MeshInstance3D:continue
  var node:MeshInstance3D=n as MeshInstance3D
  if not node.is_visible_in_tree() or node.mesh==null:return {}
  if node.mesh is ArrayMesh and node.mesh.shadow_mesh!=null:return {}
  for si:int in node.mesh.get_surface_count():
   if node.mesh is ArrayMesh and node.mesh.surface_get_primitive_type(si)!=Mesh.PRIMITIVE_TRIANGLES:return {}
   var a:Array=cache.arrays(node.mesh,si) if cache!=null else node.mesh.surface_get_arrays(si)
   if not a[Mesh.ARRAY_VERTEX] is PackedVector3Array:return {}
   var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
   var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] is PackedInt32Array else PackedInt32Array()
   if ix.is_empty():
    ix.resize(pts.size())
    for k:int in ix.size():ix[k]=k
   if ix.size()%3!=0:return {}
   for k:int in range(0,ix.size(),3):
    var p:Array=[]
    for i:int in 3:
     var j:int=ix[k+i]
     if j<0 or j>=pts.size() or not pts[j].is_finite():return {}
     p.append(node.global_transform*pts[j])
    var x0:int=floori(minf(p[0].x,minf(p[1].x,p[2].x))/m+.5)
    var x1:int=floori(maxf(p[0].x,maxf(p[1].x,p[2].x))/m+.5)
    var z0:int=floori(minf(p[0].z,minf(p[1].z,p[2].z))/m+.5)
    var z1:int=floori(maxf(p[0].z,maxf(p[1].z,p[2].z))/m+.5)
    if (x1-x0+1)*(z1-z0+1)>64:return {}
    for z:int in range(z0,z1+1):
     for x:int in range(x0,x1+1):
      var c:=Vector2i(x,z)
      if v.sim.map.distance(c)>=v.sim.map.radius:return {}
      cells[c]=true
 if cells.size()>64:return {}
 return cells
