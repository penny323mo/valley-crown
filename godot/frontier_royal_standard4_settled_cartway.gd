extends RefCounted
## R101c narrow ordinary Royal Standard4 visual material only.
## Keep the existing ShaderMaterial object so inherited contact/sight
## updates retain exact live texture references and authority.
const Scope=preload("res://frontier_v10_regional_royal_product_save_scope.gd")
const Route=preload("res://frontier_v10_regional_royal_product_route_gate.gd")
const Model=preload("res://frontier_v10_regional_royal_council_match.gd")
const Map=preload("res://frontier_v10_openlands_regional_geometry_v2.gd")
const Bot=preload("res://frontier_v10_regional_royal_council_ai.gd")
const Contact=preload("res://frontier_v9_r043e_district_contact.gd")
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
const PRIOR=preload("res://frontier_v9_r043e_landscape.gdshader")
const CANDIDATE=preload("res://frontier_r101c_broken_cartway.gdshader")
const FLAG:="realm_settled_approach"
var material:ShaderMaterial
var district:RefCounted
var attempted:RefCounted
var failure:=""
func scoped(v,current)->bool:
	if v==null or current==null or current.get_script()!=Contact or v.sim==null or v.bots==null:return false
	if not Route.ordinary_active_for(v) or not Scope.enabled() or v.title_active or v.staff_overview or not v.enable_bots or v.royal_adaptive_selected or v.seat!=0 or v.realm_difficulty!="normal":return false
	var g=v.sim;var m=g.map
	return g.get_script()==Model and g.players.size()==4 and g.open_identity==Model.ROYAL_MODEL_IDS[4] and m.get_script()==Map and m.mirror_layout_id==Map.OPENLANDS_IDS[4] and g.openlands_enabled() and v.bots.get_script()==Bot and is_same(v.bots.match_state,g) and v.bots.human_seat==0
func parameters(m:ShaderMaterial,shader:Shader)->Dictionary:
	var out:Dictionary={}
	for u:Dictionary in shader.get_shader_uniform_list():
		var value:Variant=m.get_shader_parameter(u.name)
		if value!=null:out[u.name]=value
	return out
func write_and_check(m:ShaderMaterial,values:Dictionary)->bool:
	for name:String in values:m.set_shader_parameter(name,values[name])
	for name:String in values:
		if m.get_shader_parameter(name)!=values[name]:return false
	return true
func release()->void:
	if material!=null and material.shader==CANDIDATE:
		# Copy CURRENT inherited values not a stale mount-time snapshot.
		var values:=parameters(material,PRIOR)
		material.shader=PRIOR
		if not write_and_check(material,values):push_error("Royal cartway exact live rollback mismatch")
	material=null;district=null;attempted=null
func sync(v,current)->bool:
	if not scoped(v,current):
		release()
		return false
	if material!=null:
		if district==current and current.material==material and material.shader==CANDIDATE:return true
		release()
	if attempted==current:return false
	attempted=current
	if not Scope.controller(v.sim,v.bots) or not Stone.ready() or v.terrain_art==null or not is_instance_valid(v.world):
		failure="exact standard Royal route or source gate";return false
	var holder:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
	if holder==null or not holder.material_override is ShaderMaterial:
		failure="continuous terrain not available";return false
	var m:ShaderMaterial=holder.material_override
	if m!=current.material or m.shader!=PRIOR:
		failure="exact R043e mounted material gate";return false
	for name:String in ["realm_mature_roads","realm_worn_route_profile","realm_town_court","realm_meadow_photo","fog_enabled","district_landscape","district_contact_enabled"]:
		if m.get_shader_parameter(name)!=true:failure="exact feature "+name;return false
	if m.get_shader_parameter("sight_cells")!=v.sight_texture or m.get_shader_parameter("civic_legal")!=v.terrain_art.civic_atlas.legal_mask or m.get_shader_parameter("mature_road_atlas")!=v.terrain_art.civic_atlas.mature_atlas or m.get_shader_parameter("paid_court_authority")!=current.authority or m.get_shader_parameter("paid_court_atlas")!=current.texture:
		failure="current exact inherited authority mismatch";return false
	for row:Array in [["town_pavers",Stone.COURT_DIFF],["town_pavers_normal",Stone.COURT_NORMAL],["town_pavers_arm",Stone.COURT_ARM]]:
		var tex:Texture2D=m.get_shader_parameter(row[0])
		if tex==null or tex.resource_path!=row[1]:failure="licensed texture pin "+str(row[0]);return false
	var values:=parameters(m,PRIOR)
	m.shader=CANDIDATE
	if not write_and_check(m,values):
		m.shader=PRIOR;write_and_check(m,values);failure="candidate uniform mismatch";return false
	m.set_shader_parameter(FLAG,true)
	if m.get_shader_parameter(FLAG)!=true:
		m.shader=PRIOR;write_and_check(m,values);failure="candidate flag mismatch";return false
	material=m;district=current
	return true
