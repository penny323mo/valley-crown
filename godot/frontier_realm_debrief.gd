extends RefCounted
## Read only terminal projection. No new game counters or saved fields.
var view
var layer:CanvasLayer
var table:VBoxContainer
var scroll:ScrollContainer
var headline:Label
var detail:Label
var rows:Array=[]
var summary_cards:Array[Control]=[]
var summary_data:Array=[]
var buttons:Array[Button]=[]
const GOLD=Color("#e4c789")
const INK=Color("#111f20")
const SOFT=Color("#dcd6bd")
const HUD=preload("res://frontier_realm_hud_premium.gd")
var frame:PanelContainer
var modal:Control

func _team_color(t:int)->Color:
	return Color("#a7d3e0") if t==0 else Color("#e1b3a2")

func _safe_layout():
	if not is_instance_valid(frame) or not is_instance_valid(modal):return
	var bounds:=modal.get_global_rect()
	var safe:=bounds
	var physical_scale:=1.
	if DisplayServer.get_name()!="headless" and not OS.has_feature("web") and OS.get_name() in ["iOS","Android"]:
		var native:=DisplayServer.get_display_safe_area()
		var physical:Vector2=Vector2(view.get_window().size)
		if bounds.size.x>0. and bounds.size.y>0.:physical_scale=minf(physical.x/bounds.size.x,physical.y/bounds.size.y)
		var inv:Transform2D=view.get_viewport().get_screen_transform().affine_inverse()
		var a:Vector2=inv*Vector2(native.position);var b:Vector2=inv*Vector2(native.end)
		var proposed:=Rect2(a,b-a)
		if proposed.has_area() and safe.intersects(proposed):safe=safe.intersection(proposed)
	if OS.has_feature("web") and DisplayServer.get_name()!="headless":
		var raw=JavaScriptBridge.eval("""(()=>{const c=document.getElementById('canvas');if(!c)return '';const r=c.getBoundingClientRect();if(!r.width||!r.height)return '';const d=document.createElement('div');d.style.cssText='position:fixed;pointer-events:none;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.appendChild(d);const s=getComputedStyle(d);const q=[r.width,r.height,parseFloat(s.paddingTop)||0,parseFloat(s.paddingRight)||0,parseFloat(s.paddingBottom)||0,parseFloat(s.paddingLeft)||0];d.remove();return JSON.stringify(q)})()""",true)
		if raw is String:
			var q=JSON.parse_string(raw)
			if q is Array and q.size()==6 and q.all(func(x):return (typeof(x) in [TYPE_INT,TYPE_FLOAT]) and is_finite(float(x)) and float(x)>=0.) and q[0]>0 and q[1]>0:
				var rx:float=bounds.size.x/q[0];var ry:float=bounds.size.y/q[1]
				physical_scale=1./maxf(rx,ry)
				var css:=Rect2(bounds.position+Vector2(q[5]*rx,q[2]*ry),Vector2(bounds.size.x-(q[5]+q[3])*rx,bounds.size.y-(q[2]+q[4])*ry))
				if css.has_area() and safe.intersects(css):safe=safe.intersection(css)
	frame.offset_left=safe.position.x-bounds.position.x+16.
	frame.offset_right=safe.end.x-bounds.end.x-16.
	frame.offset_top=safe.position.y-bounds.position.y+12.
	frame.offset_bottom=safe.end.y-bounds.end.y-12.
	if physical_scale>0. and is_finite(physical_scale):
		for b:Button in buttons:b.custom_minimum_size.y=maxf(114.,ceilf(44./physical_scale))


static func snapshot(sim,seat:int)->Dictionary:
	if sim.winner not in [0,1] or seat<0 or seat>=sim.players.size():return {}
	var rows:Array=[]
	for p:Dictionary in sim.players:
		var workers:=0
		var troops:=0
		if p.hp>0:
			for id:int in p.worker_ids:
				if sim.people.has(id) and sim.people[id].hp>0.:workers+=1
			for id:int in p.troop_ids:
				if sim.people.has(id) and sim.people[id].hp>0.:troops+=1
		var buildings:=0
		for s:Dictionary in sim.sites:
			if s.owner==p.seat and s.done and (s.kind in ["barracks","stable"] or s.get("hp",0.)>0.) and p.hp>0.:buildings+=1
		rows.append({"seat":p.seat,"team":p.team,"own":p.seat==seat,"deposited":p.deposited.duplicate(),"workers":workers,"troops":troops,"buildings":buildings,"age":p.get("age",1),"keep_alive":p.hp>0.})
	return {"winner":sim.winner,"won":sim.players[seat].team==sim.winner,"ticks":sim.ticks,"elapsed":floori(sim.time),"reason":sim.reason,"rows":rows}

static func team_totals(rows:Array)->Array:
	var teams:Array=[]
	for t in 2:teams.append({"team":t,"deposited":[0,0,0],"keeps":0,"seats":0,"workers":0,"troops":0,"buildings":0})
	for r:Dictionary in rows:
		var d:Dictionary=teams[r.team];d.seats+=1
		d.keeps+=int(r.keep_alive);d.workers+=r.workers;d.troops+=r.troops;d.buildings+=r.buildings
		for k in 3:d.deposited[k]+=r.deposited[k]
	return teams

func label(text:String,size:int,color:Color=SOFT,display:bool=false)->Label:
	var out:=Label.new()
	out.text=text;view.locale.label(out,"title" if display else "body")
	out.add_theme_font_size_override("font_size",size)
	out.add_theme_color_override("font_color",color)
	out.mouse_filter=Control.MOUSE_FILTER_IGNORE
	return out

func skin(fill:Color,edge:Color,margin:int=10)->StyleBoxFlat:
	var s:=StyleBoxFlat.new();s.bg_color=fill;s.border_color=edge;s.set_border_width_all(1)
	s.set_corner_radius_all(6)
	s.content_margin_left=margin;s.content_margin_right=margin
	s.content_margin_top=margin;s.content_margin_bottom=margin
	return s

func line(parent:Control,texts:Array,widths:Array,color:Color,fill:Color,sz:int)->HBoxContainer:
	var panel:=PanelContainer.new()
	panel.add_theme_stylebox_override("panel",skin(fill,Color("#374a47"),4))
	parent.add_child(panel)
	var row:=HBoxContainer.new();row.add_theme_constant_override("separation",6);panel.add_child(row)
	for i in texts.size():
		var t:=label(str(texts[i]),sz,color)
		t.custom_minimum_size.x=float(widths[i])
		t.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		t.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT if i==0 else HORIZONTAL_ALIGNMENT_CENTER
		row.add_child(t)
	return row

func team_summary(parent:Control,data:Dictionary):
	summary_data=team_totals(rows)
	var row:=HBoxContainer.new();row.name="DebriefTeamComparison";row.add_theme_constant_override("separation",10);parent.add_child(row)
	for team:Dictionary in [summary_data[data.winner],summary_data[1-data.winner]]:
		var tint:=_team_color(team.team)
		var winner:bool=team.team==data.winner
		var card:=PanelContainer.new();card.name="TeamSummary%d"%team.team
		card.size_flags_horizontal=Control.SIZE_EXPAND_FILL;card.custom_minimum_size.y=128
		card.add_theme_stylebox_override("panel",skin(Color("#243c3e") if team.team==0 else Color("#3d2b29"),GOLD if winner else Color("#786b56"),8))
		row.add_child(card);summary_cards.append(card)
		var col:=VBoxContainer.new();col.add_theme_constant_override("separation",3);card.add_child(col)
		var top:=HBoxContainer.new();col.add_child(top)
		var name:=label("石衛" if team.team==0 else "灰原",27,tint,true);name.size_flags_horizontal=Control.SIZE_EXPAND_FILL;top.add_child(name)
		top.add_child(label("主城 %d/%d"%[team.keeps,team.seats],19,SOFT))
		top.add_child(label("勝出" if winner else "戰敗",21,GOLD if winner else SOFT))
		col.add_child(label("村民 %d  ｜  軍隊 %d  ｜  建築 %d"%[team.workers,team.troops,team.buildings],19,SOFT))
		var resources:=HBoxContainer.new();resources.add_theme_constant_override("separation",12);col.add_child(resources)
		for k in 3:
			var metric:=VBoxContainer.new();metric.size_flags_horizontal=Control.SIZE_EXPAND_FILL;metric.add_theme_constant_override("separation",1);resources.add_child(metric)
			var heading:=HBoxContainer.new();metric.add_child(heading)
			var icon:=TextureRect.new();icon.texture=view.command_resource_symbol(k);icon.custom_minimum_size=Vector2(24,24)
			icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;icon.mouse_filter=Control.MOUSE_FILTER_IGNORE
			icon.modulate=[Color("#dfc47e"),Color("#d7b182"),Color("#a5c1cc")][k];heading.add_child(icon)
			heading.add_child(label(["糧食","木材","鐵礦"][k],19))
			metric.add_child(label(str(team.deposited[k]),27,tint))
			# Each bar uses the shared maximum of both teams, same metric.
			# Exact zero stays zero, no visual extrapolation.
			var chart:=ProgressBar.new();chart.show_percentage=false;chart.mouse_filter=Control.MOUSE_FILTER_IGNORE;chart.custom_minimum_size.y=6
			chart.max_value=maxi(1,maxi(summary_data[0].deposited[k],summary_data[1].deposited[k]))
			chart.value=team.deposited[k]
			chart.add_theme_stylebox_override("background",skin(Color("#152421"),Color("#152421"),0))
			chart.add_theme_stylebox_override("fill",skin(tint,tint,0))
			metric.add_child(chart)

func mount(v):
	view=v
	var data:Dictionary=snapshot(v.sim,v.seat)
	if data.is_empty():return
	rows=data.rows
	layer=CanvasLayer.new();layer.layer=30;layer.name="RealmDebrief";v.add_child(layer)
	modal=Control.new();layer.add_child(modal);modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	modal.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new();shade.color=Color("#101819b8");modal.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	frame=PanelContainer.new();modal.add_child(frame);frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	frame.offset_left=18;frame.offset_right=-18;frame.offset_top=12;frame.offset_bottom=-12
	frame.add_theme_stylebox_override("panel",HUD.frame())
	var col:=VBoxContainer.new();col.add_theme_constant_override("separation",5);frame.add_child(col)
	var header_frame:=PanelContainer.new();header_frame.name="DebriefStandard";header_frame.add_theme_stylebox_override("panel",skin(Color("#304435") if data.won else Color("#3d302a"),_team_color(data.winner),8));col.add_child(header_frame)
	var header:=HBoxContainer.new();header.add_theme_constant_override("separation",16);header_frame.add_child(header)
	headline=label("勝利" if data.won else "戰敗",48,GOLD if data.won else Color("#dcad82"),true);header.add_child(headline)
	var right:=VBoxContainer.new();right.size_flags_horizontal=Control.SIZE_EXPAND_FILL;header.add_child(right)
	var winner_name:="石衛" if data.winner==0 else "灰原"
	var why:="守住過半旗點 120 秒" if data.reason=="territory" else "攻陷敵方所有主城"
	detail=label("%s勝出  ｜  %s"%[winner_name,why],24,GOLD);detail.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;right.add_child(detail)
	var seconds:int=data.elapsed
	right.add_child(label("%d 人對局  ｜  %02d:%02d  ｜  本局戰報"%[rows.size(),floori(seconds/60.0),seconds%60],20))
	# Scroll the whole evidence journal, not the result or navigation.
	scroll=ScrollContainer.new();scroll.name="DebriefRows";scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;col.add_child(scroll)
	table=VBoxContainer.new();table.size_flags_horizontal=Control.SIZE_EXPAND_FILL;table.add_theme_constant_override("separation",7);scroll.add_child(table)
	team_summary(table,data)
	table.add_child(label("本局戰報   ｜   採集：已交回   ｜   村民、軍隊、建築：結束時可用",18,SOFT))
	for team:int in [data.winner,1-data.winner]:
		var group:=label("石衛領" if team==0 else "灰原騎盟",25,_team_color(team),true)
		table.add_child(group)
		for r:Dictionary in rows:
			if r.team!=team:continue
			seat_entry(table,r)
	var footer:=HBoxContainer.new();footer.add_theme_constant_override("separation",10);col.add_child(footer)
	for item in [["再戰","rematch"],["返回主選單","debrief_title"]]:
		var b:Button=v.order_button(item[0],item[1])
		b.name="DebriefRematch" if item[1]=="rematch" else "DebriefTitle"
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		b.custom_minimum_size=Vector2(220,114)
		HUD.decorate(b)
		footer.add_child(b);buttons.append(b)

	modal.resized.connect(_safe_layout)
	_safe_layout()

func seat_entry(parent:Control,r:Dictionary):
	var tint:=_team_color(r.team)
	var card:=PanelContainer.new();card.name="Seat%d"%r.seat
	var style:=skin(Color("#273734") if r.own else Color("#192a2b"),tint.darkened(.45),6)
	style.border_width_left=5 if r.own else 2
	card.add_theme_stylebox_override("panel",style);parent.add_child(card)
	var lines:=VBoxContainer.new();lines.add_theme_constant_override("separation",1);card.add_child(lines)
	var top:=HBoxContainer.new();top.add_theme_constant_override("separation",16);lines.add_child(top)
	var who:=label(("石衛" if r.team==0 else "灰原")+" %d"%[r.seat+1]+("  (我)" if r.own else ""),24,tint,true)
	who.size_flags_horizontal=Control.SIZE_EXPAND_FILL;top.add_child(who)
	top.add_child(label("時代 %d"%r.age,20,SOFT))
	top.add_child(label("主城尚存" if r.keep_alive else "主城失守",20,tint if r.keep_alive else Color("#c9b3a0")))
	var metrics:=HBoxContainer.new();metrics.add_theme_constant_override("separation",8);lines.add_child(metrics)
	var names:Array=["採集糧","採集木","採集鐵","村民","軍隊","建築"]
	var values:Array=[r.deposited[0],r.deposited[1],r.deposited[2],r.workers,r.troops,r.buildings]
	for i:int in 6:
		var item:=VBoxContainer.new();item.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		item.add_theme_constant_override("separation",0);metrics.add_child(item)
		item.add_child(label(names[i],18,SOFT))
		item.add_child(label(str(values[i]),24,tint))
