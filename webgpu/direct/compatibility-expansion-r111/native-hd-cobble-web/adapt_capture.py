from pathlib import Path
d=Path(__file__).parent
s=(d.parent/'vc-r108-native-hd-materials-web/capture_once.py').read_text().replace('R108','R111').replace('r108','r111')
a=s.index(" paving=t['native_original_cobblestone']");b=s.index(" need(h['native_ground_actual_bound']",a)
s=s[:a]+''' paving=t['native_original_cobblestone'];need(paving['actual_bound'] and paving['same_material_shader_and_legal_masks'] and paving['actual_authorized_aux_shader_enabled'] and paving['actual_aux_bound'] and len(paving['actual_rows'])==3,'actual current authorized 2K cobblestone including paid-only source shader')
 pins={'diff':'cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc','normal':'f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b','arm':'933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a'}
 need(all(paving['actual_rows'][k]['actual_pixels']==[2048,2048] and paving['actual_rows'][k]['source_sha256']==v for k,v in pins.items()),'actual three exact 2K cobblestone source maps')
'''+s[b:]
s=s.replace("x['actual_existing_gate_stone_pixels']==512","x['actual_existing_gate_stone_pixels']==2048")
s=s.replace("'native_cobblestone_qualified':False,'full_integrated_native_pass':False,'partial_private_visual_scope':'actual current mature castle, darker 2K curtain masonry and 2K forest; paver 512 held, paid house not spawned'","'native_cobblestone_qualified':False,'full_integrated_native_pass':False,'private_visual_scope':'actual castle, darker 2K curtain, current 2K foliage/bark and cobblestone; paid house not spawned in browser'")
s=s.replace("result['private_actual_partial_visual_pass']","result['private_actual_visual_pass']")
# same task strict gate and actual current art check using source-only exact R61 JS helper.
i=s.index('def native(q):')
s=s[:i]+'''WITNESS_JS=(D/'fresh-witness-functions.js').read_text()
ART_JS="""q=>{const n=q.title,e=n?.native_environment,p=n?.native_original_cobblestone;return n?.active&&n.tick>=40&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0&&x.actual_existing_gate_stone_pixels===2048&&x.actual_original_query_body_retained&&x.actual_occupied_cells===81)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&!n.native_hud?.actual_geometry_hold&&e?.native_authored_forest_pilot_enabled&&!e?.native_authored_forest_admitted&&e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.actual_leaf_mip_textures_bound&&e?.actual_hd_bark_mip_textures_bound&&e?.actual_leaf_source_dimensions?.beech===2048&&e?.actual_leaf_source_dimensions?.spruce===2048&&[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound))&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&p?.actual_bound&&p?.actual_authorized_aux_shader_enabled&&p?.actual_aux_bound&&p?.actual_rows?.diff?.actual_pixels?.[0]===2048&&e?.normal_source_pixels?.[0]===2048&&e?.normal_source_pixels?.[1]===2048;}"""
def atomic(page,result,persist,key,timeout=90000):
 expr="()=>{"+WITNESS_JS+";return captureOneAtomicCurrentNativeSample("+READ+","+ART_JS+",{requireArtStamp:true,targetBacking:[1280,720]});}"
 try:
  h=page.wait_for_function(expr,timeout=timeout,polling=400)
  obj=h.json_value()
  result[key]=obj
  persist()
  need(obj['actualWitness']['all'] and obj['actualWitness']['artReady'] and obj['actualWitness']['actualSameTaskReadAndGate'],'actual same-task strict native and art evidence')
  return obj['q']
 except Exception:
  try:result[key+'_diagnostic']=page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
  except Exception:pass
  persist()
  raise
'''+s[i:]
a=s.index('   page.wait_for_function("()=>{const r=window.ValleyCrownR111NativeScope')
b=s.index("   physical=op['nativeCanvas']",a)
s=s[:a]+'''   op=atomic(page,result,persist,'opening_atomic_witness');n0=native(op);i0=identity(n0);result['actual_native_art']=art(op);result['native_opening_pass']=True;result['native_cobblestone_qualified']=True
'''+s[b:]
s=s.replace("cap_after=page.evaluate(READ);result['screenshot_post_q']=cap_after;persist();cap_native=native(cap_after)","cap_after=atomic(page,result,persist,'post_capture_atomic_witness',timeout=30000);result['screenshot_post_q']=cap_after;persist();cap_native=native(cap_after)")
# Add exact previous R108 HOLD instead of hidden failure.
a=s.index("   result['followup_command']")
s=s[:a]+'''   previous=D.parent/'vc-r108-native-only-browser-proof/receipt.json'
   need(sha(previous)=='19018054c14aeb70ab203d6e3b0f4da57c578961c1aaaa8798ab9fefe9044a08' and not json.loads(previous.read_text())['actual_native_capture'],'previous R108 native fresh-gate HOLD retained, never a raster')
   result['r108_prior_capture_hold']={'actual_screenshot_available':False,'failure':json.loads(previous.read_text())['failure']}
'''+s[a:]
(d/'capture_once.py').write_text(s)
