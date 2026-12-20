extends SceneTree
const Gesture=preload("res://frontier_team_selection.gd")
var failures:=0
var checks:=0
func _initialize():call_deferred("run")
func expect(ok:bool,message:String):
	checks+=1
	if not ok:
		failures+=1
		printerr(message)
func run():
	var g=Gesture.new()
	expect(g.finish(99,Vector2.ZERO).kind=="none","Unmatched contact cannot command")
	g.begin(0,Vector2(100,100))
	expect(g.drag(0,Vector2(105,102),0.72).kind=="none","Finger jitter should not begin a box")
	expect(g.finish(0,Vector2(106,103),0.72).kind=="tap","Short isolated contact remains a contextual tap")
	g.begin(1,Vector2(210,180))
	var reverse:Dictionary=g.drag(1,Vector2(100,90),0.72)
	expect(reverse.kind=="box_preview" and reverse.rect==Rect2(100,90,110,90),"Reverse direction must normalize its visible box")
	var box:Dictionary=g.finish(1,Vector2(100,90),0.72)
	expect(box.kind=="box" and box.rect==reverse.rect,"Raising a dragging finger must select without issue of tap")
	var units:Array=[{"id":8,"seat":0,"alive":true,"visible":true,"screen":Vector2(102,91)},
		{"id":1,"seat":0,"alive":true,"visible":true,"screen":Vector2(200,170)},
		{"id":2,"seat":1,"alive":true,"visible":true,"screen":Vector2(140,150)},
		{"id":3,"seat":0,"alive":false,"visible":true,"screen":Vector2(140,150)},
		{"id":4,"seat":0,"alive":true,"visible":false,"screen":Vector2(140,150)},
		{"id":5,"seat":0,"alive":true,"visible":true,"screen":Vector2(20,150)}]
	expect(Gesture.pick(box.rect,0,units)==[1,8],"Selection includes only own visible live units inside a box")
	g.begin(1,Vector2(100,100))
	expect(g.drag(1,Vector2(130,130)).kind=="box_preview","Hold-drag starts box")
	g.begin(2,Vector2(150,130))
	var cam:Dictionary=g.drag(2,Vector2(169,130))
	expect(cam.kind=="camera" and cam.scale<1.0 and cam.center_delta.x>0.0,"Second finger moves camera")
	expect(g.finish(2,Vector2(169,130)).kind=="none","First lift cannot issue selection")
	expect(g.drag(1,Vector2(166,170)).kind=="none","Remaining finger cannot issue selection")
	expect(g.finish(1,Vector2(166,170)).kind=="none","Second lift cannot issue ground command")
	g.begin(3,Vector2(100,100))
	expect(g.finish(3,Vector2(101,100),1.0,true).kind=="none","System gesture cancel never taps")
	g.begin(4,Vector2(100,100))
	expect(g.finish(4,Vector2(100,100)).kind=="tap","Next isolated tap resets correctly")
	print("TEAM_SELECTION %d/%d" % [checks-failures,checks])
	quit(1 if failures>0 else 0)
