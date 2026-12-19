extends SceneTree
const M=preload("res://frontier_mobile.gd")
var taps=0
var boxes=0
var pans=0
func _initialize():call_deferred("run")
func touch(m,idx:int,pos:Vector2,down:bool):
	var e=InputEventScreenTouch.new();e.index=idx;e.position=pos;e.pressed=down;m.feed_touch(e)
func drag(m,idx:int,pos:Vector2):
	var e=InputEventScreenDrag.new();e.index=idx;e.position=pos;m.feed_touch(e)
func run():
	var m=M.new();root.add_child(m)
	m.world_tap.connect(func(_p):taps+=1)
	m.world_box.connect(func(_p):boxes+=1)
	m.camera_gesture.connect(func(_d,_s,_p):pans+=1)
	touch(m,0,Vector2(40,40),true);touch(m,0,Vector2(42,41),false)
	touch(m,0,Vector2(40,40),true);drag(m,0,Vector2(90,90));touch(m,0,Vector2(90,90),false)
	touch(m,0,Vector2(40,40),true);drag(m,0,Vector2(80,50));touch(m,1,Vector2(120,50),true);drag(m,1,Vector2(130,50));touch(m,1,Vector2(130,50),false);drag(m,0,Vector2(90,90));touch(m,0,Vector2(90,90),false)
	var pass_all=[taps,boxes,pans]==[1,1,1]
	print("Gesture contract ",[taps,boxes,pans])
	quit(0 if pass_all else 1)
