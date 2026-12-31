extends RefCounted
## Original restrained medieval iron/leather interface. No images pretending
## to be game screenshots; texture generated once, all controls stay live.
static var plate:Texture2D
static func frame()->StyleBoxTexture:
	if plate==null:
		var im:=Image.create(128,80,false,Image.FORMAT_RGBA8)
		for y in 80:
			for x in 128:
				var edge:=mini(mini(x,127-x),mini(y,79-y))
				var d:=Vector2(maxf(0.,7.-minf(x,127-x)),maxf(0.,7.-minf(y,79-y)))
				if d.length()>8.3:im.set_pixel(x,y,Color.TRANSPARENT);continue
				var grain:float=.009*sin(x*1.41+y*2.38)+.012*sin(x*.31+y*.72)+.006*cos(x*3.7-y*4.2)
				var relief:float=.012*cos(y*PI/80.)
				var c:=Color(.075+grain+relief,.107+grain+relief,.104+grain+relief,.97)
				if edge==0:c=Color("#141815")
				elif edge==1:c=Color("#786344")
				elif edge==2:c=Color("#bda26c") if y<40 else Color("#5e513a")
				elif edge in [3,4]:c=Color("#363b31")
				elif edge==5:c=Color("#172622")
				if mini(x,127-x)<9 and mini(y,79-y)<9 and edge in [2,3,4]:c=c.lerp(Color("#ddc487"),.46)
				im.set_pixel(x,y,c)
		plate=ImageTexture.create_from_image(im)
	var s:=StyleBoxTexture.new();s.texture=plate
	for side in 4:s.set_texture_margin(side,9)
	s.content_margin_left=12;s.content_margin_right=12
	s.content_margin_top=5;s.content_margin_bottom=5
	return s

static func tile(kind:String="normal")->StyleBoxFlat:
	var s:=StyleBoxFlat.new();s.set_corner_radius_all(5);s.set_border_width_all(1)
	s.content_margin_left=12;s.content_margin_right=12;s.content_margin_top=5;s.content_margin_bottom=5
	match kind:
		"active":s.bg_color=Color("#514329");s.border_color=Color("#dfbd72");s.border_width_bottom=4
		"hover":s.bg_color=Color("#344b42");s.border_color=Color("#d4b677");s.border_width_top=2
		"pressed":s.bg_color=Color("#3c5648");s.border_color=Color("#e9ce94");s.border_width_top=3
		"disabled":s.bg_color=Color("#242a27");s.border_color=Color("#676253")
		"resource":s.bg_color=Color("#1a2b28");s.border_color=Color("#5e6653");s.content_margin_left=3;s.content_margin_right=3;s.content_margin_top=1;s.content_margin_bottom=1
		"side":s.bg_color=Color("#172824");s.border_color=Color("#967f54");s.border_width_top=2
		_:s.bg_color=Color("#293b34");s.border_color=Color("#8d825f");s.border_width_top=2
	return s

static func decorate(b:Button):
	for state in ["normal","hover","pressed","disabled"]:b.add_theme_stylebox_override(state,tile(state))
	b.add_theme_color_override("font_color",Color("#f0e3b9"))
	b.add_theme_color_override("font_hover_color",Color("#fff4ce"))
	b.add_theme_color_override("font_pressed_color",Color("#fff0bc"))
	b.add_theme_color_override("font_disabled_color",Color("#beb3a0"))
