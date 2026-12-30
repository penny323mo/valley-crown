from pathlib import Path
import json,hashlib,difflib
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r258-integrated-private-source/project';R=W/'vc-r259-native-horse-tack-authentic-material-prep'
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
assert sha(W/'vc-r262-integrated-four-loaded-compact-ibl-prep/source-receipt.json')=='41a67a2dd0518cc2577c7db26899738af300223d90113d93df755e86eb887146'
assert sha(R/'source-receipt.json')=='054aab485c0cec7cf94d93f00c3dea319d7663d04879373819d8290b96d40bb1'
assert sha(W/'vc-r229-integrated-private-source/actual-native-paid-horse-receipt.json')=='48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775'
assert sha(B/'frontier_r219_native_horse_detail.gd')=='7229895ab98ab16600bc77b98b89c95c1860bce69025077c1abfff3379b8c35b'
r262=json.loads((W/'vc-r262-integrated-four-loaded-compact-ibl-prep/expected-source-files.json').read_text())
assert r262['frontier_r219_native_horse_detail.gd']==sha(B/'frontier_r219_native_horse_detail.gd')
c=json.loads((D/'shared-coat-receipt.json').read_text());assert c['compact_sha256']==sha(D/'native-r267-horse-tack-shared-coat.glb') and c['compact_bytes']==871924
oldhelper=(R/'frontier_r259_native_tack_pbr.gd').read_text();assert h(oldhelper.encode())=='9c6d319ae3f4c21cf097e0fc65501020dc9ad8dfc6ca42127e95db331742922a'
shader=(R/'frontier_r259_native_tack_pbr.gdshader').read_text();assert h(shader.encode())=='ab1518440d1b67ec80742db341cfc02c6024f7e94d251e75f42b7cdf46475245'
# The original R259 shader is unchanged. Helper upgraded to independently
# recheck current shared provider objects, preserve prior overrides, and
# verify actual imported geometry before any optional candidate shown.
helper=oldhelper.replace('const SOURCE_SHA="42102fcb3f5cacfe42faf730c414373dee8cdd8188bb044bc0a6405649b495a4"','const SOURCE_SHA="'+c['compact_sha256']+'"')
helper=helper.replace(' if ix.size()!=count*3 or normals.size()!=uv.size() or tan.size()!=uv.size()*4:return false',''' var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var bones:PackedInt32Array=a[Mesh.ARRAY_BONES]
 var weights:PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS]
 if ix.size()!=count*3 or positions.size()!=uv.size() or normals.size()!=uv.size() or tan.size()!=uv.size()*4 or bones.size()!=uv.size()*4 or weights.size()!=bones.size():return false
 for id:int in ix:
  if id<0 or id>=uv.size():return false
 for j:int in uv.size():
  var total:=0.
  if not positions[j].is_finite() or not normals[j].is_finite():return false
  for k:int in range(j*4,j*4+4):
   if bones[k]<0 or bones[k]>=56 or not is_finite(weights[k]) or weights[k]<0. or weights[k]>1.:return false
   total+=weights[k]
  if absf(total-1.)>.015:return false''')
start=helper.index('func bind_exact_current(')
helper=helper[:start]+'''# No cache warming, original texture redecoding or upload from this helper.
# The existing actual worker providers own both material caches.
func providers_ready(owner)->bool:
 if owner==null or not owner.error.is_empty():return false
 for key:String in ["cloth","leather"]:
  var p=owner.r193_worker_wool if key=="cloth" else owner.r224_worker_leather
  if not p.enabled() or not p.error.is_empty():return false
  for role:String in ["color","normal","rough"]:
   var t:=p.textures.get(role) as Texture2D
   if t==null or t.get_width()!=2048 or t.get_height()!=2048 or not String(t.resource_name).contains(String(PINS[key][role])):return false
 return true

func imported_candidate_geometry(row:Dictionary)->bool:
 var mi:=row.get("mesh") as MeshInstance3D
 if not is_instance_valid(mi) or mi.mesh==null or mi.skin==null or mi.skin.get_bind_count()!=56:return false
 if not row.has("role_slots") or not row.role_slots.has(ROLE_CLOTH) or not row.role_slots.has(ROLE_LEATHER):return false
 return _slot_geometry(mi.mesh,int(row.role_slots[ROLE_CLOTH]),240) and _slot_geometry(mi.mesh,int(row.role_slots[ROLE_LEATHER]),868)

func _material_current(m:ShaderMaterial,source:StandardMaterial3D,p,key:String)->bool:
 if m==null or source==null or m.shader!=ShaderSource:return false
 if m.get_shader_parameter("source_tint")!=Vector3(source.albedo_color.r,source.albedo_color.g,source.albedo_color.b):return false
 if absf(float(m.get_shader_parameter("source_rough"))-source.roughness)>.00001:return false
 for role:String in ["color","normal","rough"]:
  if m.get_shader_parameter("donor_"+role)!=p.textures.get(role):return false
 return true

func current(row:Dictionary,owner)->bool:
 if not row.has("r259_binding") or not providers_ready(owner):return false
 var mi:=row.get("mesh") as MeshInstance3D
 var b:Dictionary=row.r259_binding
 if not is_instance_valid(mi) or mi.mesh!=b.mesh or mi.skin!=b.skin:return false
 if mi.get_active_material(b.cs)!=b.cloth or mi.get_active_material(b.ls)!=b.leather or row.cloth!=b.cloth:return false
 return _material_current(b.cloth,b.old_cloth,owner.r193_worker_wool,"cloth") and _material_current(b.leather,b.old_leather,owner.r224_worker_leather,"leather")

func restore(row:Dictionary)->void:
 if not row.has("r259_binding"):return
 var mi:=row.get("mesh") as MeshInstance3D
 var b:Dictionary=row.r259_binding
 if is_instance_valid(mi) and mi.mesh==b.mesh and mi.skin==b.skin:
  if mi.get_active_material(b.cs)==b.cloth:mi.set_surface_override_material(b.cs,b.old_cloth)
  if mi.get_active_material(b.ls)==b.leather:mi.set_surface_override_material(b.ls,b.old_leather_override)
 if row.cloth==b.cloth:row.cloth=b.old_cloth
 row.erase("r259_binding")

func bind_exact_current(row:Dictionary,owner,verified_candidate_raw_sha:String)->bool:
 if not "--r259-native-horse-tack-pilot" in OS.get_cmdline_user_args() or verified_candidate_raw_sha!=SOURCE_SHA or ShaderSource.code.sha256_text()!=SHADER_SHA:return false
 if not providers_ready(owner) or not imported_candidate_geometry(row) or row.has("r259_binding"):return false
 var mi:MeshInstance3D=row.mesh
 var cs:int=row.role_slots[ROLE_CLOTH];var ls:int=row.role_slots[ROLE_LEATHER]
 var old_cloth:=row.cloth as StandardMaterial3D
 var old_leather:=mi.mesh.surface_get_material(ls) as StandardMaterial3D
 var prior_leather_override:=mi.get_surface_override_material(ls)
 if old_cloth==null or old_leather==null or mi.get_active_material(cs)!=old_cloth or mi.get_active_material(ls)!=old_leather or prior_leather_override!=null:return false
 if old_cloth.albedo_color!=Color("#526e7c") and old_cloth.albedo_color!=Color("#925b49"):return false
 var cloth:=_make(old_cloth,owner.r193_worker_wool,"cloth")
 var leather:=_make(old_leather,owner.r224_worker_leather,"leather")
 if cloth==null or leather==null:return false
 row["r259_binding"]={"cs":cs,"ls":ls,"mesh":mi.mesh,"skin":mi.skin,"old_cloth":old_cloth,"old_leather":old_leather,"old_leather_override":prior_leather_override,"cloth":cloth,"leather":leather}
 mi.set_surface_override_material(cs,cloth);mi.set_surface_override_material(ls,leather)
 row["cloth"]=cloth
 if not current(row,owner):
  restore(row);return false
 return true
'''
# Correct stale introductory comment on raw source and make helper filename
# consistent with existing shader.
helper=helper.replace('Separate optional already-authored horse tack source chart only.','Optional exact R267 compact R259 chart with shared existing coat resources only.')
(D/'frontier_r259_native_tack_pbr.gd').write_text(helper)
(D/'frontier_r259_native_tack_pbr.gdshader').write_text(shader)
source=(B/'frontier_r219_native_horse_detail.gd').read_text()
old=source
def rep(a,b):
 global source
 assert source.count(a)==1,a[:120]
 source=source.replace(a,b)
rep('const SOURCE_BYTES=3813704\n','''const SOURCE_BYTES=3813704
# R267 optional compact R259 variant; the only three coat texture resources
# are exact existing R219 authored images, not copied or enlarged.
const Tack=preload("res://frontier_r259_native_tack_pbr.gd")
const TACK_SOURCE="res://art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb"
const TACK_SHA="'''+c['compact_sha256']+'''"
const TACK_BYTES='''+str(c['compact_bytes'])+'''
const COAT_PINS={
 "basecolor":{"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-basecolor.png","sha":"a21a240903f2a25ed1b8be174e8aa1085d47ea89ccb063c4734b188454f384e6","bytes":707914},
 "normal":{"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-normal.png","sha":"de653298e8adc7d4e5cb7e2ad7280d8762ef0c152e6152686c030464c0143475","bytes":1579631},
 "rough":{"path":"res://art/native-r219-mounted/original-author-horse-lod1_authored-coat-rough-metal.png","sha":"1fc78c678f88e57479b71f75f080d00fe07e9d12852998f756954c75409f7e06","bytes":731052}}
''')
rep('var error:=""\nfunc enabled()', '''var error:=""
var tack=Tack.new()
var tack_pack_active:=false
var tack_error:=""
func _tack_requested()->bool:return "--r259-native-horse-tack-pilot" in OS.get_cmdline_user_args()
func enabled()''')
rep('bound.clear();pack=null;session=0;last_load_frame=-1;source_raw_verified=false;error=""','bound.clear();pack=null;session=0;last_load_frame=-1;source_raw_verified=false;error="";tack_pack_active=false;tack_error=""')
rep(' if not ResourceLoader.exists(SOURCE,"PackedScene"):return false\n pack=ResourceLoader.load(SOURCE,"PackedScene") as PackedScene\n return pack!=null',''' # Optional candidate is fail-closed: actual raw candidate and exact
 # existing coat source bytes required. Remap-only Web export cannot assert
 # this; it uses ordinary proven R219. No source raw duplication.
 if _tack_requested():
  if source_raw_verified and FileAccess.file_exists(TACK_SOURCE) and FileAccess.get_file_as_bytes(TACK_SOURCE).size()==TACK_BYTES and FileAccess.get_sha256(TACK_SOURCE)==TACK_SHA and _tack_coat_raw():
   if ResourceLoader.exists(TACK_SOURCE,"PackedScene"):
    pack=ResourceLoader.load(TACK_SOURCE,"PackedScene") as PackedScene
    if pack!=null:tack_pack_active=true;return true
   tack_error="exact compact chart import unavailable; original retained"
  else:tack_error="exact raw compact chart or original coat unavailable; original retained"
 return _load_original()
func _load_original()->bool:
 tack_pack_active=false
 if not ResourceLoader.exists(SOURCE,"PackedScene"):return false
 pack=ResourceLoader.load(SOURCE,"PackedScene") as PackedScene
 return pack!=null
func _tack_coat_raw()->bool:
 for p:Dictionary in COAT_PINS.values():
  if not FileAccess.file_exists(p.path) or FileAccess.get_file_as_bytes(p.path).size()!=p.bytes or FileAccess.get_sha256(p.path)!=p.sha:return false
 return true
func _tack_original_coat(coat:StandardMaterial3D)->bool:
 if coat==null:return false
 var existing:Dictionary={"basecolor":coat.albedo_texture,"normal":coat.normal_texture,"rough":coat.roughness_texture}
 for role:String in existing:
  var t:=existing[role] as Texture2D
  if t==null or t.resource_path!=COAT_PINS[role].path or t.get_width()!=2048 or t.get_height()!=2048 or ResourceLoader.load(COAT_PINS[role].path)!=t:return false
 return coat.metallic_texture==coat.roughness_texture
func _fallback_tack(why:String)->bool:
 # One-way fallback for this native session. If a chart mount/pose fails,
 # restore all authoritative original presentations before ordinary R219.
 for r:Dictionary in bound.values():_restore(r)
 bound.clear();tack_error=why
 return _load_original()
func _tack_owner(v):
 var owner=v.r83_worker_detail
 return owner if owner.model_id==v.sim.get_instance_id() else null
func _update_tack(v,row:Dictionary)->void:
 if not tack_pack_active:return
 var owner=_tack_owner(v)
 if row.has("r259_binding"):
  if not tack.current(row,owner):
   tack.restore(row)
   row["tack_reason"]="exact current shared cache no longer current; flat source restored"
  return
 # No allocate or retry failed binding, no new provider load. A new actor
 # gets one opportunity only after original same-live-model caches ready.
 if bool(row.get("tack_attempted",false)) or not tack.providers_ready(owner):return
 row["tack_attempted"]=true
 var c:=_current(v,int(row.id))
 if c.is_empty() or c.actor!=row.actor or c.body!=row.body or c.rider!=row.rider or c.grip!=row.grip or c.lance!=row.lance or c.selection!=row.selection:return
 var held:bool=not tack.bind_exact_current(row,owner,TACK_SHA)
 row["tack_reason"]="actual original shared maps bound" if not held else "exact imported material binding held; flat source retained"
''')
rep(' row.merge(art)\n row["root"]=root',''' if tack_pack_active and (not tack.imported_candidate_geometry(art) or not _tack_original_coat(art.coat)):
  root.queue_free();return false
 row.merge(art)
 row["root"]=root''')
rep(' for q:Dictionary in row.hidden:q.node.hide()\n root.show();bound[row.id]=row',''' if tack_pack_active:
  row["tack_reason"]="waiting for existing shared current worker source maps"
  _update_tack(v,row)
 for q:Dictionary in row.hidden:q.node.hide()
 root.show();bound[row.id]=row''')
rep('   _restore(bound[id]);bound.erase(id);error="actual native source saddle registration held; original restored";return','''   if tack_pack_active:
    if not _fallback_tack("actual chart saddle registration held; original R219 restored"):error="original R219 fallback load held"
   else:
    _restore(bound[id]);bound.erase(id);error="actual native source saddle registration held; original restored"
   return
  _update_tack(v,bound[id])''')
rep('  if not _install(v,row):error="actual exact source horse rig/socket/material held; original remains"','''  if not _install(v,row):
   if tack_pack_active:
    if not _fallback_tack("exact chart import geometry/coat/socket/material held; original R219 restored"):error="original R219 fallback load held"
   else:error="actual exact source horse rig/socket/material held; original remains"''')
rep(' return {"schema":"vc-r219-native-authored-mounted-horse/1","enabled":enabled(),',''' var result={"schema":"vc-r219-native-authored-mounted-horse/1","enabled":enabled(),''')
# only added opt-in readback, keeping default original exact schema
source+=''' if _tack_requested():
  var active:Array=[]
  var hold:Array=[]
  var owner=_tack_owner(v)
  if enabled() and Scope.active_view(v) and session==v.sim.get_instance_id():
   for row:Dictionary in rows:
    var r:Dictionary=bound[int(row.id)]
    if tack_pack_active and tack.current(r,owner):
     active.append({"id":row.id,"actual_tack_triangles":[240,868],"actual_existing_shared_source_2k_pixels":[2048,2048,2048],"actual_native_original_faction_tint_uniform_preserved":true,"actual_raster_verified":false})
    else:hold.append({"id":row.id,"reason":r.get("tack_reason",tack_error)})
  result["native_tack_r267_private"]={"schema":"vc-r267-native-tack-runtime/1","tack_pack_active_exact_raw":tack_pack_active,"candidate_sha256":TACK_SHA,"current_bound_rows":active,"held_rows":hold,"reason":tack_error,"actual_gameplay_mutation":false,"actual_raster_verified":false,"actual_phone_verified":false}
 return result
'''
# The helper is opt-in via existing R219 route; no changes to view, model,
# commands, pose/ground compensation or save codec.
assert '\n'.join(old.splitlines()[old.splitlines().index('func _pose(v,r:Dictionary)->bool:'):old.splitlines().index('func _install(v,row:Dictionary)->bool:')])==source[source.index('func _pose(v,r:Dictionary)->bool:'):source.index('func _install(v,row:Dictionary)->bool:')].rstrip('\n')
(D/'frontier_r219_native_horse_detail.gd').write_text(source)
patch=''.join(difflib.unified_diff(old.splitlines(keepends=True),source.splitlines(keepends=True),fromfile='a/frontier_r219_native_horse_detail.gd',tofile='b/frontier_r219_native_horse_detail.gd'))
(D/'frontier_r219_native_horse_detail.patch').write_text(patch)
print('horse helper',sha(D/'frontier_r219_native_horse_detail.gd'),'tack helper',sha(D/'frontier_r259_native_tack_pbr.gd'))
