from pathlib import Path
import hashlib, shutil, py_compile
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r230-private-ibl-visual-witness-prep';p=B/'capture_once.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='85a3c21a816ecb73595ecdc11a6d51d5d30e784d142ddbf95f0cea95f3166ac3';s=p.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
one("'R230');need(re.fullmatch", "'R250');need(re.fullmatch")
one("'actualSkyGL:window.__r230SkyGL??null,touches:window.__nativeOnlyTouches'", "'actualSkyGL:window.__r230SkyGL??null,route:window.ValleyCrownR222NativeRoute??null,touches:window.__nativeOnlyTouches'")
one("r['actual_prior_stage_sha256']==PINS['prior_stage_sha256']", "r['actual_prior_stage_sha256']==PINS['prior_stage_sha256'] and r['actual_ibl_optin_prior_stage_sha256']=='aa235c9614e6f339afe74af5b75b58a487ea6af3e1fd510902556dd21834131c' and r['actual_ibl_optin_only_added_user_arg']=='--r220-native-static-sky-ibl-private'")
one("n.buttons?.length===1", "n.buttons?.some(b=>b.name==='NewSpacingFour')")
one("b=t['buttons'][0];c=q['nativeCanvas'];modes=t.get('r158_title_modes') or {};result['actual_title_modes']=modes", "b=next(z for z in t['buttons'] if z['name']=='NewSpacingFour');c=q['nativeCanvas'];modes=t.get('r158_title_modes') or {};result['actual_title_modes']=modes;route=q.get('route') or {};rt=route.get('title_observation') or {};rows=route.get('buttons') or [];need(route.get('schema')=='vc-r222-private-native-duel-route/1' and route.get('state')=='hub' and route.get('current_count')==4 and route.get('web_admission')==[2,4] and route.get('native_canvas_only') is True and route.get('native_duel_command_host') is False and rt.get('schema')=='vc-r222-live-concrete-native-title/1' and rt.get('actual_expected_script')==rt.get('actual_observed_script')=='res://frontier_r122_cinematic_direct_title.gd' and all(rt.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')) and len(rows)==3 and {z.get('action') for z in rows}=={'mode_2','mode_4','start_selected'} and all(z.get('actual_exact_connected_callback') is True and z.get('pressed_connections')==1 for z in rows),'actual current original R222 native title callback and safe geometry');result['actual_current_route_title']=route")
one("modes.get('actual_router_admitted_modes')==[4]", "modes.get('actual_router_admitted_modes')==[2,4]")
one("actual Web native title default four only and gated Continue", "actual Web native default4 and admitted 2/4 title with gated Continue")
one("oldimg=OLD/prior['screenshot']['path'];need", "oldimg=OLD/prior['screenshot']['path'];need") if False else None
# R230 strict source gate remains. Only label exact current alternate host.
one("vc-r230-actual-native-sky-ibl-raster/1", "vc-r250-actual-native-sky-ibl-raster/1")
one("actual-r230-native-ibl-opening-1280x720.png", "actual-r250-native-ibl-opening-1280x720.png")
(D/'capture_once.py').write_text(s)
for name in ('webgl-actual-target-witness.js','webgl-actual-cubemap-use-witness.js','ibl-gate.js'):
 shutil.copyfile(B/name,D/name)
py_compile.compile(str(D/'capture_once.py'),doraise=True)
