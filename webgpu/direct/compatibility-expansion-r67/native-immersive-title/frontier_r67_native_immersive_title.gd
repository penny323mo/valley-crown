extends Control
## Presentation only. One static camera looks at the exact licensed castle art.
## No simulation, fake battlefield, game start, save or host/bridge ownership.
const COURT_SCENE:="res://art/strongholds/stone-keep-compound.glb"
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
	env.background_color=Color("#263b34")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#bfc8b9")
	env.ambient_light_energy=.68
	var world_environment:=WorldEnvironment.new()
	world_environment.environment=env
	scene.add_child(world_environment)
	var sun:=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-42.,-34.,0.)
	sun.light_color=Color("#f3d5a3")
	sun.light_energy=1.38
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=26.
	scene.add_child(sun)
	var rim:=DirectionalLight3D.new()
	rim.rotation_degrees=Vector3(-25.,142.,0.)
	rim.light_color=Color("#a6c9d1")
	rim.light_energy=.42
	scene.add_child(rim)
	var court:=load(COURT_SCENE) as PackedScene
	var castle:=court.instantiate() as Node3D if court!=null else null
	if castle!=null:
		scene.add_child(castle)
		var nodes:=castle.find_children("*","MeshInstance3D",true,false)
		if castle is MeshInstance3D:
			nodes.push_front(castle)
		# This exact GLB has one authored mesh; fit to its actual source AABB.
		if nodes.size()==1:
			var mesh_instance:=nodes[0] as MeshInstance3D
			var box:=mesh_instance.get_aabb()
			if box.has_volume():
				var center:=mesh_instance.transform*box.get_center()
				castle.position=Vector3(-center.x,-box.position.y,-center.z)
				artwork_fit=Vector3(box.size.x,box.size.y,box.size.z)
				artwork_live=true
	if not artwork_live:
		# Neutral backdrop instead of inventing/replacing the real title model.
		stage_view.queue_free()
		stage_view=null
	else:
		var ground:=MeshInstance3D.new()
		var plane:=PlaneMesh.new()
		plane.size=Vector2(85.,85.)
		ground.mesh=plane
		var material:=StandardMaterial3D.new()
		material.albedo_texture=load(MEADOW) as Texture2D
		material.albedo_color=Color("#98a58b")
		material.roughness=1.
		material.uv1_scale=Vector3(25.,25.,1.)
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
	shade_texture=_gradient(PackedColorArray([Color("#101912f8"),Color("#101912eb"),Color("#10191265"),Color("#1019120a")]),PackedFloat32Array([0.,.32,.64,1.]))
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
	crest=CrownMark.new()
	crest.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(crest)
	title_word=_label("霧谷王旗",IVORY,true)
	title_en=_label("V A L L E Y  &  C R O W N",GOLD,true)
	mode_name=_label("木材前線",IVORY,true)
	mode_meta=_label("四人戰場  ·  2 對 2",MUTED)
	title_new=Button.new()
	title_new.name="NewSpacingFour"
	title_new.text="開始戰局  ›"
	locale.button(title_new)
	title_new.add_theme_color_override("font_color",Color("#182117"))
	title_new.add_theme_color_override("font_hover_color",Color("#101a10"))
	title_new.add_theme_color_override("font_pressed_color",Color("#0d120d"))
	title_new.add_theme_color_override("font_disabled_color",Color("#b9c0b2"))
	title_new.add_theme_stylebox_override("normal",_button_style(Color("#bda16b"),Color("#f1d698")))
	title_new.add_theme_stylebox_override("hover",_button_style(Color("#e0bf7d"),Color("#ffe8b3")))
	title_new.add_theme_stylebox_override("pressed",_button_style(Color("#a68b57"),Color("#e4c785")))
	title_new.add_theme_stylebox_override("disabled",_button_style(Color("#41493b"),Color("#737963")))
	var focus:=_button_style(Color.TRANSPARENT,Color("#fff1bc"))
	focus.shadow_size=0
	title_new.add_theme_stylebox_override("focus",focus)
	add_child(title_new)
	lab_status=_label("新戰局 · 不沿用舊存檔",MUTED)
	lab_status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	build_mark=_label("R67  ·  PRIVATE BUILD",Color("#b6b8a3"))
	art_mark=_label("開場模型展示 · Vinish.dev · CC BY 4.0",Color("#b6b8a3"))
	art_mark.visible=artwork_live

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
	_font(title_new,clampf(small*1.55,20.,38.));_place(title_new,text_x,at_y,text_w,touch_height);at_y+=touch_height+gap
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
	if artwork_live and is_instance_valid(stage_view):
		# Cap actual title raster to one 1440x1080 surface. Redraw only once on
		# mount/resize, no second continuous game renderer during gameplay.
		var scale:=minf(MAX_RENDER.x/size.x,MAX_RENDER.y/size.y)
		stage_view.size=Vector2i(maxi(1,roundi(size.x*scale)),maxi(1,roundi(size.y*scale)))
		var aim:=Vector3(0.,artwork_fit.y*.48,0.)
		var offset:=Vector3(6.7,4.8,6.7)
		stage_camera.position=aim+offset
		stage_camera.look_at(aim,Vector3.UP)
		var view_height:=artwork_fit.length()*1.54 if not portrait else artwork_fit.length()*2.05
		stage_camera.size=view_height
		var world_width:=view_height*size.x/size.y
		var shift:=stage_camera.basis.y*(-view_height*.22) if portrait else stage_camera.basis.x*(-world_width*.22)
		stage_camera.position+=shift
		stage_view.render_target_update_mode=SubViewport.UPDATE_ONCE
