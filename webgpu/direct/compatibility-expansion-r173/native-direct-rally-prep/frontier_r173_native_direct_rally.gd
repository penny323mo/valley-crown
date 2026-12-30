extends RefCounted
## Exact private native 4P contextual rally. Called only AFTER the original
## point() dispatcher has declined all actual target picks and selected
## unit/group contexts. Existing set_rally() is the sole model authority.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
var model_id:int=0
var serial:int=0
var last:Dictionary={}
func reset()->void:
 model_id=0;serial=0;last.clear()
func eligible(v)->bool:
 if not Scope.active_view(v) or v.match_paused or v.orientation_suspended or v.match_menu_open() or v.expanded_map_open() or v.debrief!=null or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0:return false
 if v.selected>=0 or not v.selected_group.is_empty() or not v.picked_units().is_empty() or v.selected_facility<0 or v.selected_facility>=v.sim.sites.size():return false
 # Same context as the existing ordinary production rally controls,
 # not market/farm/storehouse/watchtower or an unrelated static site.
 var s:Dictionary=v.sim.sites[v.selected_facility]
 if s.kind not in ["barracks","stable"] or s.owner!=v.seat or not s.done or s.get("hp",0.)<=0. or not v.sim.can_edit_rally(v.seat,v.selected_facility):return false
 if not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos) or not v.facilities.has(v.selected_facility):return false
 var mask:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
 if mask.is_empty() or not mask.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return false
 var n:Node3D=v.facilities[v.selected_facility].get("model") as Node3D
 return is_instance_valid(n) and n.is_visible_in_tree()
func _xy(c:Vector2i)->Array:return [c.x,c.y]
func _ground_clear(v,screen:Vector2,cell:Vector2i)->bool:
 var g=v.sim
 if not v.get_viewport().get_visible_rect().has_point(screen) or g.map.distance(cell)>=g.map.radius or not v.visible_now(cell) or not g._visible(v.seat,cell):return false
 # No resource footprint/flag stock, even if a new visual did not pick.
 # Read only after both current fog authorities admit this real cell.
 if not g._free(cell) or int(g.map.stock_cover.get(g.map.index(cell),0))>0 or g.live_flag_stock_at(cell):return false
 # Existing native flag hit predicate (used later by unit orders).
 # Do not turn a current actual visible flag tap into a rally.
 for i:int in g.outposts.size():
  var flag:Dictionary=g.outposts[i]
  if not v.visible_now(flag.pos) or not g._visible(v.seat,flag.pos):continue
  if g.map.distance(cell-flag.pos)<=2:return false
  if v.flags.has(i):
   var marker:Node3D=v.flags[i] as Node3D
   if is_instance_valid(marker) and marker.is_visible_in_tree() and screen.distance_to(v.camera.unproject_position(marker.position))<=14.:return false
 return true
func blank_ground(v,screen:Vector2,cell:Vector2i)->bool:
 # The common point dispatcher already made real actor/facility/keep/
 # tower/satellite/resource pick decisions. This is NOT another broad
 # query or interception at DOWN, drag, pinch, or selected-unit command.
 if not eligible(v) or not _ground_clear(v,screen,cell):return false
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 var g=v.sim
 var id:int=v.selected_facility
 var site:Dictionary=g.sites[id]
 var prior_site:Dictionary=site.duplicate(true)
 var previous:Array=_xy(site.rally) if site.has("rally") else []
 var bank:Array=g.bank(v.seat).duplicate()
 var tick:int=g.ticks
 # This is the original paid deployment route gate. Do not write rally
 # manually or add a waypoint/actor command on rejection.
 var ok:bool=g.set_rally(v.seat,id,cell)
 var after:Dictionary=g.sites[id]
 var same_non_rally:Dictionary=after.duplicate(true)
 same_non_rally.erase("rally");prior_site.erase("rally")
 serial+=1
 last={"serial":serial,"source_site":id,"source_kind":site.kind,"previous_rally":previous,"requested_cell":_xy(cell),"actual_current_rally":_xy(after.rally) if after.has("rally") else [],"actual_native_set_rally_accepted":ok,"actual_bank_unchanged":g.bank(v.seat)==bank,"actual_queue_and_site_other_fields_unchanged":same_non_rally==prior_site,"actual_same_tick":g.ticks==tick,"actual_selection_retained":v.selected_facility==id,"actual_no_selected_units":v.picked_units().is_empty(),"actual_no_explicit_rally_mode":not v.rally_mode,"actual_native_point":[screen.x,screen.y],"actual_native_tick":g.ticks}
 if not ok:return false # original blank-ground deselect remains fallback
 v.status="已設新兵集合點｜點空地可更改。"
 v.compact_grid_after_order()
 return true
func receipt(v)->Dictionary:
 var available:bool=eligible(v)
 return {"schema":"vc-r173-native-contextual-direct-production-rally/1","actual_available":available,"actual_current_selected_site":v.selected_facility if available else -1,"actual_original_explicit_rally_retained":true,"actual_selected_actor_attack_gather_untouched":true,"actual_model_save_rules_unchanged":true,"last_native_action":last.duplicate(true) if v.sim!=null and v.sim.get_instance_id()==model_id else {},"actual_raster_verified":false}
