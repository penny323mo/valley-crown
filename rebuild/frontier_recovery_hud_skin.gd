extends RefCounted
## Original UI art, not screenshot. 9-slice frame maps to real Godot controls.
static var plates:Dictionary={}
static func plate()->Texture2D:
	if plates.has("ledger"):return plates.ledger
	var i:=Image.create(96,64,false,Image.FORMAT_RGBA8)
	for y in 64:
		for x in 96:
			var edge:=mini(mini(x,95-x),mini(y,63-y))
			var at_corner:=Vector2(maxf(0.,5.-minf(x,95-x)),maxf(0.,5.-minf(y,63-y)))
			if at_corner.length()>5.6:
				i.set_pixel(x,y,Color.TRANSPARENT);continue
			var grain:=sin(x*.71+y*.93)*.012+sin(x*2.35-y*1.7)*.006
			var relief:=.018*cos(float(y)/63.*PI)
			var c:=Color(.068+relief+grain,.10+relief+grain,.104+relief+grain,.97)
			if edge==0:c=Color("#171914")
			elif edge==1:c=Color("#a89157")
			elif edge==2:c=Color("#d5bf82") if y<31 else Color("#7b6b45")
			elif edge<=4:c=Color("#3c3b2f")
			elif edge==5:c=Color("#131e20")
			if edge in [2,3,4] and mini(x,95-x)<13 and mini(y,63-y)<9:
				c=c.lerp(Color("#e8cc87"),.30)
			i.set_pixel(x,y,c)
	plates.ledger=ImageTexture.create_from_image(i)
	return plates.ledger
static func frame()->StyleBoxTexture:
	var s:=StyleBoxTexture.new();s.texture=plate()
	for side in 4:s.set_texture_margin(side,8)
	s.content_margin_left=12;s.content_margin_right=12;s.content_margin_top=5;s.content_margin_bottom=5
	return s
static func tile(fill:Color,edge:Color)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	var warm:=fill.r>fill.b*1.15
	var c:=Color("#1c2c2a") if not warm else Color("#30342b")
	if fill.g>fill.r*1.08:c=Color("#294c44")
	elif fill.r>.28:c=Color("#3b382b")
	s.bg_color=c.lerp(fill,.19)
	s.border_color=edge.lerp(Color("#d1b46c"),.33)
	s.set_border_width_all(1);s.border_width_top=2
	s.set_corner_radius_all(4)
	s.content_margin_left=12.;s.content_margin_right=12.;s.content_margin_top=5.;s.content_margin_bottom=5.
	return s
