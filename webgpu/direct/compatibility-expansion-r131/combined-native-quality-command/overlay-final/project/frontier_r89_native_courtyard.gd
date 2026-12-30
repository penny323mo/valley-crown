extends RefCounted
## Exact R62/R51 presentation-only retirement of the old beige plinth.
## Keep physical occupied cells, old mesh/node, query body, transform and
## Precinct.set_alive unchanged; only hide that legacy render when the real
## current ground apron atlas is actually mounted and authoritative.
const ROUTES={
 "res://frontier_r62_duel_art_view.gd":{"count":2,"width":197,"shader":"3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978"},
 "res://frontier_r51_spacing_view.gd":{"count":4,"width":257,"shader":"39b3c3ad798434ef6976a302261fdb4c50ade6ee8d57ad2ff923d1417433a237"}
}
var retired:Dictionary={}
var failure:=""
# Cache only the digest of the actual immutable shader TEXT, never a
# live material/authority/model/visibility decision. Read actual source on
# every call and recompute on any source/id change (including in-place edits).
var shader_digest_id:int=0
var shader_digest_code:String=""
var shader_digest_value:String=""
func _actual_shader_sha(shader:Shader)->String:
 if shader==null:return ""
 var id:int=shader.get_instance_id()
 var source:String=shader.code
 if id!=shader_digest_id or source!=shader_digest_code or shader_digest_value.is_empty():
  shader_digest_id=id;shader_digest_code=source;shader_digest_value=source.sha256_text()
 return shader_digest_value
func reset():
 for id:int in retired.keys():_restore(id)
 failure=""
 shader_digest_id=0;shader_digest_code="";shader_digest_value=""
func _restore(id:int):
 if not retired.has(id):return
 var row:Dictionary=retired[id]
 var p:MeshInstance3D=row.paving
 if is_instance_valid(p) and p.mesh==row.mesh and p.material_override==row.material:
  p.visible=row.old_visible
 retired.erase(id)
func _current(v,c:Vector2i)->bool:
 return v.visible_now(c) and v.sim._visible(v.seat,c)
func _ground(v,scope_ok:bool)->Dictionary:
 if not scope_ok or not is_instance_valid(v) or not is_instance_valid(v.world) or not is_instance_valid(v.product_landscape):return {}
 var path:String=v.get_script().resource_path
 if not ROUTES.has(path):return {}
 var route:Dictionary=ROUTES[path]
 if v.sim==null or v.seat!=0 or v.staff_overview or v.sim.players.size()!=route.count or v.sim.map.hex or v.sim.map.width!=route.width:return {}
 var land=v.product_landscape
 var ground:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 var m:ShaderMaterial=land.material
 if ground==null or m==null or ground.material_override!=m or land.layout!=v.sim.map or m.shader==null or _actual_shader_sha(m.shader)!=route.shader:return {}
 if m.get_shader_parameter("water") or m.get_shader_parameter("decor") or not m.get_shader_parameter("district_contact_enabled") or not m.get_shader_parameter("district_landscape") or not m.get_shader_parameter("realm_meadow_photo"):return {}
 if m.get_shader_parameter("sight_cells")!=v.sight_texture or m.get_shader_parameter("paid_court_atlas")!=land.texture or m.get_shader_parameter("paid_court_authority")!=land.authority or m.get_shader_parameter("timber_gate_mask")!=land.apron_texture or m.get_shader_parameter("timber_gate_authority")!=land.apron_authority:return {}
 if not land.has_signature or not land.apron_initialized or land.uploads<1 or land.authority_uploads<1:return {}
 var textures:Dictionary=v.duel_product_materials.textures if route.count==2 else v.r70_native_hd.textures
 var meadow:Texture2D=textures.get("meadow_diff")
 var track:Texture2D=textures.get("earth_diff")
 if meadow==null or track==null or meadow.get_width()!=2048 or meadow.get_height()!=2048 or track.get_width()!=2048 or track.get_height()!=2048:return {}
 if m.get_shader_parameter("meadow_photo")!=meadow or m.get_shader_parameter("track_photo")!=track:return {}
 var stone:Texture2D=m.get_shader_parameter("town_pavers")
 if stone==null:return {}
 return {"land":land,"material":m,"track":track,"meadow":meadow,"stone":stone}
func _eligible(v,g:Dictionary,id:int)->Dictionary:
 if g.is_empty() or id<0 or id>=v.sim.players.size() or not v.keep_views.has(id):return {}
 var p:Dictionary=v.sim.players[id]
 if not _current(v,p.keep):return {}
 var cells:Array=v.sim.civic_keep_footprint(id)
 if cells.is_empty() or not cells.all(func(c):return _current(v,c)) or p.hp<=0.:return {}
 var holder:Node3D=v.keep_views[id]
 var old:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 var paving:=holder.get_node_or_null("OccupiedPaving") as MeshInstance3D
 if old==null or old.mesh==null or not old.is_visible_in_tree() or paving==null or paving.mesh==null or not paving.material_override is ShaderMaterial:return {}
 var land=g.land
 if not land.courtyard_ready(id):return {}
 var cached:Dictionary=land.sparse_cache.get("keep:"+str(id),{})
 if cached.is_empty() or cached.get("item",{}).get("cells",[])!=cells or not cached.get("sparse",{}).get("keep_courtyard",false):return {}
 # Actual native uploaded authority still marks ALL exact occupied cells.
 if land.authority_bytes.size()!=v.sight_now.size() or land.combined_authority.size()!=v.sight_now.size()*2:return {}
 for c:Vector2i in cells:
  var index:int=v.sim.map.index(c)
  if land.authority_bytes[index]!=255 or land.combined_authority[index*2]!=255:return {}
 # Confirm actual baked earth and stone gate channels, no guessed pixel
 # coverage; every raster sample was clipped to actual keep mask by source.
 # Counts stored with the same actual sparse bake, not recomputed over
 # atlas/geometry on every render frame.
 var earthy:int=int(cached.sparse.get("r89_earth_samples",0))
 var stony:int=int(cached.sparse.get("r89_stone_samples",0))
 if earthy<1 or stony<1:return {}
 return {"paving":paving,"mesh":paving.mesh,"material":paving.material_override,"query":old,"query_mesh":old.mesh,"query_transform":old.global_transform,"cells":cells,"earth_samples":earthy,"stone_samples":stony}
func sync(v,scope_ok:bool):
 var g:=_ground(v,scope_ok)
 if g.is_empty():
  reset();failure="actual exact current HD ground/courtyard unavailable";return
 failure=""
 for id:int in retired.keys():
  var current:=_eligible(v,g,id)
  var row:Dictionary=retired[id]
  if current.is_empty() or current.paving!=row.paving or current.mesh!=row.mesh or current.material!=row.material or current.query!=row.query or current.query_mesh!=row.query_mesh or not current.query_transform.is_equal_approx(row.query_transform):
   _restore(id)
 for id:int in v.keep_views:
  if retired.has(id):continue
  var row:=_eligible(v,g,id)
  if row.is_empty() or not row.paving.visible:continue
  row["old_visible"]=bool(row.paving.visible)
  row.paving.hide()
  retired[id]=row
func receipt(v,scope_ok:bool)->Dictionary:
 var g:=_ground(v,scope_ok)
 var actual:Array=[]
 if not g.is_empty():
  for id:int in retired:
   var row:Dictionary=retired[id]
   var now:=_eligible(v,g,id)
   if now.is_empty() or now.paving!=row.paving or now.mesh!=row.mesh or now.material!=row.material or now.paving.visible or now.query_mesh!=row.query_mesh or not now.query_transform.is_equal_approx(row.query_transform):continue
   actual.append({"seat":id,"actual_legacy_square_hidden":true,"actual_original_paving_mesh_retained":true,"actual_original_query_body_retained":true,"actual_occupied_cells":now.cells.size(),"actual_earth_atlas_samples":now.earth_samples,"actual_stone_atlas_samples":now.stone_samples,"actual_ground_source_pixels":[g.meadow.get_width(),g.track.get_width()],"actual_existing_gate_stone_pixels":g.stone.get_width()})
 return {"schema":"vc-r89-native-organic-courtyard/1","actual_current_retired_paving":actual,"error":failure,"native_model_changed":false,"actual_raster_verified":false,"phone_verified":false}
