extends SceneTree
## Actual non-Web native transport parity, real ordinary Civic/Crossroads title scope, genuine archived QA saves only.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const StandardSlot=preload("res://frontier_v16_civic_crossroads_product_slot.gd")
const TimberSlot=preload("res://frontier_v19_civic_crossroads_timber_product_slot.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var trace:Array=[]
var result:Dictionary={}
var arm:String=""
var rid:int=0
var title_rows:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R242_NONWEB ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")

func capture_native(name_:String)->Dictionary:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree(),"actual visible title row "+name_):return {}
 var r:=b.get_global_rect()
 var conn:=b.pressed.get_connections()
 if not ck(conn.size()==1,"actual sole native title pressed callback "+name_):return {}
 var cb:Callable=conn[0].callable
 var args:Array=[]
 for a in cb.get_bound_arguments():
  if a is Object:args.append(String(a.get_script().resource_path) if a.get_script()!=null else String(a.get_class()))
  else:args.append(a)
 return {"name":name_,"label":b.text,"enabled":not b.disabled,"rect":[r.position.x,r.position.y,r.size.x,r.size.y],"method":String(cb.get_method()),"args":args}
func title_read(tag:String,names:Array)->bool:
 var rows:Array=[]
 for name_:String in names:
  var row:=capture_native(name_)
  if row.is_empty():return false
  rows.append(row)
 title_rows.append({"tag":tag,"rows":rows})
 return true
func current_names()->Array:
 var a:Array=[]
 for n:int in [2,4,6]:
  a.append("NewPockets"+str(n));a.append("ContinuePockets"+str(n))
 return a
func exercise_title()->bool:
 if not title_read("fresh",current_names()):return false
 for n:int in [2,4,6]:
  var c:=v.find_child("ContinuePockets"+str(n),true,false) as Button
  if not ck(is_instance_valid(c) and c.disabled,"fresh actual Continue disabled "+str(n)):return false
  if not await raw("NewPockets"+str(n)):return false
  if not ck(is_instance_valid(v.pocket_picker) and v.pocket_picker.name=="CrossroadsNewVariantPicker" and v.pocket_picker_count==n,"real current new picker "+str(n)):return false
  if not title_read("new-"+str(n),["CrossroadsNewStandard","CrossroadsNewTimber","CrossroadsCancelPicker"]):return false
  if not await raw("CrossroadsCancelPicker"):return false
  if not ck(not is_instance_valid(v.pocket_picker) and v.title_active,"raw cancel actual title "+str(n)):return false
 return true

func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func finish():
 var f:=FileAccess.open(OS.get_environment("VC_R242_RECEIPT"),FileAccess.WRITE)
 if f==null:quit(2);return
 result["actual_title_rows"]=title_rows
 f.store_string(JSON.stringify({"schema":"vc-r242-actual-native-nonweb-title-parity-v1","arm":arm,"checks":checks,"failures":failures,"actual_nonweb":not OS.has_feature("web"),"state":result}))
 f.close();quit(0 if failures.is_empty() else 1)
func run():
 arm=OS.get_environment("VC_R242_ARM")
 if arm not in ["legacy","candidate"] or OS.has_feature("web") or not OS.get_cmdline_user_args().is_empty():quit(2);return
 var width:=int(OS.get_environment("VC_R242_WIDTH"))
 if width not in [568,844]:quit(2);return
 root.size=Vector2i(width,320 if width==568 else 390);await frames(3)
 var user_dir:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and user_dir.begins_with(data_home+"/") and files().is_empty(),"fresh disposable isolated non-Web profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 if not await exercise_title():finish();return
 var all_rows:Array=[]
 for n:int in [2,4,6]:
  for version:int in [2,3]:
   var slot=StandardSlot.new(n) if version==2 else TimberSlot.new(n)
   var expected_key:String=("valley-crown.realm.session.civic-crossroads-product.v2." if version==2 else "valley-crown.realm.session.civic-crossroads-timber.v1.")+str(n)
   var expected_path:String=("user://realm-session-civic-crossroads-product-v2-" if version==2 else "user://realm-session-civic-crossroads-timber-v1-")+str(n)+".json"
   if not ck(slot.slot_key()==expected_key and slot.slot_path()==expected_path and slot.read_slot()=={"ok":true,"text":""},"exact old non-Web logical key/path and empty slot"):finish();return
   var input_path:String=OS.get_environment("VC_R242_SEED_DIR").path_join("actual-v%d-%dp.transport.json"%[version,n])
   var raw:String=FileAccess.get_file_as_string(input_path)
   var decoded:Dictionary=slot.decode_slot(raw)
   if not ck(decoded.ok and not decoded.text.is_empty(),"actual typed archived QA transport decoded n%d v%d"%[n,version]):finish();return
   var before:Dictionary=files()
   if not ck(slot.write_slot(decoded.text).ok,"actual native validated write"):finish();return
   var got:Dictionary=slot.read_verified()
   var after:Dictionary=files()
   var expected:Dictionary=before.duplicate();expected[slot.slot_path().get_file()]=FileAccess.get_sha256(slot.slot_path())
   if not ck(got.ok and got.text==decoded.text and FileAccess.get_file_as_string(slot.slot_path())==raw and after==expected and not FileAccess.file_exists(slot.slot_tmp()),"actual canonical verified readback raw exact, only native target changed"):finish();return
   all_rows.append({"count":n,"version":version,"logical_key":slot.slot_key(),"native_path":slot.slot_path(),"input_sha256":raw.sha256_text(),"decoded_sha256":decoded.text.sha256_text(),"native_bytes_sha256":FileAccess.get_sha256(slot.slot_path()),"before":before,"after":after})
 # Genuine raw regional back and re-enter; no direct refresh/menu bypass.
 if not await raw("RegionalBackToMaps"):finish();return
 if not ck(await wait_for(func():return not OldRoute.ordinary_active() and not NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_script()!=null and h.match_view.get_script().resource_path=="res://frontier_team_view.gd" and h.match_view.title_active and is_instance_valid(h.match_view.find_child("CompactV5Selector",true,false))),"actual native return to Team map selector"):finish();return
 v=h.match_view;await frames(7)
 if not await enter():finish();return
 if not title_read("genuinely-saved",current_names()):finish();return
 for n:int in [2,4,6]:
  if not await raw("ContinuePockets"+str(n)):finish();return
  if not ck(is_instance_valid(v.pocket_picker) and v.pocket_picker.name=="CrossroadsSavePicker" and v.pocket_picker_count==n,"actual existing typed slot picker "+str(n)):finish();return
  if not title_read("continue-"+str(n),["CrossroadsContinueVersion2","CrossroadsContinueVersion3","CrossroadsCancelPicker"]):finish();return
  if not await raw("CrossroadsCancelPicker"):finish();return
 result={"rows":all_rows,"final_profile":files()}
 ck(all_rows.size()==6 and result.final_profile.size()==6,"all six actual isolated typed non-Web writes")
 finish()
