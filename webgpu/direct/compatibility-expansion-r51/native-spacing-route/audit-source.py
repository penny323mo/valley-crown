import pathlib,hashlib,json
here=pathlib.Path(__file__).parent
root=pathlib.Path('/tmp/vc-r50-traffic-native-proof')
project=root/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def check(name,ok):
    assert ok,name
    checks.append(name)
pins={'frontier_r50_timber_reserved_contacts_candidate.gd':'283786c20696e735df6ca15d0574ba99d0855b2d484f7294677b269e2f16b848','frontier_r49_timber_native_traffic_candidate.gd':'5aacb7eb49b4c88c3bd7bebbbb5756077e69ecdf18eda968d533d50c706faa50','frontier_v19_civic_crossroads_timber_secure_composition_ai.gd':'a15bac73c5f4d1e38b2513ee3e03d63f574a1c43e2e789d6cd754c0af9ad3004','frontier_v15_civic_crossroads_product_preview_view.gd':'42e5db3d64f4b0a484cdb6edc4aea9488118a3091b26c701241431ef2d561815','frontier_v21_crossroads_webgpu_bridge.gd':'6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b','frontier_v17_civic_crossroads_timber_match_checkpoint.gd':'27767d3ef2d08cad297ef043ce502269a68fd6f694ccea203ec4c15cb01fd8b5'}
for name,h in pins.items():check('exact '+name,sha(project/name)==h)
check('exact R50 target-native proof',sha(root/'run.log')=='0a6f0384cd21a7df2056e905a3444b03b67c85e476b6ca0ed1d746cfb2ccef72')
r=json.loads((root/'run.log').read_text().splitlines()[-1])
check('R50 native strict gates passed',not r['failures'] and r['baseline_overlap_tick13'] and not r['candidate_overlap_tick13'] and r['candidate_owned_overlap_count']==0)
check('R50 real resource rates all seats',all(x['baseline']==[168,208,104] and x['candidate']==[160,192,104] for x in r['deposits']))
check('R50 real paid path complete',r['paid_path']['complete'] and r['paid_path']['spawned']==37 and r['paid_path']['training_accepted'] and not r['paid_path']['overlaps'])
check('R50 physical native move exact',r['paid_path']['move']['arrived']==r['paid_path']['move']['target']==[64,2])
check('5 bounded hold samples retained',len(r['throughput_hold_samples'])==5)
scope=(here/'frontier_r51_spacing_scope.gd').read_text()
entry=(here/'frontier_r51_spacing_entry.gd').read_text()
view=(here/'frontier_r51_spacing_view.gd').read_text()
bridge=(here/'frontier_r51_spacing_render_bridge.gd').read_text()
check('exact new model geometry controller identity','g.get_script()!=Model' in scope and 'm.get_script()==Geometry' in scope and 'bot.get_script()==AI' in scope and 'g.throughput_scope()' in scope)
check('explicit four only fresh seed1','count!=4 or seed!=1' in entry and 'g.setup_candidate()' in entry and 'spacing_codec_not_qualified' in entry)
check('actual native view inherits existing art/controls',view.startswith('extends "res://frontier_v15_civic_crossroads_product_preview_view.gd"') and 'rebuild_map_view("grand_estates_realm","stronghold")' in view and 'title_new.pressed.connect(request_lab_new.bind(4,true))' in view)
check('no legacy storage via view','realm_save_flow=SpacingSlotFence.new()' in view and 'func restore_lab_text(_text:String)->bool:return false' in view and 'func request_realm_save_slot():return' in view)
check('new host/protocol not old','vc-r51-native-spacing-render/1' in bridge and 'ValleyCrownSpacingRenderBridge' in bridge and 'q.get("schema")!=SPACING_WIRE' in bridge)
check('no native draw lease','func _native_draw_opted()->bool:return false' in bridge and 'native_canvas_required":true' in bridge)
check('strict current actor/site footprint','if not _visible(g,cell):continue' in bridge and 'footprint.all(func(c):return _visible(g,c))' in bridge and 'row["cell_world"]=_vec3(g.where(cell))' in bridge)
check('genuine parent native input, no direct mutation','super.dispatch(JSON.stringify(inner))' in bridge and 'int(q.sequence)!=seq' in bridge and '.train(' not in bridge and '.build_open(' not in bridge and '.order_move(' not in bridge)
check('new native proof actual paid callbacks and old gate rejection','single actual native paid barracks 70 wood' in (here/'proof_r51_spacing_native_route.gd').read_text() and 'single actual spear paid 30F20W' in (here/'proof_r51_spacing_native_route.gd').read_text())
check('old legacy scope remains exact','g.get_script()==Pocket' in (project/'frontier_v19_civic_crossroads_timber_product_save_scope.gd').read_text())
fixture=json.loads((here/'host-fixture-result.json').read_text())
check('host fixtures pass and no install',fixture['checks']==18 and not fixture['web_host_installed'])
print(json.dumps({'checks':len(checks),'assertions':checks,'source_pins':pins,'R50_native_proof_sha256':sha(root/'run.log'),'R50_native_paid_path':r['paid_path'],'R50_deposits':r['deposits'],'R50_hold_count':len(r['throughput_hold_samples']),'R51_native_executed':False,'R51_exported':False,'R51_browser_executed':False,'R51_host_installed':False},indent=2))
