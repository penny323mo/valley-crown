extends Control
## Presentation-only face of an exact existing real paid command. No signals.
var data:Dictionary={}
var sc:=Vector2.ONE
var body:Font
var key:Array=[]
static func describe(v,b:Button)->Dictionary:
	var g=v.sim;var seat:int=v.seat
	if g==null or v.grand_controls==null:return {}
	var title:="";var kind:="";var mode:=""
	var i:int=v.ordinary_build_buttons.find(b)
	if i>=0 and i<2:
		kind=["barracks","stable"][i];title=["兵營","馬廄"][i];mode="build"
	i=v.training_buttons.find(b)
	if i>=0 and i<3:
		kind=["spear","bow","horse"][i];title=["長槍兵","弓兵","騎兵"][i];mode="train"
	if b==v.workshop_button:kind="siege_workshop";title="工場";mode="build"
	elif b==v.watchtower_button:kind="watchtower";title="瞭望塔";mode="build"
	elif b==v.market_build_button:kind="market";title="市集";mode="build"
	elif b==v.woodlot_button and g.woodlot_site(seat)<0:kind="woodlot";title="林場";mode="build"
	elif b==v.storehouse_button:kind="storehouse";title="倉庫";mode="build"
	i=v.grand_controls.buttons.find(b)
	if i>=0 and i<v.grand_controls.actions.size():
		var action:String=v.grand_controls.actions[i]
		if action=="grand_armour":kind="armour";title="重甲兵";mode="train"
		elif action=="grand_siege_crew":kind="siege_crew";title="攻城隊";mode="train"
		else:return {}
	if kind.is_empty() or mode.is_empty():return {}
	var art:=b.get_node_or_null("ArtPortrait") as TextureRect
	if not is_instance_valid(art) or art.texture==null or not art.visible:return {}
	var spec:Dictionary=g._building_spec(kind) if mode=="build" else g.unit_spec(kind)
	if spec.is_empty() or not spec.has("cost"):return {}
	var costs:Array=spec.cost.duplicate()
	if costs.size()!=3 or costs.all(func(c):return c==0):return {}
	var bank:Array=g.bank(seat)
	var shortage:Array=range(3).map(func(k):return bank[k]<costs[k])
	var age:int=g.players[seat].age;var status:=""
	if not g._can_order(seat):status="暫不可用"
	elif kind=="siege_workshop":
		if g.siege_workshop(seat)>=0:status="已有"
		elif age<3:status="需時代III"
	elif kind=="watchtower":
		if g.watchtower_count(seat)>=g.WATCHTOWER_MAX:status="上限"
		elif age<2:status="需時代II"
	elif kind=="market":
		if g.market_count(seat)>0:status="已有"
		elif age<2:status="需時代II"
	elif kind=="woodlot":
		if age<2:status="需時代II"
		elif not g.woodlot_available(seat):status="暫不可用"
	elif kind=="storehouse":
		if age<2:status="需時代II"
	elif kind=="armour" and age<2:status="需時代II"
	elif kind=="siege_crew" and age<3:status="需時代III"
	if status.is_empty() and mode=="train":
		var population:int=g.players[seat].troop_ids.filter(func(id):return g.people[id].hp>0.).size()
		for s:Dictionary in g.sites:
			if s.owner==seat:population+=s.queue.size()
		if population>=g.troop_cap(seat):status="人口已滿"
		elif v.selected_facility>=0 and v.selected_facility<g.sites.size():
			var site:Dictionary=g.sites[v.selected_facility]
			if site.owner==seat and site.kind==spec.facility and site.done and site.queue.size()>=4:status="隊列已滿"
	if status.is_empty() and shortage.has(true):status="資源不足"
	if status.is_empty() and b.disabled:status="暫不可用"
	if status.is_empty():status="選地建造" if mode=="build" else "訓練指令"
	var icons:Array=[v.command_resource_symbol(0),v.command_resource_symbol(1),v.command_resource_symbol(2)]
	if icons.any(func(x):return x==null):return {}
	return {"kind":kind,"mode":mode,"title":title,"status":status,"cost":costs,"shortages":shortage,"portrait":art.texture,"icons":icons,"disabled":b.disabled}
func _cost_width(desc:Dictionary,f:Font)->float:
	var total:=0.
	for k:int in 3:
		if desc.cost[k]<=0:continue
		total+=10.+f.get_string_size(str(desc.cost[k]),HORIZONTAL_ALIGNMENT_LEFT,-1,12).x+3.
	return total
func fits_css(desc:Dictionary,px:Vector2,f:Font)->bool:
	if desc.is_empty() or f==null or px.x<78. or px.y<94.:return false
	return f.get_string_size(desc.title,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x<=px.x-6. and f.get_string_size(desc.status,HORIZONTAL_ALIGNMENT_LEFT,-1,11).x<=px.x-6. and _cost_width(desc,f)<=px.x-6.
func configure(desc:Dictionary,scale_css:Vector2,font:Font):
	if desc.is_empty() or scale_css.x<=0. or scale_css.y<=0.:hide();return
	var next:Array=[desc.kind,desc.status,desc.cost,desc.shortages,desc.portrait.get_instance_id(),desc.disabled,scale_css]
	if key==next and visible:return
	key=next.duplicate(true);data=desc;sc=scale_css;body=font
	mouse_filter=Control.MOUSE_FILTER_IGNORE;focus_mode=Control.FOCUS_NONE;z_index=1
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	show();queue_redraw()
func _label(text:String,y:float,w:float,s:int,ink:Color):
	draw_string(body,Vector2(3.,y),text,HORIZONTAL_ALIGNMENT_CENTER,w-6.,s,ink)
func _draw():
	if data.is_empty() or body==null or sc.x<=0. or sc.y<=0.:return
	var px:=size*sc
	if not fits_css(data,px,body):return
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/sc)
	var tint:=Color("#222920") if data.disabled else Color("#283c31")
	draw_rect(Rect2(Vector2(2,2),px-Vector2(4,4)),tint)
	draw_rect(Rect2(3.,3.,px.x-6.,16.),Color("#3c4e41") if not data.disabled else Color("#3b4036"))
	_label(str(data.title),16.,px.x,14,Color("#f2e5c9"))
	var art:Texture2D=data.portrait
	var span:=44.;var left:=(px.x-span)*.5
	draw_texture_rect(art,Rect2(left,19.,span,span),false)
	var status_ink:=Color("#e5cda2") if data.disabled else Color("#d8e6cf")
	draw_rect(Rect2(3.,63.,px.x-6.,15.),Color("#17231d"))
	_label(str(data.status),75.,px.x,11,status_ink)
	draw_rect(Rect2(3.,79.,px.x-6.,px.y-82.),Color("#151f18"))
	var total:=_cost_width(data,body);var x:=(px.x-total)*.5
	for k:int in 3:
		if data.cost[k]<=0:continue
		var value:=str(data.cost[k]);var width:=10.+body.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x+3.
		var shortage:bool=data.shortages[k]
		var color:=Color("#eda88d") if shortage else Color("#ead3a1")
		draw_texture_rect(data.icons[k],Rect2(x,82.,10.,10.),false,color)
		draw_string(body,Vector2(x+11.,92.),value,HORIZONTAL_ALIGNMENT_LEFT,-1,12,color)
		if shortage:draw_line(Vector2(x+11.,93.),Vector2(x+width-1.,93.),color,1.)
		x+=width
