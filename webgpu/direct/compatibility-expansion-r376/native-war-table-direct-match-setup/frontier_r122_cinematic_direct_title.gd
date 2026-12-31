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
	if r158_modes.count()<2 or r158_modes.r306_cards.size()!=3:return false
	var safe:Rect2=area.rect
	var w:float=safe.size.x;var h:float=safe.size.y
	var portrait:bool=size.y>size.x*1.05
	var touch:float=maxf(54.,ceilf(44./float(area.px_per_logical)))
	var deck_w:float=minf(w,850.)
	var gap:float=clampf(h*.012,6.,10.)
	_font(title_new,clampf(h*.038,19.,26.))
	_font(records_button,clampf(h*.026,14.,19.))
	var primary_min:float=maxf(touch,title_new.get_combined_minimum_size().x)
	var records_min:float=maxf(touch,records_button.get_combined_minimum_size().x)
	var side:bool=deck_w>=primary_min+records_min+gap
	var action_h:float=maxf(touch,58.)
	var action_total:float=action_h if side else action_h*2.+gap
	var small:float=clampf(h*.029,13.,20.)
	var hero_h:float=maxf(58.,minf(h*.19,104.))
	_font(lab_status,small*.8)
	var status_h:float=maxf(26.,lab_status.get_combined_minimum_size().y+4.)
	var avail:float=h-hero_h-action_total-status_h-gap*5.
	if avail<=0.:return false
	var spec:=r158_modes.r306_layout_spec(deck_w,avail,touch,gap)
	if not spec.fits:return false
	var deck_x:float=safe.position.x+(w-deck_w)*.5
	var deck_y:float=safe.end.y-(spec.total+action_total+status_h+gap*3.)
	if deck_y<safe.position.y+hero_h:return false
	# Art stays the approved decorative native background, not game pixels.
	# More space is allocated to actionable map cards rather than a web badge.
	var hero_y:float=safe.position.y+gap*.5
	var emblem:float=minf(hero_h*.72,64.)
	var title_size:float=clampf(minf(deck_w*.085,hero_h*.55),24.,54.)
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
	_place(art_mark,deck_x,deck_y-art_h-gap*.65,deck_w,art_h)
	if portrait:
		shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	else:
		shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	if fallback_art_live and fallback_atlas!=null:
		var source_size:=fallback_source.get_size()
		var fw:=minf(source_size.x,source_size.y*size.x/size.y)
		var fh:=minf(source_size.y,source_size.x*size.y/size.x)
		var cx:=source_size.x*.68 if portrait else source_size.x*.5
		fallback_atlas.region=Rect2(Vector2(clampf(cx-fw*.5,0.,source_size.x-fw),(source_size.y-fh)*.5),Vector2(fw,fh))
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":portrait,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":touch,"actual_geometry_hold":false,"one_direct_start_button":title_new.pressed.get_connections().size()==1,"default_four_start":r158_modes.chosen==4,"records_secondary":true,"r158_inline_mode_layout":true,"r306_single_native_battlefield_deck":true,"r306_columns":spec.columns})
	if is_instance_valid(records_modal):_layout_records()
	return true

func _layout():
	layout_waiting=false
	if not is_inside_tree() or size.x<=0. or size.y<=0. or not is_instance_valid(title_new):return
	var area:=_safe_logical()
	var safe:Rect2=area.rect
	if not safe.has_area():return
	if _r376_layout_war_table(area):return
	r158_modes.r376_clear();build_mark.show();art_mark.visible=fallback_art_live
	if _r306_layout_battlefield(area):return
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

# Native cinematic game composition. One selected scenario, compact real
# admitted mode controls, one Start, independent authenticated records.
# Uses existing title Art and exact router buttons, no added scene or modal.
func _r376_layout_war_table(area:Dictionary)->bool:
	if r158_modes.count()<2 or not is_instance_valid(r158_modes.r376_panel):return false
	var safe:Rect2=area.rect;var w:float=safe.size.x;var h:float=safe.size.y
	var touch:float=maxf(48.,ceilf(44./float(area.px_per_logical)))
	var gap:float=clampf(h*.015,6.,12.)
	var wide:bool=w>=maxf(580.,touch*10.+gap*3.) and h>=maxf(230.,touch*3.+70.)
	var title_size:float=clampf(minf(w*.085,h*.11),25.,60.)
	var short:bool=h<360.
	if short:title_size=minf(title_size,38.)
	var hero:float=maxf(46.,title_size*1.50)
	var crest_w:float=minf(hero*.78,72.)
	var art_h:float=maxf(17.,minf(h*.035,23.))
	var rail_head:float=maxf(20.,minf(h*.045,29.))
	var tab_h:float=maxf(touch,48.)
	var primary_h:float=maxf(touch,56.)
	var record_h:float=maxf(touch,46.)
	var status_h:float=maxf(29.,minf(h*.08,47.))
	var top:float=safe.position.y+hero+gap
	var bottom:float=safe.end.y-art_h-gap
	var left_w:float=w
	var table_rect:Rect2
	var rail_rect:Rect2
	var start_rect:Rect2
	var records_rect:Rect2
	var status_rect:Rect2
	var heading_rect:Rect2
	_font(title_new,clampf(h*.042,20.,29.));_font(records_button,clampf(h*.027,14.,19.));_font(lab_status,clampf(h*.024,12.,16.))
	if wide:
		left_w=clampf(w*.43,maxf(touch*float(r158_modes.count())+gap*2.,260.),w-maxf(250.,touch*3.)-gap*2.)
		var lw:float=left_w
		var tw:float=minf(w-left_w-gap*2.,420.)
		var same_row:bool=lw>=title_new.get_combined_minimum_size().x+records_button.get_combined_minimum_size().x+gap+16.
		var actions:float=primary_h if same_row else primary_h+gap+record_h
		var body:float=rail_head+tab_h+actions+status_h+gap*4.
		var table_h:float=minf(bottom-top,maxf(body+gap,clampf(h*.56,215.,340.)))
		if tw<220. or table_h<160. or bottom-top<body:return false
		var y:float=bottom-body
		heading_rect=Rect2(safe.position.x,y,lw,rail_head);y+=rail_head+gap
		rail_rect=Rect2(safe.position.x,y,lw,tab_h);y+=tab_h+gap
		if same_row:
			var rw:float=maxf(records_button.get_combined_minimum_size().x,touch)
			start_rect=Rect2(safe.position.x,y,lw-rw-gap,primary_h)
			records_rect=Rect2(start_rect.end.x+gap,y,rw,primary_h);y+=primary_h+gap
		else:
			start_rect=Rect2(safe.position.x,y,lw,primary_h);y+=primary_h+gap
			records_rect=Rect2(safe.position.x,y,lw,record_h);y+=record_h+gap
		status_rect=Rect2(safe.position.x,y,lw,status_h)
		table_rect=Rect2(safe.end.x-tw,bottom-table_h,tw,table_h)
	else:
		var same_row:bool=w>=title_new.get_combined_minimum_size().x+records_button.get_combined_minimum_size().x+gap+12.
		var actions:float=primary_h if same_row else primary_h+gap+record_h
		var want:float=bottom-top-rail_head-tab_h-actions-status_h-gap*5.
		var table_h:float=minf(285.,want)
		if table_h<128. or w<float(r158_modes.count())*touch+gap*2.:return false
		var y:float=bottom-(rail_head+tab_h+table_h+actions+status_h+gap*5.)
		heading_rect=Rect2(safe.position.x,y,w,rail_head);y+=rail_head+gap
		rail_rect=Rect2(safe.position.x,y,w,tab_h);y+=tab_h+gap
		table_rect=Rect2(safe.position.x,y,w,table_h);y+=table_h+gap
		if same_row:
			var rw:float=maxf(records_button.get_combined_minimum_size().x,touch)
			start_rect=Rect2(safe.position.x,y,w-rw-gap,primary_h)
			records_rect=Rect2(start_rect.end.x+gap,y,rw,primary_h);y+=primary_h+gap
		else:
			start_rect=Rect2(safe.position.x,y,w,primary_h);y+=primary_h+gap
			records_rect=Rect2(safe.position.x,y,w,record_h);y+=record_h+gap
		status_rect=Rect2(safe.position.x,y,w,status_h)
	var rects:Array[Rect2]=[heading_rect,rail_rect,table_rect,start_rect,records_rect,status_rect]
	var checked:Array[Rect2]=[]
	for r:Rect2 in rects:
		if not safe.encloses(r) or r.position.y<top or checked.any(func(other):return other.intersects(r)):return false
		checked.append(r)
	if minf(minf(start_rect.size.x,start_rect.size.y),minf(records_rect.size.x,records_rect.size.y))<touch:return false
	if start_rect.size.x<title_new.get_combined_minimum_size().x or records_rect.size.x<records_button.get_combined_minimum_size().x:return false
	if not r158_modes.r376_place_rail(self,rail_rect,safe,touch,gap):return false
	if not r158_modes.r376_place_table(self,table_rect,safe):return false
	var x:float=safe.position.x;var y:float=safe.position.y
	var brand_w:float=minf(w,560.)
	crest.show();title_en.show();build_mark.visible=wide and w>650.
	_font(title_word,title_size);title_word.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(crest,x,y,crest_w,crest_w)
	_place(title_word,x+crest_w+gap,y,brand_w-crest_w-gap,title_size*1.12)
	_font(title_en,clampf(title_size*.33,12.,20.));title_en.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(title_en,x+crest_w+gap,y+title_size*1.12,brand_w-crest_w-gap,maxf(15.,title_size*.36))
	mode_name.hide();mode_meta.hide()
	r158_modes.r376_rail_label.show();_font(r158_modes.r376_rail_label,clampf(rail_head*.78,16.,24.));_place(r158_modes.r376_rail_label,heading_rect.position.x,heading_rect.position.y,heading_rect.size.x,heading_rect.size.y)
	_place(title_new,start_rect.position.x,start_rect.position.y,start_rect.size.x,start_rect.size.y)
	_place(records_button,records_rect.position.x,records_rect.position.y,records_rect.size.x,records_rect.size.y);records_button.show()
	lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;_place(lab_status,status_rect.position.x,status_rect.position.y,status_rect.size.x,status_rect.size.y)
	_font(art_mark,12.);art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_place(art_mark,safe.position.x,safe.end.y-art_h,w,art_h);art_mark.visible=fallback_art_live
	if build_mark.visible:
		_font(build_mark,12.);build_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;_place(build_mark,safe.end.x-205.,safe.position.y,205.,art_h)
	# Existing decorative landscape stays full bleed. Wide layout preserves
	# the castle/sunset at upper right instead of opaque 3 cards across it.
	shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	if fallback_art_live and fallback_atlas!=null:
		var source_size:=fallback_source.get_size()
		var fw:=minf(source_size.x,source_size.y*size.x/size.y);var fh:=minf(source_size.y,source_size.x*size.y/size.x)
		var center:float=source_size.x*.5 if wide else source_size.x*.66
		fallback_atlas.region=Rect2(Vector2(clampf(center-fw*.5,0.,source_size.x-fw),(source_size.y-fh)*.5),Vector2(fw,fh))
	var actual_start:Rect2=title_new.get_global_rect();var actual_records:Rect2=records_button.get_global_rect()
	if not safe.encloses(actual_start) or not safe.encloses(actual_records) or actual_start.intersects(actual_records) or minf(minf(actual_start.size.x,actual_start.size.y),minf(actual_records.size.x,actual_records.size.y))<touch:return false
	r158_modes.r376_active=true
	r158_modes.r376_layout_info={"wide":wide,"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"minimum_touch_logical":touch,"measured_css":area.actual_web_css_measured,"map_panel":[table_rect.position.x,table_rect.position.y,table_rect.size.x,table_rect.size.y],"mode_rail":[rail_rect.position.x,rail_rect.position.y,rail_rect.size.x,rail_rect.size.y],"actual_start_rect":[actual_start.position.x,actual_start.position.y,actual_start.size.x,actual_start.size.y],"actual_records_rect":[actual_records.position.x,actual_records.position.y,actual_records.size.x,actual_records.size.y],"no_inner_navigation":true}
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":not wide,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":touch,"actual_geometry_hold":false,"one_direct_start_button":title_new.pressed.get_connections().size()==1,"default_four_start":r158_modes.chosen==4,"records_secondary":true,"r158_inline_mode_layout":true,"r306_single_native_battlefield_deck":false,"r376_selected_war_table":true})
	if is_instance_valid(records_modal):_layout_records()
	return true
