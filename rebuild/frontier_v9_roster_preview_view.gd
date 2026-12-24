extends "res://frontier_team_view.gd"
## Separate explicit private scene. No old title, slot or codec widening.
const LabRoster=preload("res://frontier_v9_roster_lab_match.gd")
const LabOpen=preload("res://frontier_v9_openlands_roster_match.gd")
const LabAI=preload("res://frontier_v9_roster_preview_ai.gd")
var lab_count:=0
var lab_wide:=false
var lab_ready:=false
var lab_error:=""
var lab_menu:CanvasLayer
var lab_status:Label
var lab_new_pending:=false

func _ready():
	set_process(false)
	boot_title=false;title_active=true
	_show_lab_menu()

func _lab_scope()->bool:
	return lab_ready and sim!=null and (sim.get_script()==LabRoster or sim.get_script()==LabOpen) and sim.roster_enabled() and sim.satellite_enabled() and realm_difficulty=="normal"
# Shared real mechanics/art presentation hook, NOT the old slot gate.
func compact_doctrine_mechanics_active()->bool:return _lab_scope()
func compact_unified_mechanics_active()->bool:return _lab_scope()
func compact_v9_ui_enabled()->bool:return false
func compact_v9_slot_active()->bool:return false
func request_realm_save_slot():return
func finish_realm_save_slot():return
func load_realm_saved_slot(_resume_process:bool=true,_variant:bool=false,_combat:bool=false,_highlands:bool=false,_depot:bool=false,_recovery:bool=false)->bool:return false
func has_realm_saved_slot(_variant:bool=false,_combat:bool=false,_highlands:bool=false,_depot:bool=false,_recovery:bool=false)->bool:return false
func open_map(_count:int,_profile:String="classic",_dev_map:String="",_resources:String="classic",_landscape:String="plain",_pattern:int=0,_settlement_profile:String="classic",_development:String="standard",_layout_identity:String=MirrorLayout.LEGACY_LAYOUT)->bool:return false

func _show_lab_menu():
	set_process(false);lab_ready=false;title_active=true;lab_count=0
	if is_instance_valid(world):remove_child(world);world.queue_free()
	for level in get_children():
		if level is CanvasLayer:remove_child(level);level.queue_free()
	world=null;pause_ui=null;debrief=null;bots=null
	lab_menu=CanvasLayer.new();lab_menu.name="PrivateRosterFreshMenu";add_child(lab_menu)
	var root:=ColorRect.new();root.color=Color("#15211b");lab_menu.add_child(root);root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box:=VBoxContainer.new();root.add_child(box);box.set_anchors_preset(Control.PRESET_CENTER);box.offset_left=-345;box.offset_right=345;box.offset_top=-210;box.offset_bottom=210;box.add_theme_constant_override("separation",12)
	var title:=Label.new();locale.label(title,"title");title.text="霧谷王旗｜獨立試玩";title.add_theme_font_size_override("font_size",39);title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(title)
	lab_status=Label.new();locale.label(lab_status);lab_status.text="全新對局，不讀寫舊存檔。分開出生、原版或大型地圖。";lab_status.add_theme_font_size_override("font_size",22);lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;box.add_child(lab_status)
	for wide:bool in [false,true]:
		var row:=HBoxContainer.new();row.add_theme_constant_override("separation",12);box.add_child(row)
		for n:int in [2,4,6]:
			var b:=Button.new();b.name=("NewOpenlands" if wide else "NewRoster")+str(n);locale.button(b);b.text=("大型" if wide else "原版")+" "+str(n)+"人";b.custom_minimum_size=Vector2(216,78);b.size_flags_horizontal=Control.SIZE_EXPAND_FILL;row.add_child(b)
			b.pressed.connect(request_lab_new.bind(n,wide))

# Real touch can dispatch a mouse-emulated release after Button.pressed.
# Keep the emitting title CanvasLayer in the scene for that input event.
# This handler belongs only to the new explicit roster/pocket menu;
# historical V9/classic title/controller paths never call it.
func request_lab_new(count:int,wide:bool):
	if lab_new_pending or transition_pending or not title_active or count not in [2,4,6] or not is_instance_valid(lab_menu):return
	lab_new_pending=true
	var origin:=lab_menu
	for node:Node in origin.find_children("*","Button",true,false):
		(node as Button).disabled=true
	finish_lab_new.call_deferred(origin,count,wide)

func finish_lab_new(origin:CanvasLayer,count:int,wide:bool):
	await get_tree().process_frame
	if not lab_new_pending:return
	lab_new_pending=false
	if not is_instance_valid(origin) or not is_same(lab_menu,origin) or not title_active or transition_pending:return
	# Dynamic dispatch preserves exact chosen typed model/camera/architecture.
	if not start_lab(count,wide) and is_instance_valid(origin) and is_same(lab_menu,origin):
		for node:Node in origin.find_children("*","Button",true,false):
			(node as Button).disabled=false

func start_lab(count:int,wide:bool)->bool:
	if count not in [2,4,6] or not title_active or transition_pending:return false
	if not Precinct.ready() or not GrandControls.assets_ready() or not StorehouseArt.prepare() or not ResourceLoader.exists("res://ui/storehouse.svg"):
		lab_error="required recovered game art unavailable";lab_status.text=lab_error;return false
	var next=LabOpen.new() if wide else LabRoster.new()
	var profile:String=LabOpen.OPEN_MODEL_PROFILE if wide else LabRoster.ROSTER_PROFILE
	var identity:String=LabOpen.OPEN_MODEL_IDS[count] if wide else LabRoster.ROSTER_IDS[count]
	if not next.setup(count,"grand_estates_realm","stronghold","belt","plain",MatchModel.VALLEY_COMPACT_HALL_COMBAT,0,profile,identity) or not next.roster_enabled():
		lab_error=next.open_failure if wide else next.roster_failure
		lab_status.text="地圖未通過："+lab_error;return false
	set_process(false)
	if sim!=null and sim.watchtower_fired.is_connected(on_tower_fired):sim.watchtower_fired.disconnect(on_tower_fired)
	sim=next;realm_difficulty="normal";lab_count=count;lab_wide=wide;lab_ready=true;lab_error=""
	# Parent view renderer/HUD uses actual model, but do not create its old
	# typed bot/old save UI. Install exact new bot before first process tick.
	enable_bots=false
	var ok:=rebuild_map_view("grand_estates_realm","stronghold")
	if not ok:
		lab_ready=false;_show_lab_menu();return false
	bots=LabAI.new(sim,seat,1)
	enable_bots=true
	if not _lab_scope() or not bots._selected(1) or is_instance_valid(pause_ui.save_button):
		lab_error="new runtime scope rejected";_show_lab_menu();return false
	if is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="獨立試玩｜不儲存"
	set_process(true)
	return true

func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	if _lab_scope() and is_instance_valid(pause_ui.mode_label):pause_ui.mode_label.text="獨立試玩｜不儲存"

func command(action:String):
	if action in ["two","four","six"]:return
	if action=="rematch" and _lab_scope() and sim.winner>=0:
		var count:=lab_count;var wide:=lab_wide
		_show_lab_menu();start_lab(count,wide);return
	if action=="debrief_title" and sim.winner>=0:
		_show_lab_menu();return
	super.command(action)
