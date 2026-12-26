extends SceneTree
const PINS={"frontier_v21_crossroads_webgpu_bridge.gd.remap":"1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34","frontier_v21_crossroads_webgpu_bridge.gdc":"a4f86fb073ace2b4c3ed96aa20239fc49f1a36e4d438d6f4f148a44048947fe8","frontier_v15_civic_crossroads_product_landscape_view.gdc":"43a82eba3721394454b1b7c5d2a8c41425e46b2fd45cf7234f1777fccc017198","frontier_v15_crossroads_ridge.gdc":"e5d6a569cd47df620a473990ed38249a0b8619903169f898c74474028ff7e750","frontier_v15_crossroads_ridge.gd.remap":"0b0f54bf07df91adbe27c5e1ab4d2540cd94db7cb38de8141d141841baead5a3","frontier_v15_civic_crossroads_geometry.gdc":"59872fe45db42ecb497e561ddafe3188ccbd2b339a32ee48936ed771a7b731c3","frontier_v22_current_terrain_authority.gdc":"c70b36982cd4fd821885479fa372a155addcf5760e10b63562b1e57c0c693ee9","frontier_v25_current_ash_settlement_authority.gdc":"9a96ee222cc46926043e6d18aa91a3136bc26bc20f3d4c523e5f9663d6cd3d90","frontier_v26_current_outpost_stock_presentation.gdc":"486db1cd033093125874c8b3f02c6355c5cfc83b31396cf60b7b2886c7ea27ae","frontier_v26_current_outpost_stock_presentation.gd.remap":"47ecf3a9cbb451ddf9d876c903b90ecdf59b91f4b94bed3bc4432e39179225cb"}
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var br:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var qa:String="qa-native-current-ridge-scout.gd"
 var helper:String="frontier_v26_current_outpost_stock_presentation.gd"
 var wire:bool=OS.get_environment("VC_RIDGE_QA")=="wire"
 if wire:qa="qa-r281-wire.gd"
 for k:String in PINS:
  if FileAccess.get_sha256("res://"+k)!=PINS[k]:push_error("immutable 727 PCK preimage mismatch "+k);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_RIDGE_OVERLAY"),true):quit(4);return
 if FileAccess.file_exists("res://"+helper+".remap") or FileAccess.file_exists("res://"+helper+"c") or FileAccess.get_sha256("res://"+helper)!="f9adfc3d87164d64fb3fd056ec6644f360a5a33867633fd2ffe9275746d0d34d":quit(15);return
 var hh:=load("res://"+helper) as GDScript
 if hh==null or not hh.can_instantiate() or hh.source_code!=FileAccess.get_file_as_string("res://"+helper):quit(16);return
 if FileAccess.file_exists("res://"+br+".remap") or FileAccess.file_exists("res://"+br+"c") or FileAccess.get_sha256("res://"+br)!="43dd36587685885ac3b25860c5e6f01bc5f94851a4778ef386b2ad4b4322ceea":quit(5);return
 for k:String in PINS:
  if k in [br+".remap",br+"c",helper+".remap",helper+"c"]:continue
  if FileAccess.get_sha256("res://"+k)!=PINS[k]:quit(6);return
 var bridge:=load("res://"+br) as GDScript
 if bridge==null or not bridge.can_instantiate() or bridge.source_code!=FileAccess.get_file_as_string("res://"+br):quit(7);return
 if FileAccess.get_sha256("res://"+qa)!=("48d3b77f4098e162b51874ec0ba86a1611884359989a84cc4176607a10b582cc" if wire else "80452028bd121d087115cd6607389dcb09034f4412831409cc8dcae5a76bbcd8"):quit(8);return
 var q:=load("res://"+qa) as GDScript
 if q==null or not q.can_instantiate() or q.source_code!=FileAccess.get_file_as_string("res://"+qa):quit(9);return
 print("RIDGE_ACTUAL_V281_SOURCE_OVERLAY_MOUNT_PASS")
 set_script(q);call_deferred("run")
