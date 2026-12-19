extends RefCounted

const BODY="res://ui/fonts/field_hk.otf"
const DISPLAY="res://ui/fonts/field_display_hk.otf"
const HOUSE={"wardens":"石衛領","riders":"灰原騎盟"}
const BUILDING={"cottage":"民居","barracks":"兵營","stable":"馬廄"}
const TROOP={"spear":"長矛兵","bow":"弓兵","horse":"騎兵"}
const LOCATIONS=["石門堡","北林","舊渡口","赤脊","東境堡"]
var body:Font
var display:Font

func _init():
	body=get_font(BODY, PackedStringArray(["Noto Sans CJK HK","PingFang HK","Microsoft JhengHei"]))
	display=get_font(DISPLAY, PackedStringArray(["Noto Serif CJK HK","Songti TC","PingFang HK"]))
func get_font(path:String,families:PackedStringArray)->Font:
	if ResourceLoader.exists(path):
		var f=load(path)
		if f is Font:return f
	var system=SystemFont.new()
	system.font_names=families
	return system
func label(node:Label,role:String="body"):
	node.add_theme_font_override("font",display if role=="title" else body)
	if role=="body":node.add_theme_constant_override("line_spacing",3)
func button(node:Button):
	node.add_theme_font_override("font",body)
