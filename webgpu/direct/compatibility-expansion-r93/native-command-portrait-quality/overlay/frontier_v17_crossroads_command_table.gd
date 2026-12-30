extends Control
## Product integration candidate for exact native-qualified Standard and
## Timber controller families only; actual broader qualification pending.
const REVIEW_CANDIDATE:=true
const PRODUCT="res://frontier_v15_civic_crossroads_product_landscape_view.gd"
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Planner=preload("res://frontier_v17_crossroads_console_geometry_proposal.gd")
const Blueprint=preload("res://frontier_v10_regional_blueprint_card.gd")
const Folio=preload("res://frontier_v10_regional_command_folio.gd")
const Atlas=preload("res://ui/folios/command-folio-atlas.png")
const Console=preload("res://frontier_v9_pocket_tactical_console.gd")
const INK:=Color("#19231d")
const CELL:=Color("#243228")
const BRONZE:=Color("#8f7950")
const IVORY:=Color("#f4e6c8")
const MUTED:=Color("#c5cdc2")
const AMBER:=Color("#d3a660")
const DEFICIT:=Color("#f1a28a")
# R149 actual mixed central 428 x 99; shrink only the original mixed
# card/deck by four CSS pixels. Font, original authored face and fee
# rows are unchanged; actual original_fits remains required.
const MIXED_CARD_CSS:=92.
const MIXED_DECK_RECLAIM_CSS:=4.
var originals:Dictionary={}
var faces:Array[Dictionary]=[]
var fingerprint:Array=[]
var body:Font
var sc:=Vector2.ONE

static func active(v)->bool:
	if not REVIEW_CANDIDATE or v==null or v.get_script()==null or v.get_script().resource_path!=PRODUCT or not v._lab_scope():return false
	# Exact typed version authority, never old V1 or an untyped/fake bot.
	# live_view() is specifically paused-save authority, not gameplay.
	var ver:=Versions.version(v.bots)
	if ver not in [Versions.NEW,Versions.TIMBER] or not v.enable_bots or v.seat!=0 or not Versions.controller(v.sim,v.bots):return false
	return not v.title_active and not v.staff_overview and not v.orientation_suspended and not v.transition_pending and not v.match_paused and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and v.sim.winner<0 and v.sim._live(0)

static func font_size_px(size:int,scale:Vector2)->int:
	return maxi(16,roundi(float(size)/scale.y))

static func measured(font:Font,t:String,px:int,scale:Vector2)->float:
	return font.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size_px(px,scale)).x*scale.x

static func line_height(font:Font,px:int,scale:Vector2)->float:
	return font.get_height(font_size_px(px,scale))*scale.y

static func original_only(v,b:Button)->bool:
	# Exact actual R146b mixed-page commands. They retain exact legacy
	# inline text, portrait, affordability, tooltip and button input.
	var i:int=v.grand_controls.buttons.find(b)
	return i>=0 and i<v.grand_controls.actions.size() and ((v.deck_category=="build" and str(v.grand_controls.actions[i]) in ["grand_house","grand_farm"]) or (v.deck_category=="train" and str(v.grand_controls.actions[i])=="grand_keep"))

static func descriptor(v,b:Button)->Dictionary:
	# Blueprint recognizes exact existing real Button identities and reads
	# actual model spec, bank/age/queue and real portrait. Some true Grand
	# paid actions intentionally lack a CommandPrice node in original UI.
	var d:Dictionary=Blueprint.describe(v,b)
	if d.is_empty() or not b.has_node("ArtPortrait"):return {}
	var price:=b.get_node_or_null("CommandPrice") as Control
	var fee:Array=[]
	for k:int in 3:
		if int(d.cost[k])<=0:continue
		if d.icons[k]==null:return {}
		fee.append({"icon":d.icons[k],"label":str(d.cost[k]),"short":d.shortages[k]})
	if fee.is_empty():return {}
	if is_instance_valid(price):
		if not price.visible:return {}
		var labels:Array=[]
		for group:Node in price.get_children():
			for child:Node in group.get_children():
				if child is Label and child.visible:labels.append(child.text)
		if labels!=fee.map(func(item):return item.label):return {}
	elif str(d.kind) not in ["siege_workshop","watchtower","armour"]:
		# Only these actual source-backed known Blueprint actions can have
		# an inline price instead of CommandPrice. Unknown paid cards HOLD.
		return {}
	# Missing separate price is accepted ONLY for exact observed real Blueprint
	# identities with their real original caption/reason. The new cost is
	# the independent actual model cost, never a guessed parsed price.
	if not is_instance_valid(price):
		var raw_title:String=str(d.title)
		var raw_status:String=str(d.status)
		if b.disabled and b.text!=raw_title+"\n"+raw_status:return {}
		if not b.disabled and b.text not in [raw_title,raw_title+"\n"+raw_status]:return {}
	var status:String=str(d.status)
	if not b.disabled and status in ["選地建造","訓練指令"]:status=""
	if b.disabled and status.is_empty():return {}
	var pic:Texture2D=d.portrait
	if pic==null:return {}
	var crop:=Rect2()
	var key:=pic.resource_path.get_file().get_basename()
	if pic.resource_path.get_base_dir()=="res://ui/portraits" and Folio.CROPS.has(key):crop=Folio.CROPS[key]
	return {"button":b,"title":str(d.title),"status":status,"fee":fee,"icon":pic,"crop":crop,"disabled":b.disabled,"hover":b.is_hovered(),"pressed":b.is_pressed(),"focus":b.has_focus(),"kind":d.kind}

static func fits(d:Dictionary,size:Vector2,scale:Vector2,font:Font)->bool:
	if d.is_empty() or font==null or size.x<112.-.01 or size.y<72.-.01:return false
	var art:=44. if size.y>=80. else 36.
	var room:=size.x-art-18.
	var title_px:=15 if size.y>=80. else 14
	var th:=line_height(font,title_px,scale)
	var sh:=line_height(font,12,scale) if not str(d.status).is_empty() else 0.
	# Fit actual rendered text against actual interior; absent status
	# occupies no height. Never reduce min font size or clip a true fee.
	if measured(font,d.title,title_px,scale)>room or measured(font,d.status,12,scale)>room:return false
	var title_end:=4.+th
	var text_end:=title_end if sh==0. else title_end+2.+sh
	# Draw starts at y+4; optional status starts y+6+title height.
	# The fee footer begins at y+h-23. All actual glyph line boxes must
	# end at least 1px before footer; the fee line must fit its real 22px box.
	if text_end>size.y-24. or line_height(font,12,scale)>22.:return false
	var total:=0.
	for item:Dictionary in d.fee:total+=11.+measured(font,item.label,12,scale)+5.
	return total<=size.x-12.

static func original_fits(b:Button,size:Vector2,scale:Vector2,font:Font)->bool:
	# Original visible face gets no simulated art/cost. It retains at
	# least 92 CSS height and wider card. Measure actual
	# live text against the existing authored picture/cost row margins.
	if size.y<MIXED_CARD_CSS-.01 or size.x<112.-.01 or font==null:return false
	var portrait:=b.get_node_or_null("ArtPortrait") as TextureRect
	var price:=b.get_node_or_null("CommandPrice") as Control
	var top:=34. if is_instance_valid(portrait) and portrait.visible and portrait.texture!=null else 3.
	if is_instance_valid(price) and price.visible:return false
	var bottom:=3.
	var lines:=b.text.split("\n",false)
	if lines.is_empty():return false
	for line:String in lines:
		if measured(font,line,13,scale)>size.x-8.:return false
	return float(lines.size())*line_height(font,13,scale)<=size.y-top-bottom
## Actual Godot Button intrinsic minimum still includes authored visual
## captions/margins even when the paid face is drawn by our overlay.
## The unchanged real Button is now only the hit surface for supported
## paid faces. Retain text, font, descendants and signals, but remove
## the decorative legacy content margins that are never drawn there.
const PREPARED_STYLE_META="r151_command_table_prepared_styles"
static var fit_observations:Dictionary={}
static func report_fit(data:Dictionary):
	var row:=JSON.stringify(data)
	var pin:=row.sha256_text()
	if fit_observations.has(pin) or fit_observations.size()>=160:return
	fit_observations[pin]=true
	print("R151_HITBOX_FIT ",row)
## R152 read-only full nested layout observations, same behavior as R151.
static func snapshot_control(c:Control,scale:Vector2)->Dictionary:
	return {"name":str(c.name),"class":c.get_class(),"visible":c.visible,"visible_tree":c.is_visible_in_tree(),"rect_css":str(Rect2(c.get_global_rect().position*scale,c.size*scale)),"custom_min_css":str(c.custom_minimum_size*scale),"intrinsic_min_css":str(c.get_minimum_size()*scale),"combined_min_css":str(c.get_combined_minimum_size()*scale),"flags":[c.size_flags_horizontal,c.size_flags_vertical],"top_level":c.is_set_as_top_level()}
static func snapshot(v,phase:String):
	if not REVIEW_CANDIDATE or not is_instance_valid(v.compact_action_grid) or v.console_plan.is_empty() or not v.console_plan.get("command_table_v3",false):return
	var scale:Vector2=v.console_plan.scale
	var grid:GridContainer=v.compact_action_grid
	var data:Array=[]
	for node:Node in grid.get_children():
		if not node is Control or not node.is_visible_in_tree():continue
		var c:=node as Control
		var row:=snapshot_control(c,scale)
		if c is Button:
			var button:=c as Button
			row.text=button.text
			row.font_size=button.get_theme_font_size("font_size")
			row.disabled=button.disabled
			var skins:Dictionary={}
			for k:String in ["normal","hover","pressed","disabled"]:
				var skin:StyleBox=c.get_theme_stylebox(k)
				skins[k]=[skin.get_content_margin(SIDE_LEFT)*scale.x,skin.get_content_margin(SIDE_TOP)*scale.y,skin.get_content_margin(SIDE_RIGHT)*scale.x,skin.get_content_margin(SIDE_BOTTOM)*scale.y]
			row.style_margins_css=skins
		data.append(row)
	var ancestors:Array=[]
	var current:Node=grid
	for i:int in 5:
		if not current is Control:break
		ancestors.append(snapshot_control(current as Control,scale))
		current=current.get_parent()
	report_fit({"phase":"layout_"+phase,"category":v.deck_category,"page":v.console_page,"planned_card_height_css":v.console_plan.get("card_height_css"),"columns":grid.columns,"grid_separation":[grid.get_theme_constant("h_separation")*scale.x,grid.get_theme_constant("v_separation")*scale.y],"children":data,"ancestors":ancestors})
static func restore_prepared_hitbox(b:Button):
	if not is_instance_valid(b) or not b.has_meta(PREPARED_STYLE_META):return
	var original:Dictionary=b.get_meta(PREPARED_STYLE_META)
	b.remove_meta(PREPARED_STYLE_META)
	for state:String in original:b.add_theme_stylebox_override(state,original[state])
static func restore_prepared_buttons(v):
	# A typed iterator assigns a potentially freed Godot instance before
	# restore_prepared_hitbox() can check it. Validate the raw Variant first.
	for raw:Variant in v.console_commands:
		if not is_instance_valid(raw) or not raw is Button:continue
		restore_prepared_hitbox(raw as Button)
static func prepare_overlay_hitbox(v,b:Button,dimensions:Vector2,scale:Vector2)->bool:
	if not REVIEW_CANDIDATE or not active(v) or v.command_table_hold or not v.console_plan.get("command_table_v3",false):return true
	var d:=descriptor(v,b)
	if d.is_empty():return true
	if b.has_meta(PREPARED_STYLE_META):return true
	var before:=b.get_minimum_size()*scale
	var original:Dictionary={}
	for state:String in ["normal","hover","pressed","disabled"]:
		var authored:StyleBox=b.get_theme_stylebox(state)
		if authored==null:return false
		original[state]=authored
	b.set_meta(PREPARED_STYLE_META,original)
	for state:String in original:
		var flat:=original[state].duplicate() as StyleBox
		flat.set_content_margin(SIDE_TOP,3./scale.y)
		flat.set_content_margin(SIDE_BOTTOM,3./scale.y)
		b.add_theme_stylebox_override(state,flat)
	var after:=b.get_minimum_size()*scale
	var cap:=dimensions*scale
	report_fit({"phase":"prepare","category":v.deck_category,"node":str(b.name),"text":b.text,"before_intrinsic_css":[before.x,before.y],"after_intrinsic_css":[after.x,after.y],"planned_css":[cap.x,cap.y],"font_size":b.get_theme_font_size("font_size"),"disabled":b.disabled})
	if after.x>cap.x+.01 or after.y>cap.y+.01:
		restore_prepared_hitbox(b)
		return false
	return true

## Explicit final requested grid geometry, after the authoritative
## landscape skin and after actual deferred minimum-size recomputation.
## Never coerce a Control below its real combined minimum; no clipping.
static func planned_grid_rect(v)->Rect2:
	var rail:Rect2=v.console_plan.deck
	var scale:Vector2=v.console_plan.scale
	return Rect2(Vector2(4.,50.)/scale,Vector2(rail.size.x-8./scale.x,float(v.console_plan.card_height_css)/scale.y))
static func settle_requested_grid(v)->bool:
	if not is_instance_valid(v.compact_action_grid):return false
	var grid:GridContainer=v.compact_action_grid
	var scale:Vector2=v.console_plan.scale
	var requested:=planned_grid_rect(v)
	var minimum:=grid.get_combined_minimum_size()
	var fit:=minimum.x<=requested.size.x+.01/scale.x and minimum.y<=requested.size.y+.01/scale.y
	report_fit({"phase":"settle_requested_grid","category":v.deck_category,"page":v.console_page,"requested_css":str(Rect2(requested.position*scale,requested.size*scale)),"actual_css":str(Rect2(grid.position*scale,grid.size*scale)),"combined_min_css":[minimum.x*scale.x,minimum.y*scale.y],"fit":fit})
	if not fit:return false
	Console.place(grid,requested)
	return true
static func css_rect(r:Rect2i,safe:Rect2,scale:Vector2)->Rect2:
	return Rect2(safe.position+Vector2(r.position)/scale,Vector2(r.size)/scale)

static func plan(v,baseline:Dictionary)->Dictionary:
	if baseline.is_empty() or not active(v) or v.command_table_hold or not baseline.get("battle_console_v2",false):return baseline
	var safe:Rect2=baseline.safe
	var scale:Vector2=baseline.scale
	if scale.x<=0. or scale.y<=0. or v.locale.body==null:return baseline
	var current:Array[Button]=[]
	for b:Button in v.console_commands:
		if is_instance_valid(b) and b.visible:current.append(b)
	var expanded:bool=v.compact_action_grid.visible
	var cap:=3 if safe.size.x*scale.x>=740. else 2
	var physical:=Rect2i(Vector2i.ZERO,Vector2i(floori(safe.size.x*scale.x),floori(safe.size.y*scale.y)))
	var p:=Planner.layout_css(physical,expanded,current.size()>cap,current.size())
	if p.is_empty():return baseline
	# Validate every real visible command, including parked off-page buttons,
	# before shrinking. Any unsupported/overflow card retains exact old layout.
	var mixed:=false
	var at_least_one:=false
	if expanded:
		if current.is_empty() or v.deck_category not in ["build","train"]:return baseline
		for b:Button in current:
			var d:=descriptor(v,b)
			if d.is_empty():
				if not original_only(v,b):return baseline
				mixed=true
			else:at_least_one=true
		if not at_least_one:return baseline
		for b:Button in current:
			var d:=descriptor(v,b)
			var size:=Vector2(p.cards[0].size)
			if mixed:size.y=MIXED_CARD_CSS
			if d.is_empty():
				if not original_fits(b,size,scale,v.locale.body):return baseline
			elif not fits(d,size,scale,v.locale.body):return baseline
	var out:=baseline.duplicate(true)
	for k:String in ["header","map","info","deck","central"]:
		out[k]=css_rect(p[k],safe,scale)
	var slots:Array=[]
	for r:Rect2i in p.header_slots:slots.append(css_rect(r,safe,scale))
	out.slots=slots
	out.cards=cap
	out.card_height_css=MIXED_CARD_CSS if mixed else float(p.cards[0].size.y)
	if mixed:
		# Reclaim exactly four CSS pixels from the old 96px mixed row.
		# Keep deck bottom fixed; preserve all original live Buttons and
		# their font/picture, while validating the 92px fit above and again
		# at settled actual geometry. Do not relax the 100px central gate.
		var deck:Rect2=out.deck
		var shift:=MIXED_DECK_RECLAIM_CSS/scale.y
		deck.position.y=baseline.deck.position.y+shift
		deck.size.y=baseline.deck.size.y-shift
		out.deck=deck
		# The old central lower boundary is permitted to follow at most the
		# exact real deck displacement. Still clip to the new planner's
		# already-safe central rectangle and at least 4 CSS from the actual
		# mixed deck. Never expand the old horizontal bounds.
		var old_clear:Rect2=baseline.central
		var lower:=minf(old_clear.end.y+shift,deck.position.y-4./scale.y)
		if lower<=old_clear.position.y:return baseline
		old_clear.size.y=lower-old_clear.position.y
		out.central=out.central.intersection(old_clear)
		if out.central.size.x*scale.x<180. or out.central.size.y*scale.y<100.:return baseline
	out.command_table_mixed=mixed
	out.command_table_v3=true
	return out

func _ready():
	mouse_filter=Control.MOUSE_FILTER_IGNORE;focus_mode=Control.FOCUS_NONE;z_index=6;hide()

func restore():
	for b:Variant in originals.keys():
		if is_instance_valid(b):
			b.modulate=originals[b]
			restore_prepared_hitbox(b)
	originals.clear();faces.clear();fingerprint.clear();hide()

func _exit_tree():restore()

func apply(v)->bool:
	if not active(v) or not v.console_active or not v.console_plan.get("command_table_v3",false) or not is_instance_valid(v.compact_action_grid) or not v.compact_action_grid.visible:
		restore();return false
	snapshot(v,"settled_before_gate")
	var grid:Control=v.compact_action_grid
	var origin:=grid.get_global_rect().position
	sc=v.console_plan.scale;body=v.locale.body
	var next:Array[Dictionary]=[]
	var wanted:Dictionary={}
	for b:Button in v.console_commands:
		if not is_instance_valid(b) or b.get_parent()!=grid or not b.is_visible_in_tree():continue
		var d:=descriptor(v,b)
		var r:=b.get_global_rect()
		var px:=r.size*sc
		# Enforce actual logical safe/deck rect on every unchanged real card,
		# including mixed originals and paid overlays, before hiding any face.
		var safe:Rect2=v.console_plan.safe
		var rail:Rect2=v.console_plan.deck
		var centre:Rect2=v.console_plan.central
		var safe_ok:=safe.encloses(r) and rail.encloses(r) and not centre.intersects(r)
		report_fit({"phase":"settled","category":v.deck_category,"page":v.console_page,"node":str(b.name),"text":b.text,"actual_css":str(Rect2(r.position*sc,r.size*sc)),"safe_css":str(Rect2(safe.position*sc,safe.size*sc)),"deck_css":str(Rect2(rail.position*sc,rail.size*sc)),"central_css":str(Rect2(centre.position*sc,centre.size*sc)),"safe_deck_clear":safe_ok,"paid_face":not d.is_empty()})
		if not safe_ok:
			restore()
			return false
		if d.is_empty():
			if not v.console_plan.get("command_table_mixed",false) or not original_only(v,b) or not original_fits(b,px,sc,body):restore();return false
			# No synthetic face or hidden Button for unsupported actual
			# grand house/farm/return. Keep original full live face.
			continue
		if not fits(d,px,sc,body):restore();return false
		d.rect=Rect2((r.position-origin)*sc,px)
		next.append(d);wanted[b]=true
	if next.is_empty():
		restore()
		return v.console_plan.get("command_table_mixed",false)
	for b:Variant in originals.keys():
		if not wanted.has(b):
			if is_instance_valid(b):
				b.modulate=originals[b]
				restore_prepared_hitbox(b)
			originals.erase(b)
	for b:Variant in wanted:
		if not originals.has(b):originals[b]=b.modulate
		var tint:Color=originals[b];tint.a=0.;b.modulate=tint
	set_as_top_level(true);global_position=origin;size=grid.size
	var key:Array=[sc,body.get_instance_id(),next]
	if fingerprint==key and visible:return true
	faces=next;fingerprint=key;show();queue_redraw();return true

func text_at(t:String,r:Rect2,px:int,color:Color):
	if t.is_empty():return
	var fs:=font_size_px(px,sc)
	var y:float=r.position.y+(r.size.y-line_height(body,px,sc))*.5+body.get_ascent(fs)*sc.y
	draw_string(body,Vector2(r.position.x/sc.x,y/sc.y),t,HORIZONTAL_ALIGNMENT_LEFT,r.size.x/sc.x,fs,color)

func _draw():
	if faces.is_empty() or body==null:return
	for d:Dictionary in faces:
		var r:Rect2=d.rect
		var color:=INK if d.disabled else CELL
		if d.pressed:color=Color("#665331")
		elif d.hover and not d.disabled:color=Color("#354a38")
		var border:=AMBER if d.focus or d.pressed else BRONZE
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/sc)
		draw_rect(r,color)
		draw_rect(r,border,false,1.)
		var footer:=Rect2(r.position+Vector2(1.,r.size.y-23.),Vector2(r.size.x-2.,22.))
		draw_rect(footer,Color("#111b16"))
		var span:=44. if r.size.y>=80. else 36.
		var art:=Rect2(r.position+Vector2(6.,6.),Vector2(span,span))
		var tex:Texture2D=d.icon
		var crop:Rect2=d.crop
		var src:=crop.size if crop.has_area() else tex.get_size()
		var scale_art:=span/maxf(src.x,src.y)
		var size_art:=src*scale_art
		var dest:=Rect2(art.get_center()-size_art*.5,size_art)
		if crop.has_area():draw_texture_rect_region(Atlas,dest,crop)
		else:draw_texture_rect(tex,dest,false)
		var fee_total:=0.
		for fee:Dictionary in d.fee:fee_total+=11.+measured(body,fee.label,12,sc)+5.
		var left:=r.position.x+(r.size.x-fee_total)*.5
		for fee:Dictionary in d.fee:
			var ink:=DEFICIT if fee.short else IVORY
			draw_texture_rect(fee.icon,Rect2(left,footer.position.y+5.,10.,12.),false,ink)
			left+=11.;var width:=measured(body,fee.label,12,sc)
			draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
			text_at(fee.label,Rect2(left,footer.position.y,width+1.,22.),12,ink)
			draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/sc)
			if fee.short:draw_line(Vector2(left,footer.end.y-3.),Vector2(left+width,footer.end.y-3.),ink,1.)
			left+=width+5.
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
		var tx:=art.end.x+6.
		var tw:=r.end.x-tx-6.
		var tp:=15 if r.size.y>=80. else 14
		var th:=line_height(body,tp,sc)
		var sh:=line_height(body,12,sc)
		text_at(d.title,Rect2(tx,r.position.y+4.,tw,th),tp,IVORY)
		if not str(d.status).is_empty():text_at(d.status,Rect2(tx,r.position.y+6.+th,tw,sh),12,DEFICIT if d.disabled else MUTED)
