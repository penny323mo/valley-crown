extends SceneTree
## Future independent proof-only native fixture. Actual existing UI nodes,
## no synthetic input event, no injected treasury or constructing fake site.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Hud=preload("res://frontier_r66_command_art_hud.gd")
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r96-native-visual-product-actual-binding-proof/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"browser":false,"physical_phone":false,"actual_native_method_only":true})
 print("R96_NATIVE_VISUAL_PRODUCT_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func _current(c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _texture(key:String)->Dictionary:
 var old:=load("res://ui/portraits/%s.png"%key) as Texture2D
 var fresh:Texture2D=v.command_portrait(key)
 if old==null or fresh==null:return {}
 var im:=fresh.get_image()
 if im==null:return {}
 return {"old":old,"fresh":fresh,"old_path":old.resource_path,"old_pixels":[old.get_width(),old.get_height()],"fresh_path":fresh.resource_path,"fresh_pixels":[fresh.get_width(),fresh.get_height()],"actual_image_pixels":[im.get_width(),im.get_height()]}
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
func _candidate_hall()->Dictionary:
 var g=v.sim
 var entry:Vector2i=g.players[v.seat].entry
 var candidates:Array=g.map.area(entry,22)
 candidates.sort_custom(func(a,b):return g.map.distance(a-entry)<g.map.distance(b-entry))
 var checks:=0
 for site:Vector2i in candidates:
  if g.map.distance(site-entry)<8:continue
  var point:Vector2=v.camera.unproject_position(v.where(site))
  if v.camera.is_position_behind(v.where(site)) or not v.get_viewport().get_visible_rect().grow(-12.).has_point(point):continue
  var footprint:Array=g.site_footprint("barracks",site)
  if not footprint.all(func(c):return _current(c) and g._free(c) and not g.map.artery_cells.has(c)):continue
  if g.people.values().any(func(a):return a.hp>0. and a.pos in footprint):continue
  for id:int in g.players[v.seat].worker_ids:
   var a:Dictionary=g.people[id]
   if a.hp<=0. or a.mode=="build" or a.cargo>0:continue
   checks+=1
   if g.preview_open_barracks(v.seat,id,site):return {"site":site,"worker":id,"checks":checks}
   if checks>=24:return {}
 return {}
func _texture_row(t:Dictionary)->Dictionary:
 return {"old_path":t.old_path,"old_pixels":t.old_pixels,"fresh_path":t.fresh_path,"fresh_pixels":t.fresh_pixels,"actual_image_pixels":t.actual_image_pixels}
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual existing exact 4P battle"):finish();return
 v.set_process(false);v.refresh(0.);v.refresh_deck()
 # Actual game advances normally to deferred architecture/lead material admission.
 v.sim.advance_ticks(42)
 for attempt:int in range(20):
  await process_frame
  v.refresh(0.)
  if v.r95_lead_roof.receipt(v).actual_bound:break
 var ground:Dictionary=v.r82_native_environment_receipt()
 var ground_mat:ShaderMaterial=v.r82_environment.material
 var relief_ok:bool=ground.get("ground_material_profile","")=="vc-r95-original-photo-relief-2k/1" and ground.actual_normal_maps_bound and ground.normal_source_pixels==[2048,2048] and ground_mat!=null
 if relief_ok:
  relief_ok=ground_mat.get_shader_parameter("sight_cells")==v.sight_texture and ground_mat.get_shader_parameter("r82_native_detail")==true
  for role:String in ["r82_leaf_normal","r82_track_normal"]:
   var tex:Texture2D=ground_mat.get_shader_parameter(role)
   var im:Image=tex.get_image() if tex!=null else null
   relief_ok=relief_ok and tex==v.r82_environment.normals.get(role) and im!=null and im.get_size()==Vector2i(2048,2048) and im.has_mipmaps()
 check(relief_ok,"actual current genuine 2K terrain relief and original sight binding")
 var roof:Dictionary=v.r95_lead_roof.receipt(v)
 check(roof.actual_bound and roof.actual_diffuse_normal_arm_dims==[2048,256,256] and roof.actual_role=="lead_l1" and roof.triangles==94 and roof.same_original_metal_roughness,"actual precise genuine lead photo and original metal role, no geometry change")
 var arch:Dictionary=v.r82_native_architecture.receipt(v)
 check(arch.current_onscreen_castle_roles.size()==3 and arch.current_onscreen_castle_roles.all(func(row):return row.get("r93_actual_material_uv_scale_verified",false)),"prior readable actual castle UV material still bound")
 check(ground.actual_prior_native_photo_groves.any(func(row):return row.actual_current_bound_surface_dimensions.any(func(slot):return slot.pixels==[836,1708]) and row.actual_current_bound_surface_dimensions.any(func(slot):return slot.pixels==[2048,2048])),"prior genuine 4K-source pine crop and 2K bark still visible")
 var courtyard:Dictionary=v.r89_courtyard.receipt(v,true)
 check(courtyard.actual_current_retired_paving.any(func(row):return row.seat==0 and row.actual_legacy_square_hidden and row.actual_occupied_cells==81 and row.actual_original_query_body_retained),"prior organic occupied courtyard and native query still intact")
 evidence["actual_ground"]=ground;evidence["actual_roof"]=roof;evidence["actual_architecture"]=arch;evidence["actual_courtyard"]=courtyard;evidence["native_art_tick"]=v.sim.ticks
 var worker:=_texture("villager")
 var archer:=_texture("archer")
 if not check(not worker.is_empty() and not archer.is_empty(),"both actual imported native portrait resources"):finish();return
 for key:String in ["villager","archer"]:
  var t:Dictionary=worker if key=="villager" else archer
  check(t.old_pixels==[128,128] and t.fresh_pixels==[512,512] and t.actual_image_pixels==[512,512] and t.fresh_path=="res://ui/portraits/r93/%s.png"%key and t.old_path=="res://ui/portraits/%s.png"%key and t.old!=t.fresh,"true 512 source, original 128 fallback retained "+key)
 evidence["actual_textures"]={"villager":_texture_row(worker),"archer":_texture_row(archer)}
 var bank:Array=v.sim.bank(0).duplicate()
 var site_count:int=v.sim.sites.size()
 var people:Dictionary=v.sim.people.duplicate(true)
 var candidate:=_projection_pick()
 if not check(not candidate.is_empty(),"one actual direct own worker candidate"):finish();return
 v.point(candidate.point);v.refresh(0.);v.refresh_deck();await process_frame
 if not check(v.picked_units()==[candidate.id] and is_instance_valid(v.realm_card_icon) and v.realm_card_icon.is_visible_in_tree() and v.realm_card_icon.texture==worker.fresh,"actual selected real worker native card uses new direct 512 source"):finish();return
 check(v.sim.bank(0)==bank and v.sim.sites.size()==site_count and v.sim.people==people,"select/portrait art did not change native resources or actor data")
 evidence["worker_visible_card"]={"id":candidate.id,"path":v.realm_card_icon.texture.resource_path,"pixels":[v.realm_card_icon.texture.get_width(),v.realm_card_icon.texture.get_height()],"actual_rect_size":[v.realm_card_icon.size.x,v.realm_card_icon.size.y]}
 var button:Button=v.training_buttons[1]
 var portrait:=button.get_node_or_null("ArtPortrait") as TextureRect
 if not check(portrait!=null and portrait.texture==archer.fresh,"actual original archer training button already bound to new source"):finish();return
 var signals:int=button.pressed.get_connections().size()
 var button_id:int=button.get_instance_id()
 if not check(signals>0,"real native archer button has original pressed signal"):finish();return
 # Existing ordinary paid barracks construction, exact legal current site,
 # one actual 70 wood payment; no altered model/treasury to expose UI.
 var hall:=_candidate_hall()
 if not check(not hall.is_empty() and v.sim.bank(0)[1]>=70,"one actual current legal affordable barracks plot"):finish();return
 var paid_bank:Array=v.sim.bank(0)
 var paid:bool=v.sim.build_open(0,hall.worker,"barracks",hall.site)
 if not check(paid and v.sim.sites.size()==site_count+1 and v.sim.bank(0)==[paid_bank[0],paid_bank[1]-70,paid_bank[2]],"one actual existing 70 wood native build"):finish();return
 var started:int=v.sim.ticks
 for tick:int in range(400):
  if v.sim.sites[site_count].done:break
  v.sim.advance_ticks(1)
 if not check(v.sim.sites[site_count].done,"real paid barracks completed with fixed native ticks"):finish();return
 v.refresh(0.);v.refresh_deck();await process_frame
 if not check(v.select_facility(site_count),"actual completed own barracks selection"):finish();return
 v.compact_grid_manual(true);v.refresh_deck();await process_frame
 check(button.get_instance_id()==button_id and button.pressed.get_connections().size()==signals and button.is_visible_in_tree(),"same real visible native training button and signal")
 var face=button.get_node_or_null(Hud.FACE)
 var direct:=false
 var kind:=""
 if is_instance_valid(face) and face.is_visible_in_tree() and not face.data.is_empty():
  direct=face.data.pic==archer.fresh and not face.data.crop.has_area();kind="actual_r66_direct_face"
 else:
  direct=portrait.is_visible_in_tree() and portrait.texture==archer.fresh;kind="actual_native_texture_rect"
 check(direct,"actual visible archer command paints direct true 512 texture, not old atlas crop")
 var spec:Dictionary=v.sim.unit_spec("bow")
 evidence["actual_paid_barracks"]={"site":site_count,"wood_debit":70,"construction_ticks":v.sim.ticks-started,"actual_cells":v.sim.site_footprint("barracks",hall.site).size()}
 evidence["archer_visible_command"]={"path":archer.fresh_path,"pixels":archer.fresh_pixels,"actual_draw_kind":kind,"same_native_button":button.get_instance_id()==button_id,"same_original_pressed_connection_count":button.pressed.get_connections().size()==signals,"actual_native_disabled":button.disabled,"actual_native_spec_cost":spec.cost,"actual_button_rect":[button.get_global_rect().position.x,button.get_global_rect().position.y,button.get_global_rect().size.x,button.get_global_rect().size.y]}
 evidence["actual_r66_visible_receipt"]=Hud.r93_actual_portrait_receipt(v)
 evidence["actual_archer_paid_or_trained"]=false
 finish()
