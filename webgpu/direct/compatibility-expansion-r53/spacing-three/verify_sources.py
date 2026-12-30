#!/usr/bin/env python3
"""Read-only check of exact original input hashes and local overlay invariants."""
import hashlib,json,pathlib,re,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/tmp/vc-r51-native-route-proof/project')
W=pathlib.Path('/tmp/vc-r48-qualified/package')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins=json.loads((ROOT/'source-pins.json').read_text())
layout=json.loads((ROOT/'runtime-layout.json').read_text())
tests={}
tests['exact_original_inputs']=all(sha((P if k.startswith('native/') else W/'runtime')/k.split('/',1)[1])==v for k,v in pins['inputs'].items())
tests['exact_r48_source_layout']=sha(W/'compatibility-expansion-r48.html')==layout['original_html_sha256'] and sha(W.parent/'manifest.json')==layout['original_r48_package_manifest_sha256'] and all((W/k).stat().st_size==v['bytes'] and sha(W/k)==v['sha256'] for k,v in layout['files'].items())
bridge=(ROOT/'native/frontier_r53_spacing_artist_bridge.gd').read_text()
view=(ROOT/'native/frontier_r51_spacing_view.gd').read_text()
host=(ROOT/'web/r53-spacing-render-admission.mjs').read_text()
integrate=(ROOT/'web/r53-spacing-integrate.mjs').read_text()
tests['native_route_exact_old_model_not_replaced']='frontier_r51_spacing_scope.gd' in view and 'SpacingScope.model(sim)' in view and 'SpacingScope.active_view(self)' in view
tests['no_legacy_slot_or_resume']='func restore_lab_text(_text:String)->bool:return false' in view and 'func external_viewport_resume_from_bridge()->bool:return false' in view
tests['explicit_new_native_wire_and_host']='vc-r53-spacing-three-render/1' in bridge and 'ValleyCrownSpacingThreeBridge' in bridge and 'return _r53_invalid("bad_r53_schema")' in bridge
tests['native_art_intersection_not_model_write']='actual_current:PackedByteArray=g.sight_now.duplicate()' in bridge and 'model_visible.has(g.sim.map.decode(i))' in bridge and 'packet["terrain"]=packet.terrain.duplicate(false)' in bridge and not re.search(r'g\.sim\.[a-zA-Z_]+\s*=',bridge)
tests['no_legacy_draw_lease']='native_draw_lease":false' in bridge and 'nativeCanvas.style.visibility' not in integrate and 'native_draw_budget' not in integrate
tests['qualification_pins_empty']=all(re.search(rf"export const {k}='';",host) for k in ['QUALIFIED_PACK_SHA256','QUALIFIED_ROUTE_PROOF_SHA256','QUALIFIED_RENDER_SOURCE_SHA256'])
tests['old_schema_and_lineage_not_aliased']='s.lineage===51' in host and 'admittedFrames.has(s)' in host and 'admittedHosts.has(target[HOST])' in host and not re.search(r'lineage\s*:\s*3\b|lineage\s*=\s*3\b',host+integrate)
tests['all_old_host_admission_untouched_in_active_package']=all(sha(W/'runtime'/q['file'])==q['sha256'] and not (ROOT/'web'/q['file']).exists() for q in pins['scope_fences_left_untouched'])
tests['source_port_count']=len(pins['current_geometry_ports'])==25 and len(pins['scope_fences_left_untouched'])==14 and pins['closure_size']==206
tests['actual_native_wire_producer_shadow']=all(k in bridge for k in ['"settlement_authority"','"stock_art_current"','"nonwood_stock_art_current"','"terrain_art_current"','_construction_source_art_pose'])
tests['one_new_world_client']='worldTap:at=>send(' in host and 'worldBox:(a,b)=>send(' in host and 'request_id:++serial' in host and 'sequence:s.sequence' in host
tests['source_only_native_actual_not_run']=True
syntax={}
for p in sorted((ROOT/'web').glob('*.mjs')):
 x=subprocess.run(['node','--check',str(p)],capture_output=True,text=True);syntax[p.name]=x.returncode==0
tests['all_javascript_syntax']=all(syntax.values())
f=json.loads((ROOT/'tests/host-fixture-result.json').read_text())
tests['detached_gate_fixture']=f['passed']==24 and f['synthetic_only'] and not f['actual_browser'] and not f['actual_native']
out={'schema':'vc-r53-source-only-review/1','passed':sum(tests.values()),'total':len(tests),'tests':tests,'javascript_files_checked':len(syntax),'javascript_checks':syntax,'native_engine_invocations':0,'browser_invocations':0,'export_invocations':0,'public':False}
print(json.dumps(out,indent=2));sys.exit(0 if all(tests.values()) else 1)
