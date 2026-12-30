from pathlib import Path
import hashlib,json
p=Path(__file__).parent
pins=json.loads((p/'input-pins.json').read_text())
for path, pin in pins.items():
 b=Path(path).read_bytes()
 assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'],path
s=lambda f:(p/f).read_text()
scope=s('frontier_r62_duel_art_scope.gd')
bridge=s('frontier_r62_duel_art_bridge.gd')
terrain=s('frontier_r62_duel_current_terrain.gd')
view=s('frontier_r62_duel_art_view.gd')
assert 'frontier_r62_duel_art_view.gd' in scope and 'players.size()!=2' in scope and 'm.radius==98 and m.width==197' in scope
assert 'return count==2' in terrain and 'if w!=197 or r!=98 or v.sim.map.hex:' in terrain and 'requested_count:int=2' in terrain
assert 'frontier_r62_duel_gate_forecourt.gd' in terrain and 'prod.layout!=v.sim.map' in terrain
assert 'not v.visible_now(cell) or not v.sim._visible(v.seat,cell)' in terrain
assert 'func mount_web(_pre_camera:bool=false)->bool:return false' in bridge
assert 'native_cpu_terrain_ready' in bridge and '["terrain_pbr_admitted"]=false' in bridge
assert 's.kind!="housing"' in bridge and 'if owner!=0:return {}' in bridge and 'native_layer_triangles' in bridge
assert 'actual_courtyard_ready' in bridge and 'meshes.push_front(real)' in bridge
assert 'func _publish_web_readback():return' in view and 'func capture_realm_session()->Dictionary:return {"ok":false' in view
assert 'R62Terrain.new()' in view and 'terrain_art.build(sim.map,CELL,sight_texture' in view
assert 'frontier_r51_spacing_scope.gd' not in terrain+view+bridge+s('frontier_r62_duel_gate_forecourt.gd')+s('frontier_r62_duel_district_contact.gd')
assert 'var square_four' not in bridge
shader=next(Path(x).read_bytes() for x in pins if x.endswith('frontier_v19_timber_gate_forecourt_ground.gdshader'))
assert hashlib.sha256(shader).hexdigest()=='3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978'
factory=next(Path(x).read_bytes() for x in pins if x.endswith('frontier_realm_construction_art.gd'))
assert hashlib.sha1(f'blob {len(factory)}\0'.encode()+factory).hexdigest()=='e33037c8eeeb2a118b55edbd38b82c8418884d0d'
result={'pass':True,'input_pins':len(pins),'source_checks':'scope/actual shader and factory bytes/current-only CPU channels/own paid housing/fresh-only/native fallback','godot_run':False,'parse_qualified':False,'browser':False,'export':False,'public':False}
(p/'static-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
