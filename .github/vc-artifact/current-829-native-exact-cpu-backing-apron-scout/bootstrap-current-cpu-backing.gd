extends SceneTree
const PINS={"frontier_spacious_civic_atlas.gd":"3d5a06a72606c8ec20cc45575dee7181c2c0411ba1efda5da4e0a2e90aa07033","frontier_v22_current_terrain_authority.gd":"fef61365bb50fe1948a26be03ebc90f1a0c10611e23a104e5eca4e287ba25c29","frontier_v21_crossroads_webgpu_bridge.gd":"5b5caea69c3e38638b3b1beced0e864f2ef8e745ddc5f1a86c89e2ba027b87a8"}
const QA="qa-native-direct-cpu-backing.gd"
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var donor:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_CPU_BACKING_DONOR_PINS")))
 if donor.size()!=8:quit(3);return
 for k:String in donor:
  if FileAccess.get_sha256("res://"+k)!=donor[k]:push_error("exact official current donor mismatch "+k);quit(4);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_CPU_BACKING_OVERLAY"),true):quit(5);return
 for n:String in PINS:
  if FileAccess.file_exists("res://"+n+".remap") or FileAccess.file_exists("res://"+n+"c") or FileAccess.get_sha256("res://"+n)!=PINS[n]:quit(6);return
  var script:=load("res://"+n) as GDScript
  if script==null or not script.can_instantiate() or script.source_code!=FileAccess.get_file_as_string("res://"+n):quit(7);return
 for k:String in donor:
  if k in ["frontier_v15_civic_crossroads_product_district_contact.gdc","frontier_v19_timber_gate_forecourt.gdc"] and FileAccess.get_sha256("res://"+k)!=donor[k]:quit(8);return
 if FileAccess.get_sha256("res://"+QA)!="8febd080d20954e99f5c85a55b87cf0f2f83516f97e641823ebfc48a4733e776":quit(9);return
 var q:=load("res://"+QA) as GDScript
 if q==null or not q.can_instantiate() or q.source_code!=FileAccess.get_file_as_string("res://"+QA):quit(10);return
 print("EXACT CURRENT 829 PRIVATE CPU BACKING SOURCE OVERLAY MOUNT PASS")
 set_script(q);call_deferred("run")
