extends RefCounted
## Typed immutable licensed source geometry catalog. No Node/Mesh/RID or
## renderer dependencies. Only source-local hierarchical transforms,
## AABB/faces/vertex-normal arrays, role and source occupancy semantics.
## Never actual world root transforms, seat/player ID, fog or actor state.
const SCHEMA="vc-r267-local-role-geometry/1"
var entries:Dictionary={}

static func digest(data:PackedByteArray)->String:
 var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(data);return h.finish().hex_encode()

static func valid_mesh(r:Dictionary)->bool:
 if r.size()!=5 or not r.get("chain") is Array or not r.get("bounds") is AABB or not r.get("faces") is PackedVector3Array or not r.get("surfaces") is Array or not r.get("source_contact") is bool:return false
 if r.chain.size()>32 or r.faces.is_empty() or r.faces.size()%3!=0:return false
 for x:Variant in r.chain:
  if not x is Transform3D or not x.is_finite():return false
 if not r.bounds.is_finite():return false
 for x:Variant in r.surfaces:
  if not x is Dictionary or x.size()!=2 or not x.get("vertices") is PackedVector3Array or not x.get("normals") is PackedVector3Array or x.vertices.size()!=x.normals.size():return false
 return true
static func valid_role(r:Dictionary)->bool:
 if r.size()!=3 or r.get("schema","")!=SCHEMA or not r.get("role") is String or not r.get("meshes") is Array or r.meshes.is_empty():return false
 if r.role not in ["keep:team0","keep:team1","barracks:team0","barracks:team1","stable:team0","stable:team1"]:return false
 for row:Variant in r.meshes:
  if not row is Dictionary or not valid_mesh(row):return false
 return true

# No identity/pose fields accepted in immutable wire. Exact binary typed
# source serialization, object decoding explicitly disabled.
func seal(role:String,meshes:Array)->Dictionary:
 var raw:Dictionary={"schema":SCHEMA,"role":role,"meshes":meshes}
 if not valid_role(raw):return {}
 var bytes:=var_to_bytes(raw)
 var decoded:Variant=bytes_to_var(bytes)
 if not decoded is Dictionary or not valid_role(decoded) or var_to_bytes(decoded)!=bytes:return {}
 var key:=role+":"+digest(bytes)
 if entries.has(key) and entries[key]!=bytes:return {}
 entries[key]=bytes
 return {"key":key,"bytes":bytes.size(),"source_sha256":digest(bytes),"typed_roundtrip_exact":true}

func decode(key:String)->Dictionary:
 if not entries.has(key):return {}
 var encoded:PackedByteArray=entries[key]
 var decoded:Variant=bytes_to_var(encoded)
 if not decoded is Dictionary or not valid_role(decoded) or var_to_bytes(decoded)!=encoded or key!=decoded.role+":"+digest(encoded):return {}
 return decoded

# Reconstruct world transform by same parent order; deliberately never
# multiply a preflattened local transform with root (different association
# can change native float32 results near exact geometry).
func compose(root:Transform3D,chain:Array)->Transform3D:
 var world:=root
 for local:Transform3D in chain:world=world*local
 return world

# Root pose and native visible flags are current instance parameters, not
# serialized source catalog data. Callers must prove current authorization.
func instantiate_cpu(key:String,root:Transform3D,visibility:Array)->Array:
 var role:=decode(key)
 if role.is_empty() or not root.is_finite() or visibility.size()!=role.meshes.size():return []
 var rows:Array=[]
 for i:int in role.meshes.size():
  var item:Dictionary=role.meshes[i]
  if not visibility[i] is bool:return []
  var world:=compose(root,item.chain)
  if not world.is_finite():return []
  rows.append({"visible":visibility[i],"source_transform":world,"inverse":world.affine_inverse(),"bounds":item.bounds,"faces":item.faces,"cpu_surfaces":item.surfaces,"stock":false,"source_contact":item.source_contact})
 return rows
