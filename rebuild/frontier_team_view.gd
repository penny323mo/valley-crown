extends Node3D
## Dedicated local research scene. No save, networking, or Realm/menu integration.
const MatchModel=preload("res://frontier_team_match.gd")
const TeamAI=preload("res://frontier_team_ai.gd")
const Stronghold=preload("res://frontier_stronghold.gd")
const Settlement=preload("res://frontier_settlement.gd")
const Units=preload("res://frontier_units.gd")
const Locale=preload("res://frontier_locale.gd")
const Flora=preload("res://frontier_flora.gd")
const Woodland=preload("res://frontier_team_woodland.gd")
const TacticalMap=preload("res://frontier_team_minimap.gd")
const Landmark=preload("res://frontier_team_landmark.gd")
const SelectionGesture=preload("res://frontier_team_selection.gd")
const StockArt=preload("res://frontier_team_stock_art.gd")
const Terrain=preload("res://frontier_team_terrain.gd")
const ExpansionHint=preload("res://frontier_team_expansion_hint.gd")
const CELL=0.85
# In logical viewport pixels. Near a visible production model a direct
# touch still means the actor, but its forgiving halo must not mask the roof.
const DIRECT_ACTOR_RADIUS_MAX:=8.0
const INK=Color("#181f1d")
const TEAMS=[Color("#71a8bb"),Color("#ca7266")]

var sim=MatchModel.new()
var bots:RefCounted
var enable_bots=true
var focus=Vector3.ZERO
var touch=SelectionGesture.new()
var selected_group:Array[int]=[]
var selection_box:Panel
var selected=-1
var selected_facility:=-1
var production_marker:MeshInstance3D
var rally_marker:MeshInstance3D
var rally_arm:Button
var rally_clear:Button
var ordinary_build_buttons:Array[Button]=[]
var command_prices:Dictionary={}
var price_symbols:Dictionary={}
var rally_mode:=false
var seat=0
var pending=""
var clock_remainder=0.0
var status=""
var units={}
var facilities={}
var flags={}
var resource_views={}
var keep_views={}
var flag_pieces={}
var landmarks=Landmark.new()
var map_panel:Control
var map_pixels:=PackedInt32Array()
var seen_flags={}
var seen_stocks={}
var seen_sites={}
var seen_keeps={}
var staff_overview=false
var sight_now:=PackedByteArray()
var sight_then:=PackedByteArray()
var sight_sources:Array=[]
var sight_texture:ImageTexture
var terrain_art
var camera:Camera3D
var yard_nodes:Array[MeshInstance3D]=[]
var expansion_guide=ExpansionHint.new()
var expansion_marker:MeshInstance3D
var expansion_key:Array=[]
var expansion_show:=false
var status_label:Label
var hint_label:Label
var selection_summary:Label
var end_card:Panel
var end_title:Label
var end_detail:Label
var rematch_button:Button
var end_announced:=false
var world:Node3D
var settlement=Settlement.new()
var flora=Flora.new()
var woodland=Woodland.new()
var locale=Locale.new()
var material_cache={}

func _ready():
	var count=6 if "--six" in OS.get_cmdline_user_args() else 4
	open_map(count)

func open_map(count:int)->bool:
	if not sim.setup(count):return false
	if is_instance_valid(world):
		remove_child(world)
		world.queue_free()
	for level in get_children():
		if level is CanvasLayer:
			remove_child(level)
			level.queue_free()
	world=Node3D.new()
	add_child(world)
	units.clear()
	facilities.clear()
	flags.clear()
	resource_views.clear()
	keep_views.clear()
	flag_pieces.clear()
	seen_flags.clear()
	seen_stocks.clear()
	seen_sites.clear()
	seen_keeps.clear()
	staff_overview=false
	sight_sources.clear()
	sight_now.resize(sim.map.width*sim.map.width)
	sight_now.fill(0)
	sight_then=sight_now.duplicate()
	sight_texture=ImageTexture.create_from_image(Image.create_from_data(sim.map.width,sim.map.width,false,Image.FORMAT_R8,sight_now))
	touch.reset()
	selected_group.clear()
	yard_nodes.clear()
	command_prices.clear()
	expansion_key.clear()
	expansion_show=false
	pending=""
	rally_mode=false
	ordinary_build_buttons.clear()
	selected=-1
	selected_facility=-1
	seat=0
	sim.enable_home_food_handoff(seat)
	bots=TeamAI.new(sim,seat,1) if enable_bots else null
	clock_remainder=0.0
	end_announced=false
	status="點單位選取，再點地面移動；選村民可採集或建造。"
	var environment=WorldEnvironment.new()
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=INK
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#bcb8a6")
	env.ambient_light_energy=0.64
	environment.environment=env
	world.add_child(environment)
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-55,-33,0)
	sun.light_energy=1.03
	sun.shadow_enabled=true
	world.add_child(sun)
	camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=31.0
	camera.far=360.0
	world.add_child(camera)
	var initial:Vector2i=sim.players[seat].entry
	focus=where(initial)
	pan(Vector3.ZERO)
	flora.load_assets()
	draw_ground()
	for player in sim.players:
		var base=Node3D.new()
		world.add_child(base)
		base.position=where(player.keep)
		base.scale=Vector3.ONE*1.18
		base.rotation.y=atan2(float(player.entry.x-player.keep.x),float(player.entry.y-player.keep.y))
		Stronghold.new().attach_team_gatecourt(base,TEAMS[player.team])
		var label=Label3D.new()
		label.text="%s %d" % ["石衛" if player.team==0 else "灰原",player.seat+1]
		label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
		label.font=locale.body
		label.font_size=40
		label.pixel_size=0.019
		label.position.y=3.25
		base.add_child(label)
		keep_views[player.seat]=base
	var stock_art:=StockArt.new()
	var grove_material:ShaderMaterial=terrain_art._material(false,true)
	for pile in sim.stock:
		var p=where(pile.pos)
		var first=world.get_child_count()
		if pile.source>=0:
			var marker:=Node3D.new()
			world.add_child(marker)
			marker.position=p
			if pile.kind==1:
				woodland.mount(marker,Vector3.ZERO,grove_material,hash(pile.pos))
				marker.scale=Vector3.ONE*0.40
			else:
				marker.add_child(stock_art.make(pile.kind,pile.id%3,Vector3.ZERO))
			marker.visible=false
		else:
			match int(pile.kind):
				0:
					world.add_child(stock_art.make(0,pile.id%3,p))
				1:
					woodland.mount(world,p,grove_material,hash(pile.pos))
				2:
					world.add_child(stock_art.make(2,pile.id%3,p))
		resource_views[pile.id]=world.get_children().slice(first)
	for i in sim.outposts.size():
		var p=where(sim.outposts[i].pos)
		var marker:=landmarks.create(i==0,Vector2(p.x,p.z).normalized())
		world.add_child(marker)
		marker.position=p
		flags[i]=marker
		flag_pieces[i]=[marker]
	for pad in sim.map.seats[seat].yards:
		yard_nodes.append(draw_yard_hint(where(pad)))
	expansion_marker=draw_yard_hint(where(expansion_guide.anchor(sim,seat)),1.40)
	expansion_marker.name="SuggestedFifthBarracks"
	expansion_marker.visible=false
	production_marker=draw_yard_hint(Vector3.ZERO,1.95)
	production_marker.name="SelectedProductionFacility"
	production_marker.hide()
	rally_marker=draw_yard_hint(Vector3.ZERO,.64)
	rally_marker.name="CurrentRallyPoint"
	var rally_ink:StandardMaterial3D=rally_marker.material_override
	rally_ink.albedo_color=Color("#a9e1c7")
	rally_marker.hide()
	make_ui()
	refresh(0.0)
	return true

func where(cell:Vector2i)->Vector3:
	var p:Vector2=sim.map.world_position(cell,CELL)
	return Vector3(p.x,0.0,p.y)

func cell_at(p:Vector3)->Vector2i:
	var y:float=p.z/CELL/(sqrt(3.0)*0.5) if sim.map.hex else p.z/CELL
	var x:float=p.x/CELL-0.5*y if sim.map.hex else p.x/CELL
	var center=Vector2i(roundi(x),roundi(y))
	var best=center
	var distance=INF
	for q in sim.map.area(center,1):
		var d=where(q).distance_squared_to(p)
		if d<distance:
			distance=d
			best=q
	return best

func color_mat(color:Color)->StandardMaterial3D:
	if not material_cache.has(color):
		var mat=StandardMaterial3D.new()
		mat.albedo_color=color
		mat.roughness=0.93
		material_cache[color]=mat
	return material_cache[color]

func mesh_at(p:Vector3,mesh:Mesh,tint:Color)->MeshInstance3D:
	var view=MeshInstance3D.new()
	view.mesh=mesh
	view.material_override=color_mat(tint)
	view.position=p
	world.add_child(view)
	return view

func box(p:Vector3,size:Vector3,tint:Color)->MeshInstance3D:
	var mesh=BoxMesh.new()
	mesh.size=size
	return mesh_at(p,mesh,tint)

func sphere(p:Vector3,size:Vector3,tint:Color)->MeshInstance3D:
	var mesh=SphereMesh.new()
	mesh.radial_segments=8
	mesh.rings=4
	var thing=mesh_at(p,mesh,tint)
	thing.scale=size
	return thing

## Optional suggested plots, not world blockers and not a filled footprint.
func draw_yard_hint(at:Vector3,edge:=1.67)->MeshInstance3D:
	var mesh:=SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	const WIDTH:=0.095
	const LEG:=0.59
	# Four thin brackets leave the floor, grass and workers readable underneath.
	for sx in [-1.0,1.0]:
		for sz in [-1.0,1.0]:
			var x:float=sx*edge
			var z:float=sz*edge
			yard_stroke(mesh,Vector2(x,z),Vector2(x-sx*LEG,z-sz*WIDTH))
			yard_stroke(mesh,Vector2(x,z-sz*WIDTH),Vector2(x-sx*WIDTH,z-sz*LEG))
	var marker=mesh_at(at+Vector3.UP*0.045,mesh.commit(),Color("#c9a565"))
	var ink:=StandardMaterial3D.new()
	ink.albedo_color=Color("#c9a565")
	ink.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.cull_mode=BaseMaterial3D.CULL_DISABLED
	marker.material_override=ink
	marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return marker

func yard_stroke(mesh:SurfaceTool,a:Vector2,b:Vector2):
	var p:=Vector3(a.x,0,a.y)
	var q:=Vector3(b.x,0,a.y)
	var r:=Vector3(b.x,0,b.y)
	var s:=Vector3(a.x,0,b.y)
	for v in [p,q,r,p,r,s]:mesh.add_vertex(v)

func draw_ground():
	terrain_art=Terrain.new()
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture))

func panel_skin(fill:Color,edge:Color)->StyleBoxFlat:
	var skin=StyleBoxFlat.new()
	skin.bg_color=fill
	skin.border_color=edge
	skin.set_border_width_all(1)
	skin.set_corner_radius_all(7)
	skin.content_margin_left=12.0
	skin.content_margin_right=12.0
	skin.content_margin_top=5.0
	skin.content_margin_bottom=5.0
	return skin

func order_button(title:String,action:String,icon_path:String="")->Button:
	var button=Button.new()
	button.text=title
	locale.button(button)
	button.custom_minimum_size=Vector2(91,60)
	button.add_theme_font_size_override("font_size",19)
	button.add_theme_color_override("font_color",Color("#ebdebd"))
	button.add_theme_color_override("font_hover_color",Color("#fff4ce"))
	button.add_theme_stylebox_override("normal",panel_skin(Color("#262d29"),Color("#6b6a4a")))
	button.add_theme_stylebox_override("hover",panel_skin(Color("#39473e"),Color("#b6a66b")))
	button.add_theme_stylebox_override("pressed",panel_skin(Color("#455853"),Color("#c4b379")))
	if not icon_path.is_empty():
		button.icon=load(icon_path)
		button.add_theme_constant_override("icon_max_width",24)
		button.expand_icon=true
	if MatchModel.BUILD.has(action) or MatchModel.UNIT.has(action):
		bind_command_price(button,action)
	button.pressed.connect(command.bind(action))
	return button

# Label-only second row inside the existing command hit boxes. Cost is
# derived from the same command tables as payment, never used to gate input.
func bind_command_price(button:Button,action:String):
	var cost:Array=MatchModel.BUILD[action].cost if MatchModel.BUILD.has(action) else MatchModel.UNIT[action].cost
	for state in ["normal","hover","pressed"]:
		var skin:StyleBoxFlat=button.get_theme_stylebox(state).duplicate()
		skin.content_margin_bottom=22.0
		button.add_theme_stylebox_override(state,skin)
	var row:=HBoxContainer.new()
	row.name="CommandPrice"
	row.mouse_filter=Control.MOUSE_FILTER_IGNORE
	row.alignment=BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation",2)
	button.add_child(row)
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	row.offset_left=2.0
	row.offset_right=-2.0
	row.offset_top=-23.0
	row.offset_bottom=-3.0
	var items:Array[Dictionary]=[]
	for k in cost.size():
		if cost[k]<=0:continue
		var group:=HBoxContainer.new()
		group.mouse_filter=Control.MOUSE_FILTER_IGNORE
		group.add_theme_constant_override("separation",0)
		row.add_child(group)
		var symbol:=TextureRect.new()
		symbol.custom_minimum_size=Vector2(11.0,13.0)
		symbol.mouse_filter=Control.MOUSE_FILTER_IGNORE
		symbol.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		symbol.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		symbol.texture=command_resource_symbol(k)
		group.add_child(symbol)
		var count:=Label.new()
		locale.label(count)
		count.mouse_filter=Control.MOUSE_FILTER_IGNORE
		count.text=str(cost[k])
		count.add_theme_font_size_override("font_size",15)
		group.add_child(count)
		var deficit:=ColorRect.new()
		deficit.mouse_filter=Control.MOUSE_FILTER_IGNORE
		deficit.color=Color.WHITE
		count.add_child(deficit)
		deficit.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		deficit.offset_top=-2.5
		deficit.offset_bottom=-1.0
		deficit.hide()
		items.append({"index":k,"cost":int(cost[k]),"node":group,"mark":deficit,"label":count})
	command_prices[action]={"row":row,"items":items}
	button.tooltip_text="  ".join(Array(items).map(func(item):return "%s %d" % [["糧食","木材","鐵礦"][item.index],item.cost]))

func command_resource_symbol(kind:int)->ImageTexture:
	if price_symbols.has(kind):return price_symbols[kind]
	var paths:=["M6 11V5M6 7C2 7 1 3 1 2C4 2 6 4 6 7M6 8C6 5 8 3 11 3C11 6 9 8 6 8",
		"M2 8L8 2L11 5L5 11Z M2 8L5 11M3 8L4 9",
		"M1 7L4 3H9L11 7L9 10H3Z M4 3L5 7H11"]
	var im:=Image.new()
	if im.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12"><path d="%s" fill="none" stroke="#ffffff" stroke-width="1.25" stroke-linejoin="round" stroke-linecap="round"/></svg>'%paths[kind])!=OK:return null
	var tex:=ImageTexture.create_from_image(im)
	price_symbols[kind]=tex
	return tex

func refresh_command_prices(bank:Array):
	for action in command_prices:
		var entry:Dictionary=command_prices[action]
		entry.row.visible=pending!=action
		for item in entry.items:
			var shortage:bool=bank[item.index]<item.cost
			var tone:=Color("#eda88d") if shortage else Color("#d4bf91")
			if item.mark.visible!=shortage:item.mark.visible=shortage
			if item.node.modulate!=tone:item.node.modulate=tone

func rally_icon(clear:bool)->ImageTexture:
	var image:=Image.new()
	var path:="M7 4v16 M7 5c4-4 6 3 12 0v8c-6 3-8-4-12 0 M5 20h5"
	if clear:path="M7 7l10 10 M17 7L7 17"
	image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="%s" fill="none" stroke="#eeddb8" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'%path)
	return ImageTexture.create_from_image(image)

func make_ui():
	var ui=CanvasLayer.new()
	add_child(ui)
	var root=Control.new()
	ui.add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var upper=PanelContainer.new()
	upper.name="TeamHeader"
	root.add_child(upper)
	upper.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	upper.offset_left=16.0;upper.offset_right=-16.0;upper.offset_top=10.0
	upper.add_theme_stylebox_override("panel",panel_skin(Color("#151f21ef"),Color("#a59264")))
	var header=HBoxContainer.new()
	header.add_theme_constant_override("separation",10)
	upper.add_child(header)
	var column=VBoxContainer.new()
	column.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	header.add_child(column)
	var title=Label.new()
	title.text="霧谷王旗 ／ 分隊遭遇戰"
	locale.label(title)
	title.add_theme_font_size_override("font_size",24)
	title.add_theme_color_override("font_color",Color("#ddca9c"))
	column.add_child(title)
	status_label=Label.new()
	locale.label(status_label)
	status_label.add_theme_font_size_override("font_size",19)
	status_label.add_theme_color_override("font_color",Color("#e5dac0"))
	column.add_child(status_label)
	var nav=HBoxContainer.new()
	nav.alignment=BoxContainer.ALIGNMENT_END
	nav.add_theme_constant_override("separation",6)
	header.add_child(nav)
	for pair in [["四人","four",4],["六人","six",6],["回主城","home",0]]:
		var button:=order_button(pair[0],pair[1])
		if pair[2]==sim.players.size():
			button.add_theme_stylebox_override("normal",panel_skin(Color("#475749"),Color("#c8b883")))
		nav.add_child(button)
	var lower=PanelContainer.new()
	lower.name="CommandDeck"
	root.add_child(lower)
	lower.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	lower.grow_vertical=Control.GROW_DIRECTION_BEGIN
	lower.offset_left=16.0;lower.offset_right=-16.0;lower.offset_bottom=-9.0
	lower.add_theme_stylebox_override("panel",panel_skin(Color("#151f21ef"),Color("#a59264")))
	var deck=HBoxContainer.new()
	deck.add_theme_constant_override("separation",7)
	lower.add_child(deck)
	var context:=VBoxContainer.new()
	context.name="SelectionContext"
	context.custom_minimum_size.x=160.0
	context.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	context.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	context.add_theme_constant_override("separation",2)
	deck.add_child(context)
	selection_summary=Label.new()
	selection_summary.name="SelectionSummary"
	locale.label(selection_summary)
	selection_summary.add_theme_font_size_override("font_size",22)
	selection_summary.add_theme_color_override("font_color",Color("#ffe1a1"))
	selection_summary.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	selection_summary.mouse_filter=Control.MOUSE_FILTER_IGNORE
	selection_summary.hide()
	context.add_child(selection_summary)
	hint_label=Label.new()
	locale.label(hint_label)
	hint_label.add_theme_font_size_override("font_size",18)
	hint_label.custom_minimum_size.x=160.0
	hint_label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	hint_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	hint_label.add_theme_color_override("font_color",Color("#d7ccb2"))
	context.add_child(hint_label)
	for row in [["兵營","barracks","barracks"],["馬廄","stable","stable"]]:
		var building:=order_button(row[0],row[1],"res://ui/%s.svg" % row[2])
		ordinary_build_buttons.append(building)
		deck.add_child(building)
	rally_arm=order_button("集結","rally_point")
	rally_clear=order_button("清除","rally_clear")
	rally_arm.icon=rally_icon(false)
	rally_clear.icon=rally_icon(true)
	for button in [rally_arm,rally_clear]:
		button.add_theme_constant_override("icon_max_width",22)
		button.expand_icon=true
	deck.add_child(rally_arm)
	deck.add_child(rally_clear)
	rally_arm.hide()
	rally_clear.hide()
	for row in [["長槍兵","spear","spearman"],["弓兵","bow","archer"],["騎兵","horse","cavalry"]]:
		deck.add_child(order_button(row[0],row[1],"res://ui/%s.svg" % row[2]))
	map_panel=TacticalMap.new()
	map_panel.name="TacticalMap"
	map_panel.caption_font=locale.body
	root.add_child(map_panel)
	map_panel.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	map_panel.offset_left=-206.0
	map_panel.offset_right=-16.0
	map_panel.offset_top=99.0
	map_panel.offset_bottom=243.0
	var extent:float=sim.map.radius*CELL
	var shape:=Vector2(1.0,0.8660254) if sim.map.hex else Vector2.ONE
	map_panel.set_frame(Rect2(-extent*shape,extent*shape*2.0))
	map_panel.destination_requested.connect(jump_map)
	map_pixels.resize(TacticalMap.RASTER*TacticalMap.RASTER)
	for k in map_pixels.size():
		@warning_ignore("integer_division")
		var uv:Vector2=(Vector2(k%TacticalMap.RASTER,k/TacticalMap.RASTER)+Vector2.ONE*0.5)/float(TacticalMap.RASTER)
		var ground:Vector2=map_panel.bounds.position+uv*map_panel.bounds.size
		var cell:=cell_at(Vector3(ground.x,0,ground.y))
		map_pixels[k]=sim.map.index(cell) if sim.map.distance(cell)<sim.map.radius else -1
	selection_box=Panel.new()
	selection_box.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var casing=StyleBoxFlat.new()
	casing.bg_color=Color(0.45,0.76,0.82,0.17)
	casing.border_color=Color(0.65,0.90,0.92,0.9)
	casing.set_border_width_all(1)
	selection_box.add_theme_stylebox_override("panel",casing)
	root.add_child(selection_box)
	selection_box.hide()
	make_end_card(root)
	announce_round("%d 人對局已開始" % sim.players.size(),"running")

func make_end_card(parent:Control):
	end_card=Panel.new()
	end_card.name="MatchResult"
	parent.add_child(end_card)
	end_card.set_anchors_preset(Control.PRESET_CENTER)
	end_card.offset_left=-240.0
	end_card.offset_right=240.0
	end_card.offset_top=-116.0
	end_card.offset_bottom=116.0
	end_card.add_theme_stylebox_override("panel",panel_skin(Color("#18272b"),Color("#d9b879")))
	end_title=Label.new()
	end_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	end_title.position=Vector2(0,24)
	end_title.size=Vector2(480,58)
	locale.label(end_title)
	end_title.add_theme_font_size_override("font_size",40)
	end_title.add_theme_color_override("font_color",Color("#ecca8a"))
	end_card.add_child(end_title)
	end_detail=Label.new()
	end_detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	end_detail.position=Vector2(0,89)
	end_detail.size=Vector2(480,44)
	locale.label(end_detail)
	end_detail.add_theme_font_size_override("font_size",19)
	end_detail.add_theme_color_override("font_color",Color("#e8dfc9"))
	end_card.add_child(end_detail)
	rematch_button=order_button("再戰","rematch")
	rematch_button.name="Rematch"
	end_card.add_child(rematch_button)
	rematch_button.position=Vector2(130,155)
	rematch_button.size=Vector2(220,60)
	end_card.hide()

func announce_round(message:String,phase:String):
	if not OS.has_feature("web"):return
	# The canvas cannot expose changing result text to a screen reader. Mirror
	# only the public label; there is no engine command or state-control API.
	var payload:=JSON.stringify([message,phase])
	JavaScriptBridge.eval("""(function(d){ const id='valley-team-status'; let n=document.getElementById(id);
	if(!n){n=document.createElement('div');n.id=id;n.setAttribute('role','status');n.setAttribute('aria-live','polite');
	n.lang='zh-Hant';n.style.cssText='position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);pointer-events:none';document.body.appendChild(n);}
	n.dataset.phase=d[1];n.textContent=d[0]; })("""+payload+");",true)

func refresh_result():
	if sim.winner<0 or end_announced:return
	end_announced=true
	end_title.text="石衛勝出" if sim.winner==0 else "灰原勝出"
	end_detail.text="守住過半旗點 120 秒" if sim.reason=="territory" else "攻陷敵方所有主城"
	end_card.show()
	announce_round("%s。%s" % [end_title.text,end_detail.text],"finished")

func command(action:String):
	if action!="rally_point":rally_mode=false
	match action:
		"rally_point":
			if not sim.can_edit_rally(seat,selected_facility):return
			rally_mode=not rally_mode
			status="點可見空地，設定新兵集合點。" if rally_mode else "取消設定集合點。"
		"rally_clear":
			if sim.clear_rally(seat,selected_facility):status="已清除集合點，新兵留喺門口。"
		"four","six":
			open_map(4 if action=="four" else 6)
		"rematch":
			if sim.winner>=0:open_map(sim.players.size())
		"home":
			focus=where(sim.players[seat].entry)
			pan(Vector3.ZERO)
		"barracks","stable":
			if pending==action:
				pending=""
				status="已取消建造，村民維持原本指令。"
			else:
				selected_facility=-1
				pending=action
				status="點可見空地建造；再撳同一掣可取消。"
		_:
			if selected_facility>=0 and MatchModel.UNIT.has(action):
				if selected_facility>=sim.sites.size() or not sim._can_order(seat):
					selected_facility=-1
					status="所選建築已唔能夠訓練。"
					return
				var target:Dictionary=sim.sites[selected_facility]
				if target.owner!=seat or not target.done or not visible_now(target.pos):
					selected_facility=-1
					status="所選建築唔喺視野內，請重新揀。"
					return
				if MatchModel.UNIT[action].facility!=target.kind:
					status="所選建築唔能夠訓練呢個兵種。"
				elif sim.train(seat,selected_facility,action):
					status="已排入所選%s訓練。" % facility_name(target.kind)
				else:
					status="所選%s未能訓練：檢查資源、人口或隊列。" % facility_name(target.kind)
				return
			for i in sim.sites.size():
				if sim.train(seat,i,action):
					status="已排入訓練。"
					return
			status="未能訓練：檢查建築、資源同人口。"

func pan(delta:Vector3):
	focus+=delta
	var bound:float=sim.map.radius*CELL
	focus.x=clampf(focus.x,-bound,bound)
	focus.z=clampf(focus.z,-bound,bound)
	camera.position=focus+Vector3(0,49,37)
	camera.look_at(focus)

func advance_one():
	sim.advance_ticks()
	if bots!=null:bots.update()

func _process(delta:float):
	clock_remainder+=minf(delta,0.25)
	while clock_remainder>=sim.DT:
		clock_remainder-=sim.DT
		advance_one()
	var move=Vector3(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),0,float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	if move!=Vector3.ZERO:pan(move.normalized()*camera.size*delta)
	refresh(delta)

func _unhandled_input(event:InputEvent):
	if event.device==InputEvent.DEVICE_ID_EMULATION:return
	if event is InputEventMouseButton and event.pressed:
		if event.button_index==MOUSE_BUTTON_LEFT:
			point(event.position)
		elif event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			camera.size=clampf(camera.size*(0.88 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.13),12.0,145.0)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		var shift:Vector2=-event.relative*camera.size/maxf(1.0,get_viewport().get_visible_rect().size.y)
		pan(Vector3(shift.x,0,shift.y*1.2))
	elif event is InputEventScreenTouch:
		if event.pressed:
			touch.begin(event.index,event.position)
			if touch.positions.size()>1:selection_box.hide()
		else:
			var result:Dictionary=touch.finish(event.index,event.position,pixel_scale(),event.canceled)
			selection_box.hide()
			if result.kind=="tap":point(result.at)
			elif result.kind=="box" and pending.is_empty():select_rectangle(result.rect)
	elif event is InputEventScreenDrag:
		var result:Dictionary=touch.drag(event.index,event.position,pixel_scale())
		if result.kind=="camera":
			selection_box.hide()
			camera.size=clampf(camera.size*result.scale,12.0,145.0)
			var shift:Vector2=-result.center_delta*camera.size/maxf(1.0,get_viewport().get_visible_rect().size.y)
			pan(Vector3(shift.x,0,shift.y*1.2))
		elif result.kind=="box_preview" and pending.is_empty():
			selection_box.position=result.rect.position
			selection_box.size=result.rect.size
			selection_box.show()

func pixel_scale()->float:
	var axes:Vector2=get_viewport().get_stretch_transform().get_scale()
	return minf(absf(axes.x),absf(axes.y))

func select_rectangle(rect:Rect2):
	rally_mode=false
	selected_facility=-1
	var projected:Array=[]
	for a in sim.people.values():
		if a.seat!=seat or not units.has(a.id):continue
		var model:Node3D=units[a.id]
		var pos:=model.position+Vector3.UP*0.52
		projected.append({"id":a.id,"seat":a.seat,"alive":a.hp>0.0,
			"visible":model.visible and not camera.is_position_behind(pos),"screen":camera.unproject_position(pos)})
	selected_group=SelectionGesture.pick(rect,seat,projected)
	selected=-1 if selected_group.is_empty() else selected_group[0]
	status="未揀中單位。" if selected<0 else "已選 %d 個單位。" % selected_group.size()

func picked_units()->Array:
	return selected_group if not selected_group.is_empty() else ([selected] if selected>=0 else [])

func group_attack(kind:String,target:int)->bool:
	var acted:=false
	for id in picked_units():
		if sim.attack(seat,id,kind,target):acted=true
	return acted

func formation_rank(kind:String)->int:
	match kind:
		"spear":return 0
		"horse":return 1
		"bow":return 2
		_:return 3

func group_move(cell:Vector2i)->bool:
	# An ordinary tap to open ground is still a move, not a stance or attack.
	# Preserve old single-unit orders exactly and keep loaded/building workers.
	var ids:Array=picked_units()
	if selected_group.size()<2:
		return not ids.is_empty() and sim.order_move(seat,ids[0],cell)
	var actors:Array=[]
	var origin:=Vector2.ZERO
	for id in ids:
		var a:Dictionary=sim.people.get(id,{})
		if a.is_empty() or a.hp<=0.0 or a.seat!=seat or a.cargo>0 or a.mode=="build":continue
		actors.append(a)
		origin+=sim.map.world_position(a.pos,1.0)
	if actors.is_empty():return false
	if actors.size()==1:return _ground_fallback(cell,actors[0].id,{})
	var anchor:Vector2=sim.map.world_position(cell,1.0)
	var heading:Vector2=anchor-origin/actors.size()
	if heading.length_squared()<0.01:heading=Vector2.RIGHT
	heading=heading.normalized()
	var across:=Vector2(-heading.y,heading.x)
	var near:Array=sim.map.area(cell,3).filter(func(p):return sim._free(p))
	near.sort_custom(func(a:Vector2i,b:Vector2i):
		var pa:Vector2=sim.map.world_position(a,1.0)
		var pb:Vector2=sim.map.world_position(b,1.0)
		var aa:=roundi(100.0*pa.distance_squared_to(anchor))
		var bb:=roundi(100.0*pb.distance_squared_to(anchor))
		return aa<bb or (aa==bb and (a.y<b.y or (a.y==b.y and a.x<b.x))))
	var slots:Array=near.slice(0,actors.size())
	slots.sort_custom(func(a:Vector2i,b:Vector2i):
		var pa:Vector2=sim.map.world_position(a,1.0)-anchor
		var pb:Vector2=sim.map.world_position(b,1.0)-anchor
		var fa:=roundi(100.0*pa.dot(heading))
		var fb:=roundi(100.0*pb.dot(heading))
		var la:=roundi(100.0*pa.dot(across))
		var lb:=roundi(100.0*pb.dot(across))
		return fa>fb or (fa==fb and (la<lb or (la==lb and (a.y<b.y or (a.y==b.y and a.x<b.x))))))
	actors.sort_custom(func(a:Dictionary,b:Dictionary):
		var ra:=formation_rank(a.kind)
		var rb:=formation_rank(b.kind)
		var la:=roundi(100.0*sim.map.world_position(a.pos,1.0).dot(across))
		var lb:=roundi(100.0*sim.map.world_position(b.pos,1.0).dot(across))
		return ra<rb or (ra==rb and (la<lb or (la==lb and a.id<b.id))))
	var used:Dictionary={}
	var failed:Array=[]
	var ordered:Array=[]
	for i in actors.size():
		var id:int=actors[i].id
		if i<slots.size() and sim.order_move(seat,id,slots[i]):
			used[slots[i]]=true
			ordered.append(id)
		else:failed.append(id)
	for id in failed:
		if _ground_fallback(cell,id,used,near):ordered.append(id)
	sim.pace_mixed_march(seat,ids,ordered)
	return not ordered.is_empty()

func _ground_fallback(cell:Vector2i,id:int,used:Dictionary,near:Array=[])->bool:
	var choices:Array=near if not near.is_empty() else sim.map.area(cell,3)
	if near.is_empty():
		choices.sort_custom(func(a:Vector2i,b:Vector2i):
			var aa:=a.distance_squared_to(cell)
			var bb:=b.distance_squared_to(cell)
			return aa<bb or (aa==bb and (a.y<b.y or (a.y==b.y and a.x<b.x))))
	for pos in choices:
		if used.has(pos) or not sim._free(pos):continue
		if sim.order_move(seat,id,pos):
			used[pos]=true
			return true
	return false

func try_resume_at(cell:Vector2i)->bool:
	if selected<0:return false
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if site.owner!=seat or site.done or sim.map.distance(cell-site.pos)>2:continue
		var incumbent:Dictionary=sim.people.get(site.builder,{})
		if not incumbent.is_empty() and incumbent.hp>0.0 and incumbent.mode=="build" and incumbent.job==i:continue
		for id in picked_units():
			if sim.resume_construction(seat,id,i):
				status="新村民接手未完工程，唔使再扣木材。"
				return true
	return false

func point(screen:Vector2):
	var start=camera.project_ray_origin(screen)
	var ray=camera.project_ray_normal(screen)
	if absf(ray.y)<0.0001:return
	var at=start-ray*start.y/ray.y
	var cell=cell_at(at)
	if rally_mode:
		if not sim.can_edit_rally(seat,selected_facility):
			rally_mode=false
			selected_facility=-1
			status="所選建築唔喺視野內，請重新揀。"
		elif visible_now(cell) and sim.set_rally(seat,selected_facility,cell):
			rally_mode=false
			status="已設集合點，新兵會自動行過去。"
		else:
			status="集合點要揀可見、行得到嘅空地。"
		return
	if not pending.is_empty():
		var pads:Array=sim.map.seats[seat].yards
		var suggested:=-1
		for i in pads.size():
			if sim.map.distance(cell-pads[i])>sim.map.yard_radius:continue
			suggested=i
			if try_build_selected(pending,i):
				pending=""
				status="村民交貨後會去建造，木材已扣除。" if sim.people[sim.sites[-1].builder].cargo>0 else "村民出發建造，木材已扣除。"
				return
			break
		# A blocked suggestion must not consume a legal off-center touch.
		# Exact-center taps retain the existing suggestion and move-aside hint.
		if (suggested<0 or cell!=pads[suggested]) and visible_now(cell):
			for id in picked_units():
				if sim.build_open(seat,id,pending,cell):
					pending=""
					status="村民交貨後會去建造，木材已扣除。" if sim.people[id].cargo>0 else "村民出發建造，木材已扣除。"
					return
		if suggested>=0 and cell==pads[suggested]:
			if suggested_pad_blocked_by_selected_builder(pending,suggested):
				# Exit placement mode so the next tap can be a normal move.
				# Keep the worker selected; the player explicitly retries the build.
				pending=""
				status="村民企咗喺地基內。點外圍空地移開，再揀建築。"
			else:
				status="未能建造：選村民，確認有木材同空地。"
		else:
			status="未能建造：揀可見空地，避開資源、地標同通道。"
		return
	if try_resume_at(cell):return
	var production_target:=facility_at(at,ray)
	var logical_pixels_per_m:=get_viewport().get_visible_rect().size.y/camera.size
	var direct_actor_radius:=clampf(logical_pixels_per_m*0.8,3.0,DIRECT_ACTOR_RADIUS_MAX)
	var closest=-1
	var best=22.0
	for a in sim.people.values():
		if a.hp<=0.0 or not units.has(a.id) or not units[a.id].visible:continue
		var pos:Vector3=units[a.id].position+Vector3.UP*0.52
		if camera.is_position_behind(pos):continue
		var d=camera.unproject_position(pos).distance_to(screen)
		if d<best:
			best=d
			closest=a.id
	if closest>=0:
		var a:Dictionary=sim.people[closest]
		if a.seat==seat and (production_target<0 or best<=direct_actor_radius):
			selected_facility=-1
			selected=closest
			selected_group.clear()
			status="已選取 %s #%d" % [unit_name(a.kind),closest]
			return
		if not sim.allied(seat,a.seat) and group_attack("unit",closest):
			status="部隊已出發迎敵。"
			return
	if selected<0:
		if select_facility(production_target):return
		if selected_facility>=0:
			selected_facility=-1
			status="已取消選取建築。"
		return
	var nearest:Dictionary={}
	var stock_distance:=3
	for pile in sim.stock:
		if pile.owner!=seat or pile.left<=0 or (pile.source>=0 and not visible_now(pile.pos)):continue
		var distance:int=sim.map.distance(cell-pile.pos)
		if distance<stock_distance:
			nearest=pile
			stock_distance=distance
	if not nearest.is_empty():
		var ordered:=false
		for id in picked_units():
			if sim.gather(seat,id,nearest.id):ordered=true
		if ordered:
			status="村民已出發採集%s。" % ["糧食","木材","鐵礦"][nearest.kind]
			return
	for i in sim.outposts.size():
		var outpost:Dictionary=sim.outposts[i]
		if not visible_now(outpost.pos):continue
		if sim.map.distance(cell-outpost.pos)>2 and screen.distance_to(camera.unproject_position(flags[i].position))>14.0:continue
		if sim.claim(seat,i):
			status="隊伍已佔領據點。"
			return
		if group_attack("outpost",i):
			status="部隊已出發攻打據點。"
			return
	for foe in sim.players:
		if visible_now(foe.keep) and sim.map.distance(cell-foe.keep)<=2 and group_attack("keep",foe.seat):
			status="部隊已出發攻打主城。"
			return
	# Don't consume an existing contextual resource/attack order if a
	# building's projected roof overlaps the same touch.
	if select_facility(production_target):return
	if group_move(cell):
		status="已落移動指令。"

func facility_name(kind:String)->String:
	return "兵營" if kind=="barracks" else "馬廄"

func facility_at(ground:Vector3,ray:Vector3)->int:
	# Check the footprint and the roof projection. Security still comes
	# from the same seat-owned, finished-site gate used by sim.train.
	var picked:=-1
	var best:=INF
	for i in sim.sites.size():
		var site:Dictionary=sim.sites[i]
		if site.owner!=seat or not site.done or not visible_now(site.pos):continue
		var at:Vector3=where(site.pos)
		var footprint_size:Vector2=sim.foundation_size(site.kind,site.get("legacy_pad",false))
		var roof:Vector3=ground+ray*(1.65/ray.y)
		var base_rect:=Rect2(Vector2(at.x,at.z)-footprint_size*0.5,footprint_size)
		var base2:=Vector2(ground.x,ground.z)
		var roof2:=Vector2(roof.x,roof.z)
		if not base_rect.has_point(base2) and not base_rect.has_point(roof2):continue
		var score:=minf(base2.distance_squared_to(base_rect.get_center()),roof2.distance_squared_to(base_rect.get_center()))
		if score<best:
			picked=i
			best=score
	return picked

func select_facility(picked:int)->bool:
	if picked<0:return false
	selected=-1
	selected_group.clear()
	selected_facility=picked
	var site:Dictionary=sim.sites[picked]
	status="已選%s，兵種會喺呢度訓練。" % facility_name(site.kind)
	return true

func suggested_pad_blocked_by_selected_builder(kind:String,pad:int)->bool:
	# Diagnostic only for a single selected builder standing in a suggested
	# footprint. Require every examined cell to be known now; the hint
	# must not distinguish a hidden-occupant denial from ordinary denial.
	var picked:=picked_units()
	if picked.size()!=1 or not MatchModel.BUILD.has(kind):return false
	var worker:int=picked[0]
	var actor:Dictionary=sim._actor(seat,worker,true)
	if actor.is_empty() or actor.mode!="idle" or actor.cargo!=0:return false
	var yards:Array=sim.map.seats[seat].yards
	if pad<0 or pad>=yards.size() or pad in sim.players[seat].pledges:return false
	var price:Array=MatchModel.BUILD[kind].cost
	var bank:Array=sim.bank(seat)
	if range(price.size()).any(func(i):return bank[i]<price[i]):return false
	var center:Vector2i=yards[pad]
	var footprint:Array=sim.site_footprint(kind,center,true)
	if not actor.pos in footprint:return false
	if not footprint.all(func(p):return sim._free(p) and visible_now(p)):return false
	for person in sim.people.values():
		if person.id!=worker and person.hp>0.0 and person.pos in footprint:return false
	var rim:Array=sim.site_contact(kind,center,true).filter(func(p):return visible_now(p) and sim._free(p))
	var route:Dictionary=sim._search(actor.pos,rim)
	return not route.is_empty() and route.cells.all(func(p):return visible_now(p))

func try_build_selected(kind:String,pad:int)->bool:
	for id in picked_units():
		if sim.build(seat,id,kind,pad):return true
	return false

func unit_name(kind:String)->String:
	return {"worker":"村民","spear":"長槍兵","bow":"弓兵","horse":"騎兵"}.get(kind,kind)

## Privileged screenshot framing, never exposed through a game button or command.
## Rendering override only: must not teach or mutate the player's knowledge.
func set_staff_overview(enabled:bool):
	staff_overview=enabled
	terrain_art.set_staff_overview(enabled)
	map_panel.visible=not enabled
	refresh(0.0)

func visible_now(p:Vector2i)->bool:
	return sim.map.distance(p)<sim.map.radius and sight_now[sim.map.index(p)]!=0

func refresh_sight():
	var sources:Array=[]
	for ally in sim.players:
		if ally.hp>0.0 and sim.allied(seat,ally.seat):
			sources.append([ally.entry,10])
			sources.append([ally.entry,-1,ally.seat])
	for actor in sim.people.values():
		if actor.hp>0.0 and sim.players[actor.seat].hp>0.0 and sim.allied(seat,actor.seat):
			sources.append([actor.pos,8])
	if sources==sight_sources:return
	sight_sources=sources
	sight_now.fill(0)
	for src in sources:
		if src[1]<0:
			for index in sim.home_sight_indices[src[2]]:
				sight_now[index]=255
			continue
		for p in sim.map.area(src[0],src[1]):
			if sim.map.distance(p)>=sim.map.radius:continue
			var i:int=sim.map.index(p)
			sight_now[i]=255
	var pixels:=sight_now.duplicate()
	for i in pixels.size():
		if sight_now[i]>0:sight_then[i]=128
		elif sight_then[i]>0:pixels[i]=128
	var sight_image:=Image.create_from_data(sim.map.width,sim.map.width,false,Image.FORMAT_R8,pixels)
	sight_texture.update(sight_image)
	terrain_art.update_soft_sight(sight_image)
	update_map_bitmap()

func jump_map(ground:Vector2):
	# Camera jumps cannot change selection, spawn anything or grant knowledge.
	focus=Vector3(ground.x,0,ground.y)
	pan(Vector3.ZERO)
	update_map_marks()

func update_map_bitmap():
	var rgb:=PackedByteArray()
	rgb.resize(map_pixels.size()*3)
	for k in map_pixels.size():
		var idx:=map_pixels[k]
		var tone:=0 if idx<0 else (2 if sight_now[idx]>0 else (1 if sight_then[idx]>0 else 0))
		rgb[k*3]=[16,43,78][tone]
		rgb[k*3+1]=[26,52,96][tone]
		rgb[k*3+2]=[27,45,66][tone]
	map_panel.set_bitmap(Image.create_from_data(TacticalMap.RASTER,TacticalMap.RASTER,false,Image.FORMAT_RGB8,rgb))

func map_point(p:Vector2i)->Vector2:
	return sim.map.world_position(p,CELL)

func build_map_marks()->Array:
	var items:Array=[]
	var resource_colors:=[Color("#b5ae69"),Color("#91ae76"),Color("#b39b83")]
	# The player already knows their starting resource plots. On unrevealed
	# terrain represent that knowledge on the map, not as floating world models.
	for pile in sim.stock:
		if pile.owner!=seat or pile.source>=0 or seen_stocks.get(pile.id,0)<=0:continue
		items.append({"kind":"stock","id":pile.id,"where":map_point(pile.pos),"tint":resource_colors[pile.kind]})
	for keep in sim.players:
		if seen_keeps.get(keep.seat,false):
			items.append({"kind":"keep","id":keep.seat,"where":map_point(keep.keep),"tint":TEAMS[keep.team],"home":keep.seat==seat})
	for id in seen_flags:
		var owner:int=seen_flags[id]
		items.append({"kind":"flag","id":id,"where":map_point(sim.outposts[id].pos),
			"tint":Color("#d1bf85") if owner<0 else TEAMS[sim.players[owner].team]})
	for a in sim.people.values():
		if a.hp>0 and (sim.allied(seat,a.seat) or visible_now(a.pos)):
			items.append({"kind":"unit","id":a.id,"where":map_point(a.pos),"tint":TEAMS[sim.players[a.seat].team]})
	return items

func update_map_marks():
	if staff_overview or not is_instance_valid(map_panel):return
	var window_size:=get_viewport().get_visible_rect().size
	var coverage:=Vector2(camera.size*window_size.aspect(),camera.size*1.27)
	map_panel.update_marks(build_map_marks(),Vector2(focus.x,focus.z),coverage)

func presented_scores()->Array:
	if staff_overview:return sim.team_flags()
	var counts=[0,0]
	for owner in seen_flags.values():
		if owner>=0:counts[sim.players[owner].team]+=1
	return counts

func refresh(delta:float):
	refresh_sight()
	for a in sim.people.values():
		var target=where(a.pos)
		# Separate occupants visually; simulation remains on its existing cell.
		if a.pos==sim.players[a.seat].entry:
			var angle=float(a.id%7)*TAU/7.0
			target+=Vector3(cos(angle),0,sin(angle))*0.72
		if not units.has(a.id):
			var team:int=sim.players[a.seat].team
			var look=Units.build("labor" if a.kind=="worker" else a.kind,team,world,"wardens" if team==0 else "riders")
			if look==null:look=sphere(target+Vector3.UP*0.44,Vector3(0.50,0.88,0.50),TEAMS[team])
			look.position=target
			units[a.id]=look
		var view:Node3D=units[a.id]
		view.visible=a.hp>0.0 and (sim.allied(seat,a.seat) or visible_now(a.pos))
		var shift=target-view.position
		if shift.length_squared()>0.0001 and delta>0.0:
			view.rotation.y=lerp_angle(view.rotation.y,atan2(shift.x,shift.z),minf(1.0,delta*13.0))
		view.position=view.position.lerp(target,1.0 if delta<=0.0 else minf(1.0,delta*14.0))
		var marker=view.get_node_or_null("Selection") as Node3D
		if marker!=null:marker.visible=a.id==selected or a.id in selected_group
		if a.kind=="worker":
			Units.update_labor(view,{"building_at_site":a.mode=="build" and a.cargo==0 and a.pos==a.goal,"carry":a.cargo,"phase":a.phase,"load":a.work,"kind":sim.stock[a.job].kind if a.mode=="gather" and a.job>=0 else 0},view.position)
		else:
			Units.update_troop(view,{"wait":a.cool},view.position)
	for k in sim.players.size():
		var hold:Dictionary=sim.players[k]
		if sim.allied(seat,k) or visible_now(hold.keep):seen_keeps[k]=hold.hp>0.0
		keep_views[k].visible=hold.hp>0.0 if staff_overview else seen_keeps.get(k,false)
	for i in sim.sites.size():
		var s:Dictionary=sim.sites[i]
		if sim.allied(seat,s.owner) or visible_now(s.pos):seen_sites[i]=s.done
		var known:bool=seen_sites.has(i)
		if not known and not staff_overview:
			if facilities.has(i):
				var hidden:Dictionary=facilities[i]
				hidden.foundation.visible=false
				if hidden.model!=null:hidden.model.visible=false
			continue
		if not facilities.has(i):
			var ground:Vector2=sim.foundation_size(s.kind,s.get("legacy_pad",false))
			facilities[i]={"foundation":box(where(s.pos)+Vector3.UP*0.095,Vector3(ground.x,0.19,ground.y),Color("#927955")),"model":null}
		var v:Dictionary=facilities[i]
		var done:bool=s.done if staff_overview else seen_sites[i]
		if done and v.model==null:
			v.model=settlement.build(world,where(s.pos),s.kind,sim.players[s.owner].team,true)
			if v.model==null:v.model=v.foundation
			v.model.scale=Vector3.ONE*1.40
		var halted:=false
		if s.owner==seat and not s.done:
			var builder:Dictionary=sim.people.get(s.builder,{})
			halted=builder.is_empty() or builder.hp<=0.0
		v.foundation.material_override=color_mat(Color("#c28d56") if halted else Color("#927955"))
		v.foundation.visible=not done or v.model==v.foundation
		if v.model!=null and v.model!=v.foundation:v.model.visible=done
	production_marker.visible=false
	rally_marker.hide()
	var can_rally:bool=sim.can_edit_rally(seat,selected_facility)
	for i in ordinary_build_buttons.size():
		var build_button:Button=ordinary_build_buttons[i]
		build_button.visible=not can_rally
		var kind: String="barracks" if i==0 else "stable"
		build_button.text="取消" if pending==kind else facility_name(kind)
	rally_arm.visible=can_rally
	rally_clear.visible=can_rally
	rally_arm.text="取消" if rally_mode else "集結"
	rally_clear.disabled=not can_rally or not sim.sites[selected_facility].has("rally")
	if selected_facility>=0 and not staff_overview and sim.winner<0:
		var site:Dictionary=sim.sites[selected_facility]
		var center:Vector3=where(site.pos)
		var marker_in_sight:bool=visible_now(site.pos)
		for corner in [Vector3(-1.95,0,-1.95),Vector3(1.95,0,-1.95),Vector3(-1.95,0,1.95),Vector3(1.95,0,1.95)]:
			marker_in_sight=marker_in_sight and visible_now(cell_at(center+corner))
		production_marker.position=center+Vector3.UP*0.065
		production_marker.visible=marker_in_sight
		if can_rally and site.has("rally") and visible_now(site.rally) and sim._free(site.rally):
			var target:=where(site.rally)
			var whole:=true
			for corner in [Vector3(-.64,0,-.64),Vector3(.64,0,-.64),Vector3(-.64,0,.64),Vector3(.64,0,.64)]:
				whole=whole and visible_now(cell_at(target+corner))
			rally_marker.position=target+Vector3.UP*.085
			rally_marker.visible=whole
	for pile_id in resource_views:
		var pile:Dictionary=sim.stock[pile_id]
		if pile.source>=0:
			for piece in resource_views[pile_id]:
				piece.visible=pile.left>0 and pile.owner>=0 and (staff_overview or visible_now(pile.pos))
			continue
		if pile.owner==seat or visible_now(pile.pos):seen_stocks[pile_id]=pile.left
		var remaining:int=pile.left if staff_overview else seen_stocks.get(pile_id,0)
		var explored:=sight_then[sim.map.index(pile.pos)]>0
		for piece in resource_views[pile_id]:piece.visible=remaining>0 and (staff_overview or explored)
	for i in flags:
		var flag:Dictionary=sim.outposts[i]
		if visible_now(flag.pos):seen_flags[i]=flag.owner
		var known:bool=seen_flags.has(i) or staff_overview
		for piece in flag_pieces[i]:piece.visible=known
		var owner:int=flag.owner if staff_overview else seen_flags.get(i,-1)
		landmarks.set_color(flags[i],Color("#d3bd87") if owner==-1 else TEAMS[sim.players[owner].team])
	for i in yard_nodes.size():
		yard_nodes[i].visible=not pending.is_empty() and i not in sim.players[seat].pledges
	refresh_expansion_hint()
	var bank=sim.bank(seat)
	refresh_command_prices(bank)
	var scores=sim.team_flags() if sim.winner>=0 else presented_scores()
	var end="" if sim.winner<0 else "  ｜  %s勝出" % ("石衛" if sim.winner==0 else "灰原")
	status_label.text="%d人  糧%d  木%d  鐵%d   旗 %d:%d%s" % [sim.players.size(),bank[0],bank[1],bank[2],scores[0],scores[1],end]
	hint_label.text=status if selected_facility<0 else "%s 隊列 %d/4" % [status,sim.sites[selected_facility].queue.size()]
	var summary:=own_selection_summary()
	if selection_summary.text!=summary:selection_summary.text=summary
	selection_summary.visible=not summary.is_empty()
	update_map_marks()
	refresh_result()

func own_selection_summary()->String:
	if staff_overview or sim.winner>=0 or selected_facility>=0:return ""
	var counts:Dictionary={}
	var count:=0
	var active_cohorts:Array[Dictionary]=[]
	var marching:=false
	for id in picked_units():
		var actor:Dictionary=sim._actor(seat,id)
		if actor.is_empty() or not units.has(id) or not units[id].visible:continue
		var kind:String=actor.kind
		counts[kind]=int(counts.get(kind,0))+1
		var march:Dictionary=actor.get("march",{})
		if actor.mode=="move" and not march.is_empty() and march.valid:
			for earlier in active_cohorts:
				if is_same(earlier,march):marching=true;break
			active_cohorts.append(march)
		count+=1
	if count<1:return ""
	var tags:=PackedStringArray()
	for kind in ["worker","spear","bow","horse"]:
		if counts.has(kind):
			tags.append({"worker":"村","spear":"槍","bow":"弓","horse":"騎"}[kind]+str(counts[kind]))
	return ("行軍 " if marching else "已選 ")+" ".join(tags)

func refresh_expansion_hint():
	if pending!=ExpansionHint.KIND or staff_overview or sim.winner>=0:
		expansion_key.clear()
		expansion_marker.visible=false
		return
	var picked:=picked_units()
	# World positions/resources/sight change on simulation ticks. A different
	# selection can arrive between ticks; recompute then as well.
	var key:Array=[sim.ticks,seat,picked.duplicate()]
	if expansion_key!=key:
		expansion_key=key
		expansion_show=expansion_guide.show_for(sim,seat,picked,visible_now)
	expansion_marker.visible=expansion_show
