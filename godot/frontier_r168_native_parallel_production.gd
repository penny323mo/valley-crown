extends RefCounted
## Real multi-hall production: copy selected hall's last paid queued role
## to other current own completed same-kind halls. Existing train() is sole
## economy/queue authority; no grant, faster build, refund, new save field,
## synthetic event, altered selection, or modification to existing buttons.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Duel=preload("res://frontier_r62_duel_art_scope.gd")
const ACTION="r168_parallel_copy_train"
const CAP=4
const ROLE_ART={"spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour"}
var button:Button
var offer_key:String=""
var displayed:Dictionary={}
var last_order:Dictionary={}
var model_id:int=0
var observed_serial:int=0
var offer_reason:String="not_evaluated"
var presentation_reason:String="not_evaluated"
var scope_diagnostic:Dictionary={}

func reset()->void:
 _retire()
 last_order.clear();model_id=0;observed_serial=0
 offer_reason="not_evaluated";presentation_reason="not_evaluated";scope_diagnostic.clear()
func hide_if_inactive(v)->void:
 if not _scope(v):_retire()
func _retire()->void:
 if is_instance_valid(button):
  button.hide();button.disabled=true;button.queue_free()
 button=null;offer_key="";displayed.clear()
func _hud(v):
 return v.r239_duel_hud if Duel.scene(v) else v.r70_battle_hud
func _scope(v)->bool:
 var duel:bool=not OS.has_feature("web") and Duel.active_view(v) and v.get_tree().current_scene==v
 var scoped:bool=duel or Scope.active_view(v)
 scope_diagnostic={"actual_scoped_view":scoped,"web_runtime":OS.has_feature("web")}
 if not scoped:return false
 # The R51 bridge is genuinely Web-only (mount_web returns false on
 # desktop/headless). Local native GUI is final, with the same clipped
 # STOP/Button geometry as R70 worker selection. No fabricated bridge.
 var web:bool=OS.has_feature("web")
 var hud=_hud(v)
 if duel and (not v.is_processing() or not v.is_processing_unhandled_input() or v.get_viewport().gui_disable_input or not v.touch.positions.is_empty() or is_instance_valid(v.realm_lobby.layer) or v.sim.winner>=0):return false
 var g:Dictionary={"actual_native_3d":not v.get_viewport().disable_3d,"actual_exact_native_route":v.exact_open_pad_fallback_active(),"actual_native_surface_web":v.r90_compact_aim.native_surface(v) if web else true,"actual_bridge_not_external":duel or v.spacing_render_bridge==null or v.spacing_render_bridge.transition_state=="native","orientation_current":not v.orientation_suspended,"transition_clear":not v.transition_pending,"unpaused":not v.match_paused,"no_debrief":v.debrief==null,"no_match_menu":not v.match_menu_open(),"no_expanded_map":not v.expanded_map_open(),"no_pending":v.pending.is_empty(),"no_rally":not v.rally_mode,"no_construction_retreat":v.construction_retreat_actor<0,"train_category":v.deck_category=="train","actual_open_grid":is_instance_valid(v.compact_action_grid) and v.compact_action_grid.is_visible_in_tree() and v.compact_grid_retract_enabled(),"actual_hud":hud!=null and hud.active(v) and is_instance_valid(hud.root),"native_can_order":v.sim._can_order(v.seat)}
 scope_diagnostic.merge(g,true)
 var ok:bool=g.values().all(func(x):return x==true)
 scope_diagnostic["eligible_scope"]=ok
 return ok
func _hall(v,id:int,kind:String)->bool:
 if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return false
 var s:Dictionary=v.sim.sites[id]
 if s.owner!=v.seat or s.kind!=kind or not s.done or s.get("hp",0.)<=0. or not v.sim._live_hall_site(s):return false
 if not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos):return false
 var fp:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
 if fp.is_empty() or not fp.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return false
 var n:Node3D=v.facilities[id].get("model") as Node3D
 return is_instance_valid(n) and n.is_visible_in_tree()
func _no_offer(reason:String)->Dictionary:
 offer_reason=reason
 return {}
func offer(v)->Dictionary:
 if not _scope(v):return _no_offer("scope_not_eligible")
 var g=v.sim
 var source:int=v.selected_facility
 if source<0 or source>=g.sites.size():return _no_offer("no_current_source_site")
 var s:Dictionary=g.sites[source]
 if s.kind not in ["barracks","stable"] or not _hall(v,source,s.kind) or s.queue.is_empty():return _no_offer("source_hall_not_current_or_paid_queue_empty")
 # The actual last already paid training role is the player's recent
 # production choice at this hall, not an invented preference.
 var role:String=String(s.queue[-1].get("kind",""))
 if not ROLE_ART.has(role):return _no_offer("unsupported_role")
 if role=="armour" and (not g.armory_enabled() or g.players[v.seat].age<2):return _no_offer("native_role_locked")
 var spec:Dictionary=g.unit_spec(role)
 if spec.is_empty() or spec.get("facility","")!=s.kind:return _no_offer("native_role_facility_mismatch")
 var cost:Array=spec.get("cost",[])
 if cost.size()!=3 or cost.any(func(x):return not x is int or x<0) or cost.all(func(x):return x==0):return _no_offer("invalid_native_price")
 # Actual train() counts all living troops plus all owned queued roles.
 # Preview uses this exact native capacity; train() still owns all gates.
 var population:int=0
 for id:int in g.players[v.seat].troop_ids:
  if g.people.has(id) and g.people[id].hp>0.:population+=1
 for other:Dictionary in g.sites:
  if other.owner==v.seat:population+=other.queue.size()
 var cap:int=g.troop_cap(v.seat)
 var capacity:int=maxi(0,cap-population)
 var bank:Array=g.bank(v.seat)
 if bank.size()!=3:return _no_offer("invalid_native_bank")
 var affordable:int=CAP
 for k:int in 3:
  if cost[k]>0:affordable=mini(affordable,floori(float(bank[k])/float(cost[k])))
 var eligible:Array[int]=[]
 # Stable ascending site identity; no hidden terrain or route probing.
 for id:int in g.sites.size():
  if id!=source and _hall(v,id,s.kind) and g.sites[id].queue.size()<4:eligible.append(id)
 # Native Duel and exact native 4P each need batch recruitment when
 # there is only one production hall. The existing cross-hall offer
 # retains priority and Web admission does not change.
 var current_single_hall_route:bool=not OS.has_feature("web") and (Duel.active_view(v) or Scope.active_view(v))
 var same_hall:bool=eligible.is_empty() and current_single_hall_route
 if eligible.is_empty() and not same_hall:return _no_offer("no_other_current_own_completed_compatible_hall")
 var targets:Array[int]=[]
 var count:int=0
 if same_hall:
  count=mini(3,mini(4-s.queue.size(),mini(capacity,affordable)))
  if count<2:return _no_offer("native_same_hall_batch_requires_two_slots_and_fees")
  for i:int in range(count):targets.append(source)
  eligible.append(source)
 else:
  count=mini(eligible.size(),mini(CAP,mini(capacity,affordable)))
  for i:int in range(count):targets.append(eligible[i])
 var total:Array=[]
 for k:int in 3:total.append(int(cost[k])*count)
 var key:String=JSON.stringify([g.get_instance_id(),source,s.kind,role,eligible,targets,cost,total]).sha256_text()
 if same_hall:key=JSON.stringify([key,"same_hall",s.queue.size()]).sha256_text()
 offer_reason="ready" if count>0 else ("native_population_capacity" if capacity<=0 else "native_resources_insufficient")
 return {"key":key,"source":source,"source_kind":s.kind,"role":role,"targets":targets,"eligible":eligible,"unit_cost":cost.duplicate(),"total":total,"planned_count":count,"same_hall_batch":same_hall,"population":population,"capacity":cap,"bank":bank.duplicate(),"model":g.get_instance_id()}
func _clear_actual_rect(v,r:Rect2)->bool:
 # Existing native world input exclusion predicate, exact clipped
 # rectangles. The independent new button is excluded only from its own
 # placement check; every original Control/disabled Button still counts.
 for node:Node in v.find_children("*","Control",true,false):
  var c:=node as Control
  if c==null or not c.is_visible_in_tree():continue
  if is_instance_valid(button) and (c==button or button.is_ancestor_of(c)):continue
  if c.mouse_filter!=Control.MOUSE_FILTER_STOP and not c is Button:continue
  var old:Rect2
  if OS.has_feature("web"):
   # Web still uses the actual mounted R51 native lease and bridge.
   if v.spacing_render_bridge==null:return false
   old=v.spacing_render_bridge._clipped_control_rect(v,c)
  else:
   old=c.get_global_rect().intersection(v.get_viewport().get_visible_rect())
   var parent:Node=c.get_parent()
   while is_instance_valid(parent):
    if parent is Control and parent.clip_contents:old=old.intersection(parent.get_global_rect())
    parent=parent.get_parent()
  if old.has_area() and r.grow(3.).intersects(old):return false
 return true
func _layout(v)->Rect2:
 var hud=_hud(v)
 var root:Control=hud.root
 var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
 if not root.get_global_transform().is_equal_approx(Transform2D.IDENTITY) or bool(root.get_meta("r70_hud_geometry_hold",true)) or not safe.has_area() or not is_instance_valid(hud.commands) or not hud.commands.is_visible_in_tree():
  presentation_reason="native_hud_safe_geometry_not_ready";return Rect2()
 if OS.has_feature("web") and not hud.cached_css_measured:
  presentation_reason="web_css_measurement_required";return Rect2()
 var scale:float=float(hud.cached_css_scale)
 if scale<=0. or scale<.5:
  presentation_reason="native_css_scale_invalid";return Rect2()
 var factor:float=maxf(1.,1./scale)
 var size:=Vector2(182.,64.)*factor
 if is_instance_valid(button):size=size.max(button.get_combined_minimum_size())
 var deck:Rect2=hud.commands.get_global_rect()
 var gap:float=5.
 # Separate native action immediately beside/above the selected hall's
 # existing deck. Never add a grid row, resize original buttons, or cover
 # a genuine input control. If cramped, ordinary single train stays.
 var points:Array[Vector2]=[Vector2(deck.position.x-size.x-gap,deck.position.y),Vector2(deck.end.x-size.x,deck.position.y-size.y-gap),Vector2(deck.position.x,deck.position.y-size.y-gap),Vector2(deck.end.x+gap,deck.position.y)]
 for pos:Vector2 in points:
  var candidate:=Rect2(pos,size)
  if safe.encloses(candidate) and _clear_actual_rect(v,candidate):
   presentation_reason="actual_nonoverlapping_native_rect_ready";return candidate
 presentation_reason="no_safe_nonoverlapping_native_rect"
 return Rect2()
func _safe(v)->bool:
 if not is_instance_valid(button) or not button.is_visible_in_tree() or button.get_parent()!=_hud(v).root:return false
 var hud=_hud(v)
 var root:Control=hud.root
 var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
 var r:Rect2=button.get_global_rect()
 if bool(root.get_meta("r70_hud_geometry_hold",true)) or not safe.encloses(r) or not _clear_actual_rect(v,r):return false
 if OS.has_feature("web") and not hud.cached_css_measured:return false
 var scale:float=float(hud.cached_css_scale)
 return scale>0. and r.size.x*scale>=44. and r.size.y*scale>=44.
func _cost_text(cost:Array)->String:
 var bits:PackedStringArray=[]
 for i:int in 3:
  if cost[i]>0:bits.append(str(cost[i])+["糧","木","鐵"][i])
 return " ".join(bits)
func refresh(v)->void:
 if v.sim==null or model_id!=v.sim.get_instance_id():
  reset()
  if v.sim==null:return
  model_id=v.sim.get_instance_id()
 var plan:=offer(v)
 if plan.is_empty():
  presentation_reason="no_current_offer";_retire();return
 # New actual button identity only when displayed action meaning changes.
 # No per-tick replacement just for bank or countdown changes.
 var root:Control=_hud(v).root
 if not is_instance_valid(button) or button.get_parent()!=root or offer_key!=plan.key:
  _retire()
  var b:Button=v.order_button("聯合訓練",ACTION)
  # The native button factory initially routes through generic command().
  # Replace ONLY its newly created callback, before attaching to scene.
  # Existing training, build, research, rally and cancel callbacks unchanged.
  var con:Array=b.pressed.get_connections()
  if con.size()!=1:
   presentation_reason="native_button_factory_signal_count";b.free();return
  var original:Callable=con[0].callable
  if original.get_object()!=v or original.get_method()!="command" or original.get_bound_arguments()!=[ACTION]:
   presentation_reason="native_button_factory_signal_identity";b.free();return
  b.pressed.disconnect(original)
  b.name="R168ParallelProduction"
  b.custom_minimum_size=Vector2(182.,64.)
  b.add_theme_font_size_override("font_size",17)
  b.icon=v.command_portrait(ROLE_ART[plan.role])
  b.expand_icon=true;b.add_theme_constant_override("icon_max_width",32)
  b.hide()
  b.pressed.connect(_issue.bind(v,plan.key,b.get_instance_id()))
  if b.pressed.get_connections().size()!=1:
   presentation_reason="new_native_button_signal_count";b.free();return
  button=b;offer_key=plan.key;root.add_child(button)
 displayed=plan
 if button.is_pressed() and _safe(v):return
 var css:float=maxf(.5,float(_hud(v).cached_css_scale))
 var fontsize:int=ceili(16./css)
 if button.get_theme_font_size("font_size")!=fontsize:button.add_theme_font_size_override("font_size",fontsize)
 var icon_width:int=ceili(30./css)
 if button.get_theme_constant("icon_max_width")!=icon_width:button.add_theme_constant_override("icon_max_width",icon_width)
 var role_name:String=v.unit_name(plan.role)
 var n:int=plan.planned_count
 var verb:String="加訓 " if plan.same_hall_batch else "聯訓 "
 var title:String=verb+role_name+"×"+str(n)+"\n"+_cost_text(plan.total) if n>0 else verb+role_name+"\n資源／人口不足"
 if button.text!=title:button.text=title
 var tip:String="複製所選建築最後一個已付款兵種，到其他同類可見建築；每座排一名，最多4座。"+(" 今次 "+str(n)+"/"+str(plan.eligible.size())+"座，合計 "+_cost_text(plan.total)+"。" if n>0 else " 未付款。")
 if plan.same_hall_batch:tip="喺目前所選軍事建築追加 "+str(n)+" 個同款兵種，正常逐項付款，合計 "+_cost_text(plan.total)+"。原隊列保留。"
 if button.tooltip_text!=tip:button.tooltip_text=tip
 # Layout changes apply only when the actual momentary target is not held.
 var box:=_layout(v)
 if not box.has_area():button.hide();button.disabled=true;return
 button.position=box.position;button.size=box.size
 button.disabled=plan.planned_count<=0
 button.show()
func _issue(v,key:String,instance:int)->void:
 if not _scope(v) or not is_instance_valid(button) or button.get_instance_id()!=instance or button.get_parent()!=_hud(v).root or not _safe(v) or button.disabled or button.pressed.get_connections().size()!=1:return
 var fresh:=offer(v)
 if fresh.is_empty() or fresh.key!=key or key!=offer_key or displayed.get("key","")!=key or fresh.planned_count<=0:
  v.status="聯訓條件已改變，未付款。";refresh(v);return
 var g=v.sim;var before:Array=g.bank(v.seat).duplicate()
 var source_before:Array=g.sites[fresh.source].queue.duplicate(true)
 var selected_before:int=v.selected_facility
 var tick_before:int=g.ticks
 var accepted:Array[int]=[]
 var actual_rows:Array=[]
 var failed:int=-1
 var audit_ok:bool=true
 # Exactly one ordinary authoritative train per displayed target. If
 # unexpectedly rejected, stop; never try a different hall, refund or retry.
 for id:int in fresh.targets:
  if not _hall(v,id,fresh.source_kind) or g.sites[id].queue.size()>=4:
   failed=id;break
  var prior:Array=g.sites[id].queue.duplicate(true)
  var step_bank:Array=g.bank(v.seat).duplicate()
  var ok:bool=g.train(v.seat,id,fresh.role)
  if not ok:
   failed=id;audit_ok=audit_ok and g.sites[id].queue==prior and g.bank(v.seat)==step_bank;break
  accepted.append(id)
  var after:Array=g.sites[id].queue
  var delta:Array=[]
  for i:int in 3:delta.append(int(g.bank(v.seat)[i])-int(step_bank[i]))
  var exact:bool=after.size()==prior.size()+1 and after.slice(0,prior.size())==prior and after[-1].kind==fresh.role
  for i:int in 3:exact=exact and delta[i]==-int(fresh.unit_cost[i])
  audit_ok=audit_ok and exact
  actual_rows.append({"site":id,"role":fresh.role,"actual_queue_before":prior.size(),"actual_queue_after":after.size(),"actual_head_or_tail":after[-1].duplicate(true) if not after.is_empty() else {},"actual_bank_delta":delta,"actual_native_train_accepted":ok,"actual_exact_append":exact})
  if not exact:failed=id;break
 var after_bank:Array=g.bank(v.seat).duplicate();var total_delta:Array=[]
 for i:int in 3:total_delta.append(int(after_bank[i])-int(before[i]));audit_ok=audit_ok and total_delta[i]==-int(fresh.unit_cost[i])*accepted.size()
 var source_queue:Array=g.sites[fresh.source].queue
 var source_ok:bool=source_queue==source_before if not fresh.same_hall_batch else source_queue.size()==source_before.size()+accepted.size() and source_queue.slice(0,source_before.size())==source_before
 audit_ok=audit_ok and source_ok and g.ticks==tick_before and v.selected_facility==selected_before
 observed_serial+=1
 last_order={"serial":observed_serial,"actual_button_instance":instance,"source_site":fresh.source,"role":fresh.role,"actual_planned_ids":fresh.targets.duplicate(),"actual_accepted_ids":accepted,"actual_failed_site":failed,"actual_target_rows":actual_rows,"actual_total_bank_delta":total_delta,"actual_native_tick":g.ticks,"actual_same_hall_batch":fresh.same_hall_batch,"actual_source_queue_prefix_preserved":source_ok,"actual_source_queue_unchanged":g.sites[fresh.source].queue==source_before,"actual_selection_unchanged":v.selected_facility==selected_before,"actual_same_tick":g.ticks==tick_before,"actual_authority_receipt_consistent":audit_ok}
 if accepted.is_empty():v.status="聯訓未成功，未新增訓練。"
 elif accepted.size()==fresh.planned_count and audit_ok:v.status=("已加訓 " if fresh.same_hall_batch else "已聯訓 ")+v.unit_name(fresh.role)+" ×"+str(accepted.size())+("，原隊列保留。" if fresh.same_hall_batch else "，每座一名。")
 else:v.status=("已加訓 " if fresh.same_hall_batch else "已聯訓 ")+v.unit_name(fresh.role)+" ×"+str(accepted.size())+"；其餘未新增。"
 v.refresh(0.)
func receipt(v)->Dictionary:
 # Always evaluate the actual offer even if the native Button never
 # mounted. This distinguishes scope, visibility, finance and layout.
 var fresh:Dictionary=offer(v)
 var actual:bool=not fresh.is_empty() and is_instance_valid(button) and button.is_visible_in_tree() and button.get_parent()==_hud(v).root and fresh.get("key","")==offer_key
 var row:Dictionary={}
 if actual:
  var box:=button.get_global_rect()
  row={"source_site":displayed.source,"role":displayed.role,"target_ids":displayed.targets.duplicate(),"eligible_count":displayed.eligible.size(),"unit_cost":displayed.unit_cost.duplicate(),"actual_displayed_total_cost":displayed.total.duplicate(),"actual_planned_count":displayed.planned_count,"actual_same_hall_batch":displayed.same_hall_batch,"actual_button_instance":button.get_instance_id(),"actual_rect":[box.position.x,box.position.y,box.size.x,box.size.y],"actual_disabled":button.disabled,"actual_one_pressed_connection":button.pressed.get_connections().size()==1,"actual_native_safe_touch":_safe(v)}
 return {"schema":"vc-r168-native-parallel-paid-production/1","actual_current_button":actual,"offer":row,"actual_offer_reason":offer_reason,"actual_presentation_reason":presentation_reason,"actual_scope_diagnostic":scope_diagnostic.duplicate(true),"actual_eligible_count":fresh.get("eligible",[]).size(),"actual_affordable_planned_count":fresh.get("planned_count",0),"actual_button_exists":is_instance_valid(button),"last_order":last_order.duplicate(true) if v.sim!=null and v.sim.get_instance_id()==model_id else {},"native_train_only":true,"max_additional_halls":CAP,"native_model_save_economy_unchanged":true,"actual_raster_verified":false}
