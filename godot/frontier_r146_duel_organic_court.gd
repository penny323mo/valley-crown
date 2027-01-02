extends "res://frontier_r89_native_courtyard.gd"
## The actual two-player native route did not mount the R89 retirement
## helper. Preserve every old occupied tile/query, but only retire the
## beige renderer plinth after exact current 81-cell atlas is uploaded.
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const SHADER_SHA="a859540ae9baf56e5fac22a7dc25d93c4dd1ac95e2cc9cc679060eb756d405ca"
func _ground(v,scope_ok:bool)->Dictionary:
 if not scope_ok or not DuelScope.active_view(v) or not is_instance_valid(v.world) or not is_instance_valid(v.product_landscape) or v.staff_overview or v.seat!=0:return {}
 var land=v.product_landscape
 var ground:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 var m:ShaderMaterial=land.material
 if ground==null or m==null or ground.material_override!=m or land.layout!=v.sim.map or v.sim.map.width!=197 or v.sim.map.hex or m.shader==null or _actual_shader_sha(m.shader)!=SHADER_SHA:return {}
 if m.get_shader_parameter("water") or m.get_shader_parameter("decor") or not m.get_shader_parameter("district_contact_enabled") or not m.get_shader_parameter("district_landscape") or not m.get_shader_parameter("realm_meadow_photo"):return {}
 if m.get_shader_parameter("sight_cells")!=v.sight_texture or m.get_shader_parameter("paid_court_atlas")!=land.texture or m.get_shader_parameter("paid_court_authority")!=land.authority or m.get_shader_parameter("timber_gate_mask")!=land.apron_texture or m.get_shader_parameter("timber_gate_authority")!=land.apron_authority:return {}
 if not land.has_signature or not land.apron_initialized or land.uploads<1 or land.authority_uploads<1 or land.apron_uploads<1:return {}
 var textures:Dictionary=v.duel_product_materials.textures
 var meadow:Texture2D=textures.get("meadow_diff")
 var track:Texture2D=textures.get("earth_diff")
 if meadow==null or track==null or meadow.get_width()!=2048 or meadow.get_height()!=2048 or track.get_width()!=2048 or track.get_height()!=2048:return {}
 if m.get_shader_parameter("meadow_photo")!=meadow or m.get_shader_parameter("track_photo")!=track:return {}
 var stone:Texture2D=m.get_shader_parameter("town_pavers")
 if stone==null:return {}
 return {"land":land,"material":m,"track":track,"meadow":meadow,"stone":stone}
func _eligible(v,g:Dictionary,id:int)->Dictionary:
 if id!=v.seat:return {} # own actual fully visible keep only (no new enemy art)
 var row:Dictionary=super._eligible(v,g,id)
 if row.is_empty() or row.cells.size()!=81:return {}
 return row
func sync(v,scope_ok:bool):
 super.sync(v,scope_ok)
 # Native refresh may set the old marker visible again. Only repeat the
 # render hide while same exact current model, atlas, geometry and query
 # still qualify; authority loss restores the old fallback in super.
 for id:int in retired.keys():
  var live:Dictionary=_eligible(v,_ground(v,scope_ok),id)
  if not live.is_empty() and live.paving==retired[id].paving and live.mesh==retired[id].mesh and live.material==retired[id].material and live.paving.visible:live.paving.hide()
