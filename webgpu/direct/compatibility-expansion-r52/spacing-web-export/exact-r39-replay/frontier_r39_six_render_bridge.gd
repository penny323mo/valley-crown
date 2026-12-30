extends "res://frontier_v21_crossroads_webgpu_bridge.gd"
## Isolated read-only current presentation transport for exact R35 geometry +
## R36 controller + R37 private scene. Existing 4P source untouched.
const SixScope=preload("res://frontier_v37_food_access_scope.gd")
const SixSettlement=preload("res://frontier_r39_six_settlement_authority.gd")
const SixStock=preload("res://frontier_r39_six_stock_authority.gd")
const SixProfile="vc-r39-food-access-six/1"
const SixGeometry="v35_civic_crossroads_6p_food_access_geometry_v1"

func scope()->bool:
 var g=v()
 if disposed or not SixScope.scene(g) or not g._lab_scope() or g.staff_overview or g.title_active or g.transition_pending or not g.lab_wide or g.seat!=0:return false
 if not is_instance_valid(g.camera) or not SixScope.controller(g.sim,g.bots):return false
 var m=g.sim.map
 return m!=null and m.get_script()==g.sim.OpenMap and m.player_count==6 and g.sim.players.size()==6 and m.radius==168 and m.width==337 and m.hex and m.mirror_layout_id==SixGeometry and is_equal_approx(g.CELL,.85) and g.sight_now.size()==337*337 and g.sight_then.size()==337*337

func input_allowed()->bool:
 return scope() and not v().save_busy and super.input_allowed()
func lifecycle_state()->String:
 if scope() and v().save_busy:return "saving"
 return super.lifecycle_state()

# No host-driven 3D disable or legacy recovery lease: native fallback remains
# visible and the original native pause/save/controller authority is retained.
func _native_draw_opted()->bool:return false
func _pre_camera_host()->bool:return false
func _art_delta_enabled()->bool:return true
func _grand_slot_enabled()->bool:return true
func _presentation_slot_row(g,b:Button,c:Callable,box:Rect2)->Dictionary:
 # Six view has compact deck open/close, not legacy console paging.
 if not _grand_slot_enabled() or not c.is_valid() or not is_same(c.get_object(),g) or not b.is_visible_in_tree() or b.disabled:return {}
 if not g.pending.is_empty() or g.rally_mode or g.construction_retreat_actor>=0:return {}
 var method:=String(c.get_method())
 var args:Array=c.get_bound_arguments()
 if method!="compact_grid_manual" or args.size()!=1 or not args[0] is bool or not g.compact_grid_retract_enabled():return {}
 var action:=""
 if bool(args[0]) and b.name=="CompactGridReopen" and is_same(b,g.compact_grid_reopen) and not g.compact_grid_want_open:action="deck_open"
 elif not bool(args[0]) and b.name=="CompactGridClose" and is_same(b,g.compact_grid_close) and g.compact_grid_want_open:action="deck_close"
 if action.is_empty():return {}
 var picked:Array=g.picked_units().duplicate();picked.sort()
 var context:Array=[session(),action,method,args,picked,int(g.selected_facility),String(g.pending),String(g.deck_category),bool(g.compact_grid_want_open),b.text,[box.position.x,box.position.y,box.size.x,box.size.y]]
 return {"token":"button:"+str(b.get_instance_id())+":presentation:"+JSON.stringify(context).sha256_text(),"button":b,"action":action,"method":"presentation_control","rect":box}
func _current_ridge_opted(_g)->bool:return false
func mount_web(_pre_camera:bool=false)->bool:
 if not OS.has_feature("web"):return false
 var profile:Variant=JavaScriptBridge.eval("(function(){var h=window.ValleyCrownRenderBridge;return h&&h.enabled===true&&h.six_authority_profile==='vc-r39-food-access-six/1'?'ready':'absent';})()",true)
 return str(profile)=="ready" and super.mount_web(false)

func snapshot(force_art:bool=false)->Dictionary:
 var packet:=super.snapshot(force_art)
 if not bool(packet.get("active",false)):return packet
 var g=v()
 # Unlike the 4P core packet's allied roster exception, this separate
 # 6P projection only admits current human-view + model-visible cells.
 for key:String in ["actors","sites","keeps","stocks","flags"]:
  var rows:Array=[]
  for row:Dictionary in packet[key]:
   var cell:=Vector2i(row.cell[0],row.cell[1])
   if _visible(g,cell):rows.append(row)
  packet[key]=rows
 var ids:Array=packet.actors.map(func(row):return row.id)
 packet.hud.selected=packet.hud.selected.filter(func(id):return id in ids)
 if not packet.sites.any(func(row):return row.id==packet.hud.facility):packet.hud.facility=-1
 packet["lineage"]=39
 # No hidden design atlas: only explicit topology identity and real public
 # coordinate basis. Actual actors/sites/known terrain/fog remain inherited.
 packet["six_authority"]={"profile":SixProfile,"count":6,"geometry":SixGeometry,"coordinate_space":"axial_qr","cell_basis_world_xz":[[g.CELL,0.0],[g.CELL*.5,g.CELL*sqrt(3.0)*.5]],"native_direct_scene":true,"host_native_draw_lease":false,"native_current_only_art":true}
 packet["settlement_authority"]=SixSettlement.capture(g,6)
 packet["stock_art_current"]=SixStock.capture(g,packet.stocks,6)
 packet["nonwood_stock_art_current"]=NonwoodStockArt.capture(g,packet.stocks)
 return packet
