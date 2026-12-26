extends RefCounted
## Isolated CPU atlas provider. Never exported to the browser: only the
## existing current-only crop may become a renderer packet. Production
## native source unchanged. This first reference proof necessarily reads
## original native current legal mesh arrays; future CPU-only authority
## must supply those exact arrays and transforms from admitted source.
const Atlas=preload("res://frontier_r265_cpu_regional_atlas.gd")
const Contact=preload("res://frontier_r265_cpu_timber_contact.gd")
const Crop=preload("res://frontier_r265_cpu_terrain_crop.gd")
const NativeCrop=preload("res://frontier_v22_current_terrain_authority.gd")
const KEYS=["civic_atlas","civic_legal","mature_road_atlas","projected_wheel_atlas","paid_court_authority","paid_court_atlas","timber_gate_authority","timber_gate_mask"]
var atlas
var contact
var layout
var cell_size:float

func begin(v,count:int)->bool:
 if not Crop.exact_map_scope(v,count):return false
 layout=v.sim.map;cell_size=v.CELL
 atlas=Atlas.new()
 if not atlas.build(layout,cell_size) or not atlas.build_mature_roads(true):return false
 if atlas.image==null or atlas.legal_cpu_image==null or atlas.mature_image==null or atlas.projected_wheel_image==null:return false
 contact=Contact.new();contact.layout=layout;contact.cell_size=cell_size
 return atlas.atlas==null and atlas.legal_mask==null and atlas.mature_atlas==null and atlas.projected_wheel_atlas==null

# CPU dynamic path consumes explicitly current, authorized source records.
# No material/mesh/renderer calls in this method. Future CPU authority must
# prove exact raw geometry/dynamic state provenance before invoking it.
func arrays_from_current_sources(v,source_rows:Array,plans:Array)->Dictionary:
 if atlas==null or contact==null or v.sim.map!=layout:return {}
 for item:Dictionary in source_rows:
  if item.cells.is_empty() or item.parts.is_empty():return {}
  for c:Vector2i in item.cells:
   if not v.visible_now(c) or not v.sim._visible(v.seat,c):return {}
  for p:Dictionary in item.parts:
   if p.has("mesh") or not p.has("cpu_surfaces") or not p.transform is Transform3D:return {}
 for plan:Dictionary in plans:
  for c:Vector2i in plan.allowed:
   if not v.visible_now(c) or not v.sim._visible(v.seat,c):return {}
 var paid:PackedByteArray=contact.bake(source_rows)
 var paid_auth:PackedByteArray=contact.edge_mask(v.sight_then)
 contact.bake_apron(plans)
 return {"civic_atlas":atlas.image.get_data(),"civic_legal":atlas.legal_cpu_image.get_data(),"mature_road_atlas":atlas.mature_image.get_data(),"projected_wheel_atlas":atlas.projected_wheel_image.get_data(),"paid_court_authority":paid_auth,"paid_court_atlas":paid,"timber_gate_authority":contact.apron_cells.duplicate(),"timber_gate_mask":contact.apron_bytes.duplicate()}

# Reference-only exact conversion: same ordered source surface eligibility,
# actual vertex/normal arrays, actual transform, no guessed contact points.
# Do not call this from a released CPU-only route.
func _reference_parts(rows:Array)->Array:
 var out:Array=[]
 for row:Dictionary in rows:
  var m:Mesh=row.mesh
  var surfaces:Array=[]
  for i:int in (1 if row.stock else m.get_surface_count()):
   if m is ArrayMesh and (m as ArrayMesh).surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
   var a:Array=m.surface_get_arrays(i)
   if a.is_empty() or a[Mesh.ARRAY_VERTEX]==null or a[Mesh.ARRAY_NORMAL]==null:continue
   var verts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
   if verts.size()!=normals.size():continue
   surfaces.append({"vertices":verts,"normals":normals})
  out.append({"cpu_surfaces":surfaces,"transform":row.transform,"stock":row.stock})
 return out

func reference_inputs(v)->Dictionary:
 # Existing authority/source logic supplies only admitted full current
 # source rows and actual legal gate plans. This research adapter never
 # expands the source set or rewrites native transforms.
 var product=v.product_landscape
 if product==null or product.material==null or product.material.shader.code.sha256_text()!=NativeCrop.SOURCE_SHA:return {}
 var rows:Array=[]
 for item:Dictionary in product.sources(v):
  var r:Dictionary=item.duplicate(false)
  r.parts=_reference_parts(item.parts)
  rows.append(r)
 var plans:Array=[]
 if not v.staff_overview:
  for id:int in v.keep_views:
   var plan:Dictionary=product._plan(v,id)
   if not plan.is_empty():plans.append(plan)
 plans.sort_custom(func(a,b):return a.seat<b.seat)
 if plans!=product.apron_plans:return {}
 return {"rows":rows,"plans":plans}

func reference_arrays(v)->Dictionary:
 var mat:ShaderMaterial=v.product_landscape.material
 if mat==null or mat.shader==null or mat.shader.code.sha256_text()!=NativeCrop.SOURCE_SHA:return {}
 var w:int=layout.width
 var formats=[Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RG8,Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RG8]
 var widths=[w,w,w*3,w*3,w,w*3,w,w*6]
 var channels=[4,1,4,1,2,4,1,2]
 var out:Dictionary={}
 for i:int in KEYS.size():
  var t:Variant=mat.get_shader_parameter(KEYS[i])
  if not t is Texture2D:return {}
  var im:Image=t.get_image()
  if im==null or im.get_width()!=widths[i] or im.get_height()!=widths[i] or im.get_format()!=formats[i] or im.has_mipmaps():return {}
  var data:PackedByteArray=im.get_data()
  if data.size()!=widths[i]*widths[i]*channels[i]:return {}
  out[KEYS[i]]=data
 return out

# Exact comparison against real rendered reference. All eight source bytes
# (not only crop) and full current-masked packet must be byte-identical.
# Receipt contains private local hashes/counts only, no full hidden atlas.
func compare_reference(v,count:int)->Dictionary:
 var ref:=reference_arrays(v);var src:=reference_inputs(v)
 if ref.size()!=8 or src.is_empty():return {"pass":false,"reason":"actual native reference source unavailable"}
 var cpu:=arrays_from_current_sources(v,src.rows,src.plans)
 if cpu.size()!=8:return {"pass":false,"reason":"CPU current source unavailable"}
 # Independent original CPU backing bytes before texture upload. A headless
 # dummy renderer may keep only initial zero upload; never waive true
 # texture comparison or claim the original current crop from these alone.
 var prod=v.product_landscape
 var native_cpu:Dictionary={"paid_court_authority":prod.combined_authority,"paid_court_atlas":prod.shade,"timber_gate_authority":prod.apron_cells,"timber_gate_mask":prod.apron_bytes}
 var rows:Array=[];var ok:=true;var cpu_exact:=true
 for k:String in KEYS:
  var a:PackedByteArray=ref[k];var b:PackedByteArray=cpu[k]
  var same_bytes:=a==b;ok=ok and same_bytes
  var row:Dictionary={"key":k,"native_bytes":a.size(),"cpu_bytes":b.size(),"native_sha256":sha256(a),"cpu_sha256":sha256(b),"byte_exact":same_bytes,"native_nonzero":nonzero(a),"cpu_nonzero":nonzero(b)}
  if native_cpu.has(k):
   var backing:PackedByteArray=native_cpu[k]
   var backing_exact:=backing==b
   cpu_exact=cpu_exact and backing_exact
   row.merge({"native_original_cpu_backing_bytes":backing.size(),"native_original_cpu_backing_sha256":sha256(backing),"native_original_cpu_backing_nonzero":nonzero(backing),"original_cpu_backing_exact":backing_exact})
  rows.append(row)
 var prior:Dictionary=NativeCrop.snapshot(v,count)
 var candidate:Dictionary=Crop.snapshot_arrays(v,count,cpu)
 var masked_exact:bool=prior.get("eligible",false) and candidate.get("eligible",false) and prior==candidate
 return {"pass":ok and masked_exact and cpu_exact,"actual_native_original_cpu_backing_four_exact":cpu_exact,"actual_count":count,"tick":int(v.sim.ticks),"all_eight_arrays_exact":ok,"current_crop_exact":masked_exact,"native_current_crop_sha256":JSON.stringify(prior).sha256_text(),"cpu_current_crop_sha256":JSON.stringify(candidate).sha256_text(),"arrays":rows,"actual_cpu_contact_rows":src.rows.size(),"actual_gate_plans":src.plans.size(),"reference_live_native_geometry_required":true,"cpu_only_gameplay":false,"actual_browser":false,"public":false}

static func sha256(data:PackedByteArray)->String:
 var c:=HashingContext.new();c.start(HashingContext.HASH_SHA256);c.update(data);return c.finish().hex_encode()

static func nonzero(data:PackedByteArray)->int:
 var n:=0
 for b:int in data:
  if b!=0:n+=1
 return n
