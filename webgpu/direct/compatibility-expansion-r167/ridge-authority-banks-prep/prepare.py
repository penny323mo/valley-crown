import pathlib,json,hashlib
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r143-four-chainmail-ridge-private-source')
O=pathlib.Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441'
assert sha(P/'actual-import-receipt.json')=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4'
f=P/'project/frontier_r134_existing_r50_ridges.gd';g=P/'project/frontier_r134_existing_r50_ridges.gdshader'
assert sha(f)=='0496d3825c03dc6289d96ca8a0d33f9074e0c2a5691c95b4c92c76b1d3bf06be'
assert sha(g)=='1963edde0f5d8ce10f76a8ae84534c769e7695c4d17e9796c036e0cfdb087bd4'
s=f.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('const R134_SEED=1','''const R134_SEED=1
const R167_PROFILE="vc-r167-current-native-ridge-banks-private/1"''')
sub('''	material.set_shader_parameter("visible_cells",authority)
	for key:String in tex:material.set_shader_parameter(key,tex[key])''','''	material.set_shader_parameter("visible_cells",authority)
	# Same exact camera affine certified against ground_on_screen; shader
	# now separately rejects any fragment projected onto a cell that is
	# not in the existing current visible blocked-cell authority.
	material.set_shader_parameter("r167_camera_ground_ratio",r134_projection_ratio)
	material.set_shader_parameter("r167_cell_size",CELL)
	material.set_shader_parameter("r167_map_radius",layout.radius)
	for key:String in tex:material.set_shader_parameter(key,tex[key])''')
sub('''	var same_maps:bool=current and not tex.is_empty()
	if same_maps:''','''	var same_maps:bool=current and not tex.is_empty()
	var bank_bound:bool=current and material.get_shader_parameter("visible_cells")==authority and material.get_shader_parameter("r167_camera_ground_ratio")==r134_projection_ratio and is_equal_approx(float(material.get_shader_parameter("r167_cell_size")),CELL) and int(material.get_shader_parameter("r167_map_radius"))==layout.radius
	if same_maps:''')
sub('''"actual_query_projection":r134_projection_receipt.duplicate(true) if current else {},''','''"actual_query_projection":r134_projection_receipt.duplicate(true) if current else {},"r167_current_bank_presentation":{"schema":R167_PROFILE,"actual_shader_uniforms_bound":bank_bound,"actual_projection_ratio":[r134_projection_ratio.x,r134_projection_ratio.y] if bank_bound else [],"source_cell_and_projected_current_gate_configured":bank_bound,"actual_existing_authority_texture_reused":bank_bound,"actual_source_geometry_unchanged":current,"actual_visual_boundary_taper_configured":bank_bound,"actual_gpu_fragment_gate_verified":false,"actual_raster_verified":false},''')
(O/f.name).write_text(s)
s=g.read_text()
sub('''uniform sampler2D earth_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 local_position;
varying vec3 geometric_normal;''','''uniform sampler2D earth_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
// Exact actual R134 camera affine and native visible blocked cell texture.
// No new texture, mask, terrain, actor or sight source.
uniform vec2 r167_camera_ground_ratio=vec2(0.);
uniform float r167_cell_size=.85;
uniform int r167_map_radius=128;
varying vec3 local_position;
varying vec3 geometric_normal;
varying float r167_bank_weight;
float r167_current_blocked(vec2 p){
	ivec2 c=ivec2(floor(p/r167_cell_size+vec2(.5)));
	if(max(abs(c.x),abs(c.y))>r167_map_radius)return 0.;
	return step(.5,texelFetch(visible_cells,c+ivec2(r167_map_radius),0).r);
}''')
sub('''void vertex(){
	local_position=VERTEX;
	geometric_normal=NORMAL;
}''','''void vertex(){
	// Same exact shared source vertex has same world XZ for all its
	// adjacent source-cell triangles. Four bounded current-mask samples
	// taper only the visual ridge height near its current known edge.
	// No extrapolation from explored memory, and original CPU geometry,
	// source normals, static blocked mask and native query stay intact.
	vec2 p=VERTEX.xz;
	float o=r167_cell_size*.78;
	float support=(r167_current_blocked(p+vec2(-o,-o))+r167_current_blocked(p+vec2(o,-o))+r167_current_blocked(p+vec2(o,o))+r167_current_blocked(p+vec2(-o,o)))*.25;
	float bank=smoothstep(.25,1.,support);
	// Never raise above the previous audited source geometry. Leave the
	// actual native ground to draw under shallow tips (fragment below).
	VERTEX.y*=bank;
	NORMAL=normalize(mix(vec3(0.,1.,0.),NORMAL,bank));
	local_position=VERTEX;
	geometric_normal=NORMAL;
	r167_bank_weight=bank;
}''')
sub('''	// Current actual source authority per triangle. No remembered ridge or
	// neighboring fog inference. Explicit texture derivatives below.
	if(texture(visible_cells,UV2).r<.5)discard;
	vec3 gn=normalize(geometric_normal);
	float h=max(0.,local_position.y);''','''	// R134 original physical source-cell gate AND R167 exact projected
	// current blocked-cell gate. Reducing height changes projected point;
	// recompute from actual deformed interpolated position, not old UV2.
	// Both source and projected authority must be current. No fragment
	// occupies an unseen, walkable or protected neighboring cell.
	vec2 projected=p-r167_camera_ground_ratio*local_position.y;
	if(texture(visible_cells,UV2).r<.5||r167_current_blocked(projected)<.5)discard;
	float h=max(0.,local_position.y);
	// Native ground remains underneath. Let it own zero-depth contact
	// rather than draw a coplanar, visibly jagged dark border.
	if(h<.025)discard;
	vec3 gn=normalize(geometric_normal);''')
sub('''	float exposed=clamp(max(high*.77,steep*.9)*smoothstep(.02,.65,h),0.,1.);''','''	// Grass follows the true broad shoulder rather than a hard dirt slab.
	// Same existing authored soil/grass photos; no generated edge texture.
	float shoulder=smoothstep(.18,.85,h)*smoothstep(.20,.85,r167_bank_weight);
	float exposed=clamp(max(high*.77,steep*.9)*shoulder,0.,1.);''')
sub('''	NORMAL_MAP_DEPTH=mix(.30,.46,exposed)*smoothstep(.02,.18,abs(exposed-.5));''','''	NORMAL_MAP_DEPTH=mix(.30,.46,exposed)*smoothstep(.02,.18,abs(exposed-.5))*smoothstep(.025,.30,h);''')
(O/g.name).write_text(s)
R=P.parent/'vc-r150-native-chainmail-ridge-browser-proof'
Q=json.load(open(R/'receipt.json'))
rows=[]
def walk(x):
 if isinstance(x,dict):
  if 'native_existing_authoritative_ridges' in x:
   r=x['native_existing_authoritative_ridges']
   if r.get('actual_current_cells',0)>0:rows.append({k:r.get(k) for k in ['actual_current_cells','actual_geometry','actual_query_projection']})
  for v in x.values():walk(v)
 if isinstance(x,list):
  for v in x:walk(v)
walk(Q)
assert any(r['actual_current_cells']==48 for r in rows) and any(r['actual_current_cells']==102 for r in rows)
# Remove duplicates, no invented actual before screenshot.
unique={json.dumps(r,sort_keys=True):r for r in rows}
rec={'schema':'vc-r167-ridge-current-authority-source-overlay/1','status':'source-only; actual R150 raster baseline only; no candidate shader runtime or raster','base_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'replacements':{x.name:{'before':sha(x),'after':sha(O/x.name)} for x in [f,g]},'actual_r150_receipt_sha256':sha(R/'receipt.json'),'actual_r150_ridge_png_sha256':sha(R/'actual-r150-ridge-native-battlefield-960x540.png'),'actual_r150_observed_native_rows':list(unique.values()),'guard_pins':{x:sha(P/'project'/x) for x in ['frontier_v15_crossroads_ridge.gd','frontier_map_layout.gd','frontier_r51_spacing_scope.gd','frontier_r70_native_four_hd.gd','frontier_r82_native_environment.gd']},'scope':'exact existing static authority 1800 blocked ridge cells and 7200 original triangles, real same source mask texture/current visible bytes/index, no legal/physics/geometry source mutation. Rendering-only vertex taper toward actual current boundary, hard fragment gate original physical UV2 and actual deformed projected ground cell, no new current/sight state. Preserve existing true 2K grass/earth diffuse+normals, zero new maps/shaders passes/assets/lights. CPU original projection proof not conflated with actual new GPU pixel verification. Extra bounded shader samples: four vertex current-mask lookups and one additional fragment current-mask lookup. Need one actual same camera native explored ridge pan after integration.'}
(O/'source-overlay-receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
print(sha(O/'source-overlay-receipt.json'),rec['replacements'])
