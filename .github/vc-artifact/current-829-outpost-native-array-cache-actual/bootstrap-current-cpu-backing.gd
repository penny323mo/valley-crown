extends SceneTree
const PINS={"frontier_spacious_civic_atlas.gd":"3d5a06a72606c8ec20cc45575dee7181c2c0411ba1efda5da4e0a2e90aa07033","frontier_v22_current_terrain_authority.gd":"fef61365bb50fe1948a26be03ebc90f1a0c10611e23a104e5eca4e287ba25c29","frontier_v21_crossroads_webgpu_bridge.gd":"a33f6e424d45b817ebb81af1db5ef9dc1a96fb394a18f392b7ac6f08c2c3134f","frontier_v26_current_outpost_stock_presentation.gd":"18f7bac9376c141ca5c7ab5ead470aa7ef9553ef7ab372ff173f8ceb7bc75518"}
const QA="qa-native-outpost-cache.gd"
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var donor:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_CPU_BACKING_DONOR_PINS")))
 if donor.size()!=10:quit(3);return
 for k:String in donor:
  if FileAccess.get_sha256("res://"+k)!=donor[k]:push_error("exact official current donor mismatch "+k);quit(4);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_CPU_BACKING_OVERLAY"),true):quit(5);return
 for n:String in PINS:
  if FileAccess.file_exists("res://"+n+".remap") or FileAccess.file_exists("res://"+n+"c") or FileAccess.get_sha256("res://"+n)!=PINS[n]:quit(6);return
  var script:=load("res://"+n) as GDScript
  if script==null or not script.can_instantiate() or script.source_code!=FileAccess.get_file_as_string("res://"+n):quit(7);return
 for k:String in donor:
  if k in ["frontier_v15_civic_crossroads_product_district_contact.gdc","frontier_v19_timber_gate_forecourt.gdc"] and FileAccess.get_sha256("res://"+k)!=donor[k]:quit(8);return
 if FileAccess.get_sha256("res://"+QA)!="8826ecced9b983f73aca217a950d2bd09d2d2b97e038cddd158e8071f1a4bd86":quit(9);return
 var q:=load("res://"+QA) as GDScript
 if q==null or not q.can_instantiate() or q.source_code!=FileAccess.get_file_as_string("res://"+QA):quit(10);return
 print("EXACT CURRENT 829 PRIVATE CPU AND OUTPOST ARRAY CACHE SOURCE OVERLAY MOUNT PASS")
 set_script(q);call_deferred("run")
