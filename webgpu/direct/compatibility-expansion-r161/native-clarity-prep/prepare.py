import hashlib,pathlib,json
O=pathlib.Path(__file__).parent
B=O.parent/'vc-r143-four-chainmail-ridge-private-source'
C=O.parent/'vc-r160-integrated-product-slate-source-prep'
S=O.parent/'vc-r150-native-only-stage'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(B/'source-receipt.json')=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441'
assert sha(B/'actual-import-receipt.json')=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4'
f=C/'overlay/frontier_r51_spacing_view.gd';assert sha(f)=='5fd58d1314def46ca18467d950d2e752f6147fb3e2e9c5b2393fa045a76890e3'
s=f.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('const R126_SSAA_MAX_RENDER_PIXELS:=850000','''const R126_SSAA_MAX_RENDER_PIXELS:=850000
const R161NativeQuality=preload("res://frontier_r161_native_render_quality.gd")
var r161_high_requested:=true''')
sub('''	if not _r126_quality_enabled() or not SpacingScope.active_view(self) or r126_quality_manual:return
	var backing:=_r126_actual_canvas_backing()
	if backing==Vector2i.ZERO:return''','''	if not _r126_quality_enabled() or not SpacingScope.active_view(self):return
	var backing:=_r126_actual_canvas_backing()
	if backing==Vector2i.ZERO:return
	if R161NativeQuality.enabled():
		r126_quality_receipt=R161NativeQuality.apply(self,backing,r161_high_requested)
		return
	if r126_quality_manual:return''')
sub('''func toggle_realm_render_quality():
	var before:float=get_viewport().scaling_3d_scale''','''func toggle_realm_render_quality():
	if R161NativeQuality.enabled() and _r126_quality_enabled():
		if not SpacingScope.active_view(self) or not match_paused or not is_instance_valid(pause_ui) or not is_instance_valid(pause_ui.quality_button) or sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"]:return
		r161_high_requested=not r161_high_requested;r126_quality_manual=true
		_r126_apply_default_render_quality()
		return
	var before:float=get_viewport().scaling_3d_scale''')
sub('''r126_quality_manual=false;r126_quality_receipt.clear();realm_high_quality=false''','''r126_quality_manual=false;r161_high_requested=true;r126_quality_receipt.clear();realm_high_quality=false''')
(O/f.name).write_text(s)
# Current actual generated official Godot JS: prove exact resize and real
# pointer/touch ratio code exists; no editing generated official loader.
js=next(S.glob('*.js')); js=S/'frontier-r150-native-playable-private.js'; code=js.read_text()
for anchor in ['const noResize=GodotConfig.canvas_resize_policy===0','if(noResize){if(canvas.width!==width||canvas.height!==height){GodotDisplayScreen.desired_size=[canvas.width,canvas.height];GodotDisplayScreen._updateGL();return 1}','case 0:GodotDisplayScreen.desired_size=[canvas.width,canvas.height];break;','const rw=canvas.width/rect.width;const rh=canvas.height/rect.height;const x=(evt.clientX-rect.x)*rw;const y=(evt.clientY-rect.y)*rh;return[x,y]','const pos=GodotInput.computePosition(touch,rect)']:
 assert anchor in code,anchor
r=O.parent/'vc-r150-native-chainmail-ridge-browser-proof'
receipt={'schema':'vc-r161-native-adaptive-clarity-source-overlay/1','scope':'source-only, existing native GL Compatibility, current camera/gameplay/input authority unchanged. Actual existing R150 960x540 canvas/1.25 scale requested1200x675; no new runtime, raster or measured iPhone result. New actual canvas cap policy0 (official Godot generated loader already supports actual size update/input ratios), max backing1000000px/1440 each axis, max native internal requested1050000px/1440 each axis; adaptive native real supersampling1.40/1.30/1.25/1.15/1.05/1; explicit user manual standard/high respected within bound after resize; actual backing never faked. Existing old R126 unchanged when new flag absent. Native physics/camera/UI unchanged.', 'r160_base_receipt_sha256':sha(C/'receipt.json'),'r160_view_base_sha256':sha(f),'files':{x:sha(O/x) for x in ['frontier_r51_spacing_view.gd','frontier_r161_native_render_quality.gd','r161-canvas-budget.mjs']},'actual_existing_generated_godot_js_sha256':sha(js),'actual_existing_stage_receipt_sha256':sha(S/'stage-receipt.json'),'actual_r150_opening_png_sha256':sha(r/'actual-r150-opening-native-battlefield-960x540.png'),'actual_r150_receipt_sha256':sha(r/'receipt.json'),'web_boot_contract':'Ship exact r161-canvas-budget.mjs as manifest verified runtime file; static import; after exact manifest/config/source bytes checked, before Engine constructor/init, call mountNativeCanvasBudget(document.getElementById("canvas")); use new Engine({...cfg,canvasResizePolicy:0}), retain same official generated cfg and official JS/WASM bytes; native args include both --r126-native-quality-private and --r161-native-clarity-private. Keep all existing native-only/passive witness args. Dispose budget on boot catch. Native receipt under existing title.r126_native_render_quality key uses new schema vc-r161-native-adaptive-clarity/1, actual cap and requested resources; actual GPU target requires real existing GL witness. No absolute freshness or phone performance claims.'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(O/'source-overlay-receipt.json'),receipt['files'])
