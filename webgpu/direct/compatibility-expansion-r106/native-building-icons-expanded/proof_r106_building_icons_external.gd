extends SceneTree
## Real native existing button artwork binding, external proof only.
## No paid commands, game input, actual raster, phone or public claim.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const ROLES=["barracks","stable","house","farm","storehouse"]
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r106-native-visible-building-icon-binding/1","pass":failures.is_empty(),"failures":failures,"actual_native_method_only":true,"actual_gameplay_raster":false,"actual_physical_input":false,"actual_paid_commands":false,"phone":false,"public":false})
 print("R106_ACTUAL_BUILDING_ICON_BINDING "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual current private four-player scene"):finish();return
 v.set_process(false)
 v.refresh(0.);v.sim.advance_ticks(4)
 for i:int in range(3):
  await process_frame
  v.refresh(0.)
 var candidate:Dictionary={}
 for id:int in v.sim.players[v.seat].worker_ids:
  var a:Dictionary=v.sim._actor(v.seat,id,true)
  if a.is_empty() or not v.units.has(id) or not v.units[id].is_visible_in_tree() or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):continue
  var at:Vector3=v.units[id].position+Vector3.UP*.52
  if v.camera.is_position_behind(at):continue
  var point:Vector2=v.camera.unproject_position(at)
  if not v.preview_worker_tap_clear_ground(point) or v.preview_worker_tap_direct_id(point)!=id:continue
  candidate={"id":id,"point":point};break
 if not check(not candidate.is_empty(),"actual own current worker projection"):finish();return
 var bank:Array=v.sim.bank(v.seat).duplicate()
 var people:Dictionary=v.sim.people.duplicate(true)
 var stock:Array=v.sim.stock.duplicate(true)
 var sites:Array=v.sim.sites.duplicate(true)
 var prior_buttons:Dictionary={}
 # Exact existing Button objects and signals before opening worker context.
 for b:Button in [v.ordinary_build_buttons[0],v.ordinary_build_buttons[1],v.storehouse_button]:
  if is_instance_valid(b):prior_buttons[str(b.get_instance_id())]=b.pressed.get_connections().size()
 for b:Button in v.grand_controls.buttons:
  if is_instance_valid(b):prior_buttons[str(b.get_instance_id())]=b.pressed.get_connections().size()
 v.point(candidate.point);v.refresh(0.);v.compact_grid_manual(true);v.refresh_deck()
 for i:int in range(2):
  await process_frame
  v.refresh(0.)
 check(v.picked_units()==[candidate.id],"actual native worker selection")
 var hud:Dictionary=v.r70_native_hud_receipt()
 evidence["actual_hud"]=hud
 check(hud.get("actual_mounted",false) and hud.get("actual_native_command_identity_retained",false) and not hud.get("actual_geometry_hold",true) and not hud.get("actual_touch_reference_hold",true),"actual native safe command layout")
 var read:Dictionary=v.r97_visible_native_portrait_receipt()
 evidence["actual_draw_readback"]=read
 var found:Dictionary={}
 var button_lookup:Dictionary={}
 for grid in [v.compact_action_grid,v.compact_grid_target_row]:
  if not is_instance_valid(grid):continue
  for n:Node in grid.get_children():
   if n is Button and n.is_visible_in_tree():button_lookup[str(n.get_instance_id())]=n
 for row:Dictionary in read.get("actual_visible_command_art",[]):
  var tex:Dictionary=row.get("actual_source",{})
  var path:String=tex.get("actual_source_texture_path",tex.get("source_texture_path",""))
  if not path.begins_with("res://ui/portraits/r104/"):continue
  var kind:String=path.get_file().get_basename()
  if kind not in ROLES:continue
  var id:String=row.native_button_instance
  if not check(button_lookup.has(id) and prior_buttons.has(id),"existing native button identity "+kind):continue
  var b:Button=button_lookup[id]
  var source:Texture2D
  var face=b.get_node_or_null("R66CommandArtFace")
  if is_instance_valid(face) and face.is_visible_in_tree() and not face.data.is_empty():
   source=face.data.get("pic")
   if not check(face.mouse_filter==Control.MOUSE_FILTER_IGNORE and not face.data.get("crop",Rect2()).has_area(),"direct native medallion source not legacy folio crop "+kind):continue
  else:
   var tile:=b.get_node_or_null("ArtPortrait") as TextureRect
   if tile!=null and tile.is_visible_in_tree() and tile.mouse_filter==Control.MOUSE_FILTER_IGNORE:source=tile.texture
  if not check(source!=null and source.resource_path==path and source.get_size()==Vector2(512.,512.) and tex.get("actual_effective_texture_pixels",[])==[512,512] and source==v.portrait_textures.get("r104:"+kind),"actual visible original 512 art "+kind):continue
  if not check(b.pressed.get_connections().size()==prior_buttons[id] and prior_buttons[id]>0 and minf(b.size.x,b.size.y)>=44.,"retained native signal/hit rect "+kind):continue
  var im:Image=source.get_image()
  if not check(im!=null and im.get_size()==Vector2i(512,512),"actual imported image decode "+kind):continue
  found[kind]={"button":id,"native_button_size":[b.size.x,b.size.y],"pressed_connections":prior_buttons[id],"native_disabled":b.disabled,"source_path":path,"actual_pixels":[512,512],"direct_native_draw":row.actual_draw_kind}
 for kind:String in ROLES:check(found.has(kind),"visible actual candidate role "+kind)
 check(v.sim.bank(v.seat)==bank and v.sim.people==people and v.sim.stock==stock and v.sim.sites==sites,"original bank/actors/sites unchanged; selection and art only")
 evidence["actual_native_building_art"]=found
 finish()
