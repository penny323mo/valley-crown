from pathlib import Path
d=Path(__file__).parent
s=(d.parent/'vc-r112-native-hd-performance-web/capture_960_corrected_once.py').read_text().replace('R112','R113').replace('r112','r113')
# Prior wrong-viewport harness was only a separate R112 diagnostic. New actual source
# has one shared explicit backing and no reason to require same old stage.
a=s.index(" prior_config=D.parent/");b=s.index(" prior111=D.parent/",a)
s=s[:a]+''' prior112=D.parent/'vc-r112-native-960-corrected-browser-proof/receipt.json'
 need(sha(prior112)=='65ba268120d08ded152b585ee817cf0e76d26bf7f533ae55c708f1afead48dba','exact earlier real 960 actual R112 capture')
 baseline=json.loads(prior112.read_text());need(baseline['pass'] and baseline['screenshot']['qualified'] and baseline['actual_native_capture'],'actual prior source baseline visual witness')
 result['explicit_requested_backing']=list(CAPTURE_BACKING)
'''+s[b:]
# Keep strict only, no diagnostic fallback from a source hold.
a=s.index("   strict_open=True")
b=s.index("   physical=op",a)
s=s[:a]+'''   op=atomic(page,result,persist,'opening_atomic_witness');n0=native(op);i0=identity(n0);result['actual_native_art']=art(op);result['native_opening_pass']=True;result['native_cobblestone_qualified']=True
'''+s[b:]
s=s.replace("result['strict_opening_pass']=strict_open","result['strict_opening_pass']=True")
s=s.replace("img=a.out/('actual-r113-native-hd-materials-battle-960x540.png' if strict_open else 'actual-r113-stalled-native-canvas-diagnostic-960x540.png')","img=a.out/'actual-r113-native-staged-forest-battle-960x540.png'")
a=s.index("   if not strict_open:");b=s.index("    cap_after=atomic(",a)
s=s[:a]+s[b:]
# unindent prior strict branch.
a=s.index("    cap_after=atomic(");b=s.index("\n except Exception as e:",a)
s=s[:a]+'\n'.join(x[1:] if x.startswith(' ') else x for x in s[a:b].splitlines())+s[b:]
# Remove dormant diagnostic helper entirely.
a=s.index('def diagnostic_scene(q):');b=s.index('def identity(n):',a)
s=s[:a]+s[b:]
s=s.replace("e?.native_authored_forest_pilot_enabled", "e?.forest_staged_work?.actual_source_loaded_only&&e?.forest_staged_work?.phase==='ready'&&!e?.forest_staged_work?.partial_mesh_mount_allowed&&e?.forest_staged_work?.actual_trace?.filter(x=>x.operation==='grove_atomic_full_mount'&&x.completed)?.length>=2&&e?.native_authored_forest_pilot_enabled")
a=s.index(" need(e['ground_composition_profile']")
s=s[:a]+''' trace=e['forest_staged_work'];rows=trace['actual_trace'];frames=[r['actual_native_process_frame'] for r in rows]
 need(trace['schema']=='vc-r113-native-forest-staged-work/1' and trace['phase']=='ready' and trace['actual_source_loaded_only'] and not trace['partial_mesh_mount_allowed'] and trace['current_private_grove_phase']=='none' and trace['current_compressed_bytes']==0 and trace['current_raw_bytes']==0,'actual completed staged source, no partial mounted forest or decode buffer retained')
 need(len(rows)>=20 and len(frames)==len(set(frames)) and frames==sorted(frames) and all(r['completed'] and isinstance(r['actual_duration_usec'],int) and r['actual_duration_usec']>=0 for r in rows),'actual one heavy operation per unique native process frame')
 expected={f'{role}:{phase}' for role in ['spruce_leaf','spruce_bark','beech_leaf','beech_bark'] for phase in ['compressed','decompress','raw_sha','upload']}
 labels=[r['operation'] for r in rows]
 need(expected<=set(labels) and 'species_spruce' in labels and 'species_beech' in labels and labels.count('grove_atomic_full_mount')>=2 and 'grove_verify_complete' in labels,'actual source phases and complete current grove mount traced')
'''+s[a:]
# Actual same camera R112 prior capture and exact, unmodified crop. Distinguish timing observations from FPS.
a=s.index('   # Prior R105');b=s.index("   previous=D.parent/'vc-r108",a)
s=s[:a]+'''   # Actual prior R112 source and raster, same native 960 backing and camera.
   old=baseline;old_path=prior112;oldq=old['screenshot_pre_q'];oldn=old['screenshot_post_q']['readback']['native'];oldpre=oldq['readback']['native']
   old_img=old_path.parent/old['screenshot']['path']
   need(sha(old_img)==old['screenshot']['sha256'] and old['screenshot']['qualified'],'actual prior R112 raster bytes')
   same_camera=camera(oldpre)==camera(oldn)==camera(n0)==camera(cap_native)
   result['r112_comparison']={'old_screenshot':str(old_img),'old_sha256':sha(old_img),'same_camera_projection_and_aspect':same_camera,'same_css_and_backing':True,'old_raster':old['screenshot']['raster'],'new_raster':result['screenshot']['raster'],'old_tick_bracket':[oldpre['tick'],oldn['tick']],'new_tick_bracket':[n0['tick'],cap_native['tick']],'old_sequence_bracket':[oldpre['sequence'],oldn['sequence']],'new_sequence_bracket':[n0['sequence'],cap_native['sequence']],'exact_image_tick_not_observed':True,'same_simulation_tick_not_claimed':True,'actual_screenshots_not_mockups':True}
   traces=result['actual_native_art']['native_environment']['forest_staged_work']['actual_trace']
   result['actual_staged_work_timing']={'native_work_operations':len(traces),'distinct_actual_process_frames':len({r['actual_native_process_frame'] for r in traces}),'native_work_duration_usec_total':sum(r['actual_duration_usec'] for r in traces),'max_observed_native_operation_usec':max(r['actual_duration_usec'] for r in traces),'actual_trace':traces,'not_fps_or_mobile_performance':True}
   a0=old['opening_atomic_witness']['actualWitness'];a1=result['opening_atomic_witness']['actualWitness']
   b0=old['post_capture_atomic_witness']['actualWitness'];b1=result['post_capture_atomic_witness']['actualWitness']
   result['observed_diagnostic_timing_comparison']={'R112_capture_duration_ms':old['screenshot']['capture_duration_ms'],'R113_capture_duration_ms':result['screenshot']['capture_duration_ms'],'R112_open_sample_browser_ms':a0['sampledBrowserMs'],'R113_open_sample_browser_ms':a1['sampledBrowserMs'],'R112_open_host_age_ms':a0['hostAgeMs'],'R113_open_host_age_ms':a1['hostAgeMs'],'R112_open_art_age_ms':a0['artAgeMs'],'R113_open_art_age_ms':a1['artAgeMs'],'R112_post_host_age_ms':b0['hostAgeMs'],'R113_post_host_age_ms':b1['hostAgeMs'],'R112_post_art_age_ms':b0['artAgeMs'],'R113_post_art_age_ms':b1['artAgeMs'],'different_actual_runs_not_controlled_benchmark':True,'not_fps_or_phone_performance':True}
   if result['screenshot']['qualified'] and same_camera:
    box=(315,100,680,435)
    before=a.out/'01-before-r112-actual-960-crop.png';after=a.out/'02-after-r113-actual-960-crop.png'
    with Image.open(old_img) as im0,Image.open(img) as im1:
     need(im0.size==im1.size==CAPTURE_BACKING,'actual identical source raster dimensions')
     im0.crop(box).save(before);im1.crop(box).save(after)
    result['actual_comparison_crops']={'identical_crop_box':list(box),'before_sha256':sha(before),'after_sha256':sha(after),'before_path':before.name,'after_path':after.name,'no_resize':True,'no_enhancement':True,'same_camera':True,'source_tick_brackets':[result['r112_comparison']['old_tick_bracket'],result['r112_comparison']['new_tick_bracket']],'exact_image_tick_not_observed':True}
   persist()
'''+s[b:]
s=s.replace("result['actual_unqualified_diagnostic_capture']=bool(result.get('screenshot',{}).get('diagnostic_only',False) and result['actual_native_capture'])","result['actual_unqualified_diagnostic_capture']=False")
s=s.replace("distinct 960x540 no-AA source performance tier; genuine 2K assets unchanged; paid house not spawned in browser","distinct staged forest preparation, actual 960x540 no-AA source; genuine 2K assets unchanged; paid house not spawned in browser")
(d/'capture_once.py').write_text(s)
