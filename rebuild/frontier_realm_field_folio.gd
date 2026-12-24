extends RefCounted
## Original field-command matte forged iron, waxed parchment and leather,
## ivory labels and restrained burnished bronze only for selection. Runtime
## authored 9-slice material assets, not screenshots, no imported art.
## This module creates no Control and never handles input or gameplay.
const W:=144
const H:=96
const MARGIN:=4
static var plates:Dictionary={}
static var symbols:Dictionary={}

static func _colors(role:String)->Array[Color]:
	match role:
		"frame":return [Color("#282a27"),Color("#726d5d"),Color("#383a32"),Color("#171b18"),Color("#a58d59")]
		"resource":return [Color("#c5b89b"),Color("#b5a587"),Color("#9f9278"),Color("#756751"),Color("#ad9366")]
		"side":return [Color("#352b24"),Color("#6f634f"),Color("#44372c"),Color("#211c18"),Color("#a58d59")]
		"active":return [Color("#554630"),Color("#b49a61"),Color("#685b42"),Color("#27231c"),Color("#d1b77e")]
		"hover":return [Color("#41433c"),Color("#817b69"),Color("#505145"),Color("#20241e"),Color("#9c895b")]
		"pressed":return [Color("#332d24"),Color("#88764f"),Color("#484033"),Color("#211d18"),Color("#b5a06e")]
		"disabled":return [Color("#282b27"),Color("#525449"),Color("#393b34"),Color("#1d211c"),Color("#666859")]
		_:return [Color("#2d302b"),Color("#656656"),Color("#3e4137"),Color("#1d211c"),Color("#97845d")]

static func _grain(x:int,y:int)->float:
	# Toroidal isotropic mottling, not diagonal periodic weave. No RNG state.
	var a:=float(x-MARGIN)*TAU/float(W-2*MARGIN)
	var b:=float(y-MARGIN)*TAU/float(H-2*MARGIN)
	var base:=sin(a*3.0+cos(b*2.0)*.55)*cos(b*3.0+sin(a*2.0)*.4)
	var secondary:=cos(a*5.0+sin(b*4.0)*.8)*cos(b*5.0+cos(a*3.0)*.6)
	var mottling:=.010*base+.006*secondary
	var grain:=float(posmod(x*1543+y*2657+x*y*29,257))/256.-.5
	return mottling+.007*grain
static func texture(role:String)->Texture2D:
	if plates.has(role):return plates[role]
	var c:=_colors(role)
	var image:=Image.create(W,H,false,Image.FORMAT_RGBA8)
	for y in H:
		for x in W:
			var ax:=mini(x,W-1-x);var ay:=mini(y,H-1-y);var edge:=mini(ax,ay)
			# Chamfered square iron corners, not rounded app buttons.
			if ax+ay<5:
				image.set_pixel(x,y,Color.TRANSPARENT);continue
			var grain:=_grain(x,y)
			var face:=c[0]
			var tone:=Color(clampf(face.r+grain,0.,1.),clampf(face.g+grain,0.,1.),clampf(face.b+grain,0.,1.),.985)
			if edge==0:tone=c[3]
			elif edge==1:tone=c[1].lerp(c[0],.35) if x<2 or y<2 else c[2]
			elif edge==2:tone=c[2].lerp(c[0],.45)
			if role=="resource" and edge<7:tone=tone.darkened(float(7-edge)*.015)
			if role=="active" and y in [H-3,H-2] and ax>=4:tone=c[4]
			if role=="pressed" and edge==1:tone=c[2]
			image.set_pixel(x,y,tone)
	var tex:=ImageTexture.create_from_image(image);plates[role]=tex;return tex

static func _margins(style:StyleBoxTexture,margins:Vector4):
	style.content_margin_left=margins.x;style.content_margin_top=margins.y
	style.content_margin_right=margins.z;style.content_margin_bottom=margins.w

static func box(role:String,margins:Vector4)->StyleBoxTexture:
	var s:=StyleBoxTexture.new();s.texture=texture(role)
	for side in 4:s.set_texture_margin(side,MARGIN)
	s.axis_stretch_horizontal=StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	s.axis_stretch_vertical=StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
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
