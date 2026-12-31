extends RefCounted
## Current owned paid work: existing 4P, exact local native Duel/R102. Draw-only, no command/input/model writes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const DuelQueueScope=preload("res://frontier_r62_duel_art_scope.gd")
const SixQueueScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const NativePaidWorkTile=preload("res://frontier_team_role_occupancy.gd")
const UNIT_PORTRAIT={"spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour","siege_crew":"siege_crew"}
const BUILDINGS=["housing","barracks","stable","farm","woodlot","storehouse","market","watchtower","siege_workshop"]
const TRAINING=["barracks","stable","siege_workshop"]
const MAX_CARDS=3
var canvas:WorkCanvas
var model_id:int=0
var current_rows:Array=[]
var current_stamp:Array=[]
var reason:String=""
# Selected-hall FIFO is integrated into the existing selection card,
# independent of optional world-plaque projection or Web bridge.
var queue_strip:QueueStrip
var queue_block_key:Array=[]
var queue_layout_key:Array=[]
var queue_mount_frame:int=-1
class QueueStrip extends HBoxContainer:
 var owner_view:WeakRef
 var model_id:int=0
 var site_id:int=-1
 var role_rows:Array=[]
 var tiles:Array[TextureRect]=[]
 var slot_panels:Array[PanelContainer]=[]
 var current_scale:float=0.
 func _ready():
  name="NativeSelectedPaidQueue"
  mouse_filter=Control.MOUSE_FILTER_IGNORE
  focus_mode=Control.FOCUS_NONE
  add_theme_constant_override("separation",3)
  for i:int in 4:
   var panel:=PanelContainer.new();panel.name="PaidSlot"+str(i);panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
   var style:=StyleBoxFlat.new()
   style.bg_color=Color("#202e27")
   style.border_color=Color("#b89d6e") if i==0 else Color("#526050")
   style.set_border_width_all(1)
   for side:int in [SIDE_LEFT,SIDE_RIGHT,SIDE_TOP,SIDE_BOTTOM]:style.set_content_margin(side,2.)
   panel.add_theme_stylebox_override("panel",style)
   add_child(panel);slot_panels.append(panel)
   var icon:=TextureRect.new();icon.name="RolePortrait";icon.mouse_filter=Control.MOUSE_FILTER_IGNORE
   icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
   panel.add_child(icon);tiles.append(icon)
 func set_slots(next:Array,scale:float):
  if not is_equal_approx(current_scale,scale):
   current_scale=scale
   add_theme_constant_override("separation",ceili(3.*scale))
   for tile:TextureRect in tiles:tile.custom_minimum_size=Vector2.ONE*ceili(25.*scale)
  for i:int in 4:
   var item:Dictionary=next[i] if i<next.size() else {}
   var tex:Texture2D=item.get("texture")
   if tiles[i].texture!=tex:tiles[i].texture=tex
   # Never hide empty icon nodes (fixed capacity footprint), but an
   # empty texture is genuinely empty, not an implied paid unit.
  role_rows=next.duplicate()
 func _process(_delta:float):
  if not visible:return
  var v=owner_view.get_ref() if owner_view!=null else null
  if not is_instance_valid(v) or v.sim==null or v.sim.get_instance_id()!=model_id or v.selected_facility!=site_id or v.title_active or v.staff_overview or v.match_paused or v.transition_pending or v.orientation_suspended or v.match_menu_open() or v.expanded_map_open() or v.sim.winner>=0 or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0:
   hide()
class WorkCanvas extends Control:
 var rows:Array=[]
 var body:Font
 var ui_scale:float=1.
 var owner_view:WeakRef
 func _ready():
  mouse_filter=Control.MOUSE_FILTER_IGNORE
  focus_mode=Control.FOCUS_NONE
  set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 # Native player pause/menu can stop the parent refresh entirely.
 # Retire visual immediately even then; never keep stale modal overlay.
 func _process(_delta:float):
  if not visible:return
  var v=owner_view.get_ref() if owner_view!=null else null
  if not is_instance_valid(v) or v.title_active or v.staff_overview or v.match_paused or v.transition_pending or v.orientation_suspended or v.match_menu_open() or v.expanded_map_open() or v.sim==null or v.sim.winner>=0 or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0:hide()
 func set_rows(next:Array,face:Font,scale:float):
  if rows!=next or body!=face or not is_equal_approx(ui_scale,scale):
   rows=next;body=face;ui_scale=scale
   queue_redraw()
 func _draw():
  if body==null:return
  var s:float=ui_scale
  for row:Dictionary in rows:
   var r:Rect2=row.rect
   var ink:=Color("#162421ee")
   var stroke:=Color("#b89d6e")
   var green:=Color("#b1ce88")
   var orange:=Color("#e3bb78")
   var color:=green if row.phase=="working" or row.phase=="training" else orange
   # Thin native field-style plaque, not an additional actionable button.
   draw_rect(Rect2(r.position+Vector2(0.,2.*s),r.size),Color("#080e0b99"))
   draw_rect(r,ink)
   draw_rect(r,stroke,false,maxf(1.,s))
   var fs:int=roundi(12.*s)
   var top:Vector2=r.position+Vector2(7.,15.)*s
   draw_string(body,top,row.title,HORIZONTAL_ALIGNMENT_LEFT,-1.,fs,Color("#f6e8c7"))
   if row.kind=="construction":
    var bar:=Rect2(r.position+Vector2(7.,22.)*s,Vector2(r.size.x-14.*s,4.*s))
    draw_rect(bar,Color("#25362c"))
    if row.fraction>0.:draw_rect(Rect2(bar.position,Vector2(bar.size.x*row.fraction,bar.size.y)),color)
    var bottom:Vector2=r.position+Vector2(7.,39.)*s
    draw_string(body,bottom,row.subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1.,roundi(11.*s),color)
   else:
    # True FIFO, head highlighted. Every slot belongs to an actual paid
    # native queue item; empty outlines are capacity, not queued units.
    for i:int in 4:
     var slot:=Rect2(r.position+Vector2(7.+float(i)*26.,22.)*s,Vector2.ONE*23.*s)
     draw_rect(slot,Color("#202e27"))
     draw_rect(slot,stroke if i==0 else Color("#526050"),false,maxf(1.,s))
     if i>=row.queue.size():continue
     var item:Dictionary=row.queue[i]
     var pic:Texture2D=item.texture
     if pic!=null and pic.get_width()>0 and pic.get_height()>0:
      var fit:Vector2=pic.get_size()*minf((slot.size.x-4.*s)/pic.get_width(),(slot.size.y-4.*s)/pic.get_height())
      draw_texture_rect(pic,Rect2(slot.get_center()-fit*.5,fit),false)
     else:
      draw_string(body,slot.position+Vector2(4.,16.)*s,item.glyph,HORIZONTAL_ALIGNMENT_LEFT,-1.,roundi(10.*s),Color("#efdfba"))
    draw_string(body,r.position+Vector2(115.,39.)*s,row.subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1.,roundi(11.*s),color)
func active(v)->bool:
 # Keep the established 4P bridge branch byte-for-byte authoritative.
 if Scope.active_view(v):
  return not v.match_paused and not v.orientation_suspended and v.sim.winner<0 and not v.match_menu_open() and not v.expanded_map_open() and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and v.r70_battle_hud!=null and v.r70_battle_hud.active(v) and is_instance_valid(v.r70_battle_hud.root) and v.spacing_render_bridge!=null
 # Only the genuine current local native routes; never Web or R218.
 if OS.has_feature("web") or not v.is_inside_tree() or v.get_tree().current_scene!=v or not v.is_processing_unhandled_input() or v.get_viewport().gui_disable_input or v.get_viewport().disable_3d:return false
 var hud=_selected_hud(v)
 return hud!=null and hud.active(v) and is_instance_valid(hud.root) and not v.match_paused and not v.orientation_suspended and v.debrief==null and v.sim.winner<0 and not v.match_menu_open() and not v.expanded_map_open() and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0
func reset()->void:
 current_rows.clear();current_stamp.clear()
 if is_instance_valid(queue_strip):
  queue_strip.hide();queue_strip.queue_free()
 queue_strip=null;queue_layout_key.clear();queue_block_key.clear();queue_mount_frame=-1
 if is_instance_valid(canvas):
  canvas.hide();canvas.queue_free()
 canvas=null;model_id=0;reason=""
func hide_rows(why:String)->void:
 reason=why;current_rows.clear();current_stamp.clear()
 if is_instance_valid(canvas):canvas.hide();canvas.set_rows([],null,1.)
func _logical_rect(r:Rect2)->Array:return [r.position.x,r.position.y,r.size.x,r.size.y]
func _build_row(v,id:int,s:Dictionary)->Dictionary:
 var spec:Dictionary=v.sim._building_spec(s.kind)
 var duration:float=float(spec.get("seconds",0.))
 var left:float=float(s.get("remaining",-1.))
 # Woodlot replanting is a distinct native action; no original build
 # duration assumption for it. No inferred completion from HP/time.
 if s.get("replanting",false) or duration<=0. or not is_finite(left) or left<=0. or left>duration+.00001:return {}
 var builder:Dictionary=v.sim.people.get(int(s.get("builder",-1)),{})
 var assigned:bool=not builder.is_empty() and builder.hp>0. and builder.seat==v.seat and builder.kind=="worker" and builder.mode=="build" and builder.job==id
 var phase:="unassigned"
 var status_text:="待工人"
 if assigned:
  if int(builder.cargo)>0:phase="delivery";status_text="工人交貨中"
  elif builder.pos!=builder.goal:phase="approaching";status_text="工人前往中"
  else:phase="working";status_text="工人已到工地"
 var fraction:float=clampf((duration-left)/duration,0.,1.)
 return {"kind":"construction","phase":phase,"title":v.facility_name(s.kind)+"  "+str(floori(fraction*100.))+"%","subtitle":status_text+" · "+str(ceili(left))+"秒工程","fraction":fraction,"actual_work_remaining":left,"actual_work_duration":duration,"actual_builder":int(builder.get("id",-1)) if assigned else -1,"actual_builder_mode":String(builder.get("mode","")) if assigned else "","actual_builder_cargo":int(builder.get("cargo",0)) if assigned else 0}
func _queue_row(v,s:Dictionary)->Dictionary:
 var queue:Array=s.get("queue",[])
 if queue.is_empty() or queue.size()>4:return {}
 var items:Array=[]
 for raw:Dictionary in queue:
  var kind:String=String(raw.get("kind",""))
  var left:float=float(raw.get("left",-1.))
  if not UNIT_PORTRAIT.has(kind) or not is_finite(left) or left<0. or v.sim.unit_spec(kind).get("facility","")!=s.kind:return {}
  var tex:Texture2D=v.command_portrait(UNIT_PORTRAIT[kind])
  var title:String=v.unit_name(kind)
  items.append({"role":kind,"left":left,"texture":tex,"glyph":title.substr(0,1),"texture_path":tex.resource_path if tex!=null else "","source_pixels":[tex.get_width(),tex.get_height()] if tex!=null else []})
 # Do not divide a paid item's remaining by today's unrecorded duration:
 # research can change training_seconds() AFTER payment.
 var head:Dictionary=items[0];var waiting:bool=head.left<=.00001
 return {"kind":"queue","phase":"deployment" if waiting else "training","title":v.facility_name(s.kind)+" · "+v.unit_name(head.role)+" "+str(queue.size())+"/4","subtitle":"待出兵" if waiting else str(ceili(head.left))+"秒","queue":items,"actual_queue_head_left":head.left,"actual_queue_count":queue.size(),"training_fraction_claimed":false}
# The original four-player HUD and Web lease checks are unchanged.
# New routes admit only exact local native Duel and R102 6P HUDs; a
# different private Web/alternate model never inherits new admission.
func _selected_hud(v):
 if Scope.active_view(v):return v.r70_battle_hud
 if OS.has_feature("web"):return null
 if DuelQueueScope.active_view(v):return v.r239_duel_hud
 if SixQueueScope.active_view(v) and v.sim.open_identity==SixQueueScope.Model.PARALLEL_MODEL_ID:return v.r301_battle_hud
 return null
func _selected_queue_scope(v)->bool:
 var hud=_selected_hud(v)
 if hud==null or not hud.active(v) or v.match_paused or v.orientation_suspended or v.sim.winner>=0 or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0:return false
 if not is_instance_valid(v.realm_card) or not v.realm_card.is_visible_in_tree() or not is_instance_valid(v.realm_card_hint):return false
 if v.get_viewport().disable_3d:return false
 if Scope.active_view(v):
  if OS.has_feature("web") and not v.r90_compact_aim.native_surface(v):return false
  if v.spacing_render_bridge!=null and v.spacing_render_bridge.transition_state!="native":return false
 elif not v.is_processing_unhandled_input() or v.get_viewport().gui_disable_input:return false
 return true
func _current_selected_queue(v)->Dictionary:
 if not _selected_queue_scope(v):return {}
 var id:int=v.selected_facility
 if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return {}
 var site:Dictionary=v.sim.sites[id]
 if site.owner!=v.seat or site.kind not in TRAINING or not site.done or site.get("hp",0.)<=0. or not v.sim._live_hall_site(site):return {}
 if not v.visible_now(site.pos) or not v.sim._visible(v.seat,site.pos):return {}
 var fp:Array=v.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
 if fp.is_empty() or not fp.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return {}
 var holder:Node3D=v.facilities[id].get("model") as Node3D
 if not is_instance_valid(holder) or not holder.is_visible_in_tree():return {}
 var row:Dictionary=_queue_row(v,site)
 if row.is_empty() or not row.queue.all(func(r):return r.texture!=null):return {}
 row.site_id=id
 return row
func _queue_geometry_ok(v)->bool:
 if not is_instance_valid(queue_strip) or not queue_strip.is_visible_in_tree():return false
 var hud=_selected_hud(v)
 if hud==null:return false
 var rect:Rect2=queue_strip.get_global_rect()
 var safe:Rect2=hud.root.get_meta("r70_hud_safe_rect",Rect2())
 if not rect.has_area() or not safe.encloses(rect) or not hud.feedback.get_global_rect().encloses(rect) or bool(hud.root.get_meta("r70_hud_geometry_hold",true)):return false
 # Actual command button rects must stay outside this noninteractive strip.
 for node:Node in v.find_children("*","Button",true,false):
  var b:=node as Button
  if b!=null and b.is_visible_in_tree() and rect.intersects(b.get_global_rect()):return false
 return true
func _hide_selected_queue(v)->void:
 if not is_instance_valid(queue_strip) or not queue_strip.visible:return
 queue_strip.hide()
 if _selected_queue_scope(v):v._r102_reflow()
func _refresh_selected_queue(v)->void:
 var row:Dictionary=_current_selected_queue(v)
 if row.is_empty():
  _hide_selected_queue(v);queue_block_key.clear();return
 var hud=_selected_hud(v)
 if hud==null:return
 var safe:Rect2=hud.root.get_meta("r70_hud_safe_rect",Rect2())
 if not safe.has_area() or (OS.has_feature("web") and not hud.cached_css_measured):
  _hide_selected_queue(v);return
 var scale:float=clampf(1./maxf(.01,float(hud.cached_css_scale)),1.,2.)
 if OS.has_feature("web") and float(hud.cached_css_scale)*scale<.9:
  _hide_selected_queue(v);return
 var key:Array=[v.sim.get_instance_id(),row.site_id,safe,hud.root.size,v.compact_action_grid.visible,v.deck_category,scale]
 # Do not reflow held UI/input; current invalid selection/modal hides
 # separately and the next released gesture revalidates native geometry.
 if not v.touch.positions.is_empty() or hud._r126_actual_command_held(v):return
 if is_instance_valid(queue_strip) and queue_strip.visible and queue_layout_key==key and Engine.get_process_frames()>queue_mount_frame and not _queue_geometry_ok(v):
  queue_block_key=key;_hide_selected_queue(v);return
 if queue_block_key==key:return
 var parent:Node=v.realm_card_hint.get_parent()
 if not parent is VBoxContainer:return
 if not is_instance_valid(queue_strip):
  queue_strip=QueueStrip.new();queue_strip.owner_view=weakref(v);queue_strip.hide();parent.add_child(queue_strip)
 elif queue_strip.get_parent()!=parent:
  queue_strip.hide();queue_strip.queue_free();queue_strip=null;return
 var needs_layout:bool=not queue_strip.visible or key!=queue_layout_key
 queue_strip.model_id=v.sim.get_instance_id();queue_strip.site_id=row.site_id
 queue_strip.set_slots(row.queue,scale)
 queue_layout_key=key;queue_strip.show()
 if needs_layout:
  queue_mount_frame=Engine.get_process_frames()
  v._r102_reflow()
func _selected_queue_receipt(v)->Dictionary:
 var row:Dictionary=_current_selected_queue(v)
 if row.is_empty() or not _queue_geometry_ok(v) or queue_strip.site_id!=row.site_id or queue_strip.model_id!=v.sim.get_instance_id():return {"mounted":false}
 var slots:Array=[]
 for i:int in 4:
  var tex:Texture2D=queue_strip.tiles[i].texture
  var expected:Texture2D=row.queue[i].texture if i<row.queue.size() else null
  if tex!=expected:return {"mounted":false}
  slots.append({"role":row.queue[i].role if i<row.queue.size() else "","source":tex.resource_path if tex!=null else "","size":[tex.get_width(),tex.get_height()] if tex!=null else [],"actual_rect":_logical_rect(queue_strip.slot_panels[i].get_global_rect())})
 return {"mounted":true,"site":row.site_id,"actual_count":row.queue.size(),"actual_head_left":row.actual_queue_head_left,"actual_slots":slots,"actual_strip_rect":_logical_rect(queue_strip.get_global_rect()),"actual_mouse_ignore":queue_strip.mouse_filter==Control.MOUSE_FILTER_IGNORE,"actual_safe_no_button_overlap":true,"head_status":v.realm_card_hint.text,"no_raster_or_phone_claim":true}

func _footprint_rect(v,footprint:Array)->Rect2:
 var result:=Rect2()
 var n:int=0
 var offsets:Array[Vector3]=[Vector3(-.425,0,-.425),Vector3(.425,0,-.425),Vector3(.425,0,.425),Vector3(-.425,0,.425)]
 # New native modes use the same authored square/hex cell corners as
 # their real foundation preview, not a guessed square on the six map.
 if not Scope.active_view(v):
  offsets.clear()
  for vertex:Vector2 in NativePaidWorkTile.vertices(v.sim.map):offsets.append(Vector3(vertex.x,0.,vertex.y))
 for c:Vector2i in footprint:
  var world:Vector3=v.where(c)
  for offset:Vector3 in offsets:
   var p:Vector3=world+offset
   if v.camera.is_position_behind(p):return Rect2()
   var screen:Vector2=v.camera.unproject_position(p)
   if not screen.is_finite():return Rect2()
   result=Rect2(screen,Vector2.ZERO) if n==0 else result.expand(screen)
   n+=1
 return result
func _fits(r:Rect2,safe:Rect2,excluded:Array,occupied:Array)->bool:
 if not safe.encloses(r):return false
 for other:Rect2 in excluded:
  if r.grow(2.).intersects(other):return false
 for other:Rect2 in occupied:
  if r.grow(3.).intersects(other):return false
 return true
# Selected card and world plaques share the same real paid state.
# World projection remains separately qualified by active(v).
func tick_selected(v)->void:
 if is_instance_valid(v.sim) and model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 _refresh_selected_queue(v)
func selected_receipt(v)->Dictionary:return _selected_queue_receipt(v)

func tick(v)->void:
 tick_selected(v)
 if not active(v):hide_rows("inactive or ordinary targeting/overlay active");return
 var hud=_selected_hud(v)
 var root:Control=hud.root
 var vp:Rect2=v.get_viewport().get_visible_rect()
 var safe:Rect2=root.get_meta("r70_hud_safe_rect",Rect2())
 # Avoid guessed transforms or mobile sizes. Root is exact native viewport
 # coordinate space; if it is not, retain original existing HUD.
 if not root.get_global_transform().is_equal_approx(Transform2D.IDENTITY) or not safe.has_area() or not vp.encloses(safe) or bool(root.get_meta("r70_hud_geometry_hold",true)):
  hide_rows("native safe projection held");return
 if OS.has_feature("web") and not hud.cached_css_measured:
  hide_rows("actual Web scale absent");return
 var scale:float=clampf(1./maxf(.01,float(hud.cached_css_scale)),1.,2.)
 if OS.has_feature("web") and float(hud.cached_css_scale)*scale<.9:
  hide_rows("minimum actual CSS text scale unavailable");return
 var candidates:Array=[]
 for id:int in v.sim.sites.size():
  var s:Dictionary=v.sim.sites[id]
  if s.owner!=v.seat or s.kind not in BUILDINGS or float(s.get("hp",1.))<=0. or not v.facilities.has(id):continue
  if not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos):continue
  var fp:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
  if fp.is_empty() or not fp.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):continue
  var facility:Dictionary=v.facilities[id]
  var holder:Node3D=(facility.get("model") if s.done else facility.get("foundation")) as Node3D
  if not is_instance_valid(holder) or not holder.is_visible_in_tree():continue
  var row:Dictionary={}
  if not s.done:row=_build_row(v,id,s)
  elif s.kind in TRAINING:
   # Do not duplicate the selected FIFO in the world when the compact
   # real selection card already displays it without covering commands.
   if id==v.selected_facility and is_instance_valid(queue_strip) and queue_strip.site_id==id and _queue_geometry_ok(v):continue
   row=_queue_row(v,s)
  if row.is_empty():continue
  var fp_rect:=_footprint_rect(v,fp)
  if not fp_rect.has_area() or not vp.encloses(fp_rect):continue
  row.merge({"site_id":id,"actual_building_kind":s.kind,"actual_cell":[s.pos.x,s.pos.y],"actual_full_current_footprint_cells":fp.size(),"actual_footprint_rect":fp_rect,"selected":id==v.selected_facility,"distance":fp_rect.get_center().distance_squared_to(vp.get_center()),"actual_site_holder_instance":holder.get_instance_id()})
  candidates.append(row)
 if candidates.is_empty():hide_rows("no actual own current paid work in viewport");return
 candidates.sort_custom(func(a,b):return a.selected if a.selected!=b.selected else (a.distance<b.distance if a.distance!=b.distance else a.site_id<b.site_id))
 var excluded:Array=[]
 # Existing Web/4P bridge unchanged; other native HUDs inspect their
 # actual clipped visible Button/STOP controls, never fabricate a bridge.
 var exclusions:Array=v.spacing_render_bridge._world_input_exclusions() if Scope.active_view(v) else hud._worker_world_exclusions()
 for raw:Array in exclusions:excluded.append(Rect2(raw[0],raw[1],raw[2],raw[3]))
 var occupied:Array=[]
 var next:Array=[]
 for row:Dictionary in candidates:
  if next.size()>=MAX_CARDS:break
  var fp:Rect2=row.actual_footprint_rect
  var size:=Vector2(174.,45.)*scale if row.kind=="construction" else Vector2(174.,51.)*scale
  var pad:float=5.*scale
  var points:Array[Vector2]=[Vector2(fp.get_center().x-size.x*.5,fp.end.y+pad),Vector2(fp.end.x+pad,fp.get_center().y-size.y*.5),Vector2(fp.position.x-size.x-pad,fp.get_center().y-size.y*.5),Vector2(fp.get_center().x-size.x*.5,fp.position.y-size.y-pad)]
  for p:Vector2 in points:
   var rect:=Rect2(p,size)
   if not _fits(rect,safe,excluded,occupied):continue
   row["rect"]=rect;occupied.append(rect);next.append(row);break
 if next.is_empty():hide_rows("no clear native safe projected card region");return
 if not is_instance_valid(canvas):
  canvas=WorkCanvas.new();canvas.name="R147CurrentPaidProductionCues"
  canvas.owner_view=weakref(v)
  root.add_child(canvas)
 elif canvas.get_parent()!=root:
  reset();hide_rows("native HUD parent changed");return
 # Ignore mouse and focus; no pressed signals, no native input exclusions.
 canvas.mouse_filter=Control.MOUSE_FILTER_IGNORE;canvas.focus_mode=Control.FOCUS_NONE
 canvas.set_rows(next,v.locale.body,scale);canvas.show()
 current_rows=next;current_stamp=[v.sim.ticks,v.camera.global_transform,v.camera.size,v.get_viewport().get_visible_rect()];reason=""
func receipt(v)->Dictionary:
 var rows:Array=[]
 var mounted:bool=active(v) and is_instance_valid(canvas) and canvas.is_visible_in_tree() and canvas.mouse_filter==Control.MOUSE_FILTER_IGNORE and current_rows.size()>0 and canvas.rows==current_rows and v.sim.get_instance_id()==model_id and current_stamp==[v.sim.ticks,v.camera.global_transform,v.camera.size,v.get_viewport().get_visible_rect()]
 if mounted:
  for row:Dictionary in current_rows:
   var q:Dictionary=row.duplicate(true)
   q.rect=_logical_rect(row.rect);q.actual_footprint_rect=_logical_rect(row.actual_footprint_rect)
   q.erase("selected");q.erase("distance")
   if q.has("queue"):
    for i:int in q.queue.size():q.queue[i].erase("texture")
   rows.append(q)
 return {"schema":"vc-r147-native-current-paid-work-cues/1","selected_hall_queue":_selected_queue_receipt(v),"actual_mounted":mounted,"actual_rows":rows,"actual_model_instance":model_id if mounted else 0,"actual_current_native_tick":v.sim.ticks if mounted else -1,"actual_mouse_ignore":mounted,"max_cards":MAX_CARDS,"native_model_command_price_placement_signals_unchanged":true,"original_pending_cancel_retained":true,"actual_raster_verified":false,"reason":reason}
