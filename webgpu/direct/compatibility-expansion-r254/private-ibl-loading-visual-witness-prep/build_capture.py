from pathlib import Path
import hashlib,shutil,py_compile
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r250-private-ibl-optin-stage-prep';p=B/'capture_once.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='0e2f0b3c9f093ffb0bfd8c76e4231575f480d0185028f3b427185c6b1c1f5b4b';s=p.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
one("'R250');need(re.fullmatch", "'R254');need(re.fullmatch")
one(" and r['actual_ibl_optin_prior_stage_sha256']=='aa235c9614e6f339afe74af5b75b58a487ea6af3e1fd510902556dd21834131c' and r['actual_ibl_optin_only_added_user_arg']=='--r220-native-static-sky-ibl-private'", " and r['actual_current_source_receipt_sha256']=='7912d46bd89a4aa158cdf9f33cda386e2c07a57e3e624202874a372500f49e34' and r['actual_current_import_receipt_sha256']=='e0e1ba881ac86835999bb27b4e8026d3e43eb5ea5aa1ac7caeb8a577fc48c6c1'")
one("flags.count('--r220-native-static-sky-ibl-private')==1", "flags.count('--r220-native-static-sky-ibl-private')==1 and flags.count('--r252-native-sky-loading-private')==1")
one("vc-r250-actual-native-sky-ibl-raster/1", "vc-r254-actual-native-fresh-loading-ibl-raster/1")
one("actual-r250-native-ibl-opening-1280x720.png", "actual-r254-native-loading-ibl-opening-960x540.png")
one("[1,1.05].some(x=>", "[1,1.05,1.15,1.25,1.30,1.40].some(x=>")
# Replace launch/backing exact target; change only output references after main.
s=s.replace('1280,720','960,540').replace('1280x720','960x540').replace('1280×720','960×540').replace('1280*n','960*n').replace('720*n','540*n').replace('!==1280','!==960').replace('!==720','!==540').replace('===1280','===960').replace('===720','===540').replace("'width':1280,'height':720", "'width':960,'height':540").replace('*1280/vw','*960/vw').replace('*720/vh','*540/vh')
one("'current_compositor_pixels':1280*720", "'current_compositor_pixels':960*540")
one("'actual_output_pixel_ratio':(1280*720)/(960*540)", "'actual_output_pixel_ratio':1.0")
one("'same_output_aspect_not_same_backing':True", "'same_output_aspect_and_backing_as_prior_960':True")
one("'actual_1280_pixel_count':921600,'actual_960_pixel_count':518400,'output_pixel_ratio':16/9", "'actual_prior_1280_pixel_count':921600,'actual_current_960_pixel_count':518400,'current_to_1280_output_pixel_ratio':0.5625,'higher_output_claim':False")
one("result['actual_higher_output_reference']", "result['actual_equal_960_output_reference']")
one("actualNativeIBL(q);};return captureOneAtomicCurrentNativeSample", "actualNativeIBL(q);};return captureOneAtomicCurrentNativeSample") if False else None
# New active source gate verifies actual prebattle receipt independent of GL.
one("'actual_prior_paid_and_scout_regression_not_repeated':True", "'actual_prior_paid_and_scout_regression_not_repeated':True,'prior_R250_hold_receipt_sha256':'43dd904f25acee45ce931585ea78e99d580807fc3a9e16e2e33f98b523753b08','actual_R250_image_exists':False")
one("actual same current native radiance texture and camera bracket", "actual same current native loading radiance texture and camera bracket")
one("'actual_native_environment_and_same_cubemap_draw_bracket':True", "'actual_native_environment_and_same_cubemap_draw_bracket':True,'actual_r252_loading_receipt_pre_and_post':[pre['actualNativeIBL']['actualLoading'],post['actualNativeIBL']['actualLoading']],'actual_loading_scope_before_tick0_and_no_active_retry':True")
(D/'capture_once.py').write_text(s)
# Reuse actual independent cubemap code exactly. Adapt actual output target observer,
# preserving real native positive draw branch and observing all current R202 960 tiers.
shutil.copyfile(B/'webgl-actual-cubemap-use-witness.js',D/'webgl-actual-cubemap-use-witness.js')
t=(B/'webgl-actual-target-witness.js').read_text();assert t.count('[[1280,720],[1344,756]]')==1;t=t.replace('[[1280,720],[1344,756]]','[[960,540],[1008,567],[1104,621],[1200,675],[1248,702],[1344,756]]').replace('dimensions:[1280,720]','dimensions:[960,540]').replace('gl.drawingBufferWidth===1280&&gl.drawingBufferHeight===720','gl.drawingBufferWidth===960&&gl.drawingBufferHeight===540');(D/'webgl-actual-target-witness.js').write_text(t)
g=(B/'ibl-gate.js').read_text().replace('[1280,720]','[960,540]');assert g.count('const ok=Object.values(gates)')==1;g=g.replace('const ok=Object.values(gates)', '''const l=q.title?.r252_native_ibl_loading;
 Object.assign(gates,{actualLoadingSchema:l?.schema==='vc-r252-native-fresh-loading-ibl/1',actualLoadingRequested:l?.actual_requested===true&&l?.actual_loading_mount_attempted===true,actualFreshTickZero:l?.actual_process_off_before_mount===true&&l?.actual_tick_before_mount===0,actualLoadingCurrentModel:l?.actual_model_instance===n?.presentation_lease?.offer?.model_instance&&l?.actual_same_current_native_tick_zero===true,actualLoadingExactBacking:JSON.stringify(l?.actual_backing)==='[960,540]',actualLoadingEnvironmentRequested:l?.actual_same_native_environment_requested===true,actualLoadingNativePostdraw:l?.actual_native_postdraw_seen===true,actualLoadingBoundedElapsed:Number.isFinite(l?.actual_loading_elapsed_ms)&&l.actual_loading_elapsed_ms>=0&&l.actual_loading_elapsed_ms<=1500,actualLoadingCurrentEnvironmentKept:l?.actual_current_environment_kept===true,actualLoadingReason:l?.actual_reason==='actual_loading_postdraw_with_environment_bound_gpu_unverified',actualOriginalActiveStabilityUnchanged:l?.actual_original_active_battle_stability_unchanged===true,actualNoNew3DViewport:l?.actual_no_new_3d_viewport===true,actualLoadingNoGPUClaim:l?.actual_gpu_completion_verified===false&&l?.actual_raster_verified===false&&l?.actual_phone_verified===false});
 const ok=Object.values(gates)''');g=g.replace('actualNativeTick:n?.tick,actualNativeSky:s','actualNativeTick:n?.tick,actualLoading:l,actualNativeSky:s');(D/'ibl-gate.js').write_text(g)
py_compile.compile(str(D/'capture_once.py'),doraise=True)
