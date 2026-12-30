extends Control
## Presentation only. One static camera looks at the exact licensed castle art.
## No simulation, fake battlefield, game start, save or host/bridge ownership.
const COURT_SCENE:="res://art/native-r76-title/tevy-castle-keep-lod1-standard.glb"
const ROYAL_EMBLEM:="res://art/native-r76-title/royal-emblem.png"
const FALLBACK_ART:="res://art/native-r76-title/valley-title-artwork.webp"
const NativeHD=preload("res://frontier_r70_native_four_hd.gd")
const MEADOW:="res://art/civic/meadow_photo.jpg"
const SafeConsole=preload("res://frontier_v9_pocket_tactical_console.gd")
const INK:=Color("#101912")
const IVORY:=Color("#f7e9ca")
const GOLD:=Color("#e2c17a")
const MUTED:=Color("#c1c9ba")
const MAX_RENDER:=Vector2(1440.,1080.)
var owner_view:Node
var locale
var title_new:Button
var lab_status:Label
var title_word:Label
var title_en:Label
var mode_name:Label
var mode_meta:Label
var build_mark:Label
var art_mark:Label
var crest:Control
var backdrop:TextureRect
var shade:TextureRect
var shade_texture:GradientTexture2D
var vignette:TextureRect
var frame_art:Control
var stage_view:SubViewport
var stage_camera:Camera3D
var artwork_fit:=Vector3.ZERO
var artwork_live:=false
var artwork_hd_bound:=false
var fallback_art_live:=false
var fallback_source:Texture2D
var fallback_atlas:AtlasTexture
var layout_waiting:=false

class CrownMark extends Control:
	func _draw():
		var p:PackedVector2Array=PackedVector2Array([Vector2(.06,.15),Vector2(.25,.48),Vector2(.5,.025),Vector2(.75,.48),Vector2(.94,.15),Vector2(.87,.78),Vector2(.13,.78)])
		for i in p.size():p[i]*=size
		draw_colored_polygon(p,Color("#826238"))
		var edge:=p.duplicate()
		edge.append(p[0])
		draw_polyline(edge,Color("#e9c87d"),2.,true)
		draw_rect(Rect2(Vector2(.13,.79)*size,Vector2(.74,.11)*size),Color("#c7a365"))
		draw_line(Vector2(.5,.05)*size,Vector2(.5,.78)*size,Color("#e9c87d"),1.5,true)
		var gem:PackedVector2Array=PackedVector2Array([Vector2(.5,.39),Vector2(.58,.53),Vector2(.5,.67),Vector2(.42,.53)])
		for i in gem.size():gem[i]*=size
		draw_colored_polygon(gem,Color("#fae6a9"))
	func _notification(what:int):
		if what==NOTIFICATION_RESIZED:queue_redraw()

class EngravedFrame extends Control:
	func _draw():
		var p:=size
		var d:=minf(minf(p.x,p.y)*.11,57.)
		var bronze:=Color("#b99a63a6")
		draw_line(Vector2(0.,d),Vector2.ZERO,bronze,1.,true)
		draw_line(Vector2.ZERO,Vector2(d,0.),bronze,1.,true)
		draw_line(Vector2(p.x-d,0.),Vector2(p.x,0.),bronze,1.,true)
		draw_line(Vector2(p.x,0.),Vector2(p.x,d),bronze,1.,true)
		draw_line(Vector2(0.,p.y-d),Vector2(0.,p.y),bronze,1.,true)
		draw_line(Vector2(0.,p.y),Vector2(d,p.y),bronze,1.,true)
		draw_line(Vector2(p.x-d,p.y),p,bronze,1.,true)
		draw_line(p,Vector2(p.x,p.y-d),bronze,1.,true)
		draw_line(Vector2(d+12.,0.),Vector2(p.x-d-12.,0.),Color("#b99a6340"),1.,true)
		draw_line(Vector2(d+12.,p.y),Vector2(p.x-d-12.,p.y),Color("#b99a6340"),1.,true)
	func _notification(what:int):
		if what==NOTIFICATION_RESIZED:queue_redraw()

func mount(parent:CanvasLayer,view:Node,locale_source)->Dictionary:
	owner_view=view
	locale=locale_source
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	parent.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_make_artwork()
	_make_controls()
	resized.connect(_request_layout)
	_request_layout()
	return {"new_button":title_new,"status":lab_status}

func _full_texture(texture:Texture2D)->TextureRect:
	var t:=TextureRect.new()
	t.mouse_filter=Control.MOUSE_FILTER_IGNORE
	t.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode=TextureRect.STRETCH_SCALE
	t.texture=texture
	add_child(t)
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return t

func _gradient(colors:PackedColorArray,offsets:PackedFloat32Array,radial:=false)->GradientTexture2D:
	var g:=Gradient.new()
	g.colors=colors
	g.offsets=offsets
	var t:=GradientTexture2D.new()
	t.gradient=g
	t.width=512
	t.height=512 if radial else 2
	if radial:
		t.fill=GradientTexture2D.FILL_RADIAL
		t.fill_from=Vector2(.55,.46)
		t.fill_to=Vector2(1.,1.)
	return t

func _make_artwork():
	var base:=ColorRect.new()
	base.color=INK
	base.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(base)
	base.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Actual authorized artwork. A separate 3D world contains one real imported
	# castle and the game's existing ground material, never any match actors.
	stage_view=SubViewport.new()
	stage_view.name="PrivateTitleArtOnly"
	stage_view.size=Vector2i(480,270)
	stage_view.own_world_3d=true
	stage_view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	stage_view.gui_disable_input=true
	stage_view.msaa_3d=Viewport.MSAA_2X
	add_child(stage_view)
	var scene:=Node3D.new()
	stage_view.add_child(scene)
	var env:=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("#26342d")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#b5c6c7")
	env.ambient_light_energy=.56
	var world_environment:=WorldEnvironment.new()
	world_environment.environment=env
	scene.add_child(world_environment)
	var sun:=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-56.,-38.,0.)
	sun.light_color=Color("#ffe0b0")
	sun.light_energy=1.42
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=20.
	scene.add_child(sun)
	var rim:=DirectionalLight3D.new()
	rim.rotation_degrees=Vector3(-25.,142.,0.)
	rim.light_color=Color("#a6c9d1")
	rim.light_energy=.48
	scene.add_child(rim)
	var court:=load(COURT_SCENE) as PackedScene if ResourceLoader.exists(COURT_SCENE) else null
	var castle:=court.instantiate() as Node3D if court!=null else null
	var hd=NativeHD.new()
	if castle!=null:
		scene.add_child(castle)
		var nodes:=castle.find_children("*","MeshInstance3D",true,false)
		if castle is MeshInstance3D:nodes.push_front(castle)
		# Authored Tevy CC0 LOD1: eight mesh nodes, 15,600 source triangles.
		# Merge the genuine imported mesh AABBs after preserved node transforms.
		var combined:=AABB()
		var has_bounds:=false
		for n:Node in nodes:
			var mi:=n as MeshInstance3D
			if mi==null or mi.mesh==null:continue
			var actual_box:=mi.global_transform*mi.get_aabb()
			if not actual_box.has_volume():continue
			combined=combined.merge(actual_box) if has_bounds else actual_box
			has_bounds=true
		if nodes.size()==8 and has_bounds and combined.size.y>0.:
			var fit:=3.85/combined.size.y
			castle.scale=Vector3.ONE*fit
			var c:=combined.get_center()
			castle.position=Vector3(-c.x,-combined.position.y,-c.z)*fit
			artwork_fit=combined.size*fit
			artwork_live=true
			# Existing exact native 2K stone color and 1K normal/ARM only on
			# the authored structural stone material; preserve actual trim,
			# iron, lead roof and timber materials. Title instance only.
			var diffuse:Texture2D=hd.exact_texture("fort_wall_diff")
			var normal:Texture2D=hd.exact_texture("fort_wall_normal")
			var arm:Texture2D=hd.exact_texture("fort_wall_arm")
			if diffuse!=null and normal!=null and arm!=null:
				for n:Node in nodes:
					var mi:=n as MeshInstance3D
					if mi==null or mi.mesh==null:continue
					for i in mi.mesh.get_surface_count():
						var original:=mi.mesh.surface_get_material(i) as StandardMaterial3D
						if original==null or original.resource_name!="stone_l1":continue
						var m:=original.duplicate() as StandardMaterial3D
						m.albedo_texture=diffuse
						m.albedo_color=Color("#d9d1bf")
						m.normal_enabled=true
						m.normal_texture=normal
						m.normal_scale=.45
						m.roughness=.94
						m.roughness_texture=arm
						m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
						m.ao_enabled=true
						m.ao_texture=arm
						m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
						m.uv1_triplanar=true
						m.uv1_world_triplanar=true
						m.uv1_scale=Vector3.ONE*.58
						m.uv1_triplanar_sharpness=6.
						m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
						mi.set_surface_override_material(i,m)
						artwork_hd_bound=true
	if not artwork_live:
		# Never bring back the raw toy castle. Existing approved decorative
		# title key art is an explicit non-gameplay fallback, no new synthesis.
		stage_view.queue_free()
		stage_view=null
		fallback_source=load(FALLBACK_ART) as Texture2D if ResourceLoader.exists(FALLBACK_ART) else null
		if fallback_source!=null:
			fallback_atlas=AtlasTexture.new()
			fallback_atlas.atlas=fallback_source
			fallback_atlas.region=Rect2(Vector2.ZERO,fallback_source.get_size())
			backdrop=_full_texture(fallback_atlas)
			fallback_art_live=true
	else:
		var ground:=MeshInstance3D.new()
		var plane:=PlaneMesh.new()
		plane.size=Vector2(85.,85.)
		ground.mesh=plane
		var material:=StandardMaterial3D.new()
		var meadow_hd:Texture2D=hd.exact_texture("meadow_diff")
		material.albedo_texture=meadow_hd if meadow_hd!=null else load(MEADOW) as Texture2D
		material.albedo_color=Color("#68755d")
		material.roughness=1.
		material.uv1_scale=Vector3(15.,15.,1.)
		material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		ground.material_override=material
		ground.position.y=-.035
		scene.add_child(ground)
		stage_camera=Camera3D.new()
		stage_camera.projection=Camera3D.PROJECTION_ORTHOGONAL
		stage_camera.keep_aspect=Camera3D.KEEP_HEIGHT
		stage_camera.near=.1
		stage_camera.far=100.
		scene.add_child(stage_camera)
		stage_camera.current=true
		backdrop=_full_texture(stage_view.get_texture())
	# Decorative source art only; future actual title screenshot must verify
	# import, material binding and composition before any release claim.
	set_meta("r76_title_artwork",{"authored_tevy_model":artwork_live,"title_only_hd_stone_bound":artwork_hd_bound,"approved_keyart_fallback":fallback_art_live,"actual_match":false})
	shade_texture=_gradient(PackedColorArray([Color("#0e1815f2"),Color("#0e1815db"),Color("#10191235"),Color("#10191203")]),PackedFloat32Array([0.,.32,.64,1.]))
	shade=_full_texture(shade_texture)
	vignette=_full_texture(_gradient(PackedColorArray([Color("#10191200"),Color("#10191211"),Color("#101912c4")]),PackedFloat32Array([0.,.68,1.]),true))
	frame_art=EngravedFrame.new()
	frame_art.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(frame_art)

func _label(text:String,color:Color,title:=false)->Label:
	var l:=Label.new()
	locale.label(l,"title" if title else "body")
	l.text=text
	l.add_theme_color_override("font_color",color)
	l.add_theme_color_override("font_shadow_color",Color("#050c08aa"))
	l.add_theme_constant_override("shadow_offset_y",2)
	l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE
	l.clip_text=true
	add_child(l)
	return l

func _button_style(fill:Color,edge:Color)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=fill
	s.border_color=edge
	s.set_border_width_all(2)
	s.set_corner_radius_all(3)
	s.shadow_color=Color("#020805aa")
	s.shadow_size=5
	s.shadow_offset=Vector2(0.,3.)
	s.content_margin_left=18.
	s.content_margin_right=18.
	s.content_margin_top=8.
	s.content_margin_bottom=8.
	return s

func _make_controls():
	var emblem:=load(ROYAL_EMBLEM) as Texture2D if ResourceLoader.exists(ROYAL_EMBLEM) else null
	if emblem!=null:
		var emblem_view:=TextureRect.new()
		emblem_view.texture=emblem
		emblem_view.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		emblem_view.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		crest=emblem_view
	else:crest=CrownMark.new()
	crest.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(crest)
	title_word=_label("霧谷王旗",IVORY,true)
	title_en=_label("V A L L E Y  &  C R O W N",GOLD,true)
	mode_name=_label("木材前線",IVORY,true)
	mode_meta=_label("四人戰場  ·  2 對 2",MUTED)
	title_new=Button.new()
	title_new.name="NewSpacingFour"
	title_new.text="開始戰局"
	locale.button(title_new)
	title_new.add_theme_color_override("font_color",Color("#fff0cc"))
	title_new.add_theme_color_override("font_hover_color",Color("#fff8de"))
	title_new.add_theme_color_override("font_pressed_color",Color("#f2ddad"))
	title_new.add_theme_color_override("font_disabled_color",Color("#b9c0b2"))
	title_new.add_theme_stylebox_override("normal",_button_style(Color("#715936"),Color("#e6c78a")))
	title_new.add_theme_stylebox_override("hover",_button_style(Color("#937447"),Color("#ffe8b3")))
	title_new.add_theme_stylebox_override("pressed",_button_style(Color("#544229"),Color("#e4c785")))
	title_new.add_theme_stylebox_override("disabled",_button_style(Color("#41493b"),Color("#737963")))
	var focus:=_button_style(Color.TRANSPARENT,Color("#fff1bc"))
	focus.shadow_size=0
	title_new.add_theme_stylebox_override("focus",focus)
	add_child(title_new)
	lab_status=_label("新戰局 · 不沿用舊存檔",MUTED)
	lab_status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	var actual_build:=str(ProjectSettings.get_setting("application/config/version","")).strip_edges()
	build_mark=_label("版本 "+actual_build if not actual_build.is_empty() and actual_build.length()<=24 else "開發試玩",Color("#bfc2b0"))
	art_mark=_label("開場模型展示 · Tevy · CC0" if artwork_live else "開場美術 · 非實際戰場",Color("#bfc2b0"))
	art_mark.visible=artwork_live or fallback_art_live

func _request_layout():
	if layout_waiting:return
	layout_waiting=true
	_layout.call_deferred()

func _safe_logical()->Dictionary:
	var safe:Rect2=SafeConsole.safe_area(owner_view)
	var px_per_logical:float=maxf(.25,get_viewport().get_stretch_transform().get_scale().abs().y)
	# Browser CSS insets are the actual notch/foldable viewport values. Do not
	# request network/storage or write title/game state; temporary probe removed.
	if OS.has_feature("web"):
		var raw=JavaScriptBridge.eval("""(()=>{const c=document.getElementById('canvas');if(!c)return '';const r=c.getBoundingClientRect();if(!r.width||!r.height)return '';const d=document.createElement('div');d.style.cssText='position:fixed;pointer-events:none;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.appendChild(d);const s=getComputedStyle(d);const q=[r.width,r.height,parseFloat(s.paddingTop)||0,parseFloat(s.paddingRight)||0,parseFloat(s.paddingBottom)||0,parseFloat(s.paddingLeft)||0];d.remove();return JSON.stringify(q)})()""",true)
		if raw is String:
			var values=JSON.parse_string(raw)
			if values is Array and values.size()==6 and float(values[0])>0. and float(values[1])>0.:
				var rx:=size.x/float(values[0])
				var ry:=size.y/float(values[1])
				px_per_logical=1./ry
				var top:=float(values[2])*ry
				var right:=float(values[3])*rx
				var bottom:=float(values[4])*ry
				var left:=float(values[5])*rx
				var css_safe:=Rect2(left,top,maxf(0.,size.x-left-right),maxf(0.,size.y-top-bottom))
				if css_safe.has_area() and safe.intersects(css_safe):safe=safe.intersection(css_safe)
	# Conservative quiet margins even if CSS safe area is unavailable.
	var margin:=Vector2(clampf(size.x*.035,15.,50.),clampf(size.y*.032,12.,40.))
	var inset:=Rect2(safe.position+margin,safe.size-margin*2.)
	return {"rect":inset if inset.has_area() else safe,"px_per_logical":px_per_logical}

func _place(c:Control,x:float,y:float,w:float,h:float):
	c.position=Vector2(x,y)
	c.size=Vector2(maxf(1.,w),maxf(1.,h))

func _font(c:Control,v:float):
	c.add_theme_font_size_override("font_size",maxi(12,roundi(v)))

func _layout():
	layout_waiting=false
	if not is_inside_tree() or size.x<=0. or size.y<=0. or title_new==null:return
	var area:=_safe_logical()
	var safe:Rect2=area.rect
	var x:=safe.position.x
	var y:=safe.position.y
	var w:=safe.size.x
	var h:=safe.size.y
	if w<=0. or h<=0.:return
	var portrait:=size.y>size.x*1.05
	var text_w:=minf(w*.52,580.) if not portrait else minf(w*.90,680.)
	var text_x:=x if not portrait else x+(w-text_w)*.5
	var crest_size:=clampf(minf(text_w*.19,h*.115),32.,74.)
	var big:=clampf(minf(text_w*.18,h*.132),28.,86.)
	var small:=clampf(minf(text_w*.043,h*.039),13.,28.)
	var mode:=clampf(minf(text_w*.105,h*.076),20.,46.)
	var touch_height:=maxf(55.,48./float(area.px_per_logical))
	var gap:=clampf(h*.019,7.,19.)
	var content_h:=crest_size+big*1.23+small*1.4+mode*1.27+small*1.45+touch_height+small*2.2+gap*4.
	var at_y:=y+maxf(0.,(h-content_h)*.47) if not portrait else y+maxf(0.,h-content_h-small*2.)
	var align:=HORIZONTAL_ALIGNMENT_CENTER if portrait else HORIZONTAL_ALIGNMENT_LEFT
	for l:Label in [title_word,title_en,mode_name,mode_meta,lab_status]:l.horizontal_alignment=align
	_place(crest,text_x+(text_w-crest_size)*.5 if portrait else text_x,at_y,crest_size,crest_size)
	at_y+=crest_size+gap
	_font(title_word,big);_place(title_word,text_x,at_y,text_w,big*1.23);at_y+=big*1.23
	_font(title_en,small*.9);_place(title_en,text_x,at_y,text_w,small*1.4);at_y+=small*1.4+gap
	_font(mode_name,mode);_place(mode_name,text_x,at_y,text_w,mode*1.27);at_y+=mode*1.27
	_font(mode_meta,small);_place(mode_meta,text_x,at_y,text_w,small*1.45);at_y+=small*1.45+gap
	var button_width:=minf(text_w,maxf(280.,text_w*.80))
	_font(title_new,clampf(small*1.45,20.,36.));_place(title_new,text_x+(text_w-button_width)*.5 if portrait else text_x,at_y,button_width,touch_height);at_y+=touch_height+gap
	_font(lab_status,small*.9);_place(lab_status,text_x,at_y,text_w,minf(small*2.2,maxf(24.,y+h-at_y)))
	_place(frame_art,x-gap*.5,y-gap*.5,w+gap,h+gap)
	_font(build_mark,small*.76);build_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;_place(build_mark,x+w*.5,y,w*.5,small*1.5)
	_font(art_mark,small*.76);art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;_place(art_mark,x+w*.37,y+h-small*1.5,w*.63,small*1.5)
	if portrait:
		shade_texture.height=512
		shade_texture.fill_from=Vector2(.5,1.)
		shade_texture.fill_to=Vector2(.5,0.)
	else:
		shade_texture.height=2
		shade_texture.fill_from=Vector2(0.,.5)
		shade_texture.fill_to=Vector2(1.,.5)
	if fallback_art_live and fallback_atlas!=null:
		var original_size:=fallback_source.get_size()
		var fit_width:=minf(original_size.x,original_size.y*size.x/size.y)
		var fit_height:=minf(original_size.y,original_size.x*size.y/size.x)
		var center_x:=original_size.x*.76 if portrait else original_size.x*.5
		fallback_atlas.region=Rect2(Vector2(clampf(center_x-fit_width*.5,0.,original_size.x-fit_width),(original_size.y-fit_height)*.5),Vector2(fit_width,fit_height))
	if artwork_live and is_instance_valid(stage_view):
		# Cap actual title raster to one 1440x1080 surface. Redraw only once on
		# mount/resize, no second continuous game renderer during gameplay.
		var scale:=minf(MAX_RENDER.x/size.x,MAX_RENDER.y/size.y)
		stage_view.size=Vector2i(maxi(1,roundi(size.x*scale)),maxi(1,roundi(size.y*scale)))
		var aim:=Vector3(0.,artwork_fit.y*.53,0.)
		var offset:=Vector3(5.5,2.45,7.6)
		stage_camera.position=aim+offset
		stage_camera.look_at(aim,Vector3.UP)
		var view_height:=maxf(artwork_fit.y*1.38,maxf(artwork_fit.x,artwork_fit.z)*1.20)
		if portrait:view_height=maxf(artwork_fit.y*1.65,maxf(artwork_fit.x,artwork_fit.z)*1.17*size.y/size.x)
		stage_camera.size=view_height
		var world_width:=view_height*size.x/size.y
		var shift:=stage_camera.basis.y*(-view_height*.22) if portrait else stage_camera.basis.x*(-world_width*.22)
		stage_camera.position+=shift
		stage_view.render_target_update_mode=SubViewport.UPDATE_ONCE
