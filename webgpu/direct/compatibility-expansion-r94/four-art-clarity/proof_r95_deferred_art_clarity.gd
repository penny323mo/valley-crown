extends SceneTree
const DETAIL=preload("res://frontier_r93_pine_photo_detail.gd")
var failures:Array[String]=[]
var v
func _initialize():call_deferred("run")
func check(ok:bool,reason:String):
 if not ok:failures.append(reason);printerr("FAIL ",reason)
func run():
 var p:=load("res://frontier_r51_spacing_view.tscn") as PackedScene
 v=p.instantiate();root.add_child(v);await process_frame
 check(v.start_lab(4,true),"actual four player start")
 v.set_process(false)
 check(v.r53_refresh_actual_landscape(),"actual landscape mount")
 v.refresh(0.)
 # Architecture is deliberately deferred until tick26; advance ordinary native simulation only.
 v.sim.advance_ticks(26)
 for attempt:int in range(12):
  await process_frame
  v.refresh(0.)
  var current:Dictionary=v.r82_native_architecture.receipt(v)
  if current.current_onscreen_castle_roles.size()==3 or not current.current_onscreen_errors.is_empty():break
 var stock:Array=v.sim.stock.duplicate(true);var people:Dictionary=v.sim.people.duplicate(true);var bank:Array=v.sim.bank(0).duplicate();var fog:PackedByteArray=v.sight_now.duplicate();var tick:int=v.sim.ticks
 var live:Dictionary=v.r82_native_environment_receipt()
 var arch:Dictionary=v.r82_native_architecture.receipt(v)
 var rows:Array=live.actual_prior_native_photo_groves
 var qualified:Array=[]
 for row:Dictionary in rows:
  var sizes:Array=row.actual_current_bound_surface_dimensions
  if sizes.any(func(s):return s.pixels==[2048,2048] and s.actual_image_texture) and sizes.any(func(s):return s.pixels==[836,1708] and s.actual_image_texture):qualified.append(row)
 check(not qualified.is_empty(),"actual current native forest mesh has exact new true 4K-derived crop and 2K bark")
 var photo:Texture2D=DETAIL.photo();var tinted:Texture2D=DETAIL.tinted();var bark:Texture2D=DETAIL.bark()
 var actual_assets:Array=[]
 for tex:Texture2D in [photo,tinted,bark]:
  if tex==null:check(false,"actual original hashed texture loaded");continue
  var im:=tex.get_image();check(im!=null and im.has_mipmaps(),"actual generated mipmaps on source asset")
  actual_assets.append({"pixels":[tex.get_width(),tex.get_height()],"actual_mipmaps":im.get_mipmap_count() if im!=null else -1})
 var roles:Array=arch.current_onscreen_castle_roles
 check(roles.any(func(r):return r.role=="dressed_l1" and r.get("r93_actual_material_uv_scale_verified",false) and r.diffuse_pixels==2048),"actual readable castle stone")
 check(roles.any(func(r):return r.role=="wood_l1" and r.get("r93_actual_material_uv_scale_verified",false) and r.diffuse_pixels==2048),"actual readable castle timber")
 check(v.sim.stock==stock and v.sim.people==people and v.sim.bank(0)==bank and v.sight_now==fog and v.sim.ticks==tick,"native stock, people, bank, fog, tick unchanged by proof")
 var result={"schema":"vc-r95-actual-native-deferred-art-clarity/1","pass":failures.is_empty(),"failures":failures,"native_current_forest":qualified,"native_current_castle_roles":roles,"actual_original_textures":actual_assets,"native_tick":tick,"native_source_only_not_raster":true,"phone_verified":false,"public":false}
 print("R95_NATIVE_DEFERRED_ART_CLARITY "+JSON.stringify(result))
 if is_instance_valid(v):root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
