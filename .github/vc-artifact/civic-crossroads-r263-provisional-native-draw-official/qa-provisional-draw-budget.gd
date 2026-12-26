extends SceneTree
const Draw=preload("res://frontier_v24_external_battle_draw_budget.gd")
var checks:=0
var failed:=false
func _initialize()->void:call_deferred("run")
func ck(v:bool,m:String)->void:
 checks+=1
 if not v:failed=true;push_error(m)
func run()->void:
 var a=Draw.new()
 var c=Camera3D.new();c.cull_mask=0x12345
 ck(a.reserve_pre_camera(c,111,1000,10),"actual camera pre-tree reserve")
 ck(not c.is_inside_tree() and c.cull_mask==0 and a.saved_mask==0x12345 and a.held_session==0 and a.provisional_model_id==111,"actual original exact mask preserved and provisional not authority")
 ck(a.retain_pre_camera(c,111,1001),"actual same pre-camera retain")
 root.add_child(c)
 ck(a.retain_pre_camera(c,111,1002) and c.cull_mask==0,"actual camera tree insertion retains suppression")
 ck(a.adopt_pre_camera(c,111,7,1003) and a.saved_mask==0x12345 and a.held_session==7 and a.provisional_model_id==0 and c.cull_mask==0,"actual true session adoption same camera/model original exact mask")
 var b:Dictionary=a.reconcile(c,7,true,true,"preload",0,-1,1004)
 ck(b.suppressed and b.saved_native_camera_mask==0x12345,"actual normal real preload lease retains original")
 b=a.reconcile(c,7,true,true,"presented",7,1,1005)
 ck(b.suppressed and b.session==7,"actual real presentation heartbeat")
 b=a.reconcile(c,7,true,true,"native",7,1,1006)
 ck(not b.suppressed and c.cull_mask==0x12345,"actual fallback restores exact original")
 root.remove_child(c);c.free()
 var d=Camera3D.new();d.cull_mask=0x23456
 ck(a.reserve_pre_camera(d,222,2000,20),"actual second provisional")
 ck(not a.retain_pre_camera(d,333,2001) and d.cull_mask==0x23456 and a.provisional_model_id==0,"actual mismatch restores exact")
 ck(a.reserve_pre_camera(d,222,3000,30),"actual bounded provisional")
 ck(not a.retain_pre_camera(d,222,33001) and d.cull_mask==0x23456,"actual expired provisional restores")
 ck(a.reserve_pre_camera(d,222,4000,40),"actual pre-camera second")
 ck(not a.adopt_pre_camera(d,222,0,4001) and a.provisional_model_id==222,"actual no authority session0 refused")
 a.reset("actual test cleanup")
 ck(d.cull_mask==0x23456,"actual cleanup exact mask")
 root.add_child(d)
 ck(not a.reserve_pre_camera(d,222,5000,50) and d.cull_mask==0x23456,"actual already mounted camera not eligible")
 root.remove_child(d);d.free()
 print("VC_PROVISIONAL_DRAW_TEST ",JSON.stringify({"checks":checks,"failed":failed,"actual_native_camera":true,"actual_web":false,"public":false}))
 quit(1 if failed else 0)
