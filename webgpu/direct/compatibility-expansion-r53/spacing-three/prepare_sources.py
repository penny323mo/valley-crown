#!/usr/bin/env python3
"""Replay exact small R53 source variants, NEVER write active native/Web package."""
import hashlib, json, pathlib, re, sys
ROOT=pathlib.Path(__file__).resolve().parent
N=pathlib.Path('/tmp/vc-r51-native-route-proof/project')
W=pathlib.Path('/tmp/vc-r48-qualified/package/runtime')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def replace(s,a,b,n=1):
    if s.count(a)!=n: raise ValueError(f'expected {n} occurrence(s), {a[:90]}: {s.count(a)}')
    return s.replace(a,b)
pins={}
def source(root,name):
    p=root/name; k=('native/' if root==N else 'runtime/')+name
    pins[k]=sha(p); return p.read_text(encoding='utf-8')
def write(dir,name,s): (ROOT/dir/name).write_text(s,encoding='utf-8')
# Old native district/forecourt projection remains unchanged. Exact R50
# corrected model scope is the only added admission; never alias Timber.
a=source(N,'frontier_v15_civic_crossroads_product_district_contact.gd')
a=replace(a,'if view.sim==null or not preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd").exact(view.sim) or not view.sim.openlands_enabled():return false',
            'if not preload("res://frontier_r51_spacing_scope.gd").active_view(view) or not view.sim.openlands_enabled():return false')
write('native','frontier_r53_spacing_district_contact.gd',a)
a=source(N,'frontier_v19_timber_gate_forecourt.gd')
a=replace(a,'extends "res://frontier_v15_civic_crossroads_product_district_contact.gd"','extends "res://frontier_r53_spacing_district_contact.gd"')
a=replace(a,'const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")','const SpacingScope=preload("res://frontier_r51_spacing_scope.gd")')
a=replace(a,'if view.sim==null or view.sim.get_script()!=Timber or not super.mount(view):return false','if not SpacingScope.active_view(view) or not super.mount(view):return false')
a=replace(a,'if view.sim.get_script()!=Timber or material.shader!=ApronGround:return false','if not SpacingScope.active_view(view) or material.shader!=ApronGround:return false')
# The old garrison controller is absent on R51; retain exact inherited
# source meshes only, not invented old garrison witnesses.
start=a.index('func sources(view)->Array:')
end=a.index('func source_sparse(item:Dictionary)->Dictionary:',start)
a=a[:start]+'''func sources(view)->Array:
 # R51 has no old civic_guard_tower controller. The original visible native
 # meshes and paid masks remain admissible, never fabricated old garrison rows.
 return super.sources(view) if SpacingScope.active_view(view) else []

'''+a[end:]
write('native','frontier_r53_spacing_gate_forecourt.gd',a)
a=source(N,'frontier_v22_current_terrain_authority.gd')
begin=a.index('static func exact_map_scope(')
end=a.index('static func _hex_axis(',begin)
a=a[:begin]+'''static func exact_map_scope(v,count:int)->bool:
 return count==4 and preload("res://frontier_r51_spacing_scope.gd").active_view(v)
'''+a[end:]
a=replace(a,'prod.get_script().resource_path!="res://frontier_v19_timber_gate_forecourt.gd"',
          'prod.get_script().resource_path!="res://frontier_r53_spacing_gate_forecourt.gd"')
begin=a.index(' # Old 4P scope checks exactly retained.')
end=a.index(' var mat:ShaderMaterial=v.product_landscape.material as ShaderMaterial',begin)
a=a[:begin]+''' # New exact R51/R50 authority, 4P only, fresh-only. Current camera
 # crop and CPU backing remain the identical original source algorithms.
 if not exact_map_scope(v,requested_count) or v.product_landscape==null or not exact_cpu_backing:return _hold("exact R53 current native source required")
'''+a[end:]
write('native','frontier_r53_spacing_current_terrain.gd',a)
# Exact R51 native route source with presentation-only additions. Path is
# intentionally unchanged *only inside the future disposable export copy*
# so R51 strict scene identity remains authoritative. Old R52 is not touched.
a=source(N,'frontier_r51_spacing_view.gd')
a=replace(a,'const SpacingBridge=preload("res://frontier_r51_spacing_render_bridge.gd")','const SpacingBridge=preload("res://frontier_r53_spacing_artist_bridge.gd")\nconst R53Forecourt=preload("res://frontier_r53_spacing_gate_forecourt.gd")\nconst R53RegionalTerrain=preload("res://frontier_v15_civic_crossroads_product_terrain.gd")\nvar product_landscape\nvar r53_landscape_attempted:=false')
a=replace(a,'func _show_lab_menu():\n\tset_process(false)','func _show_lab_menu():\n\t_r53_release_landscape()\n\tset_process(false)')
a=replace(a,'func _exit_tree():\n\tif spacing_render_bridge!=null:','func _exit_tree():\n\t_r53_release_landscape()\n\tif spacing_render_bridge!=null:')
a+='''

# R53 region art port: exact R50 model and existing real RegionalTerrain,
# not old landscape/SaveScope or new simulation. R51 plain map only.
func draw_ground(town_court:bool=false):
	if not SpacingScope.model(sim) or staff_overview:
		super.draw_ground(town_court);return
	terrain_art=R53RegionalTerrain.new()
	world.add_child(terrain_art.build(sim.map,CELL,sight_texture,true,true,true,true,true,false,true,true))

func _r53_release_landscape():
	if is_instance_valid(product_landscape):product_landscape.restore()
	product_landscape=null;r53_landscape_attempted=false

func r53_refresh_actual_landscape()->bool:
	if not SpacingScope.active_view(self) or terrain_art==null or not terrain_art.paid_court_enabled:return false
	if not is_instance_valid(product_landscape):
		if r53_landscape_attempted:return false
		r53_landscape_attempted=true
		var candidate=R53Forecourt.new()
		if not candidate.mount(self):return false
		product_landscape=candidate
	if product_landscape.refresh(self):return true
	product_landscape.restore();product_landscape=null
	return false
'''
write('native','frontier_r51_spacing_view.gd',a)
# Store every source pin including actual inputs we intentionally do not modify.
for n in ['frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_v22_tevy_settlement_authority.gd','frontier_v22_current_stock_art_authority.gd','frontier_v23_nonwood_stock_art_authority.gd','frontier_v15_civic_crossroads_product_terrain.gd','frontier_v15_civic_crossroads_product_atlas.gd','frontier_v19_timber_gate_forecourt_ground.gdshader','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r49_timber_native_traffic_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_view.tscn','frontier_v21_crossroads_webgpu_bridge.gd']:
 p=N/n
 if p.exists():source(N,n)
# Deliberately avoid a blanket "lineage==51" replacement. These exact pure
# presentation-only scopes consume the same now-supplied real visible geometry.
# Old storage, draw/recovery/placement, source weapon and logistics remain fenced.
# Render module overlay files are only for a distinct future isolated runtime.
PORT = {
 'compatibility-expansion-r48-scene.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)'),('window.ValleyCrownR6HostStatus?.admitted===true','isSpacingRendererHostAdmitted(window)')],
 'compatibility-expansion-r47-water-source-terrain.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'actual-topology.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
 'current-terrain-pbr.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-forest-floor-r38.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)',2)],
 'compatibility-r33-sat-resource-pilot.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-r34-woodland-cached.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-r38-garrison-pilot.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-r45-settlement-town-pilot.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'complete-barracks-loader.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-actor-contact-r32.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-native-selection-duty-r37.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
 'compatibility-native-worker-cargo-motion-r35.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
 'compatibility-native-map-topology-r6.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-water-evidence-r47.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)'),('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'compatibility-group-task-r36.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
 'compatibility-paid-stable-r47.mjs': [('s.lineage!==3','!isAdmittedSpacingFrame(s)')],
 'current-warden-market-authority.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
 'compatibility-r12-storehouse-parallel.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
 'native-construction-source-art-contract.mjs': [('s.lineage===3','isAdmittedSpacingFrame(s)')],
}
HOST_PORT = {'compatibility-r12-stage-parallel.mjs':1,'compatibility-castle-contact-host-r6.mjs':1,'compatibility-expansion-r47-water-source-terrain.mjs':1,'compatibility-forest-floor-r38.mjs':1,'compatibility-r12-storehouse-parallel.mjs':1,'compatibility-r33-sat-mineral-atlas.mjs':1,'compatibility-r33-sat-resource-pilot.mjs':1,'compatibility-r34-woodland-cached.mjs':1,'compatibility-r38-garrison-frontage.mjs':1,'compatibility-r38-garrison-pilot.mjs':2,'compatibility-r45-house-frontage.mjs':1,'compatibility-r45-settlement-town-pilot.mjs':2}
for n,count in HOST_PORT.items():
 PORT.setdefault(n,[]).append(('window.ValleyCrownR6HostStatus?.admitted===true','isSpacingRendererHostAdmitted(window)',count))
for n,changes in PORT.items():
 a=source(W,n)
 for row in changes:
  a=replace(a,*row)
 a='import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";\n'+a
 write('web',n,a)
# Explicitly leave all remaining old scope gates unchanged. Their use may
# block whole overlay; this is evidence, not reason to loosen them.
closure=set();todo=[W/'compatibility-expansion-r48-scene.mjs',W/'compatibility-expansion-r48-console.mjs']
while todo:
 p=todo.pop()
 if p in closure or not p.is_file():continue
 closure.add(p)
 for m in re.finditer(r"""(?:from\s*|import\s*(?:\(\s*)?)['"](\.[^'"]+\.mjs)['"]""",p.read_text()):
  q=(p.parent/m[1]).resolve()
  if q.exists():todo.append(q)
untouched=[]
for p in sorted(closure):
 r=p.read_text();ps=[i+1 for i,line in enumerate(r.splitlines()) if re.search(r'lineage\s*[!=]=+\s*3|\[2,3\].includes\([^)]*lineage\)',line)]
 if ps and p.name not in PORT: untouched.append({'file':p.name,'old_scope_lines':ps,'sha256':sha(p)})
 source(W,p.name)
(ROOT/'source-pins.json').write_text(json.dumps({'schema':'vc-r53-exact-source-pins/1','inputs':pins,'current_geometry_ports':sorted(PORT),'scope_fences_left_untouched':untouched,'closure_size':len(closure)},indent=2,sort_keys=True)+'\n')
print('wrote native source overlays and',len(PORT),'pure current presentation variants; closure',len(closure),'unchanged old fences',len(untouched))
