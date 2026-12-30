extends "res://frontier_r118_spacing_records_title.gd"
## Native direct entry. Existing approved decorative key art only, NOT
## a battlefield screenshot. No new renderer, simulation, route or save.
const KEY_ART_SHA="5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5"
const CREST_SHA="ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964"

func _make_artwork():
	var base:=ColorRect.new()
	base.color=INK
	base.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(base)
	base.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Avoid loading the separate old title 3D SubViewport/HD terrain/roof
	# maps. The exact original approved landscape artwork has dark visual
	# negative space on the left, a castle on the right and no baked text.
	fallback_source=load(FALLBACK_ART) as Texture2D if ResourceLoader.exists(FALLBACK_ART) else null
	if fallback_source!=null and fallback_source.get_size()==Vector2(1599,900):
		fallback_atlas=AtlasTexture.new()
		fallback_atlas.atlas=fallback_source
		fallback_atlas.region=Rect2(Vector2.ZERO,fallback_source.get_size())
		backdrop=_full_texture(fallback_atlas)
		fallback_art_live=true
	artwork_live=false;artwork_hd_bound=false
	stage_view=null;stage_camera=null
	# Soft contrast only, no web card. Direction is switched on portrait.
	shade_texture=_gradient(PackedColorArray([Color("#0c1512e8"),Color("#0c1512a8"),Color("#10191214"),Color("#10191200")]),PackedFloat32Array([0.,.31,.66,1.]))
	shade=_full_texture(shade_texture)
	vignette=_full_texture(_gradient(PackedColorArray([Color("#10191200"),Color("#10191209"),Color("#10191280")]),PackedFloat32Array([0.,.73,1.]),true))
	set_meta("r76_title_artwork",{"authored_tevy_model":false,"title_only_hd_stone_bound":false,"approved_keyart_fallback":fallback_art_live,"actual_match":false})
	set_meta("r122_title_artwork",{"source_artwork":"existing_approved_decorative_keyart","source_pixels":[1599,900] if fallback_art_live else [],"source_archive_sha256":KEY_ART_SHA,"source_crest_archive_sha256":CREST_SHA,"decorative_not_actual_battle":true,"extra_native_title_3d_viewports":0,"actual_gameplay_authority":false})

func _make_controls():
	super._make_controls()
	title_en.text="VALLEY & CROWN"
	mode_name.text="木材前線  ·  2 對 2"
	mode_meta.text="單人戰局  ·  三名電腦"
	title_new.text="開始戰局"
	title_new.add_theme_color_override("font_color",Color("#132016"))
	title_new.add_theme_color_override("font_hover_color",Color("#142018"))
	title_new.add_theme_color_override("font_pressed_color",Color("#f8e4b7"))
	title_new.add_theme_stylebox_override("normal",_button_style(Color("#d9b86f"),Color("#f0d696")))
	title_new.add_theme_stylebox_override("hover",_button_style(Color("#edce8a"),Color("#ffe9b1")))
	title_new.add_theme_stylebox_override("pressed",_button_style(Color("#715a34"),Color("#ebce8f")))
	records_button.text="存檔紀錄"
	records_button.add_theme_stylebox_override("normal",_button_style(Color("#15251eaa"),Color("#aa9066")))
	records_button.add_theme_stylebox_override("hover",_button_style(Color("#30483b"),Color("#e0c184")))
	lab_status.text="新戰局 · 不沿用舊存檔"
	art_mark.text="開場美術 · 非實際戰場"
	art_mark.visible=fallback_art_live

func _safe_logical()->Dictionary:
	var bounds:Rect2=get_viewport().get_visible_rect()
	var safe:Rect2=bounds
	var px_per_logical:=1.
	var measured:=false
	if not OS.has_feature("web") and DisplayServer.get_name()!="headless":
		var scale:Vector2=get_viewport().get_stretch_transform().get_scale().abs()
		px_per_logical=minf(scale.x,scale.y) if scale.is_finite() and minf(scale.x,scale.y)>.1 else 1.
		if OS.get_name() in ["iOS","Android"]:
			var native:=DisplayServer.get_display_safe_area()
			var inv:Transform2D=get_viewport().get_screen_transform().affine_inverse()
			var a:Vector2=inv*Vector2(native.position)
			var z:Vector2=inv*Vector2(native.end)
			var physical:=Rect2(a,z-a)
			if physical.has_area() and safe.intersects(physical):safe=safe.intersection(physical)
	elif OS.has_feature("web"):
		# Read only actual canvas DOM geometry and CSS safe insets; no
		# page navigation, storage, input dispatch or game state.
		var raw=JavaScriptBridge.eval("""(()=>{const c=document.getElementById('canvas');if(!c)return '';const r=c.getBoundingClientRect();if(!r.width||!r.height)return '';const d=document.createElement('div');d.style.cssText='position:fixed;pointer-events:none;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.appendChild(d);const s=getComputedStyle(d);const q=[r.width,r.height,parseFloat(s.paddingTop)||0,parseFloat(s.paddingRight)||0,parseFloat(s.paddingBottom)||0,parseFloat(s.paddingLeft)||0];d.remove();return JSON.stringify(q)})()""",true)
		if raw is String:
			var values=JSON.parse_string(raw)
			if values is Array and values.size()==6 and values.all(func(x):return typeof(x) in [TYPE_INT,TYPE_FLOAT] and is_finite(float(x)) and float(x)>=0.) and float(values[0])>0. and float(values[1])>0. and size.x>0. and size.y>0.:
				var rx:=size.x/float(values[0])
				var ry:=size.y/float(values[1])
				var left:=float(values[5])*rx
				var right:=float(values[3])*rx
				var top:=float(values[2])*ry
				var bottom:=float(values[4])*ry
				var css:=Rect2(bounds.position+Vector2(left,top),Vector2(size.x-left-right,size.y-top-bottom))
				if css.has_area() and safe.intersects(css):
					safe=safe.intersection(css)
					px_per_logical=1./maxf(rx,ry)
					measured=true
	var pad:=minf(maxf(12.,8./px_per_logical),minf(safe.size.x,safe.size.y)*.075)
	if safe.size.x>pad*2. and safe.size.y>pad*2.:safe=safe.grow(-pad)
	return {"rect":safe,"px_per_logical":px_per_logical,"actual_web_css_measured":measured}

func _layout():
	layout_waiting=false
	if not is_inside_tree() or size.x<=0. or size.y<=0. or not is_instance_valid(title_new):return
	var area:=_safe_logical()
	var safe:Rect2=area.rect
	if not safe.has_area():return
	var x:=safe.position.x
	var y:=safe.position.y
	var w:=safe.size.x
	var h:=safe.size.y
	var portrait:=size.y>size.x*1.05
	var text_w:=minf(w*.95,590.) if portrait else minf(w*.49,590.)
	var text_x:=x+(w-text_w)*.5 if portrait else x+minf(w*.035,34.)
	var align:=HORIZONTAL_ALIGNMENT_CENTER if portrait else HORIZONTAL_ALIGNMENT_LEFT
	var min_touch:=maxf(54.,ceilf(44./float(area.px_per_logical)))
	var primary_h:=maxf(min_touch,minf(h*.135,76.))
	var secondary_h:=min_touch
	var gap:=clampf(h*.015,6.,14.)
	var big:=clampf(minf(text_w*.18,h*.12),25.,72.)
	var small:=clampf(minf(text_w*.055,h*.047),13.,23.)
	var crest_size:=clampf(minf(text_w*.20,h*.125),32.,82.)
	# Prefer one clear title and two real controls. On short layouts remove
	# only decorative emblem/English tagline, not any action or status.
	var short:=h<maxf(315.,primary_h+secondary_h+185.)
	crest.visible=not short
	title_en.visible=not short
	var title_height:=big*1.2
	var mode_h:=small*1.25
	var status_h:=maxf(22.,small*1.45)
	var content:=title_height+mode_h*2.+primary_h+secondary_h+status_h+gap*5.
	if not short:content+=crest_size+small*1.3+gap*2.
	var bottom_space:=maxf(small*1.5,gap)
	var hold:=content+bottom_space>h or text_w<min_touch
	var at_y:=y+maxf(0.,h-content-bottom_space) if portrait else y+maxf(0.,(h-content-bottom_space)*.46)
	for label:Label in [title_word,title_en,mode_name,mode_meta,lab_status]:label.horizontal_alignment=align
	if crest.visible:
		_place(crest,text_x+(text_w-crest_size)*.5 if portrait else text_x,at_y,crest_size,crest_size)
		at_y+=crest_size+gap
	_font(title_word,big);_place(title_word,text_x,at_y,text_w,title_height);at_y+=title_height+gap
	if title_en.visible:
		_font(title_en,small*.86);_place(title_en,text_x,at_y,text_w,small*1.3);at_y+=small*1.3+gap
	_font(mode_name,small);_place(mode_name,text_x,at_y,text_w,mode_h);at_y+=mode_h
	_font(mode_meta,small*.86);_place(mode_meta,text_x,at_y,text_w,mode_h);at_y+=mode_h+gap
	_font(title_new,clampf(small*1.42,19.,32.));_place(title_new,text_x,at_y,text_w,primary_h);at_y+=primary_h+gap
	# Secondary records is visually subordinate, not a second entrance.
	var rec_w:=minf(text_w,maxf(min_touch,maxf(150.,text_w*.50)))
	_font(records_button,clampf(small*.93,14.,22.));_place(records_button,text_x+(text_w-rec_w)*.5 if portrait else text_x,at_y,rec_w,secondary_h);at_y+=secondary_h+gap
	records_button.show()
	_font(lab_status,small*.85);_place(lab_status,text_x,at_y,text_w,status_h)
	_font(build_mark,small*.7);build_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;_place(build_mark,x+w*.53,y,w*.47,small*1.2)
	_font(art_mark,small*.7);art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;_place(art_mark,x+w*.48,y+h-small*1.2,w*.52,small*1.2)
	if portrait:
		shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	else:
		shade_texture.height=2;shade_texture.fill_from=Vector2(0.,.5);shade_texture.fill_to=Vector2(1.,.5)
	if fallback_art_live and fallback_atlas!=null:
		var source_size:=fallback_source.get_size()
		var fw:=minf(source_size.x,source_size.y*size.x/size.y)
		var fh:=minf(source_size.y,source_size.x*size.y/size.x)
		var cx:=source_size.x*.80 if portrait else source_size.x*.5
		fallback_atlas.region=Rect2(Vector2(clampf(cx-fw*.5,0.,source_size.x-fw),(source_size.y-fh)*.5),Vector2(fw,fh))
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":portrait,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":min_touch,"actual_geometry_hold":hold or not safe.encloses(title_new.get_global_rect()) or not safe.encloses(records_button.get_global_rect()),"one_direct_start_button":title_new.name=="NewSpacingFour","records_secondary":true})
	if is_instance_valid(records_modal):_layout_records()
