extends RefCounted
## No-args ordinary route authorization. Explicit V3 argument is separate.
## No old storage/mode scope is widened; direct unauthorized no-args scene
## cannot enable new product storage. Weak bindings clear on route teardown.
const ARG="--pocket-high-marches-frontier-settlement-v3"
const LAUNCH="res://frontier_realm_launch.gd"
const PRODUCT="res://frontier_v13_high_marches_frontier_settlement_product_landscape_view.gd"
static var _owner:WeakRef
static var _view:WeakRef
static var _count:=0
static func explicit()->bool:return OS.get_cmdline_user_args()==PackedStringArray([ARG])
static func ordinary_active()->bool:
	if not OS.get_cmdline_user_args().is_empty() or _owner==null or _view==null or _count!=0:return false
	var owner:Variant=_owner.get_ref();var v:Variant=_view.get_ref()
	return is_instance_valid(owner) and is_instance_valid(v) and owner is Node and v is Node3D and owner.is_inside_tree() and v.is_inside_tree() and owner.get_script()!=null and owner.get_script().resource_path==LAUNCH and v.get_script()!=null and v.get_script().resource_path==PRODUCT and v.scene_file_path=="res://frontier_v13_high_marches_frontier_settlement_product_title.tscn" and is_same(owner.match_view,v) and v.get_parent()==owner
static func ordinary_active_for(v)->bool:return ordinary_active() and is_same(_view.get_ref(),v)
static func ordinary_count()->int:return _count if ordinary_active() else 0
static func host(v)->Variant:return _owner.get_ref() if ordinary_active_for(v) else null
static func bind(owner:Node,v:Node3D,ticket:RefCounted,count:int)->bool:
	if not OS.get_cmdline_user_args().is_empty() or owner==null or v==null or ticket==null or count!=0 or ordinary_active():return false
	if not owner.is_inside_tree() or owner.get_script()==null or owner.get_script().resource_path!=LAUNCH or v.get_script()==null or v.get_script().resource_path!=PRODUCT or v.scene_file_path!="res://frontier_v13_high_marches_frontier_settlement_product_title.tscn":return false
	if not owner._high_marches_frontier_product_transition or not is_same(owner._high_marches_frontier_product_ticket,ticket) or not is_same(owner.match_view,v) or v.is_inside_tree():return false
	_owner=weakref(owner);_view=weakref(v);_count=count
	return true
static func clear(owner:Node,v:Node3D)->void:
	if _owner!=null and _view!=null and is_same(_owner.get_ref(),owner) and is_same(_view.get_ref(),v):
		_owner=null;_view=null;_count=0
