from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
base=root.parent/'vc-r96-four-visual-product-source/project'
out=root/'overlay'
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
def edit(name, transform):
 p=base/name; original=p.read_bytes(); result=transform(original.decode()).encode()
 assert result!=original
 (out/name).write_bytes(result);rows.append(dict(path=name,before=sha(original),after=sha(result)))
def only(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def team(s):
 return only(s,'func command_resource_symbol(kind:int)->ImageTexture:\n','''func command_resource_symbol(kind:int)->ImageTexture:
	# Only the current 4P native scene uses R97 originals; every historic route stays intact.
	if get_script().resource_path=="res://frontier_r51_spacing_view.gd":
		if kind<0 or kind>2:return null
		var art_key:=kind+97
		if price_symbols.has(art_key):return price_symbols[art_key]
		var paths:Array[String]=[
			'<path d="M15 59C23 39 32 23 48 9M31 60C37 38 47 24 60 16M8 52C16 35 20 20 20 9" fill="none" stroke="#bbb" stroke-width="3.5" stroke-linecap="round"/><path d="M20 27C9 24 7 15 10 10C20 13 24 19 20 27ZM23 38C13 36 11 28 12 24C22 26 26 31 23 38ZM31 26C28 16 32 7 40 4C43 13 38 22 31 26ZM38 30C44 19 53 17 61 19C60 29 48 33 38 30ZM30 43C29 34 34 28 43 27C46 36 39 42 30 43ZM30 52C40 44 49 44 55 48C50 56 41 58 30 52ZM22 47C9 47 6 41 6 35C16 34 24 40 22 47Z" fill="#fff"/><path d="M11 54L38 61M13 50L40 57" stroke="#888" stroke-width="3" stroke-linecap="round"/>',
			'<path d="M12 15L43 4Q55 3 58 14L56 26L25 40Z" fill="#aaa"/><path d="M16 23L46 13M18 31L53 19" stroke="#ddd" stroke-width="3"/><path d="M7 33L41 19Q55 19 57 31L55 45L20 60Z" fill="#999"/><path d="M17 39L48 28M23 53L52 40" stroke="#ddd" stroke-width="3"/><ellipse cx="16" cy="46" rx="12" ry="15" fill="#fff"/><ellipse cx="16" cy="46" rx="8" ry="10" fill="#999"/><ellipse cx="16" cy="46" rx="5" ry="6.5" fill="#eee"/><ellipse cx="16" cy="46" rx="2" ry="3" fill="#777"/><path d="M34 12Q43 7 48 9" stroke="#fff" stroke-width="2" fill="none"/>',
			'<path d="M3 40L13 17L33 6L49 15L61 34L56 52L34 60L13 53Z" fill="#aaa"/><path d="M13 17L31 25L33 6Z" fill="#eee"/><path d="M31 25L49 15L33 6Z" fill="#fff"/><path d="M31 25L42 44L61 34L49 15Z" fill="#ddd"/><path d="M3 40L13 17L31 25L20 43Z" fill="#bbb"/><path d="M20 43L42 44L31 25Z" fill="#fff"/><path d="M20 43L34 60L13 53L3 40Z" fill="#777"/><path d="M42 44L34 60L56 52L61 34Z" fill="#888"/><path d="M31 25L42 44L20 43Z" stroke="#777" stroke-width="1.5" fill="none"/>']
		var source:="<svg xmlns='http://www.w3.org/2000/svg' width='512' height='512' viewBox='0 0 64 64'>"+paths[kind]+"</svg>"
		var icon:=Image.new()
		if icon.load_svg_from_string(source)==OK:
			var tex:=ImageTexture.create_from_image(icon)
			price_symbols[art_key]=tex
			return tex
''')
def hud(s):
 s=only(s,'skin.set_corner_radius_all(3)','''skin.set_corner_radius_all(0)
	# A single understated brass lower edge, not nested gold webpage boxes.
	skin.border_width_left=0
	skin.border_width_right=0
	skin.border_width_top=0
	skin.border_width_bottom=1''')
 s=only(s,'skin.shadow_size=2','skin.shadow_size=3')
 s=only(s,'icon.custom_minimum_size=Vector2(18.,18.)','''icon.custom_minimum_size=Vector2(24.,24.)
		# Original vector symbols and the live numeric labels remain the same nodes.
		legend.add_theme_color_override("font_color",Color("#d3c8b3"))''')
 s=only(s,'_panel(Color.TRANSPARENT,Color("#a68d5b40"),Vector4(5.,0.,5.,0.))','_panel(Color.TRANSPARENT,Color.TRANSPARENT,Vector4(5.,0.,5.,0.))')
 s=only(s,'_panel(Color("#13231eea"),Color("#b3a06c"),Vector4(5.,1.,5.,1.))','_panel(Color("#171e1bed"),Color("#c9a76c"),Vector4(5.,1.,5.,1.))')
 s=only(s,'_panel(Color("#13231ee6"),Color("#9e8d60"),Vector4(4.,3.,4.,3.))','_panel(Color("#171d19eb"),Color("#a68554"),Vector4(4.,3.,4.,3.))')
 return s
def face(s):
 s=only(s,'old.configure(d,v.locale.body)','''d["r97_native_four"]=v.get_script().resource_path=="res://frontier_r51_spacing_view.gd"
			old.configure(d,v.locale.body)''')
 s=only(s,'var edge:=RED if data.disabled else GOLD','''if data.get("r97_native_four",false):
		draw_medallion(r)
		return
	var edge:=RED if data.disabled else GOLD''')
 s+='''
# A presentation-only engraved command medallion. Actual Button stays under
# it; no changes to descriptor cost/availability, signal, fit, or hit rect.
func draw_medallion(r:Rect2):
	var edge:=Color("#665f53") if data.disabled else Color("#b89a62")
	var bg:=Color("#20231f") if data.disabled else Color("#273129")
	if data.armed:edge=GREEN;bg=Color("#34452e")
	elif data.pressed or data.hover:edge=CREAM;bg=Color("#3b4632")
	draw_rect(r,Color("#151b17"))
	var w:float=r.size.x;var h:float=r.size.y
	var corners:=PackedVector2Array([Vector2(7,2),Vector2(w-7,2),Vector2(w-2,7),Vector2(w-2,h-7),Vector2(w-7,h-2),Vector2(7,h-2),Vector2(2,h-7),Vector2(2,7)])
	draw_colored_polygon(corners,bg)
	var rim:=corners.duplicate()
	rim.append(corners[0])
	draw_polyline(rim,edge,1.2,true)
	# Keep every meaningful reason and queue count. Generic availability
	# duplicates the button's visual state; suppress only that exact copy.
	var show_status:bool=data.status not in ["可用","選地建造","可研究"] or data.disabled or data.armed
	var has_cost:bool=not data.cost.is_empty()
	var tail:float=14.+(14. if show_status else 0.)+(15. if has_cost else 0.)
	var art_h:float=h-tail-6.
	var art:=Rect2(5.,4.,w-10.,maxf(20.,art_h))
	var pic:Texture2D=data.pic
	if pic!=null:
		var source:=data.crop as Rect2
		var dims:Vector2=source.size if source.has_area() else pic.get_size()
		var factor:=minf(art.size.x/dims.x,art.size.y/dims.y)
		var fitted:=Rect2(art.get_center()-dims*factor*.5,dims*factor)
		var tint:=Color(.68,.72,.69,1.) if data.disabled else Color.WHITE
		if source.has_area():draw_texture_rect_region(ATLAS,fitted,source,tint)
		else:draw_texture_rect(pic,fitted,false,tint)
	else:glyph(data.key,art,LIGHT if data.disabled else GOLD)
	var title_y:float=h-tail+10.
	line(data.title,r,title_y,14.,LIGHT if data.disabled else CREAM)
	if show_status:line(data.status,r,title_y+13.,12.,RED if data.disabled else GREEN if data.armed else LIGHT)
	if not has_cost:return
	var y:float=h-14.
	var x:float=(w-fee_width(data))*.5
	draw_line(Vector2(8,y-2.),Vector2(w-8,y-2.),Color("#776445"),.8,true)
	for i in data.cost.size():
		if data.cost[i]<=0:continue
		var txt:=str(data.cost[i])
		var ink:=RED if data.shortage[i] else CREAM
		if data.icons[i]!=null:draw_texture_rect(data.icons[i],Rect2(x,y,11.,11.),false,ink)
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
		draw_string(body,Vector2(x+13.,y+10.)/css_scale,txt,HORIZONTAL_ALIGNMENT_LEFT,-1,fs(12.),ink)
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/css_scale)
		x+=13.+width(txt,12.)+4.
'''
 return s
edit('frontier_team_view.gd',team)
edit('frontier_r70_native_battle_hud_layout.gd',hud)
edit('frontier_r66_command_art_hud.gd',face)
receipt={'schema':'vc-r97-qualified-source-hud-art/1','base_receipt':sha((base.parent/'source-receipt.json').read_bytes()),'files':rows,'scope':'R96 four-player native only. Actual new artwork authored SVG 512 vector raster, no external source. Existing R93 licensed portraits reused; no raster or runtime evidence.','native_signals_or_model_changes':False}
(root/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
