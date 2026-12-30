extends Control
## Read-only own current-unit intelligence. Existing tray remains the single
## semantic authority; never consumes input or changes gameplay.
const Folio=preload("res://frontier_v10_regional_command_folio.gd")
const Atlas=preload("res://ui/folios/command-folio-atlas.png")
const PRODUCT="res://frontier_v15_civic_crossroads_product_landscape_view.gd"
const Model=preload("res://frontier_v15_civic_crossroads_match.gd")
const KINDS=["worker","spear","bow","horse","armour","siege_crew"]
const SYMBOLS={"worker":"villager","spear":"spearman","bow":"archer","horse":"cavalry","armour":"armour","siege_crew":"siege_crew"}
const SHORT={"worker":"村","spear":"槍","bow":"弓","horse":"騎","armour":"甲","siege_crew":"攻"}
var original:Control
var prior_mod:=Color.WHITE
var sc:=Vector2.ONE
var body:Font
var dims:=Vector2.ZERO
var rows:Array[Dictionary]=[]
var left:="";var right:=""
var footer:PackedStringArray=[]
var footer_px:=12
var head_px:=12
var head_h:=0.;var tile_h:=0.;var tile_w:=0.;var ncols:=0;var nrows:=0;var foot_y:=0.;var icon_px:=0.
var signature:Array=[]
var visible_mode:=""
func _ready():
	mouse_filter=Control.MOUSE_FILTER_IGNORE;focus_mode=Control.FOCUS_NONE;z_index=5;hide()
func restore():
	if is_instance_valid(original):original.modulate=prior_mod
	original=null;signature.clear();visible_mode="";hide()
func _exit_tree():restore()
func fs(px:float)->int:return maxi(16,roundi(px/sc.y))
func tw(t:String,px:float)->float:return body.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,fs(px)).x*sc.x
func fh(px:float)->float:return body.get_height(fs(px))*sc.y
func _wrap_exact(t:String,width:float,px:float)->PackedStringArray:
	var out:=PackedStringArray();var line:=""
	for i:int in t.length():
		var c:=t.substr(i,1)
		if c=="\n":out.append(line);line="";continue
		if tw(line+c,px)>width and not line.is_empty():out.append(line);line=""
		if tw(c,px)>width:return PackedStringArray()
		line+=c
	if not line.is_empty():out.append(line)
	return out
func _scope(v)->bool:
	return v!=null and v.get_script().resource_path==PRODUCT and v.sim!=null and preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd").exact(v.sim) and v._battle_scope() and not v.title_active and not v.staff_overview and not v.match_paused and not v.match_menu_open() and not v.expanded_map_open() and not v._css_portrait_blocked() and v.debrief==null and v.sim.winner<0 and v.selected_facility<0 and v.resource_inspection_info.is_empty() and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and v.placement_ui_feedback.is_empty()
func _own(v,id:int)->Dictionary:
	var a:Dictionary=v.sim._actor(v.seat,id)
	if a.is_empty() or not v.units.has(id) or not is_instance_valid(v.units[id]) or not v.units[id].is_visible_in_tree() or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):return {}
	return a
func _data(v)->Dictionary:
	var selected:Array=v.picked_units()
	var out:Array[Dictionary]=[]
	if not selected.is_empty():
		var groups:Dictionary={};var hp:=0.;var maximum:=0.;var total:=0
		for id:int in selected:
			var a:=_own(v,id)
			if a.is_empty():continue
			var k:String=a.kind
			if k not in KINDS:return {}
			if not groups.has(k):groups[k]={"count":0,"hp":0.,"max":0.}
			var max_hp:float=30. if k=="worker" else float(v.sim.unit_spec(k).get("hp",0.))
			if max_hp<=0.:return {}
			var r:Dictionary=groups[k];r.count+=1;r.hp+=maxf(0.,float(a.hp));r.max+=max_hp
			hp+=maxf(0.,float(a.hp));maximum+=max_hp;total+=1
		if groups.size()<2 or not is_instance_valid(v.realm_card) or not v.realm_card.visible:return {}
		for k:String in KINDS:
			if not groups.has(k):continue
			var key:String=SYMBOLS[k];var pic:Texture2D=v.command_portrait(key)
			if pic==null or not pic.resource_path.begins_with("res://ui/portraits/") or not Folio.CROPS.has(key):return {}
			var is_r93:bool=pic.resource_path.get_base_dir()=="res://ui/portraits/r93" and pic.get_size()==Vector2(512.,512.)
			var r:Dictionary=groups[k]
			out.append({"label":SHORT[k]+str(r.count),"texture":pic if is_r93 else Atlas,"crop":Rect2() if is_r93 else Folio.CROPS[key],"ratio":clampf(r.hp/r.max,0.,1.),"count":r.count,"kind":k,"hp":r.hp,"max":r.max})
		return {"left":"編隊%d"%total,"right":"%d/%d HP"%[ceili(hp),ceili(maximum)],"rows":out,"hint":v.realm_card_hint.text,"mode":"cohorts"}
	if not is_instance_valid(v.hint_label) or not v.hint_label.visible:return {}
	var counts:=[0,0,0];var idle:=0;var other:=0;var total:=0
	for id:int in v.sim.players[v.seat].worker_ids:
		var a:=_own(v,id)
		if a.is_empty():continue
		total+=1
		if a.mode=="idle" and int(a.cargo)==0:idle+=1;continue
		var kind:=-1
		if a.mode=="gather":
			if int(a.cargo)>0 and int(a.material) in [0,1,2]:kind=int(a.material)
			elif int(a.job)>=0 and int(a.job)<v.sim.stock.size():
				var st:Dictionary=v.sim.stock[a.job]
				if v.sim._visible(v.seat,st.pos) and v.visible_now(st.pos) and int(st.kind) in [0,1,2]:kind=int(st.kind)
		if kind>=0:counts[kind]+=1
		else:other+=1
	for i:int in 3:
		var pic:Texture2D=v.command_resource_symbol(i)
		if pic==null:return {}
		out.append({"label":["糧","木","鐵"][i]+str(counts[i]),"texture":pic,"crop":Rect2(),"ratio":-1.,"count":counts[i],"kind":i})
	return {"left":"可見村民%d"%total,"right":"閒%d 其他%d"%[idle,other],"rows":out,"hint":v.hint_label.text,"mode":"labor"}
func refresh_from(v):
	if not _scope(v) or not is_instance_valid(v.r102_feedback) or not v.r102_feedback.is_visible_in_tree():restore();return
	var tray:Control=v.r102_feedback;var rect:=tray.get_global_rect();sc=v.console_plan.scale;body=v.locale.body
	if body==null or sc.x<=0. or sc.y<=0.:restore();return
	dims=rect.size*sc
	if dims.x<150. or dims.y<78. or dims.x>250. or dims.y>110.:restore();return
	var data:=_data(v)
	if data.is_empty():restore();return
	rows.assign(data.rows);left=data.left;right=data.right
	head_px=12 if dims.x<200. else 13
	if rows.is_empty() or rows.size()>6 or tw(left,head_px)+tw(right,12.)+12.>dims.x:restore();return
	head_h=ceilf(maxf(fh(head_px),fh(12.)))+1.
	ncols=mini(3,rows.size());nrows=ceili(float(rows.size())/float(ncols));tile_w=floorf((dims.x-8.-2.*(ncols-1))/ncols)
	tile_h=(20. if nrows==1 else 19.) if dims.x<200. else (28. if nrows==1 else 24.)
	icon_px=minf(22.,tile_h-2.)
	for row:Dictionary in rows:
		if tw(row.label,12.)>tile_w-icon_px-6.:restore();return
	foot_y=3.+head_h+1.+tile_h*nrows+float(nrows-1)+2.
	footer_px=12;footer=_wrap_exact(str(data.hint),dims.x-8.,footer_px)
	if footer.is_empty() or float(footer.size())*fh(footer_px)>dims.y-foot_y-2.:
		footer_px=11;footer=_wrap_exact(str(data.hint),dims.x-8.,footer_px)
	if footer.is_empty() or float(footer.size())*fh(footer_px)>dims.y-foot_y-2.:restore();return
	if original!=tray:
		restore();original=tray;prior_mod=tray.modulate
	var transparent:=prior_mod;transparent.a=0.;tray.modulate=transparent
	set_as_top_level(true);global_position=rect.position;size=rect.size;visible_mode=str(data.mode);show()
	var next:Array=[dims,sc,data,footer,footer_px]
	if next!=signature:signature=next;queue_redraw()
func _r(r:Rect2)->Rect2:return Rect2(r.position/sc,r.size/sc)
func _txt(t:String,r:Rect2,px:float,ink:Color,align:HorizontalAlignment=HORIZONTAL_ALIGNMENT_LEFT):
	var b:float=r.position.y+(r.size.y-fh(px))*.5+body.get_ascent(fs(px))*sc.y
	draw_string(body,Vector2(r.position.x/sc.x,b/sc.y),t,align,r.size.x/sc.x,fs(px),ink)
func _draw():
	if not visible or body==null or rows.is_empty():return
	draw_rect(_r(Rect2(Vector2.ZERO,dims)),Color("#b8a075"))
	draw_rect(_r(Rect2(Vector2.ONE,dims-Vector2(2.,2.))),Color("#17251f"))
	var head:=Rect2(4.,3.,dims.x-8.,head_h)
	_txt(left,head,head_px,Color("#f2e5c9"));_txt(right,head,12.,Color("#d8e2cc"),HORIZONTAL_ALIGNMENT_RIGHT)
	for i:int in rows.size():
		var row:Dictionary=rows[i];var r:=Rect2(4.+(i%ncols)*(tile_w+2.),3.+head_h+1.+floori(float(i)/ncols)*(tile_h+1.),tile_w,tile_h)
		draw_rect(_r(r),Color("#29372d"));var tex:Texture2D=row.texture;var crop:Rect2=row.crop
		var src:Vector2=crop.size if crop.has_area() else tex.get_size();var f:=icon_px/maxf(src.x,src.y);var sz:=src*f
		var dest:=Rect2(Vector2(r.position.x+2.+(icon_px-sz.x)*.5,r.position.y+(r.size.y-sz.y)*.5),sz)
		if crop.has_area():draw_texture_rect_region(tex,_r(dest),crop)
		else:draw_texture_rect(tex,_r(dest),false)
		_txt(row.label,Rect2(r.position+Vector2(icon_px+4.,0.),Vector2(r.size.x-icon_px-6.,r.size.y-3.)),12.,Color("#ffe6b3"))
		if float(row.ratio)>=0.:
			var bar:=Rect2(r.position+Vector2(2.,r.size.y-3.),Vector2(r.size.x-4.,2.))
			draw_rect(_r(bar),Color("#0d1c16"));bar.size.x*=float(row.ratio)
			if bar.size.x>0.:draw_rect(_r(bar),Color("#a5c184"))
	for i:int in footer.size():
		_txt(footer[i],Rect2(4.,foot_y+i*fh(footer_px),dims.x-8.,fh(footer_px)),footer_px,Color("#e0d6c2"))
func proof()->Dictionary:
	return {"active":visible,"mode":visible_mode,"rows":rows,"left":left,"right":right,"footer":footer,"size_css":str(dims),"mouse_ignored":mouse_filter==Control.MOUSE_FILTER_IGNORE,"focus_none":focus_mode==Control.FOCUS_NONE}
