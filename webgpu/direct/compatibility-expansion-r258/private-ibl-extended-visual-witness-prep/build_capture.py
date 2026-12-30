from pathlib import Path
import hashlib,shutil,py_compile
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r254-private-ibl-loading-visual-witness-prep';p=B/'capture_once.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='833e40722e79e656e1b5757c997f8c479538d51b23c8230d7aa56f63b6e41fcb';s=p.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
one("'R254');need(re.fullmatch", "'R258');need(re.fullmatch")
one("r['actual_current_source_receipt_sha256']=='7912d46bd89a4aa158cdf9f33cda386e2c07a57e3e624202874a372500f49e34' and r['actual_current_import_receipt_sha256']=='e0e1ba881ac86835999bb27b4e8026d3e43eb5ea5aa1ac7caeb8a577fc48c6c1'", "r['actual_current_source_receipt_sha256']=='6b309fc06e6d1533e87f19b09da756175e0d8403e06f23cfa08849c70a1d2aea' and r['actual_current_import_receipt_sha256']==PINS['import_receipt_sha256']")
one("flags.count('--r252-native-sky-loading-private')==1", "flags.count('--r252-native-sky-loading-private')==1 and flags.count('--r255-native-sky-extended-loading-private')==1")
one("vc-r254-actual-native-fresh-loading-ibl-raster/1", "vc-r258-actual-native-explicit-extended-loading-ibl-raster/1")
one("actual-r254-native-loading-ibl-opening-960x540.png", "actual-r258-native-extended-loading-ibl-opening-960x540.png")
one("'actual_R250_image_exists':False", "'actual_R250_image_exists':False,'actual_prior_R254_hold_receipt_sha256':'d5cc2a1c91b0e22174fe542bd32c6d6a6a184f171457ce57eabdfd3b755d8ae0','actual_prior_R254_loading_ms':6136,'actual_prior_R254_retained_battle_sky':False,'actual_prior_R254_raster':False")
one("result['actual_ibl_pre']=pre['actualNativeIBL']", "result['actual_ibl_pre']=pre['actualNativeIBL'];need(pre['readback']['native']['view']==opening['readback']['native']['view'],'same actual initial native opening camera, no pan/zoom or later view substitution');need(pre['touches']==opening['touches'] and len(pre['touches'])==2,'only actual one title touch; no battle or loading input')")
one("'actual_loading_scope_before_tick0_and_no_active_retry':True", "'actual_loading_scope_before_tick0_and_no_active_retry':True,'actual_extended_loading_soft_limit_ms':8000,'actual_current_native_input_resumed_after_loading':True,'actual_gui_disable_input_during_loading_directly_observed':False,'actual_no_battle_input_sent_during_loading':True,'actual_prior_R254_loading_ms':6136,'actual_prior_R254_retained_battle_sky':False,'actual_prior_R254_raster':False")
one("'scope':'actual current native 960×540 sky and radiance draw bracket; no per-fragment GPU sample, completion, phone or public claim'", "'scope':'actual current native 960×540 retained explicit extended-loading sky and positive radiance draw bracket, actual initial same camera; no per-fragment GPU sample, completion, phone or public claim'")
one("same current native loading radiance texture and camera bracket')", "same current native loading radiance texture and camera bracket');need(post['touches']==pre['touches']==opening['touches'] and len(post['touches'])==2,'only actual title input throughout loading and capture')")
(D/'capture_once.py').write_text(s)
for name in ('webgl-actual-target-witness.js','webgl-actual-cubemap-use-witness.js'):
 shutil.copyfile(B/name,D/name)
g=(B/'ibl-gate.js').read_text();assert g.count('l.actual_loading_elapsed_ms<=1500')==1;g=g.replace('l.actual_loading_elapsed_ms<=1500','l.actual_loading_elapsed_ms<=8000');assert g.count('actualLoadingRequested:l?.actual_requested===true&&l?.actual_loading_mount_attempted===true')==1;g=g.replace('actualLoadingRequested:l?.actual_requested===true&&l?.actual_loading_mount_attempted===true','actualLoadingRequested:l?.actual_requested===true&&l?.actual_loading_mount_attempted===true,actualExplicitExtendedLoading:l?.actual_extended_loading_explicit===true&&l?.actual_loading_soft_limit_ms===8000&&l?.actual_extended_timer_includes_native_mount_request===true&&l?.actual_hard_deadline_guaranteed===false,actualNativeControlsReleased:n?.input_allowed===true&&n?.paused===false&&q.title?.transition===false&&q.title?.title===false');(D/'ibl-gate.js').write_text(g)
py_compile.compile(str(D/'capture_once.py'),doraise=True)
