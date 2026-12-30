extends SceneTree
const Scene=preload("res://frontier_r51_spacing_view.tscn")
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r102-private-lush-forest-boundary-hud-actual-native/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"actual_raster":false,"physical_touch":false,"phone":false,"public":false,"forest_quality_admitted":false})
 print("R102_PRIVATE_LUSH_FOREST_BOUNDARY_HUD_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func _current(c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _projection_pick()->Dictionary:
 for id:int in v.sim.players[v.seat].worker_ids:
  var a:Dictionary=v.sim._actor(v.seat,id,true)
  if a.is_empty() or not v.units.has(id) or not v.units[id].is_visible_in_tree() or not _current(a.pos):continue
  var at:Vector3=v.units[id].position+Vector3.UP*.52
  if v.camera.is_position_behind(at):continue
  var point:Vector2=v.camera.unproject_position(at)
  if not v.preview_worker_tap_clear_ground(point) or v.preview_worker_tap_direct_id(point)!=id:continue
  return {"id":id,"point":point}
 return {}
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native private four battle"):finish();return
 v.set_process(false)
 check(v.r53_refresh_actual_landscape(),"actual native current district mount")
 v.refresh(0.)
 v.sim.advance_ticks(4)
 for i:int in range(3):
  await process_frame
  v.refresh(0.)
 var mask:Dictionary=v.sim.map.stock_mask.duplicate(true)
 var people:Dictionary=v.sim.people.duplicate(true)
 var bank:Array=v.sim.bank(v.seat).duplicate()
 var stock:Array=v.sim.stock.duplicate(true)
 v.refresh(0.);v.refresh_deck();await process_frame
 var env:Dictionary=v.r82_native_environment_receipt()
 evidence["environment"]=env
 var court:Dictionary=v.r89_courtyard.receipt(v,true)
 evidence["actual_court"]=court
 check(court.actual_current_retired_paving.any(func(r):return r.seat==0 and r.actual_legacy_square_hidden and r.actual_occupied_cells==81 and r.actual_original_query_body_retained),"actual current native occupied courtyard preserved")
 check(env.native_authored_forest_pilot_enabled and not env.native_authored_forest_admitted,"private pilot only")
 check(env.actual_normal_maps_bound and env.normal_source_pixels==[2048,2048] and env.ground_material_profile=="vc-r95-original-photo-relief-2k/1" and env.ground_composition_profile=="vc-r98-coherent-native-landscape/1" and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","original exact 2K ground and new continuous boundary profile")
 check(env.actual_active_grove_count==2 and env.actual_leaf_mip_textures_bound and env.authored_forest_profile=="vc-r101-native-lush-overlapping-woodland/1" and env.actual_leaf_source_dimensions=={"spruce":1024,"beech":512},"two actual own near current lush groves")
 var e=v.r82_environment
 var observed:Array=[]
 var roles:Dictionary={"spruce":[1024,10],"beech":[512,9]}
 check(FileAccess.get_sha256("res://art/native-r96-forest/spruce-leaf-rgba8-full-mips.bin")=="6cfd2f9aa41d70aa3c3994455ba06f1eb9bdaac9a2b6a993c099bece1cf02a38" and FileAccess.get_sha256("res://art/native-r96-forest/beech-leaf-rgba8-full-mips.bin")=="cdfb60c2d2b755b8f47edccbef2b0428a09aa2f50905e70df654e3a31ba6212b","actual exact graded raw mip payload pins")
 for rec:Dictionary in env.actual_current_groves:
  check(rec.triangles==37114 and rec.surface_count==6 and rec.trees==5 and rec.species==["beech","beech","beech","beech","spruce"] and rec.source_color_grade_alpha_preserved,"actual five overlapping authentic crown geometry groups")
  var id:int=rec.id
  var p:Dictionary=v.sim.stock[id]
  var row:Dictionary=e.installed[id]
  check(p.owner==v.seat and p.kind==1 and p.left>0 and p.source<0 and id in v.sim.players[v.seat].stocks,"actual owned existing stock")
  check(row.piece.mesh==row.mesh and row.piece.is_visible_in_tree() and row.piece.get_meta("belt_photo_mesh")==row.mesh and row.prior_photo!=row.mesh and row.piece.global_position.distance_to(v.where(p.pos))<.001,"actual native grove and fallback retained")
  check(v.sim.map.stock_mask[p.pos].all(func(c):return _current(c)) and e._within_stock(v,p,row.mesh) and e._canopy_resolvable(v,p,row.mesh) and e._in_camera(v,p),"real full mask, current fog and near projection")
  var bound:Array=[]
  var triangles:=0
  for slot:int in row.mesh.get_surface_count():
   var arrays:Array=row.mesh.surface_get_arrays(slot)
   triangles+=int(arrays[Mesh.ARRAY_INDEX].size()/3)
   var m:=row.mesh.surface_get_material(slot) as StandardMaterial3D
   if m==null:continue
   var role:String=""
   for key:String in roles:
    if m.albedo_texture==e.leaf_textures.get(key):role=key;break
   if role.is_empty():continue
   var pin:Array=roles[role]
   var tex:Texture2D=e.leaf_textures.get(role)
   var im:Image=tex.get_image() if tex!=null else null
   var actual:bool=tex!=null and im!=null and m.albedo_texture==tex and tex.get_width()==pin[0] and tex.get_height()==pin[0] and im.get_mipmap_count()==pin[1] and absf(m.alpha_scissor_threshold-.42)<.0002 and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and m.cull_mode==BaseMaterial3D.CULL_DISABLED and not m.vertex_color_use_as_albedo
   check(actual,"actual authored graded mip/leaf material "+role)
   if actual:bound.append({"role":role,"pixels":pin[0],"mip_count":pin[1],"alternate_beech_shade":m==e.beech_shade,"actual_vertex_color_albedo":m.vertex_color_use_as_albedo})
  check(triangles==37114 and bound.size()==3 and bound.filter(func(x):return x.role=="beech").size()==2 and bound.filter(func(x):return x.role=="spruce").size()==1 and bound.filter(func(x):return x.alternate_beech_shade).size()==1,"actual geometry, shared graded beech texture with alternate shade and spruce")
  observed.append({"id":id,"mask_cells":v.sim.map.stock_mask[p.pos].size(),"triangles":triangles,"leaf_materials":bound})
 evidence["actual_groves"]=observed
 check(v.sim.map.stock_mask==mask and v.sim.stock==stock and v.sim.people==people and v.sim.bank(v.seat)==bank,"native stock/actors/bank unchanged")
 var hud:Dictionary=v.r70_native_hud_receipt()
 evidence["initial_hud"]=hud
 check(hud.get("actual_mounted",false) and hud.get("actual_native_command_identity_retained",false) and not hud.get("actual_geometry_hold",true),"actual native HUD safe identity")
 var candidate:=_projection_pick()
 if not check(not candidate.is_empty(),"actual legal projected worker candidate"):finish();return
 v.point(candidate.point);v.refresh(0.);v.compact_grid_manual(true);v.refresh_deck();await process_frame
 check(v.picked_units()==[candidate.id],"actual native worker selection, not physical touchscreen")
 check(v.sim.people==people and v.sim.bank(v.seat)==bank and v.sim.stock==stock,"selection/presentation leaves model unchanged")
 hud=v.r70_native_hud_receipt()
 evidence["selected_hud"]=hud
 var portrait:Dictionary=v.r97_visible_native_portrait_receipt()
 evidence["actual_current_portrait_readback"]=portrait
 check(portrait.active and portrait.selected_card.get("actual_r93_texture_identity",false) and portrait.selected_card.get("native_actor_ids",[])==[candidate.id] and portrait.selected_card.get("actual_source",{}).get("actual_source_pixels",[])==[512,512],"actual visible native selected 512 portrait identity")
 check(hud.get("actual_mounted",false) and hud.get("actual_native_command_identity_retained",false) and not hud.get("actual_geometry_hold",true),"selected native HUD safe identity")
 var faces:Array=[]
 for grid in [v.compact_action_grid,v.compact_grid_target_row]:
  if not is_instance_valid(grid):continue
  for node:Node in grid.get_children():
   if not node is Button or not node.is_visible_in_tree():continue
   var button:=node as Button
   var face=button.get_node_or_null("R66CommandArtFace")
   if face==null or not face.is_visible_in_tree():continue
   var good:bool=face.data.get("r97_native_four",false) and face.mouse_filter==Control.MOUSE_FILTER_IGNORE and face.focus_mode==Control.FOCUS_NONE and button.pressed.get_connections().size()>0 and face.get_parent()==button and face.data.get("r100_scale_source","")=="native_logical_reference_headless" and face.data.get("r100_actual_css_scale",true)==false
   check(good,"actual command artwork retains authoritative button and signal")
   if good:faces.append({"button":String(button.name),"pressed_connections":button.pressed.get_connections().size(),"button_size":[button.size.x,button.size.y],"role":face.data.get("key",""),"art_mouse_ignore":true})
 check(not faces.is_empty(),"actual visible new native command medallion")
 evidence["actual_visible_native_faces"]=faces
 finish()
