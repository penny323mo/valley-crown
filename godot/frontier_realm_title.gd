extends RefCounted
## Genuine rendered title diorama, reused licensed in-game architecture,
## landscape textures and authored flora. No match state, HUD, mock image,
## hidden actors, AI or gameplay ticks are constructed for this scene.
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Settlement=preload("res://frontier_settlement.gd")
const Lookout=preload("res://frontier_realm_lookout.gd")
const Flora=preload("res://frontier_flora.gd")
const Units=preload("res://frontier_units.gd")
var view
var layer:CanvasLayer
var menu:Control
var menu_col:VBoxContainer
var buttons:Array[Button]=[]
var saved_button:Button
var saved_variant_button:Button
var saved_combat_button:Button
var saved_drawer_button:Button
var save_drawer:Control
var credits_panel:Control
var credits_button:Button
var combat_available:=false
var saved_row:HBoxContainer
var legacy_import_button:Button
var message:Label
var legacy_pending_overlay:Control
var camera:Camera3D
var world:Node3D
var hero:Node3D
var authored_ready:=false
# Private diagnostic alternatives; default/public original title unchanged.
const SAVED_TITLE_PRESENTATION:="menu"
var title_world_kind:="full"
var saved_title_backdrop:ColorRect


func ground(parent:Node3D,at:Vector3,extent:Vector2,texture:String,tint:Color,repeat:float)->MeshInstance3D:
	var plane:=PlaneMesh.new();plane.size=extent
	var material:=StandardMaterial3D.new()
	material.albedo_texture=load(texture) as Texture2D
	material.albedo_color=tint;material.uv1_scale=Vector3(repeat,repeat,1)
	material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	material.roughness=.99;material.metallic_specular=.02
	var n:=MeshInstance3D.new();n.mesh=plane;n.material_override=material
	n.position=at;parent.add_child(n);return n

func road(parent:Node3D):
	var points:=[Vector2(-7,8),Vector2(-4,5),Vector2(-1.4,3.8),Vector2(1.5,2.5),Vector2(3.8,1.4),Vector2(6,-.4),Vector2(9,-2)]
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in points.size()-1:
		var a:Vector2=points[i];var b:Vector2=points[i+1]
		var tangent:Vector2=(b-a).normalized();var side:Vector2=Vector2(-tangent.y,tangent.x)*.70
		var p0:=a-side;var p1:=a+side;var p2:=b-side;var p3:=b+side
		for p:Vector2 in [p0,p1,p2,p2,p1,p3]:
			st.set_normal(Vector3.UP);st.set_uv(p*.52);st.add_vertex(Vector3(p.x,.015,p.y))
	var n:=MeshInstance3D.new();n.mesh=st.commit()
	var m:=StandardMaterial3D.new();m.albedo_texture=load("res://art/civic/civic_earth.png") as Texture2D
	m.albedo_color=Color("#a69a7c");m.cull_mode=BaseMaterial3D.CULL_DISABLED;m.roughness=1.
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	n.material_override=m;n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;parent.add_child(n)

## Slot occupancy is used solely to decide title visual allocation.
## Never validates or loads gameplay state here, never writes any slot.
## Existing actual save availability and title action are unchanged.
func has_saved_title_bytes(v)->bool:
	var flow=v.realm_save_flow
	var slots:Array=[flow.slot,flow.pattern_slot]
	if v.HALL_COMBAT_UI_SAVE_READY:slots.append(flow.combat_slot)
	if v.HIGHLANDS_UI_READY:slots.append(flow.highland_slot)
	if v.DEPOT_UI_SAVE_READY:slots.append(flow.depot_slot)
	if v.RECOVERY_UI_SAVE_READY:slots.append(flow.recovery_slot)
	for slot in slots:
		if OS.has_feature("web"):
			# Return only an exact presence sentinel, never the payload.
			var r:Variant=JavaScriptBridge.eval("(function(){try{return localStorage.getItem("+JSON.stringify(slot.slot_key())+")!==null?'present':'absent';}catch(e){return 'unavailable';}})()",true)
			if r is String and r=="present":return true
		elif FileAccess.file_exists(slot.slot_path()):return true
	# Independent seventh namespace only when both existing private gates
	# permit it. Header check is bounded and never decodes the model.
	return v.has_mirror_saved_slot() or v.has_valley_saved_slot()

func create_world(v):
	title_world_kind="full"
	authored_ready=false
	if SAVED_TITLE_PRESENTATION!="full" and has_saved_title_bytes(v):
		title_world_kind=SAVED_TITLE_PRESENTATION
		if is_instance_valid(saved_title_backdrop):saved_title_backdrop.visible=title_world_kind=="menu"
		return create_saved_world(v,title_world_kind)
	if is_instance_valid(saved_title_backdrop):saved_title_backdrop.hide()
	return create_full_world(v)

func create_saved_world(v,mode:String):
	# Keep a real empty owner Node3D even for menu-only; existing staged
	# title release can free it through exactly the same lifecycle.
	world=Node3D.new();world.name="SavedTitleMinimalWorld";v.add_child(world)
	camera=null;hero=null
	if mode=="menu":
		# No 3D allocation or fabricated image in the actual 2D title.
		# The ordinary real menu is built by unchanged mount() below.
		return world
	var env:=Environment.new();env.background_mode=Environment.BG_COLOR
	env.background_color=Color("#202c31");env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#aabdc1");env.ambient_light_energy=.72
	var environment:=WorldEnvironment.new();environment.environment=env;world.add_child(environment)
	var sun:=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-37,-42,0)
	sun.light_color=Color("#ffdfa5");sun.light_energy=1.15;sun.shadow_enabled=false;world.add_child(sun)
	var plane:=ground(world,Vector3(0,-.018,0),Vector2(100,100),"res://art/civic/meadow_photo.jpg",Color("#758a65"),14.)
	road(world)
	# One actual licensed existing keep, no settlement, animated guards,
	# tower, duplicate houses, dense foliage or extra asset downloads.
	hero=Node3D.new();hero.name="TitleLicensedCastle";hero.position=Vector3(1.1,0.,-.7);world.add_child(hero)
	var keep_ok:=Precinct.mount(hero,Color("#71a8bb"),true)
	hero.scale=Vector3.ONE*1.95;hero.rotation_degrees.y=8.
	camera=Camera3D.new();camera.name="TitleDioramaCamera";camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=14.2;camera.far=110.;camera.position=Vector3(12,8.7,16);world.add_child(camera)
	camera.look_at(Vector3(0,2.3,0));camera.h_offset=-3.5;camera.current=true
	authored_ready=keep_ok and plane.material_override.albedo_texture!=null
	return world

func create_full_world(v):
	world=Node3D.new();world.name="RenderedTitleDiorama";v.add_child(world)
	var env:=Environment.new();env.background_mode=Environment.BG_COLOR
	env.background_color=Color("#202c31");env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#aabdc1");env.ambient_light_energy=.6
	env.fog_enabled=true;env.fog_light_color=Color("#36454a");env.fog_density=.008
	var environment:=WorldEnvironment.new();environment.environment=env;world.add_child(environment)
	var sun:=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-37,-42,0)
	sun.light_color=Color("#ffdfa5");sun.light_energy=1.15;sun.shadow_enabled=true;world.add_child(sun)
	var plane:=ground(world,Vector3(0,-.018,0),Vector2(100,100),"res://art/civic/meadow_photo.jpg",Color("#758a65"),14.)
	road(world)
	# Existing complete licensed castle, real slate/ashlar surface. Elevated
	# composition only; it is not presented as a playable map or screenshot.
	hero=Node3D.new();hero.name="TitleLicensedCastle";hero.position=Vector3(1.1,0.,-.7);world.add_child(hero)
	var keep_ok:=Precinct.mount(hero,Color("#71a8bb"),true)
	hero.scale=Vector3.ONE*1.95;hero.rotation_degrees.y=8.
	var settlement:=Settlement.new()
	var houses:=0
	for item in [[Vector3(5.4,0.,3.3),"cottage",1.34,-12.],[Vector3(6.6,0.,-3.9),"cottage",1.2,26.],[Vector3(-2.9,0.,-4.1),"storehouse",1.12,5.]]:
		var h:=settlement.build(world,item[0],item[1],0)
		if h!=null:
			h.scale*=float(item[2]);h.rotation_degrees.y=float(item[3]);houses+=1
	var tower:=Node3D.new();tower.name="TitleLicensedLookout";tower.position=Vector3(6.3,0.,-.75);world.add_child(tower)
	var tower_ok:=Lookout.attach(tower,0);tower.scale=Vector3.ONE*1.45
	var flora:=Flora.new();var forest_ok:=flora.load_assets()
	var woods:=0
	for p in [Vector3(-6,0,-6),Vector3(-4.8,0,-7.4),Vector3(-2.9,0,-7.6),Vector3(-1.2,0,-8.3),Vector3(1,0,-8),Vector3(3.4,0,-7.9),Vector3(5.8,0,-7.2),Vector3(8.2,0,-5.3),Vector3(9.2,0,-3),Vector3(9.5,0,1.3),Vector3(9.3,0,5.1),Vector3(7.6,0,6.8),Vector3(-4.5,0,6.8)]:
		var t:=flora.tree(world,p)
		if t!=null:t.scale*=1.32;woods+=1
	# Extend the title vista beyond the actual orthographic frustum, with
	# distant irregular tree silhouettes instead of an exposed plane edge.
	var distant:=0
	for row:Array in [[-4.,-11.,1.65],[-1.7,-12.2,2.05],[.8,-10.7,1.71],[3.4,-12.7,2.12],[5.3,-10.1,1.92],[7.8,-12.8,2.15],[10.4,-10.2,1.88],[12.2,-7.8,2.06],[13.6,-4.9,1.82],[13.1,-1.4,2.1],[11.7,1.0,1.51],[13.4,3.5,1.86]]:
		var t:=flora.tree(world,Vector3(row[0],0.,row[1]))
		if t!=null:
			t.scale*=float(row[2]);distant+=1
			t.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if forest_ok:
		flora.boulder(world,Vector3(4.9,0,5.5),1.0,19)
		flora.boulder(world,Vector3(-1.3,0,6.2),.63,32)
	var guards:=0
	for p in [Vector3(2.5,0,2.7),Vector3(4.2,0,1.7)]:
		var actor:=Units.build("spear",0,world,"wardens")
		if actor!=null:
			actor.position=p;actor.rotation_degrees.y=-32.;actor.scale=Vector3.ONE*1.1;guards+=1
	camera=Camera3D.new();camera.name="TitleDioramaCamera";camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=14.2;camera.far=110.;camera.position=Vector3(12,8.7,16);world.add_child(camera)
	camera.look_at(Vector3(0,2.3,0));camera.h_offset=-3.5;camera.current=true
	authored_ready=keep_ok and tower_ok and houses==3 and forest_ok and woods==13 and distant==12 and guards==2 and plane.material_override.albedo_texture!=null
	return world

func label(text:String,font_size:int,color:Color,display:bool=false)->Label:
	var n:=Label.new();n.text=text;view.locale.label(n,"title" if display else "body")
	n.add_theme_font_size_override("font_size",font_size);n.add_theme_color_override("font_color",color)
	n.mouse_filter=Control.MOUSE_FILTER_IGNORE
	return n

func skin(fill:Color,edge:Color)->StyleBoxFlat:
	var s:=StyleBoxFlat.new();s.bg_color=fill;s.border_color=edge;s.set_border_width_all(1)
	s.set_corner_radius_all(6);s.content_margin_left=20;s.content_margin_right=20
	s.content_margin_top=7;s.content_margin_bottom=7
	return s

func action(parent:Control,name:String,text:String,callback:Callable,primary:bool=false,width:float=350.)->Button:
	var b:=Button.new();b.name=name;b.text=text;view.locale.button(b)
	b.custom_minimum_size=Vector2(width,88);b.add_theme_font_size_override("font_size",26 if width<200 else 29)
	b.add_theme_color_override("font_color",Color("#17221e") if primary else Color("#eee1bc"))
	b.add_theme_color_override("font_hover_color",Color("#17221e") if primary else Color("#fff2ce"))
	b.add_theme_color_override("font_pressed_color",Color("#17221e") if primary else Color("#fff2ce"))
	b.add_theme_stylebox_override("normal",skin(Color("#d1b477") if primary else Color("#202c29"),Color("#e9d49b") if primary else Color("#887854")))
	b.add_theme_stylebox_override("hover",skin(Color("#ead6a3") if primary else Color("#354840"),Color("#efdaa2")))
	b.add_theme_stylebox_override("pressed",skin(Color("#baa068") if primary else Color("#41554a"),Color("#f0d5a1")))
	b.pressed.connect(callback);parent.add_child(b);buttons.append(b);return b

func mount(v):
	view=v
	create_world(v)
	layer=CanvasLayer.new();layer.name="RealmLaunchTitle";layer.layer=20;v.add_child(layer)
	var root:=Control.new();root.name="TitleRoot";layer.add_child(root);root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter=Control.MOUSE_FILTER_STOP
	# Menu-only mode is an honest solid title surface, never an image
	# presented as gameplay. Full/new-game title keeps original real diorama.
	if SAVED_TITLE_PRESENTATION=="menu":
		saved_title_backdrop=ColorRect.new();saved_title_backdrop.name="SavedTitlePlainBackdrop"
		saved_title_backdrop.color=Color("#182522");saved_title_backdrop.mouse_filter=Control.MOUSE_FILTER_IGNORE
		root.add_child(saved_title_backdrop);saved_title_backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		saved_title_backdrop.visible=title_world_kind=="menu"
	var gradient:=Gradient.new()
	gradient.offsets=PackedFloat32Array([0.,.32,.49,.74,1.])
	gradient.colors=PackedColorArray([Color("#111b19"),Color("#131d19"),Color("#15221ee8"),Color("#17272a22"),Color("#13202100")])
	var shade:=GradientTexture2D.new();shade.gradient=gradient;shade.width=512;shade.height=2;shade.fill_from=Vector2.ZERO;shade.fill_to=Vector2.RIGHT
	var backdrop:=TextureRect.new();backdrop.texture=shade;backdrop.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;backdrop.stretch_mode=TextureRect.STRETCH_SCALE
	backdrop.mouse_filter=Control.MOUSE_FILTER_IGNORE;root.add_child(backdrop);backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	menu=Control.new();menu.name="TitleMenu";root.add_child(menu);menu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);menu.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var col:=VBoxContainer.new();menu.add_child(col);menu_col=col
	col.mouse_filter=Control.MOUSE_FILTER_IGNORE
	col.add_theme_constant_override("separation",6);col.custom_minimum_size.x=350
	var eyebrow:=label("VALLEY CROWN",20,Color("#c7a96d"));col.add_child(eyebrow)
	var title:=label("霧谷王旗",61,Color("#f5e6c2"),true);col.add_child(title)
	var line:=ColorRect.new();line.color=Color("#bd9b61");line.custom_minimum_size=Vector2(80,2);line.size_flags_horizontal=Control.SIZE_SHRINK_BEGIN;line.mouse_filter=Control.MOUSE_FILTER_IGNORE;col.add_child(line)
	var sub:=label("王國征服 · 即時戰略",22,Color("#d2cfb4"));col.add_child(sub)
	action(col,"TitleNewMatch","新對局",func():view.open_title_lobby("normal"),true)
	saved_row=HBoxContainer.new();saved_row.name="TitleSaveChoices";saved_row.add_theme_constant_override("separation",10);col.add_child(saved_row)
	saved_button=action(saved_row,"TitleReadSave","讀取存檔",func():view.request_title_load(false))
	saved_variant_button=action(saved_row,"TitleReadPatternSave","讀取變體存檔",func():view.request_title_load(true))
	saved_combat_button=action(saved_row,"TitleReadCombatSave","讀取攻城營存檔",func():view.request_title_load(false,true))
	saved_drawer_button=action(saved_row,"TitleReadSaveDrawer","讀取對局",open_save_drawer,false,350.)
	saved_drawer_button.hide()
	# The original legacy importer remains independently positioned;
	# all ordinary/variant/combat saves share one adaptive action row.
	legacy_import_button=action(menu,"TitleImportLegacyR3","載入舊版存檔",func():view.request_title_legacy_import(),false,236.)
	legacy_import_button.custom_minimum_size=Vector2(236,78)
	legacy_import_button.add_theme_font_size_override("font_size",24)
	legacy_import_button.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	legacy_import_button.offset_left=-260.;legacy_import_button.offset_right=-24.
	legacy_import_button.offset_top=-174.;legacy_import_button.offset_bottom=-96.
	legacy_import_button.hide()
	refresh_saved_choices(false)
	probe_legacy_after_first_frame.call_deferred()
	probe_combat_after_first_frame.call_deferred()
	var secondary:=HBoxContainer.new();secondary.add_theme_constant_override("separation",10);col.add_child(secondary)
	action(secondary,"TitlePractice","練習對局",func():view.open_title_lobby("practice"),false,170)
	action(secondary,"TitleClassic","經典",func():view.request_title_classic(),false,170)
	message=label("2、4、6 人｜攻陷敵方主城\n練習：慢節奏，仍有敵軍",18,Color("#b6c4b7"));message.name="TitleStatus";col.add_child(message)
	# A subdued title card on the actual camera scene identifies the game,
	# without implying an invented campaign or multiplayer mode.
	credits_button=action(menu,"TitleCredits","授權",open_credits,false,236.)
	credits_button.custom_minimum_size=Vector2(236,76);credits_button.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	credits_button.offset_left=-260.;credits_button.offset_right=-24.;credits_button.offset_top=-88.;credits_button.offset_bottom=-12.
	menu.resized.connect(layout_menu)
	menu_col.minimum_size_changed.connect(func():layout_menu.call_deferred())
	layout_menu.call_deferred()

func refresh_saved_choices(check_legacy:bool=true):
	var original:bool=view.has_realm_saved_slot(false)
	var variant:bool=view.has_realm_saved_slot(true)
	var total:=int(original)+int(variant)+int(combat_available)
	var extended:bool=view.has_realm_saved_slot(false,false,true) or view.has_depot_saved_slot() or (view.RECOVERY_UI_SAVE_READY and view.has_realm_saved_slot(false,false,false,false,true)) or view.has_mirror_saved_slot() or view.has_valley_saved_slot()
	if extended:
		saved_row.show();saved_drawer_button.show()
		saved_button.hide();saved_variant_button.hide();saved_combat_button.hide()
		if check_legacy and is_instance_valid(legacy_import_button):legacy_import_button.visible=view.has_valid_legacy_r3_save()
		return
	saved_drawer_button.hide()
	saved_row.visible=total>0
	saved_button.visible=original;saved_variant_button.visible=variant;saved_combat_button.visible=combat_available
	saved_button.text="原版存檔" if total>1 else "讀取存檔"
	saved_variant_button.text="變體存檔" if total>1 else "讀取變體存檔"
	saved_combat_button.text="攻城營存檔" if total>1 else "讀取攻城營存檔"
	# One logical row, no extra title height. Triple row reserves 144
	# logical points for each label; reduce padding only in triple mode.
	for b:Button in [saved_button,saved_variant_button,saved_combat_button]:
		b.custom_minimum_size.x=144. if total==3 else (170. if total==2 else 350.)
		b.add_theme_font_size_override("font_size",24 if total==3 else (26 if total==2 else 29))
		for state:String in ["normal","hover","pressed"]:
			var frame:=b.get_theme_stylebox(state).duplicate() as StyleBoxFlat
			frame.content_margin_left=8. if total==3 else 20.
			frame.content_margin_right=8. if total==3 else 20.
			b.add_theme_stylebox_override(state,frame)
	if check_legacy and is_instance_valid(legacy_import_button):
		legacy_import_button.visible=view.has_valid_legacy_r3_save()

# Old frozen model verification may take seconds on mobile. Draw the
# ordinary title first; only show the legacy action after strict validation.
func probe_legacy_after_first_frame():
	if not is_instance_valid(view) or not is_instance_valid(menu):return
	await view.get_tree().process_frame
	if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	if not is_instance_valid(view) or not is_instance_valid(menu) or not view.title_active or view.title_screen!=self or view.transition_pending or not menu.visible:return
	legacy_import_button.visible=view.has_valid_legacy_r3_save()

# The separate combat slot similarly requires actual offline validation
# before showing an affirmative resume action. Preserve the legacy flow.
func probe_combat_after_first_frame():
	if not is_instance_valid(view) or not is_instance_valid(menu):return
	await view.get_tree().process_frame
	if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	if not is_instance_valid(view) or not is_instance_valid(menu) or not view.title_active or view.title_screen!=self or view.transition_pending or not menu.visible:return
	combat_available=view.has_valid_title_combat_save()
	refresh_saved_choices(false)

func layout_menu():
	if not is_instance_valid(menu) or not is_instance_valid(menu_col) or menu.size.y<=0.:return
	var minimum:Vector2=menu_col.get_combined_minimum_size()
	# Center the whole real menu, not a fixed top-aligned strip. Saved
	# state can add one row; both variants are still within phone height.
	menu_col.position=Vector2(43.,maxf(8.,(menu.size.y-minimum.y)*.5))
	menu_col.size=Vector2(maxf(350.,minimum.x),minimum.y)

func pending(text:String=""):
	for b in buttons:b.disabled=true
	if text.is_empty():return
	message.text=text
	# A real blocking conversion has no fake percentage or timed progress.
	# Display one legible modal before the strict offline import begins.
	if is_instance_valid(legacy_pending_overlay):legacy_pending_overlay.queue_free()
	legacy_pending_overlay=Control.new()
	legacy_pending_overlay.name="LegacyImportPending"
	menu.add_child(legacy_pending_overlay)
	legacy_pending_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	legacy_pending_overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new()
	shade.color=Color("#101818de")
	legacy_pending_overlay.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var panel:=Panel.new()
	legacy_pending_overlay.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left=-240.;panel.offset_right=240.;panel.offset_top=-100.;panel.offset_bottom=100.
	panel.add_theme_stylebox_override("panel",skin(Color("#1f2f2c"),Color("#d1b477")))
	panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var heading:=label(text,31,Color("#f8e6b8"),true)
	panel.add_child(heading);heading.position=Vector2(14,34);heading.size=Vector2(452,58)
	heading.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var detail:=label("正在檢查，原存檔保持不變。",24,Color("#d1c7b3"))
	panel.add_child(detail);detail.position=Vector2(14,106);detail.size=Vector2(452,52)
	detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER

func close_save_drawer():
	if is_instance_valid(save_drawer):
		buttons=buttons.filter(func(b):return is_instance_valid(b) and not save_drawer.is_ancestor_of(b))
		save_drawer.hide();save_drawer.queue_free()
	save_drawer=null
	if is_instance_valid(menu_col):menu_col.show()
	if is_instance_valid(credits_button):credits_button.show()
	if is_instance_valid(legacy_import_button):legacy_import_button.visible=view.has_valid_legacy_r3_save()

func open_save_drawer():
	if not view.title_active or view.transition_pending or is_instance_valid(save_drawer):return
	var d:=Control.new();d.name="TitleSaveDrawer";save_drawer=d
	menu.add_child(d);d.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);d.mouse_filter=Control.MOUSE_FILTER_STOP
	menu_col.hide();legacy_import_button.hide();credits_button.hide()
	var shade:=ColorRect.new();shade.color=Color("#101818ef");d.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var panel:=Panel.new();d.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER);panel.offset_left=-398.;panel.offset_right=398.;panel.offset_top=-222.;panel.offset_bottom=222.;panel.add_theme_stylebox_override("panel",skin(Color("#1b2926"),Color("#b59a60")))
	var heading:=label("讀取對局",36,Color("#f5e6c2"),true);heading.position=Vector2(24,15);heading.size=Vector2(748,50);panel.add_child(heading)
	var status:=label("正在檢查存檔...",20,Color("#c7bda2"));status.position=Vector2(25,65);status.size=Vector2(748,35);panel.add_child(status)
	var grid:=GridContainer.new();grid.columns=2;grid.position=Vector2(24,106);grid.size=Vector2(748,244);grid.add_theme_constant_override("h_separation",12);grid.add_theme_constant_override("v_separation",8);panel.add_child(grid)
	var choices:=[ ["original","標準存檔"],["pattern","變體存檔"],["combat","攻城營存檔"],["highlands","高地存檔"],["depot","前線倉存檔"] ]
	if view.RECOVERY_UI_SAVE_READY:choices.append(["recovery","長局恢復 AI"])
	var cards:Array[Button]=[]
	for row:Array in choices:
		var b:=action(grid,"TitleSlot_"+row[0],row[1]+"\n正在檢查",func():pass,false,366.)
		b.custom_minimum_size=Vector2(366,76);b.add_theme_font_size_override("font_size",23);b.disabled=true;cards.append(b)
	var back:=action(panel,"TitleCloseSaveDrawer","返回",close_save_drawer,false,180.)
	back.position=Vector2(592,360);back.custom_minimum_size=Vector2(180,76);back.size=Vector2(180,76)
	if view.has_mirror_saved_slot():
		var mirror:=action(panel,"TitleOpenMirrorSavePage","對稱存檔 v1",func():open_mirror_save_page(panel,grid,heading,status),false,232.)
		mirror.position=Vector2(24,360);mirror.custom_minimum_size=Vector2(232,76);mirror.size=Vector2(232,76)
	if view.has_valley_saved_slot():
		var valley:=action(panel,"TitleOpenValleySavePage","城區存檔 v1",func():open_valley_save_page(panel,grid,heading,status),false,232.)
		valley.position=Vector2(268,360);valley.custom_minimum_size=Vector2(232,76);valley.size=Vector2(232,76)

	var available:=0
	for i in choices.size():
		await view.get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(d) or save_drawer!=d or not view.title_active:return
		var row:Array=choices[i];var kind:String=row[0];var b:Button=cards[i]
		var meta:Dictionary=view.title_save_descriptor(kind)
		if meta.is_empty():b.text=row[1]+"\n沒有可讀存檔";continue
		available+=1
		b.text="%s\n%d 人 · %s" % [row[1],meta.count,meta.landscape]
		b.pressed.connect(func():view.request_title_drawer_load(kind,meta.sha))
		b.disabled=false
	status.text="%d 個可讀存檔 · 原存檔保持不變" % available

# Dedicated second page only; the original six-card drawer and original
# Return remain exactly positioned and original slot loading paths unchanged.
func open_mirror_save_page(panel:Control,grid:Control,heading:Label,status:Label):
	if not view.title_active or view.transition_pending or not view.has_mirror_saved_slot() or not is_instance_valid(save_drawer) or not save_drawer.is_ancestor_of(panel):return
	if is_instance_valid(panel.get_node_or_null("TitleMirrorSavePage")):return
	var entry:=panel.get_node_or_null("TitleOpenMirrorSavePage") as Button
	if not is_instance_valid(entry):return
	grid.hide();heading.hide();status.hide();entry.hide()
	var valley_entry:=panel.get_node_or_null("TitleOpenValleySavePage") as Button
	if is_instance_valid(valley_entry):valley_entry.hide()
	var page:=Control.new();page.name="TitleMirrorSavePage";panel.add_child(page)
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);page.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var title:=label("對稱存檔 v1",36,Color("#f5e6c2"),true);title.position=Vector2(24,15);title.size=Vector2(748,50);page.add_child(title)
	var detail:=label("正在檢查存檔...",20,Color("#c7bda2"));detail.position=Vector2(25,65);detail.size=Vector2(748,35);page.add_child(detail)
	var card:=action(page,"TitleReadMirrorSave","對稱存檔 v1\n正在檢查",func():pass,false,748.)
	card.position=Vector2(24,125);card.custom_minimum_size=Vector2(748,112);card.size=Vector2(748,112);card.add_theme_font_size_override("font_size",27);card.disabled=true
	var note:=label("原存檔保持不變",22,Color("#c7bda2"));note.position=Vector2(25,257);note.size=Vector2(748,42);page.add_child(note)
	var other:=action(page,"TitleMirrorOtherSlots","其他存檔",func():close_mirror_save_page(page,grid,heading,status,entry),false,232.)
	other.position=Vector2(24,360);other.custom_minimum_size=Vector2(232,76);other.size=Vector2(232,76)
	# Don't fully decode on title startup; display page first, then inspect
	# dedicated validated typed bytes in the same isolated namespace.
	await view.get_tree().process_frame
	if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
	if not is_instance_valid(page) or not page.visible or not view.title_active or view.transition_pending or not is_instance_valid(save_drawer) or not save_drawer.is_ancestor_of(page):return
	var meta:Dictionary=view.title_mirror_save_descriptor()
	if meta.is_empty():
		card.text="對稱存檔 v1\n沒有可讀存檔"
		detail.text="沒有可讀存檔"
		return
	card.text="%d 人 · %s\n%s · 對稱 v1" % [meta.count,meta.landscape,meta.mode]
	detail.text="1 個可讀存檔 · 原存檔保持不變"
	card.pressed.connect(func():view.request_title_mirror_load(meta.sha))
	card.disabled=false

func close_mirror_save_page(page:Control,grid:Control,heading:Label,status:Label,entry:Button):
	if not is_instance_valid(page) or view.transition_pending:return
	buttons=buttons.filter(func(b):return is_instance_valid(b) and not page.is_ancestor_of(b))
	page.hide();page.queue_free()
	grid.show();heading.show();status.show();entry.show()
	var valley_entry:=entry.get_parent().get_node_or_null("TitleOpenValleySavePage") as Button
	if is_instance_valid(valley_entry):valley_entry.show()

# Separate size-specific typed city save page. Legacy/mirror card positions and routes remain unchanged.
func open_valley_save_page(panel:Control,grid:Control,heading:Label,status:Label):
	if not view.title_active or view.transition_pending or not view.has_valley_saved_slot() or not is_instance_valid(save_drawer) or not save_drawer.is_ancestor_of(panel):return
	if is_instance_valid(panel.get_node_or_null("TitleValleySavePage")):return
	var entry:=panel.get_node_or_null("TitleOpenValleySavePage") as Button
	if not is_instance_valid(entry):return
	var mirror_entry:=panel.get_node_or_null("TitleOpenMirrorSavePage") as Button
	grid.hide();heading.hide();status.hide();entry.hide()
	if is_instance_valid(mirror_entry):mirror_entry.hide()
	var page:=Control.new();page.name="TitleValleySavePage";panel.add_child(page)
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);page.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var title:=label("城區存檔 v1",36,Color("#f5e6c2"),true);title.position=Vector2(24,15);title.size=Vector2(748,50);page.add_child(title)
	var detail:=label("正在檢查存檔...",20,Color("#c7bda2"));detail.position=Vector2(25,65);detail.size=Vector2(748,35);page.add_child(detail)
	var cards:Array[Button]=[]
	for i in 3:
		var count:int=[2,4,6][i]
		var card:=action(page,"TitleReadValleySave%d"%count,"%d 人｜正在檢查"%count,func():pass,false,748.)
		card.position=Vector2(24,106+i*84);card.custom_minimum_size=Vector2(748,76);card.size=Vector2(748,76);card.add_theme_font_size_override("font_size",23);card.disabled=true;cards.append(card)
	var other:=action(page,"TitleValleyOtherSlots","其他存檔",func():close_valley_save_page(page,grid,heading,status,entry,mirror_entry),false,232.)
	other.position=Vector2(24,360);other.custom_minimum_size=Vector2(232,76);other.size=Vector2(232,76)
	var available:=0
	for i in 3:
		await view.get_tree().process_frame
		if DisplayServer.get_name()!="headless":await RenderingServer.frame_post_draw
		if not is_instance_valid(page) or not page.visible or not view.title_active or view.transition_pending or not is_instance_valid(save_drawer) or not save_drawer.is_ancestor_of(page):return
		var count:int=[2,4,6][i]
		var meta:Dictionary=view.title_valley_save_descriptor(count)
		var card:Button=cards[i]
		if meta.is_empty():card.text="%d 人｜沒有可讀存檔"%count;continue
		available+=1
		card.text="%d 人 · 開放平原｜城區 v1"%count
		card.pressed.connect(func():view.request_title_valley_load(count,meta.sha))
		card.disabled=false
	detail.text="%d 個可讀存檔 · 原存檔保持不變"%available

func close_valley_save_page(page:Control,grid:Control,heading:Label,status:Label,entry:Button,mirror_entry:Button):
	if not is_instance_valid(page) or view.transition_pending:return
	buttons=buttons.filter(func(b):return is_instance_valid(b) and not page.is_ancestor_of(b))
	page.hide();page.queue_free()
	grid.show();heading.show();status.show();entry.show()
	if is_instance_valid(mirror_entry):mirror_entry.show()

func close_credits():
	if is_instance_valid(credits_panel):
		buttons=buttons.filter(func(b):return is_instance_valid(b) and not credits_panel.is_ancestor_of(b))
		credits_panel.hide();credits_panel.queue_free()
	credits_panel=null
	menu_col.show();credits_button.show();legacy_import_button.visible=view.has_valid_legacy_r3_save()

func open_credits():
	if is_instance_valid(credits_panel) or is_instance_valid(save_drawer) or view.transition_pending:return
	var d:=Control.new();d.name="RealmCredits";credits_panel=d;menu.add_child(d);d.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);d.mouse_filter=Control.MOUSE_FILTER_STOP
	menu_col.hide();credits_button.hide();legacy_import_button.hide()
	var dim:=ColorRect.new();dim.color=Color("#101818ef");d.add_child(dim);dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);dim.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var panel:=Panel.new();d.add_child(panel);panel.set_anchors_preset(Control.PRESET_CENTER);panel.offset_left=-398.;panel.offset_right=398.;panel.offset_top=-234.;panel.offset_bottom=234.;panel.add_theme_stylebox_override("panel",skin(Color("#1b2926"),Color("#b59a60")))
	var h:=label("授權 / CREDITS",34,Color("#f5e6c2"),true);h.position=Vector2(24,10);h.size=Vector2(720,50);panel.add_child(h)
	var body:=RichTextLabel.new();body.name="RealmCreditsText";body.position=Vector2(24,64);body.size=Vector2(748,307);body.scroll_active=true;body.fit_content=false;body.add_theme_font_override("normal_font",view.locale.body);body.add_theme_font_size_override("normal_font_size",22);body.add_theme_color_override("default_color",Color("#dfd7bd"));panel.add_child(body)
	body.text=FileAccess.get_file_as_string("res://art/REALM-THIRD-PARTY-NOTICES.txt")
	var back:=action(panel,"TitleCloseCredits","返回",close_credits,false,188.)
	back.position=Vector2(580,380);back.custom_minimum_size=Vector2(188,76);back.size=Vector2(188,76)

func hide_menu():
	menu.hide()

func show_menu(text:String=""):
	if is_instance_valid(credits_panel):close_credits()
	if is_instance_valid(save_drawer):close_save_drawer()
	if is_instance_valid(legacy_pending_overlay):
		legacy_pending_overlay.hide();legacy_pending_overlay.queue_free()
	legacy_pending_overlay=null
	menu.show()
	for b in buttons:b.disabled=false
	combat_available=false
	refresh_saved_choices()
	probe_combat_after_first_frame.call_deferred()
	message.text=text if not text.is_empty() else "2、4、6 人｜攻陷敵方主城\n練習：慢節奏，仍有敵軍"
	layout_menu.call_deferred()
