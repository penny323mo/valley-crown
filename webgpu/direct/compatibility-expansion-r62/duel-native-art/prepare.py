from pathlib import Path
import hashlib,json
dst=Path(__file__).parent
old=Path('/tmp/vc-r47-prep/two-player-map')
r53=Path('/tmp/vc-r53-prep/spacing-three/native')
base=Path('/tmp/vc-r58-prep/native-economy-route/project')
pins={}
def read(root,name):
 p=root/name; b=p.read_bytes(); pins[str(p)]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()};return b.decode()
def put(name,s): (dst/name).write_text(s)
# Separate route; never change old R47/R48 scope, host or file.
scope=read(old,'frontier_r47_duel_scope.gd').replace('res://frontier_r47_duel_view.gd','res://frontier_r62_duel_art_view.gd')
# Keep native model + geometry + fresh-only entry authority, new presentation identity.
scope=scope.replace('vc-r47-crossroads-duel-two/1','vc-r62-crossroads-duel-native-art/1')
put('frontier_r62_duel_art_scope.gd',scope)
# Actual renderer producers, originally using exactly the same square source
# geometry & camera but gated to 4. New exact 2P scope, preserve all sampling.
for name in ['district_contact','gate_forecourt']:
 s=read(r53,'frontier_r53_spacing_'+name+'.gd')
 s=s.replace('frontier_r51_spacing_scope.gd','frontier_r62_duel_art_scope.gd').replace('frontier_r53_spacing_district_contact.gd','frontier_r62_duel_district_contact.gd').replace('SpacingScope','DuelArtScope')
 put('frontier_r62_duel_'+name+'.gd',s)
s=read(r53,'frontier_r53_spacing_current_terrain.gd')
s=s.replace('vc-current-terrain-art/1','vc-r62-current-duel-terrain-art/1').replace('frontier_r51_spacing_scope.gd','frontier_r62_duel_art_scope.gd').replace('frontier_r53_spacing_gate_forecourt.gd','frontier_r62_duel_gate_forecourt.gd').replace('return count==4','return count==2').replace('requested_count:int=4','requested_count:int=2').replace('exact R53 current native source required','exact R62 current duel native source required').replace('if w!=int({2:197,4:257,6:337}[requested_count]):','if w!=197 or r!=98 or v.sim.map.hex:')
s=s.replace(' # New exact R51/R50 authority, 4P only, fresh-only. Current camera',' # Exact R62 actual V17/V15 authority, 2P only, fresh-only. Current camera')
put('frontier_r62_duel_current_terrain.gd',s)
# New isolated scene; exact native entry unchanged except unique view scope.
s=read(old,'frontier_r47_duel_view.gd').replace('frontier_r47_duel_scope.gd','frontier_r62_duel_art_scope.gd').replace('frontier_r47_duel_render_bridge.gd','frontier_r62_duel_art_bridge.gd')
# Future proof only, no JS/web host, no legacy native canvas lease.
a=s.index("\t# No old JS API"); z=s.index("func _lab_scope",a); s=s[:a]+"\t# Source-only; no host telemetry installed.\n\n"+s[z:]
a=s.index("func _publish_web_readback():"); z=s.index("func set_match_paused",a); s=s[:a]+"func _publish_web_readback():return # source-only, no global legacy telemetry\n\n"+s[z:]
s=s.replace('func _show_lab_menu():\n','func _show_lab_menu():\n\t_r62_release_landscape()\n')
s=s.replace('func _exit_tree():\n','func _exit_tree():\n\t_r62_release_landscape()\n')
s=s.replace('\tset_process(true)\n\treturn true','\tlast_start["duel_art_mounted"]=r62_refresh_actual_landscape()\n\tset_process(true)\n\treturn true',1)
s+='''

# Exact 197-square regional native mesh, fresh-only. Source producer installs
# actual same shader/ground resources on this scene, never on old R47.
const R62Terrain=preload("res://frontier_v15_civic_crossroads_product_terrain.gd")
const R62Forecourt=preload("res://frontier_r62_duel_gate_forecourt.gd")
var product_landscape
var r62_landscape_attempted:=false
func draw_ground(town_court:bool=false):
	if not DuelScope.model(sim) or staff_overview:
		super.draw_ground(town_court);return
	terrain_art=R62Terrain.new()
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))

func _r62_release_landscape():
	if is_instance_valid(product_landscape):product_landscape.restore()
	product_landscape=null;r62_landscape_attempted=false

func r62_refresh_actual_landscape()->bool:
	if not DuelScope.active_view(self) or terrain_art==null or not terrain_art.paid_court_enabled:return false
	if not is_instance_valid(product_landscape):
		if r62_landscape_attempted:return false
		r62_landscape_attempted=true
		var candidate=R62Forecourt.new()
		if not candidate.mount(self):return false
		product_landscape=candidate
	if product_landscape.refresh(self):return true
	product_landscape.restore();product_landscape=null
	return false

func refresh(delta:float):
	super.refresh(delta)
	if DuelScope.active_view(self):r62_refresh_actual_landscape()
'''
put('frontier_r62_duel_art_view.gd',s)
put('frontier_r62_duel_art_view.tscn',read(old,'frontier_r47_duel_view.tscn').replace('frontier_r47_duel_view.gd','frontier_r62_duel_art_view.gd').replace('CrossroadsDuelTwo','CrossroadsDuelArtTwo'))
# Native bridge keeps current-only and existing control dispatch. Never mount
# an old web host; rely solely on isolated native proof.
s=read(old,'frontier_r47_duel_render_bridge.gd').replace('frontier_r47_duel_scope.gd','frontier_r62_duel_art_scope.gd')
start=s.index('func mount_web('); end=s.index('func snapshot(',start)
s=s[:start]+'''func mount_web(_pre_camera:bool=false)->bool:return false # future isolated host not admitted
const DuelTerrain=preload("res://frontier_r62_duel_current_terrain.gd")
'''+s[end:]
s=s.replace('func _construction_source_art_v2_enabled()->bool:return false','func _construction_source_art_v2_enabled()->bool:return scope()\nfunc _construction_progress_art_v3_enabled()->bool:return scope()')
s=s.replace('packet["lineage"]=47','packet["lineage"]=62')
s=s.replace('core_fog_road_and_current_models_only','private_exact_native_duel_art_source')
s=s.replace('\treturn packet\n','\treturn packet\n') # actual active export appended below
idx=s.rindex('\treturn packet')
s=s[:idx]+'''	# Same actual current intersection as model-authoritative visible rows.
	var actual_current:PackedByteArray=g.sight_now.duplicate()
	var model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
	for i:int in actual_current.size():
		if actual_current[i]>0 and not model_visible.has(g.sim.map.decode(i)):actual_current[i]=0
	packet["terrain"]=packet.terrain.duplicate(false)
	packet.terrain["current_b64"]=Marshalls.raw_to_base64(actual_current)
	var terrain_ready:bool=g.r62_refresh_actual_landscape()
	packet["duel_terrain_art_current"]=DuelTerrain.snapshot(g,2,true) if terrain_ready else {"schema":DuelTerrain.SCHEMA,"eligible":false,"reason":"actual 197-square producer unavailable"}
	packet["two_authority"]["native_cpu_terrain_ready"]=packet.duel_terrain_art_current.eligible
	packet["two_authority"]["terrain_pbr_admitted"]=false # native bytes are not Three visual admission
	packet["duel_paid_art_scope"]="own_current_paid_house_only"
	packet["duel_grounded_keeps"]=_grounded_keep_rows(g,packet.keeps)
'''+s[idx:]
# Independently use exact actual own housing factory; all other paid art HOLD.
artist=read(r53,'frontier_r53_spacing_artist_bridge.gd')
a=artist[artist.index('func _construction_source_art_pose('):artist.index('func snapshot(')]
a=a[:a.index('\t# Non-own actual source')]
a=a.replace('var count_two:bool=_construction_count_two_paid_v3_enabled(g)','var count_two:bool=true').replace('var count_six:bool=_construction_count_six_paid_v3_enabled(g)','var count_six:bool=false')
oldguard='var square_four:bool=g.sim.players.size()==4 and not g.sim.map.hex and g.sim.map.radius==128 and g.sim.map.width==257\n\tif not _construction_source_art_v2_enabled() or not SpacingScope.active_view(g) or not square_four or count_two or count_six'
newguard='var square_two:bool=g.sim.players.size()==2 and not g.sim.map.hex and g.sim.map.radius==98 and g.sim.map.width==197\n\tif not _construction_source_art_v2_enabled() or not DuelScope.active_view(g) or not square_two'
a=a.replace(oldguard,newguard)
a=a.replace('s.kind not in ["housing","barracks","stable","market","storehouse"]','s.kind!="housing"')
a=a.replace('if count_two or count_six:\n\t\tif owner!=0 or s.kind!="barracks":return {}\n\telif owner<0 or owner>=4:return {}','if owner!=0:return {}')
a=a.replace('if count_two or count_six:\n\t\tif team!=0:return {}\n\telif team!=(0 if owner<2 else 1):return {}','if team!=0:return {}')
a=a.replace('var expected_cells:int=19 if count_six else (9 if s.kind=="housing" else (25 if s.kind=="storehouse" else 21))','var expected_cells:int=9')
a=a.replace('(6 if count_six else 4)*expected_cells','4*expected_cells').replace('(18 if count_six else 12)*expected_cells','12*expected_cells')
a=a.replace('var count_two:bool=true\n\tvar count_six:bool=false\n\t','')
a+='\treturn {}\n'
s+='\n'+a+'''
# No substitute model: require native licensed root + precise actual world
# transform and full current footprint. Metadata measures existing model
# path, materials and landscape grounding, not a new asset qualification.
func _grounded_keep_rows(g,keeps:Array)->Array:
	var rows:Array=[]
	if not scope() or not is_instance_valid(g.product_landscape):return rows
	for keep:Dictionary in keeps:
		if not keep.alive or not g.keep_views.has(keep.id):continue
		var cells:Array=g.sim.civic_keep_footprint(keep.id)
		if cells.is_empty() or not cells.all(func(c):return _visible(g,c)):continue
		var real:MeshInstance3D=g.keep_views[keep.id].get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
		if not is_instance_valid(real) or not real.is_visible_in_tree() or real.mesh==null:continue
		if not g.product_landscape.courtyard_ready(keep.id):continue
		var meshes:Array=real.find_children("*","MeshInstance3D",true,false)
		meshes.push_front(real)
		var actual:int=0
		var texture_paths:Dictionary={}
		for node:MeshInstance3D in meshes:
			if not node.is_visible_in_tree() or node.mesh==null:continue
			actual+=1
			for i:int in node.mesh.get_surface_count():
				var mat:Material=node.get_active_material(i)
				if mat is StandardMaterial3D and mat.albedo_texture!=null and not mat.albedo_texture.resource_path.is_empty():texture_paths[mat.albedo_texture.resource_path]=true
		if actual<1:continue
		rows.append({"schema":"vc-r62-duel-grounded-keep/1","id":keep.id,"team":keep.team,"mesh_resource_path":real.mesh.resource_path,"native_factory_path":"res://frontier_recovery_real_keep.gd","surface_count":real.mesh.get_surface_count(),"origin":_vec3(real.global_position),"basis":[_vec3(real.global_transform.basis.x),_vec3(real.global_transform.basis.y),_vec3(real.global_transform.basis.z)],"visible_mesh_count":actual,"native_texture_paths":texture_paths.keys(),"native_full_current_footprint":cells.size(),"actual_courtyard_ready":true})
	return rows
'''
put('frontier_r62_duel_art_bridge.gd',s)
for name in ['frontier_v15_civic_crossroads_product_terrain.gd','frontier_v19_timber_gate_forecourt_ground.gdshader','frontier_v14_civic_product_district_ground.gdshader','frontier_realm_construction_art.gd','frontier_realm_construction_soil.gdshader','frontier_recovery_real_keep.gd','frontier_v21_crossroads_webgpu_bridge.gd']:
 read(base,name)
(dst/'input-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
