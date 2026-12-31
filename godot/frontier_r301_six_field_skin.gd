extends "res://frontier_r126_native_field_skin.gd"
## Actual R191 native field instrument rail. Six exposes the existing
## worker cap as well as idle/queued counts, not a second economy UI.
func update_roster(v):
	if not is_instance_valid(roster) or v.sim==null or v.seat<0 or v.seat>=v.sim.players.size():return
	var g=v.sim
	var workers:int=g.worker_population(v.seat)
	var cap_workers:int=g.worker_cap(v.seat)
	var idle:=0;var troops:=0;var queued:=0
	for id:int in g.players[v.seat].worker_ids:
		if g.people.has(id) and g.people[id].hp>0. and g.people[id].mode=="idle":idle+=1
	for id:int in g.players[v.seat].troop_ids:
		if g.people.has(id) and g.people[id].hp>0.:troops+=1
	for site:Dictionary in g.sites:
		if site.owner==v.seat:queued+=site.queue.size()
	var cap:int=g.troop_cap(v.seat)
	var label:String="村%d/%d 待%d  軍%d/%d"%[workers,cap_workers,idle,troops+queued,cap]
	if roster.text!=label:roster.text=label
	roster_values={"actual_worker_count":workers,"actual_worker_cap":cap_workers,"actual_idle_worker_count":idle,"actual_living_troops":troops,"actual_paid_queued_troops":queued,"actual_used_troop_capacity":troops+queued,"actual_native_troop_cap":cap}

# R338 genuine command reopen/collapse controls; same original connected
# buttons. Icon-only close avoids the missing 起 glyph in current field font.
# Parent's later scale-driven resize calls this override again, never restores
# the former 110x76 close/card footprint. A real tooltip identifies the action.
var r338_dock_scale:float=1.
func resize_compact_dock(v,side:float,scale:float):
	r338_dock_scale=maxf(.01,scale)
	var font_size:int=ceili(maxf(15.,12./r338_dock_scale))
	var icon_side:int=ceili(maxf(22.,18./r338_dock_scale))
	if is_instance_valid(v.compact_grid_close):
		var close:Button=v.compact_grid_close
		if not close.text.is_empty():close.text=""
		if close.tooltip_text!="收起指令":close.tooltip_text="收起指令"
		if not close.has_meta("r338_icon_only_close"):
			close.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
			close.vertical_icon_alignment=VERTICAL_ALIGNMENT_CENTER
			close.alignment=HORIZONTAL_ALIGNMENT_CENTER
			close.set_meta("r338_icon_only_close",true)
		if close.get_theme_constant("icon_max_width")!=icon_side:close.add_theme_constant_override("icon_max_width",icon_side)
		var close_size:=Vector2(side,side)
		if close.custom_minimum_size!=close_size:close.custom_minimum_size=close_size
	if is_instance_valid(v.compact_grid_reopen):
		var reopen:Button=v.compact_grid_reopen
		if reopen.get_theme_font_size("font_size")!=font_size:reopen.add_theme_font_size_override("font_size",font_size)
		if reopen.get_theme_constant("icon_max_width")!=icon_side:reopen.add_theme_constant_override("icon_max_width",icon_side)
		var font:Font=reopen.get_theme_font("font")
		var text_w:float=font.get_string_size(reopen.text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x if font!=null else float(font_size*reopen.text.length())
		var open_size:=Vector2(ceilf(maxf(side,text_w+icon_side+16.)),side)
		if reopen.custom_minimum_size!=open_size:reopen.custom_minimum_size=open_size

func resize_dock(v,side:float):
	resize_compact_dock(v,side,r338_dock_scale)
