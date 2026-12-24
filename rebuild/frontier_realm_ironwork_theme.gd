extends RefCounted
## Original field-command visual language: oxidized iron, incised lines,
## ivory labels and restrained burnished bronze only for selection. Runtime
## authored 9-slice material assets, not screenshots, no imported art.
## This module creates no Control and never handles input or gameplay.
const W:=144
const H:=96
const MARGIN:=12
static var plates:Dictionary={}
static var symbols:Dictionary={}

static func _colors(role:String)->Array[Color]:
	# face, high bevel, low bevel, channel, small warm hardware.
	match role:
		"frame":return [Color("#20282e"),Color("#88908d"),Color("#394149"),Color("#10181c"),Color("#b29462")]
		"resource":return [Color("#253038"),Color("#677477"),Color("#2d393e"),Color("#172026"),Color("#8d7957")]
		"side":return [Color("#232e34"),Color("#778688"),Color("#39454a"),Color("#162127"),Color("#9c8257")]
		"active":return [Color("#57442d"),Color("#d2ab68"),Color("#76603e"),Color("#211c16"),Color("#edc783")]
		"hover":return [Color("#384853"),Color("#a4b4b4"),Color("#43565c"),Color("#19282e"),Color("#c2ad7d")]
		"pressed":return [Color("#3a3325"),Color("#c9a96f"),Color("#5d5034"),Color("#191a18"),Color("#e2c590")]
		"disabled":return [Color("#282e32"),Color("#4e5657"),Color("#343c41"),Color("#181f23"),Color("#6b706c")]
		"primary":return [Color("#ac8b58"),Color("#f0cd88"),Color("#6e5437"),Color("#382b21"),Color("#f4d59b")]
		_:return [Color("#2b3840"),Color("#899598"),Color("#465158"),Color("#172127"),Color("#9c8c6d")]

static func _grain(x:int,y:int)->float:
	# Periodic center weave: seamless repeated metal/cloth, no random state.
	var a:=float(x-MARGIN);var b:=float(y-MARGIN)
	return .012*sin(TAU*(a/12.+b/18.))+.009*cos(TAU*(a/5.+b/8.))+.006*sin(TAU*(a/30.-b/9.))

static func texture(role:String)->Texture2D:
	if plates.has(role):return plates[role]
	var c:=_colors(role)
	var image:=Image.create(W,H,false,Image.FORMAT_RGBA8)
	var strong:bool=role in ["frame","side","active","primary"]
	for y in H:
		for x in W:
			var ax:=mini(x,W-1-x);var ay:=mini(y,H-1-y);var edge:=mini(ax,ay)
			# Chamfered square iron corners, not rounded app buttons.
			if ax+ay<5:
				image.set_pixel(x,y,Color.TRANSPARENT);continue
			var grain:=_grain(x,y)
			var face:=c[0]
			var tone:=Color(clampf(face.r+grain,0.,1.),clampf(face.g+grain,0.,1.),clampf(face.b+grain,0.,1.),.985)
			if edge==0:tone=Color("#14191c")
			elif edge in [1,2]:tone=c[1] if x<3 or y<3 else c[2]
			elif edge==3:tone=c[3]
			elif edge==4:tone=c[2].lerp(c[1],.22) if y<5 else c[3]
			elif edge==5:tone=c[3]
			elif edge==7 and strong:tone=c[2].lerp(c[0],.28)
			# Incised L-notches and peg holes in the fixed, unscaled corners.
			if strong and ax in [6,7,8,9] and ay in [6,7,8,9]:
				var pin:=Vector2(float(ax)-7.5,float(ay)-7.5)
				if pin.length()<1.8:tone=c[4].lerp(c[3],.22 if y>H/2 else .08)
				elif pin.length()<2.5:tone=c[3]
			if strong and ((ax==5 and ay>=9 and ay<=11) or (ay==5 and ax>=9 and ax<=11)):tone=c[4].lerp(c[2],.42)
			# Only selected command gets a deliberate brass rail.
			if role=="active" and y>=H-5 and y<=H-3 and ax>=9:tone=c[4] if y==H-4 else c[2]
			# Depressed and disabled are distinct by luminance and recessed bevel.
			if role=="pressed" and edge in [1,2]:tone=c[2] if x<3 or y<3 else c[1]
			image.set_pixel(x,y,tone)
	var tex:=ImageTexture.create_from_image(image);plates[role]=tex;return tex

static func _margins(style:StyleBoxTexture,margins:Vector4):
	style.content_margin_left=margins.x;style.content_margin_top=margins.y
	style.content_margin_right=margins.z;style.content_margin_bottom=margins.w

static func box(role:String,margins:Vector4)->StyleBoxTexture:
	var s:=StyleBoxTexture.new();s.texture=texture(role)
	for side in 4:s.set_texture_margin(side,MARGIN)
	s.axis_stretch_horizontal=StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	s.axis_stretch_vertical=StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	_margins(s,margins)
	return s

static func frame()->StyleBoxTexture:
	return box("frame",Vector4(12.,5.,12.,5.))

static func tile(role:String="normal")->StyleBoxTexture:
	return box(role,Vector4(3.,1.,3.,1.) if role=="resource" else Vector4(12.,5.,12.,5.))

static func adapted(role:String,prior:StyleBox)->StyleBoxTexture:
	# Preserve the existing hit box/Control minimum from exact old margins.
	return box(role,Vector4(prior.get_content_margin(SIDE_LEFT),prior.get_content_margin(SIDE_TOP),prior.get_content_margin(SIDE_RIGHT),prior.get_content_margin(SIDE_BOTTOM)))

static func decorate(b:Button):
	for state in ["normal","hover","pressed","disabled"]:b.add_theme_stylebox_override(state,tile(state))
	b.add_theme_color_override("font_color",Color("#f5e8ce"))
	b.add_theme_color_override("font_hover_color",Color("#fff8ea"))
	b.add_theme_color_override("font_pressed_color",Color("#ffe2a6"))
	b.add_theme_color_override("font_disabled_color",Color("#a1aaab"))

static func resource_symbol(kind:int)->ImageTexture:
	if symbols.has(kind):return symbols[kind]
	# Original high-contrast silhouette and incised negative-space details.
	# Remain monochrome white so actual resource/cost modulate semantics work.
	var art:String
	match kind:
		0:art='<path d="M16 29V5 M16 22L7 15 M16 16L24 8" fill="none" stroke="white" stroke-width="2.7" stroke-linecap="round"/><path d="M14 15C7 14 4 8 6 3c5 1 9 5 8 12zm4-3c0-7 5-10 10-10 1 6-3 11-10 10zM14 24C6 24 3 18 4 13c6 0 10 5 10 11zm4-3c0-7 5-11 11-11 0 6-4 11-11 11z" fill="white"/>'
		1:art='<path d="M3 11l14-8c3-2 8-1 10 3l2 11-15 10c-4 2-9 0-11-3z" fill="white"/><ellipse cx="9.6" cy="18.5" rx="4.7" ry="6.4" fill="none" stroke="#888888" stroke-width="1.8"/><path d="M14 10l12-6M16 16l12-8M15 22l12-8" stroke="#888888" fill="none" stroke-width="1.8"/><circle cx="9.5" cy="19" r="1.4" fill="#888888"/>'
		2:art='<path d="M3 20l6-11 13-4 7 10-4 10-15 3z" fill="white"/><path d="M9 9l4 10 16-4M13 19l-3 9M22 5l-9 14" stroke="#888888" stroke-width="1.8" fill="none" stroke-linejoin="round"/>'
		_:return null
	var im:=Image.new()
	if im.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'+art+'</svg>')!=OK:return null
	var tex:=ImageTexture.create_from_image(im);symbols[kind]=tex;return tex
