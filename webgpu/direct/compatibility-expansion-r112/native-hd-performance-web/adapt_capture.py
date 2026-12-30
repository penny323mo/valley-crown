from pathlib import Path
d=Path(__file__).parent
s=(d.parent/'vc-r111-native-hd-cobble-web/capture_once.py').read_text().replace('R111','R112').replace('r111','r112')
s=s.replace('1280,720','960,540').replace('1280x720','960x540').replace('1280×720','960×540')
s=s.replace("'configured2xNotIndependentGPUProof':True","'configuredNoAAIsSourceSettingNotGPUMeasurement':True").replace('configured2xNotIndependentGPUProof:true','configuredNoAAIsSourceSettingNotGPUMeasurement:true')
# Distinct actual source/size tier. Strict witness remains unchanged except real target backing.
a=s.index('def identity(n):')
s=s[:a]+'''def diagnostic_scene(q):
 # A stale packet is NOT playable/fresh. Require actual existing battle
 # identity, direct native canvas/lease and matching current observed art
 # session/model, so a loading screen or old fallback never masquerades.
 r=q.get('readback') or {};n=r.get('native') or {};t=q.get('title') or {};c=q.get('nativeCanvas') or {}
 l=n.get('presentation_lease') or {};tr=n.get('startup_transition') or {};f=r.get('freshness') or {}
 offer=l.get('offer') or {}
 need(r.get('booted') and n.get('active') is True and n.get('schema')=='vc-r83-four-watchdog-pulse-transition/1' and l.get('state')=='native' and l.get('actual_viewport_disable_3d') is False and tr.get('state')=='native' and tr.get('native_changed_process') is False,'actual observed existing battle native authority, not loading/menu')
 need(f.get('hostSnapshotAvailable') is True and f.get('sameHostSnapshot') is True and f.get('actualHostFrameSession')==n.get('session') and f.get('actualHostFrameSequence')==n.get('sequence') and f.get('actualHostFrameTick')==n.get('tick'),'actual observed immutable native packet identity, age explicitly not qualified')
 need(t.get('active') is True and t.get('model_bound') is True and t.get('seats')==4 and isinstance(n.get('tick'),int) and n['tick']>=0 and t.get('actual_art_tick')==t.get('tick') and t.get('actual_art_session')==n.get('session') and t.get('actual_art_model_instance')==offer.get('model_instance') and isinstance(offer.get('model_instance'),str),'actual observed battle art/native model same session, stale allowed only as diagnostic')
 need(c.get('connected') and c.get('visibility')=='visible' and c.get('display')!='none' and c.get('rect')==[0,0,960,540] and [c.get('width'),c.get('height')]==[960,540] and c.get('reportedDevicePixelRatio')==1 and c.get('effectiveBackingDpr')==[1,1] and not q.get('overlay') and not q.get('serviceWorker'),'actual visible native real 960 canvas, no replacement')
 return {'observed_native_tick':n['tick'],'observed_art_tick':t['tick'],'observed_model':offer['model_instance'],'observed_session':n['session'],'source_packet_fresh':r.get('nativeFresh') is True,'actual_host_age_ms':f.get('actualAgeAfterCloneMs'),'native_art_qualified':False,'playability_verified':False,'diagnostic_only':True}
'''+s[a:]
a=s.index("   op=atomic(page,result,persist,'opening_atomic_witness')")
b=s.index('   physical=op',a)
s=s[:a]+'''   strict_open=True
   try:
    op=atomic(page,result,persist,'opening_atomic_witness');n0=native(op);i0=identity(n0);result['actual_native_art']=art(op);result['native_opening_pass']=True;result['native_cobblestone_qualified']=True
   except Exception as opening_error:
    strict_open=False
    result['strict_opening_failure']=repr(opening_error);persist()
    # Not a retry, no second touch, no fresh gate relaxation. One direct
    # observation only to qualify a genuine stalled-canvas diagnostic.
    op=page.evaluate(READ)
    result['diagnostic_before_q']=op;persist()
    result['diagnostic_scope']=diagnostic_scene(op)
    n0=op['readback']['native'];i0=identity(n0);persist()
'''+s[b:]
s=s.replace("   result['opening_native_readback']=op;persist()","   result['opening_native_readback']=op;result['strict_opening_pass']=strict_open;persist()")
s=s.replace("   img=a.out/'actual-r112-native-hd-materials-battle-960x540.png'","   img=a.out/('actual-r112-native-hd-materials-battle-960x540.png' if strict_open else 'actual-r112-stalled-native-canvas-diagnostic-960x540.png')")
# For unqualified diagnostic, no post gate wait and no fabricated full pass. Still preserve actual capture and source pack transfer.
a=s.index("   cap_after=atomic(page,result,persist,'post_capture_atomic_witness'")
b=s.index("   # Prior R105",a)
s=s[:a]+'''   if not strict_open:
    result['screenshot']['scope']='actual current observed same-source native canvas; strict freshness failed; stalled diagnostic only, not playable/qualified'
    result['screenshot']['qualified']=False;result['screenshot']['diagnostic_only']=True
    result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
    result['failure']=result['strict_opening_failure'];persist();ctx.close()
   else:
'''+''.join(' '+x+'\n' for x in s[a:b].splitlines())+s[b:]
# Indent all qualified branch comparison/post-run work (from prior R105 marker to ctx.close()).
a=s.index('   # Prior R105');b=s.index('\n except Exception as e:',a)
block=s[a:b]
# original R111 compare changed 1280→960 now matching same actual native scale.
block=block.replace("'same_css_and_backing':False","'same_css_and_backing':True")
block=block.replace("old_box=(315,100,680,435);new_box=(420,133,907,580)","old_box=(315,100,680,435);new_box=old_box")
block=block.replace("after=a.out/'02-after-r112-actual-1280-crop.png';down=a.out/'03-after-r112-downsampled-only-960-comparison.png'","after=a.out/'02-after-r112-actual-960-crop.png'")
block=block.replace("real different source raster dimensions for corresponding region","real same source raster dimensions for corresponding region")
block=block.replace("     im1.resize((960,540),Image.Resampling.LANCZOS).crop(old_box).save(down)\n","")
block=block.replace("'normalized_new_only_sha256':sha(down),","").replace("'normalized_new_only_path':down.name,","").replace("'new_only_downsampled_for_comparison':True","'no_downsample_or_upscale':True")
s=s[:a]+''.join(' '+x+'\n' for x in block.splitlines()).rstrip('\n')+s[b:]
# Include actual failed strict R111 720-pixel witness as explicit different performance evidence.
s=s.replace("   result['r108_prior_capture_hold']", "   result['r108_prior_capture_hold']") # existing indented block remains exact
s=s.replace("result['full_product_pass']=False","result['full_product_pass']=False;result['actual_unqualified_diagnostic_capture']=bool(result.get('screenshot',{}).get('diagnostic_only',False) and result['actual_native_capture'])")
s=s.replace("'private_visual_scope':'actual castle, darker 2K curtain, current 2K foliage/bark and cobblestone; paid house not spawned in browser'","'private_visual_scope':'distinct 960x540 no-AA source performance tier; genuine 2K assets unchanged; paid house not spawned in browser'")
(d/'capture_once.py').write_text(s)
