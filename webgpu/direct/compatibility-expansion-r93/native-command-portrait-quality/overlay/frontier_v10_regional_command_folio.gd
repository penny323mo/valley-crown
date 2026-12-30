extends Control
## Presentation only; exact old Button objects remain input authority.
const Blueprint=preload("res://frontier_v10_regional_blueprint_card.gd")
const Atlas=preload("res://ui/folios/command-folio-atlas.png")
const CROPS={
	"archer":Rect2(29,3,70,122),
	"armour":Rect2(159,3,65,122),
	"barracks":Rect2(259,10,122,108),
	"cavalry":Rect2(408,3,79,122),
	"farm":Rect2(3,152,122,80),
	"house":Rect2(131,131,121,122),
	"market":Rect2(259,131,122,122),
	"siege_crew":Rect2(387,140,122,104),
	"siege_workshop":Rect2(3,277,122,85),
	"spearman":Rect2(137,259,110,122),
	"stable":Rect2(259,266,122,107),
	"villager":Rect2(404,259,88,122),
	"watchtower":Rect2(31,387,66,122),
	"woodlot":Rect2(133,406,118,83),
}
var cards:Array[Dictionary]=[]
var originals:Dictionary={}
var fingerprint:Array=[]
var sc:=Vector2.ONE
var body:Font
func restore():
	for b:Variant in originals:
		if is_instance_valid(b):b.modulate=originals[b]
	originals.clear()
	cards.clear();fingerprint.clear();hide()
func _exit_tree():restore()
# Text is rasterized at real logical font size, not a tiny CSS glyph bitmap
# magnified by inverse screen scale. Same logical rule as Console.text_label.
func logical_font_size(size_px:int)->int:
	return maxi(16,roundi(float(size_px)/sc.y))
func css_text_width(t:String,size_px:int)->float:
	return body.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,logical_font_size(size_px)).x*sc.x
func _fits(lines:PackedStringArray,width:float,size_px:int)->bool:
	for line in lines:
		if css_text_width(line,size_px)>width:return false
	return true
# Exact 12 CSS text unchanged. Three-resource narrow cards may use tighter
# icon/gaps rather than suppressing the whole page or clipping a fee.
func _price_icon(compact:bool)->float:return 8. if compact else 10.
func _price_text_start(compact:bool)->float:return 9. if compact else 11.
func _price_end_gap(compact:bool)->float:return 1.5 if compact else 4.
func _price_total(items:Array,compact:bool=false)->float:
	var w:=0.
	for item:Dictionary in items:
		w+=_price_text_start(compact)+css_text_width(item.label,12)+_price_end_gap(compact)
	return w
func _actual_descriptor(v,b:Button)->Dictionary:
	var d:Dictionary=Blueprint.describe(v,b)
	var pic:=b.get_node_or_null("ArtPortrait") as TextureRect
	var icon:Texture2D=pic.texture if is_instance_valid(pic) and pic.visible else b.icon
	var entries:Array=[]
	if not d.is_empty():
		for i:int in 3:
			if d.cost[i]>0:entries.append({"label":str(d.cost[i]),"icon":d.icons[i],"ink":Color("#eda88d") if d.shortages[i] else Color("#ead3a1")})
	else:
		# Unsupported / Grand: use actual existing paid visible price rows only.
		# Never infer numeric cost from action identity or parse arbitrary tooltip.
		var price:=b.get_node_or_null("CommandPrice") as Control
		if is_instance_valid(price) and price.visible:
			for group:Node in price.get_children():
				var text:Label=null;var symbol:TextureRect=null
				for part:Node in group.get_children():
					if part is Label and part.visible:text=part
					elif part is TextureRect and part.visible:symbol=part
				if text!=null and symbol!=null and symbol.texture!=null:entries.append({"label":text.text,"icon":symbol.texture,"ink":text.modulate*text.get_theme_color("font_color")})
			if entries.is_empty():return {}
	var lines:=PackedStringArray([str(d.title)]) if not d.is_empty() else b.text.split("\n",false)
	if lines.is_empty():return {}
	var status:String=str(d.status) if not d.is_empty() else ("暫不可用" if b.disabled else "")
	var crop:=Rect2()
	if icon!=null:
		var key:String=icon.resource_path.get_file().get_basename()
		if icon.resource_path.get_base_dir()=="res://ui/portraits" and CROPS.has(key):crop=CROPS[key]
	return {"lines":lines,"status":status,"items":entries,"icon":icon,"crop":crop,"disabled":b.disabled,"pressed":b.is_pressed(),"focused":b.has_focus(),"hover":b.is_hovered()}
func update_deck(v,grid:Control,scale_css:Vector2,buttons:Array):
	if scale_css.x<=0. or scale_css.y<=0. or not is_instance_valid(grid):restore();return
	body=v.locale.body;sc=scale_css
	if body==null:restore();return
	var next:Array[Dictionary]=[];var keys:Array=[sc,body.get_instance_id()];var current:Dictionary={}
	var origin:=grid.get_global_rect().position
	for b:Button in buttons:
		if not is_instance_valid(b) or b.get_parent()!=grid or not b.is_visible_in_tree():continue
		var d:=_actual_descriptor(v,b)
		if d.is_empty():restore();return
		var rect:=b.get_global_rect();var px:=rect.size*sc
		if px.x<44. or px.y<94.:restore();return
		d.rect=Rect2((rect.position-origin)*sc,px)
		# Fail closed if exact text or existing fee cannot fit; never clip title/cost.
		var font_size:=14
		while font_size>11 and not _fits(d.lines,px.x-8.,font_size):font_size-=1
		d.compact_footer=_price_total(d.items)>px.x-8.
		if not _fits(d.lines,px.x-8.,font_size) or not _fits(PackedStringArray([d.status]),px.x-8.,11) or _price_total(d.items,d.compact_footer)>px.x-8. or d.lines.size()>3:restore();return
		d.font_size=font_size
		if d.lines.size()>1 and d.icon!=null and d.lines.size()*font_size+34.+(16. if not d.status.is_empty() else 0.)+(16. if not d.items.is_empty() else 0.)>px.y:restore();return
		current[b]=true;next.append(d);keys.append([b.get_instance_id(),d])
	if next.is_empty():restore();return
	for b:Variant in originals.keys():
		if not current.has(b):
			if is_instance_valid(b):b.modulate=originals[b]
			originals.erase(b)
	for b:Variant in current:
		if not originals.has(b):originals[b]=b.modulate
		# Only transparency: same label, image, fee nodes, callbacks and hitboxes.
		var tone:Color=originals[b];tone.a=0.;b.modulate=tone
	set_as_top_level(true);global_position=origin;size=grid.size
	mouse_filter=Control.MOUSE_FILTER_IGNORE;focus_mode=Control.FOCUS_NONE;z_index=5
	if keys==fingerprint and visible:return
	cards=next;fingerprint=keys;show();queue_redraw()
func _line(t:String,r:Rect2,baseline:float,font_size:int,ink:Color):
	draw_string(body,Vector2(r.position.x+4.,r.position.y+baseline)/sc,t,HORIZONTAL_ALIGNMENT_CENTER,(r.size.x-8.)/sc.x,logical_font_size(font_size),ink)
func _draw():
	if cards.is_empty() or body==null:return
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/sc)
	# Shared canvas: phases grouped by brush/atlas/font rather than independent card tree.
	for d:Dictionary in cards:
		var r:Rect2=d.rect
		var fill:=Color("#1c2924") if d.disabled else Color("#283e33")
		if d.pressed:fill=Color("#665331")
		elif d.hover and not d.disabled:fill=Color("#354a38")
		var edge:=Color("#596359") if d.disabled else Color("#b69c65")
		if d.focused:edge=Color("#f1db9a")
		draw_rect(r,edge);draw_rect(r.grow(-2.),fill)
		var footer:float=16. if not d.items.is_empty() else 0.
		if footer>0.:draw_rect(Rect2(r.position.x+2.,r.end.y-footer-2.,r.size.x-4.,footer),Color("#15241d"))
	for d:Dictionary in cards:
		var r:Rect2=d.rect;var icon:Texture2D=d.icon
		if icon==null:continue
		var top:float=r.position.y+3.+(d.lines.size()*d.font_size+2.);var bottom:float=r.end.y-3.-(15. if not d.items.is_empty() else 0.)-(13. if not d.status.is_empty() else 0.)
		var crop:Rect2=d.crop;var src:Vector2=crop.size if crop.has_area() else icon.get_size()
		var factor:=minf((r.size.x-8.)/src.x,maxf(0.,bottom-top)/src.y)
		var dims:=src*factor;var dest:=Rect2(Vector2(r.get_center().x-dims.x*.5,(top+bottom-dims.y)*.5),dims)
		if crop.has_area():draw_texture_rect_region(Atlas,dest,crop)
		else:draw_texture_rect(icon,dest,false)
	# Resource art stays CSS-scaled; all text is a separate logical phase.
	for d:Dictionary in cards:
		var r:Rect2=d.rect;var x:float=r.get_center().x-_price_total(d.items,d.compact_footer)*.5
		for item:Dictionary in d.items:
			var icon:Texture2D=item.icon;var width:=css_text_width(item.label,12)
			var side:=_price_icon(d.compact_footer)
			draw_texture_rect(icon,Rect2(x,r.end.y-4.-side,side,side),false,item.ink)
			x+=_price_text_start(d.compact_footer)+width+_price_end_gap(d.compact_footer)
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
	for d:Dictionary in cards:
		var r:Rect2=d.rect
		var base:float=3.+d.font_size
		if d.icon==null:base=maxf(base,(r.size.y-(d.lines.size()-1)*d.font_size)*.5)
		for i:int in d.lines.size():_line(d.lines[i],r,base+i*d.font_size,d.font_size,Color("#f2e5c9"))
		if not d.status.is_empty():_line(d.status,r,r.size.y-(18. if not d.items.is_empty() else 4.),11,Color("#e5cda2") if d.disabled else Color("#d8e6cf"))
		var x:float=r.get_center().x-_price_total(d.items,d.compact_footer)*.5
		for item:Dictionary in d.items:
			var width:=css_text_width(item.label,12)
			draw_string(body,Vector2(x+_price_text_start(d.compact_footer),r.end.y-4.)/sc,item.label,HORIZONTAL_ALIGNMENT_LEFT,-1,logical_font_size(12),item.ink)
			x+=_price_text_start(d.compact_footer)+width+_price_end_gap(d.compact_footer)
