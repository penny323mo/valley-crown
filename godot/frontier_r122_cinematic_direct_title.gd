extends "res://frontier_r118_spacing_records_title.gd"
## Native direct entry. Existing approved decorative key art only, NOT
## a battlefield screenshot. No new renderer, simulation, route or save.
const KEY_ART_SHA="5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5"
const CREST_SHA="ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964"
const R158Modes=preload("res://frontier_r158_native_title_modes.gd")
var r158_modes=R158Modes.new()

func r158_start_selected():
	r158_modes.start()

func r158_mode_receipt()->Dictionary:
	var result:Dictionary=r158_modes.receipt()
	# Native read-only metadata from actual title-local FontFile binding.
	# No new gameplay callback or synthetic glyph verification.
	var actual_font:Variant=get_meta("r316_title_locale",{})
	result["r316_title_locale"]=actual_font.duplicate(true) if actual_font is Dictionary else {}
	return result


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

# Title-local fallback pair uses exact original Noto HK glyph outlines.
# Never mutate owner_view's shared locale or cached primary Font resources.
func _r316_title_locale():
	var primary_body:Font=locale.body
	var primary_display:Font=locale.display
	var extra_body:Font=load("res://ui/fonts/r316_title_body_hk_fallback.otf") as Font
	var extra_display:Font=load("res://ui/fonts/r316_title_display_hk_fallback.otf") as Font
	if extra_body==null or extra_display==null:
		set_meta("r316_title_locale",{"actual_title_local_only":false,"actual_font_fallback_missing":true})
		return
	var body:Font=primary_body.duplicate() as Font
	var display:Font=primary_display.duplicate() as Font
	var body_fallbacks:Array[Font]=[];body_fallbacks.assign(body.fallbacks);body_fallbacks.append(extra_body);body.fallbacks=body_fallbacks
	var display_fallbacks:Array[Font]=[];display_fallbacks.assign(display.fallbacks);display_fallbacks.append(extra_display);display.fallbacks=display_fallbacks
	var title_locale=preload("res://frontier_locale.gd").new()
	title_locale.body=body;title_locale.display=display;locale=title_locale
	var missing:Array[String]=[]
	for codepoint:String in "…三並任份何光共刪功器均增展影核模無私紀編腦衡角距身輸錄離非首":
		var cp:int=codepoint.unicode_at(0)
		if not body.has_char(cp) or not display.has_char(cp):missing.append(codepoint)
	set_meta("r316_title_locale",{"actual_title_local_only":true,"actual_missing_hk_glyphs":missing,"actual_primary_font_retained":primary_body!=body and primary_display!=display,"actual_owner_locale_unchanged":owner_view.locale!=locale})

func _make_controls():
	_r316_title_locale()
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
	r158_modes.mount(self)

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
	# Headless tests use the actual window dimensions and stretch viewport,
	# not a claim of device safe-area or physical CSS measurement.
	elif DisplayServer.get_name()=="headless" and not OS.has_feature("web"):
		var physical_size:=Vector2(get_window().size)
		# Godot's unconfigured headless window is a 64×64 dummy;
		# it is not a physical canvas. Retain the logical layout
		# reference there; explicitly sized headless fixtures still
		# check the real window/viewport ratio.
		if physical_size!=Vector2(64.,64.) and bounds.has_area() and physical_size.x>0. and physical_size.y>0.:
			px_per_logical=minf(physical_size.x/bounds.size.x,physical_size.y/bounds.size.y)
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

# One native title: cinematic original key art, direct battle cards, one
# unchanged Start action and the real existing four-player records action.
# This layout has no page, modal chooser or extra loading step.
func _r306_layout_battlefield(area:Dictionary)->bool:
	if r158_modes.count()<2 or r158_modes.r306_cards.size()!=r158_modes.mode_keys().size():return false
	var safe:Rect2=area.rect
	var w:float=safe.size.x;var h:float=safe.size.y
	var portrait:bool=size.y>size.x*1.05
	var touch:float=maxf(54.,ceilf(44./float(area.px_per_logical)))
	# In portrait the physical canvas can be much narrower than the logical
	# viewport. Keep real text readable, not just the touch rectangle.
	var text_scale:float=clampf(1./float(area.px_per_logical),1.,2.4)
	r158_modes.r306_text_scale=text_scale
	var deck_w:float=minf(w,850.)
	var gap:float=clampf(h*.012,6.,10.)
	_font(title_new,clampf(h*.038,19.,26.)*text_scale)
	_font(records_button,clampf(h*.026,14.,19.)*text_scale)
	var primary_min:float=maxf(touch,title_new.get_combined_minimum_size().x)
	var records_min:float=maxf(touch,records_button.get_combined_minimum_size().x)
	var side:bool=deck_w>=primary_min+records_min+gap
	var action_h:float=maxf(touch,58.)
	var action_total:float=action_h if side else action_h*2.+gap
	var small:float=clampf(h*.029,13.,20.)*text_scale
	var hero_h:float=maxf(58.*text_scale,minf(h*.19,104.*text_scale))
	_font(lab_status,small*.8)
	var status_h:float=maxf(26.,lab_status.get_combined_minimum_size().y+4.)
	var avail:float=h-hero_h-action_total-status_h-gap*5.
	if avail<=0.:return false
	# A landscape game title is an asymmetrical scene: the native controls
	# occupy the naturally dark left woodland, the castle and river remain
	# the focal point on the right. Portrait has a vertical command folio.
	var spec:=r158_modes.r306_layout_spec(deck_w,avail,touch,gap,portrait)
	var rail_w:float=minf(w*.62,680.)
	var rail_spec:=r158_modes.r306_layout_spec(rail_w,avail,touch,gap,false)
	var landscape_rail:bool=not portrait and rail_spec.fits and rail_spec.columns==3 and rail_w>=primary_min+records_min+gap
	if landscape_rail:
		deck_w=rail_w;spec=rail_spec
	if not spec.fits:return false
	var deck_x:float=safe.position.x if landscape_rail else safe.position.x+(w-deck_w)*.5
	var deck_y:float=safe.end.y-(spec.total+action_total+status_h+gap*3.)
	if deck_y<safe.position.y+hero_h:return false
	# Art stays the approved decorative native background, not game pixels.
	# More space is allocated to actionable map cards rather than a web badge.
	var hero_y:float=safe.position.y+gap*.5
	var emblem:float=minf(hero_h*.72,64.*text_scale)
	var title_size:float=clampf(minf(deck_w*.085,hero_h*.55),24.,54.*text_scale)
	crest.show();title_en.show()
	_place(crest,deck_x,hero_y,emblem,emblem)
	_font(title_word,title_size);title_word.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(title_word,deck_x+emblem+gap,hero_y,deck_w-emblem-gap,title_size*1.2)
	_font(title_en,small*.85);title_en.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(title_en,deck_x+emblem+gap,hero_y+title_size*1.2,deck_w-emblem-gap,small*1.25)
	# The cards carry actual map/roster metadata. Compact native mode uses
	# selected detail on the title rail; no duplicated webpage-like copy.
	mode_name.hide();mode_meta.hide()
	r158_modes.r306_place(self,Rect2(deck_x,deck_y,deck_w,spec.total),spec,gap,touch,safe)
	if not r158_modes.layout_visible:return false
	var ay:float=deck_y+spec.total+gap
	if side:
		var pw:float=clampf(deck_w*.65,primary_min,deck_w-records_min-gap)
		_place(title_new,deck_x,ay,pw,action_h);_place(records_button,deck_x+pw+gap,ay,deck_w-pw-gap,action_h)
		ay+=action_h+gap
	else:
		_place(title_new,deck_x,ay,deck_w,action_h);ay+=action_h+gap
		_place(records_button,deck_x,ay,deck_w,action_h);ay+=action_h+gap
	records_button.show()
	var actual_primary:Rect2=title_new.get_global_rect()
	var actual_records:Rect2=records_button.get_global_rect()
	if not safe.encloses(actual_primary) or not safe.encloses(actual_records) or actual_primary.intersects(actual_records) or minf(minf(actual_primary.size.x,actual_primary.size.y),minf(actual_records.size.x,actual_records.size.y))<touch:return false
	lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;_font(lab_status,small*.8)
	_place(lab_status,deck_x,ay,deck_w,status_h)
	_font(build_mark,small*.62);build_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_place(build_mark,safe.end.x-minf(w*.35,230.),safe.position.y,minf(w*.35,230.),small)
	_font(art_mark,small*.62);art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	var art_h:float=maxf(small,art_mark.get_combined_minimum_size().y+2.)
	if landscape_rail:
		# Caption is explicit: the scene is cover art, not a game screenshot.
		_place(art_mark,safe.end.x-minf(w*.36,320.),safe.end.y-art_h,minf(w*.36,320.),art_h)
	elif portrait:
		# A single small caption/status band below the hero prevents the
		# build marker from overprinting the large title on narrow phones.
		var band_y:float=deck_y-art_h-gap*.65
		if band_y<hero_y+hero_h:return false
		var build_w:float=minf(deck_w*.34,230.*text_scale)
		art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
		_place(art_mark,deck_x,band_y,deck_w-build_w-gap,art_h)
		_place(build_mark,deck_x+deck_w-build_w,band_y,build_w,art_h)
	else:
		_place(art_mark,deck_x,deck_y-art_h-gap*.65,deck_w,art_h)
	if portrait:
		# Dark top for title lettering, clear castle at the centre, dark
		# bottom for controls. This uses the exact existing 1599x900 art.
		shade_texture.gradient.colors=PackedColorArray([Color("#101912eb"),Color("#101912d1"),Color("#10191217"),Color("#101912bf")])
		shade_texture.gradient.offsets=PackedFloat32Array([0.,.34,.76,1.])
		shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	elif landscape_rail:
		shade_texture.gradient.colors=PackedColorArray([Color("#08110de8"),Color("#08110dc9"),Color("#10191228"),Color("#10191200")])
		shade_texture.gradient.offsets=PackedFloat32Array([0.,.40,.72,1.])
		shade_texture.height=2;shade_texture.fill_from=Vector2(0.,.5);shade_texture.fill_to=Vector2(1.,.5)
	else:
		shade_texture.gradient.colors=PackedColorArray([Color("#0c1512e8"),Color("#0c1512a8"),Color("#10191214"),Color("#10191200")])
		shade_texture.gradient.offsets=PackedFloat32Array([0.,.31,.66,1.])
		shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	if fallback_art_live and fallback_atlas!=null:
		var source_size:=fallback_source.get_size()
		var fw:=minf(source_size.x,source_size.y*size.x/size.y)
		var fh:=minf(source_size.y,source_size.x*size.y/size.x)
		var cx:=source_size.x*.83 if portrait else source_size.x*.5
		fallback_atlas.region=Rect2(Vector2(clampf(cx-fw*.5,0.,source_size.x-fw),(source_size.y-fh)*.5),Vector2(fw,fh))
	if landscape_rail:
		var chart_x:float=deck_x+deck_w+gap*2.
		var chart_top:float=safe.position.y+h*.32
		var chart_bottom:float=art_mark.position.y-gap
		r158_modes.place_selected_chart(self,Rect2(chart_x,chart_top,safe.end.x-chart_x,maxf(0.,chart_bottom-chart_top)),safe)
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":portrait,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":touch,"actual_geometry_hold":false,"one_direct_start_button":title_new.pressed.get_connections().size()==1,"default_four_start":r158_modes.chosen==4,"records_secondary":true,"r158_inline_mode_layout":true,"r306_single_native_battlefield_deck":true,"r306_columns":spec.columns,"native_cinematic_rail":landscape_rail,"physical_text_scale":text_scale})
	if is_instance_valid(records_modal):_layout_records()
	return true

# Landscape strategy-game command rail. Let the existing authored key art
# breathe; no additional screen, route, fake battle or viewport. Compact
# landscape uses only the same three mode buttons, Start and records.
func _r318_layout_command_rail(area:Dictionary)->bool:
	if r158_modes.count()<2 or r158_modes.r306_cards.size()!=r158_modes.mode_keys().size() or size.x<size.y*1.18:return false
	var safe:Rect2=area.rect
	var w:float=safe.size.x;var h:float=safe.size.y
	var scale:float=clampf(1./float(area.px_per_logical),1.,2.4)
	var touch:float=maxf(62.,ceilf(44./float(area.px_per_logical)))
	var gap:float=clampf(h*.012,6.,10.)
	var rail_w:float=minf(w*.45,520.)
	var practice_four:bool=not OS.has_feature("web") and r158_modes.mode_keys()==[2,4,6,R158Modes.PRACTICE_MODE]
	if (rail_w<350. or h<400.) and not practice_four:return false
	var row_h:float=maxf(touch,74.*minf(scale,1.20))
	var action_h:float=maxf(touch,62.)
	var hero_h:float=maxf(74.,minf(h*.17,105.))
	_font(title_new,clampf(h*.035,18.,25.)*scale)
	_font(records_button,clampf(h*.024,14.,18.)*scale)
	var primary_min:float=maxf(touch,title_new.get_combined_minimum_size().x)
	var records_min:float=maxf(touch,records_button.get_combined_minimum_size().x)
	if rail_w<primary_min+records_min+gap and not practice_four:return false
	var small:float=clampf(h*.025,13.,18.)*scale
	_font(lab_status,small)
	var status_h:float=maxf(28.,lab_status.get_combined_minimum_size().y+4.)
	var n:float=float(r158_modes.mode_keys().size())
	var needed:float=hero_h+n*row_h+action_h+status_h+gap*(n+2.)
	# A fourth native practice choice must not expand the mobile deck
	# across the authored castle. Fit a two-by-two, left-side command
	# folio only when the ordinary stacked rail cannot fit.
	var compact_practice:bool=practice_four and (h<400. or rail_w<350. or needed>h or rail_w<primary_min+records_min+gap)
	if compact_practice:
		rail_w=minf(w*.56,575.)
		if rail_w<350. or rail_w<primary_min+records_min+gap:return false
		n=2.
		hero_h=maxf(64.,minf(h*.17,90.))
		row_h=maxf(touch,76.*minf(scale,1.20))
		needed=hero_h+n*row_h+action_h+status_h+gap*(n+2.5)
	if needed>h:return false
	r158_modes.r306_text_scale=minf(scale,1.20)
	var x:float=safe.position.x;var y:float=safe.position.y+gap*.5
	var emblem:float=minf(hero_h*.78,67.)
	var title_size:float=clampf(minf(rail_w*.105,hero_h*.57),26.,52.)
	crest.show();title_word.show();title_en.show()
	_place(crest,x,y,emblem,emblem)
	_font(title_word,title_size);title_word.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(title_word,x+emblem+gap,y,rail_w-emblem-gap,title_size*1.2)
	_font(title_en,small*.87);title_en.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(title_en,x+emblem+gap,y+title_size*1.2,rail_w-emblem-gap,small*1.3)
	mode_name.hide();mode_meta.hide()
	var row_y:float=y+hero_h
	var rail_area:=Rect2(x,row_y,rail_w,n*row_h+gap*(n-1.))
	if compact_practice:
		if not r158_modes.r318_place_practice_grid(self,rail_area,row_h,gap,touch,safe):return false
	elif not r158_modes.r318_place_rail(self,rail_area,row_h,gap,touch,safe):return false
	var ay:float=row_y+n*row_h+gap*n
	var primary_w:float=clampf(rail_w*.62,primary_min,rail_w-records_min-gap)
	_place(title_new,x,ay,primary_w,action_h);_place(records_button,x+primary_w+gap,ay,rail_w-primary_w-gap,action_h);records_button.show()
	var pr:Rect2=title_new.get_global_rect();var rr:Rect2=records_button.get_global_rect()
	if not safe.encloses(pr) or not safe.encloses(rr) or pr.intersects(rr) or minf(minf(pr.size.x,pr.size.y),minf(rr.size.x,rr.size.y))<touch:return false
	lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(lab_status,x,ay+action_h+gap,rail_w,status_h)
	_font(build_mark,small*.65);build_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_place(build_mark,safe.end.x-minf(w*.3,230.),safe.position.y,minf(w*.3,230.),small)
	_font(art_mark,small*.65);art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_place(art_mark,safe.end.x-minf(w*.38,320.),safe.end.y-small*1.4,minf(w*.38,320.),small*1.4)
	shade_texture.gradient.colors=PackedColorArray([Color("#08110de8"),Color("#08110da8"),Color("#10191218"),Color("#10191200")])
	shade_texture.gradient.offsets=PackedFloat32Array([0.,.29,.55,1.])
	shade_texture.height=2;shade_texture.fill_from=Vector2(0.,.5);shade_texture.fill_to=Vector2(1.,.5)
	if fallback_art_live and fallback_atlas!=null:
		var source_size:=fallback_source.get_size()
		var fw:=minf(source_size.x,source_size.y*size.x/size.y);var fh:=minf(source_size.y,source_size.x*size.y/size.x)
		fallback_atlas.region=Rect2(Vector2((source_size.x-fw)*.5,(source_size.y-fh)*.5),Vector2(fw,fh))
	# Lower-right chart occupies only previously unused art area; preserve all current controls.
	var chart_x:float=x+rail_w+gap*2.
	var chart_top:float=safe.position.y+h*.32
	var chart_bottom:float=art_mark.position.y-gap
	r158_modes.place_selected_chart(self,Rect2(chart_x,chart_top,safe.end.x-chart_x,maxf(0.,chart_bottom-chart_top)),safe)
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":false,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":touch,"actual_geometry_hold":false,"one_direct_start_button":title_new.pressed.get_connections().size()==1,"default_four_start":r158_modes.chosen==4,"records_secondary":true,"r158_inline_mode_layout":true,"r306_single_native_battlefield_deck":true,"r306_columns":2 if compact_practice else 1,"native_cinematic_rail":true,"r318_native_command_rail":true,"r318_native_practice_grid":compact_practice,"r318_actual_right_clear_fraction":(safe.end.x-(x+rail_w))/w,"physical_text_scale":scale})
	if is_instance_valid(records_modal):_layout_records()
	return true

var r414_previous_landscape:=false
func _layout():
	r158_modes.hide_selected_chart()
	layout_waiting=false
	if not is_inside_tree() or size.x<=0. or size.y<=0. or not is_instance_valid(title_new):return
	var area:=_safe_logical()
	var safe:Rect2=area.rect
	if not safe.has_area():return
	# Rotation can leave old portrait min-size caches until controls have
	# completed a layout. At most one deferred retry after orientation
	# change; no polling/recursion and no extra game state or route.
	var landscape_now:bool=size.x>=size.y*1.18
	var returned_landscape:bool=landscape_now and not r414_previous_landscape
	r414_previous_landscape=landscape_now
	if _r318_layout_command_rail(area):return
	if returned_landscape:_request_layout.call_deferred()
	if _r306_layout_battlefield(area):return
	# Reset derived title appearance on fallback/resize; no stale alpha or
	# font scaling leaks into the original single-mode route.
	r158_modes.r306_text_scale=1.
	shade_texture.gradient.colors=PackedColorArray([Color("#0c1512e8"),Color("#0c1512a8"),Color("#10191214"),Color("#10191200")])
	shade_texture.gradient.offsets=PackedFloat32Array([0.,.31,.66,1.])
	mode_name.show();mode_meta.show()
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
	var mode_gap:=clampf(gap*.70,5.,10.)
	var choices:=r158_modes.can_layout(text_w,min_touch,mode_gap)
	_font(title_new,clampf(small*1.42,19.,32.))
	_font(records_button,clampf(small*.93,14.,22.))
	var actual_primary_min:=maxf(min_touch,title_new.get_combined_minimum_size().x)
	var actual_records_min:=maxf(min_touch,records_button.get_combined_minimum_size().x)
	var side_actions:=choices and text_w>=maxf(actual_primary_min+actual_records_min+gap,260.)
	var strip_extra:=min_touch+gap if choices else 0.
	var side_saving:=secondary_h+gap if side_actions else 0.
	# Prefer one clear title and two real controls. On short layouts remove
	# only decorative emblem/English tagline, not any action or status.
	var short:=h<maxf(315.,primary_h+secondary_h+185.)
	# Combined route keeps the cinematic art and uses a single action row
	# whenever physical width permits; prioritize controls over decoration.
	crest.visible=not short
	title_en.visible=not short
	var title_height:=big*1.2
	var mode_h:=small*1.25
	var status_h:=maxf(22.,small*1.45)
	var base_content:=title_height+mode_h*2.+primary_h+secondary_h+status_h+gap*5.
	var bottom_space:=maxf(small*1.5,gap)
	var decoration:=crest_size+small*1.3+gap*2.
	if choices:
		if base_content+strip_extra-side_saving+bottom_space>h:
			choices=false;side_actions=false;strip_extra=0.;side_saving=0.
		elif base_content+strip_extra-side_saving+decoration+bottom_space>h:
			short=true
	crest.visible=not short
	title_en.visible=not short
	var content:=base_content+strip_extra-side_saving
	if not short:content+=decoration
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
	r158_modes.place(text_x,at_y,text_w,min_touch,mode_gap,min_touch,choices,small*.86,safe)
	if choices:at_y+=strip_extra
	_font(title_new,clampf(small*1.42,19.,32.))
	_font(records_button,clampf(small*.93,14.,22.))
	if side_actions:
		# One primary start, one genuinely distinct existing records action.
		var primary_w:=clampf(text_w*.62,actual_primary_min,text_w-gap-actual_records_min)
		_place(title_new,text_x,at_y,primary_w,primary_h)
		_place(records_button,text_x+primary_w+gap,at_y,text_w-primary_w-gap,primary_h)
		at_y+=primary_h+gap
	else:
		_place(title_new,text_x,at_y,text_w,primary_h);at_y+=primary_h+gap
		# Preserve original standalone four-player placement exactly.
		var rec_w:=minf(text_w,maxf(min_touch,maxf(150.,text_w*.50)))
		_place(records_button,text_x+(text_w-rec_w)*.5 if portrait else text_x,at_y,rec_w,secondary_h);at_y+=secondary_h+gap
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
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":portrait,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":min_touch,"actual_geometry_hold":hold or not safe.encloses(title_new.get_global_rect()) or not safe.encloses(records_button.get_global_rect()) or title_new.get_global_rect().intersects(records_button.get_global_rect()),"one_direct_start_button":title_new.pressed.get_connections().size()==1,"default_four_start":r158_modes.chosen==4,"records_secondary":true,"r158_inline_mode_layout":r158_modes.layout_visible})
	if is_instance_valid(records_modal):_layout_records()

# Independent default-native Duel records modal; 4P and Web retain original.
const NativeDuelTitleRecords=preload("res://frontier_native_duel_title_records.gd")
const NativeDuelViewCheckpoint=preload("res://frontier_native_duel_view_checkpoint.gd")
var native_duel_records=NativeDuelTitleRecords.new()
func native_duel_records_enabled()->bool:
	return NativeDuelViewCheckpoint.enabled() and r158_modes.chosen==2 and r158_modes.rows.has(2)
const NativeSixTitleRecords=preload("res://frontier_native_six_title_records.gd")
const NativeSixViewCheckpoint=preload("res://frontier_native_six_view_checkpoint.gd")
var native_six_records=NativeSixTitleRecords.new()
var native_large_records=NativeSixTitleRecords.new(true)
var native_practice_records=NativeSixTitleRecords.new(false,true)
func native_practice_records_enabled()->bool:
	return NativeSixViewCheckpoint.new(false,true)._native_enabled() and r158_modes.chosen==108 and r158_modes.rows.has(108) and r158_modes.rows[108].get("controller_profile","")=="vc-r102-native-six-practice-fresh/1"
func native_large_records_enabled()->bool:
	return NativeSixViewCheckpoint.new(true)._native_enabled() and r158_modes.chosen==107 and r158_modes.rows.has(107) and r158_modes.rows[107].identity=="vc_large_parallel_research_model_v1"
func native_six_records_enabled()->bool:
	return NativeSixViewCheckpoint.enabled() and r158_modes.chosen==6 and r158_modes.rows.has(6) and r158_modes.rows[6].identity=="v102_parallel_fronts_equal_neutral_model_v1"
func _open_records():
	if native_duel_records_enabled():native_duel_records.open(self)
	elif native_practice_records_enabled():native_practice_records.open(self)
	elif native_large_records_enabled():native_large_records.open(self)
	elif native_six_records_enabled():native_six_records.open(self)
	else:super._open_records()
