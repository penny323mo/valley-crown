extends RefCounted
## R161 actual capped Web canvas + real GLES3 bilinear supersampling.
## No camera, input, project/renderer, viewport logical-size or GPU test mutation.
const ARG="--r161-native-clarity-private"
const INTERNAL_PIXELS=1050000
const INTERNAL_AXIS=1440
const BACKING_PIXELS=1000000
const BACKING_AXIS=1440
const MAX_SCALE=1.40
static func enabled()->bool:
 return OS.has_feature("web") and ARG in OS.get_cmdline_user_args()
static func _pixels(backing:Vector2i,s:float)->int:
 return ceili(backing.x*s)*ceili(backing.y*s)
static func _safe(backing:Vector2i,s:float)->bool:
 return _pixels(backing,s)<=INTERNAL_PIXELS and ceili(backing.x*s)<=INTERNAL_AXIS and ceili(backing.y*s)<=INTERNAL_AXIS
static func _size(backing:Vector2i,s:float)->Array:
 return [ceili(backing.x*s),ceili(backing.y*s)]
static func select(backing:Vector2i,high_requested:bool,stage_cap:float=MAX_SCALE)->float:
 # Fractional scales are actual native render-target allocation settings,
 # not screen sharpening. Tiered to prevent repeated tiny reallocations.
 if high_requested:
  for s:float in [1.40,1.30,1.25,1.15,1.05]:
   if s<=stage_cap and _safe(backing,s):return s
 if _safe(backing,1.0):return 1.0
 # Defensive native fallback if external canvas sizing is unexpectedly
 # over budget. No fake claim of backing cap. Never touch HUD/input size.
 for s:float in [.85,.70,.60,.50]:
  if _safe(backing,s):return s
 return 0.
static func read_canvas()->Dictionary:
 var raw:Variant=JavaScriptBridge.eval("(function(){var b=window.ValleyCrownR161CanvasBudget;return typeof b==='function'?JSON.stringify(b()):'';})()",true)
 if not raw is String or str(raw).is_empty():return {}
 var parsed:Variant=JSON.parse_string(str(raw))
 if not parsed is Dictionary:return {}
 return parsed
static func apply(v,backing:Vector2i,high_requested:bool,stage_cap:float=MAX_SCALE)->Dictionary:
 if backing==Vector2i.ZERO:return {"schema":"vc-r161-native-adaptive-clarity/1","reason":"actual_backing_unknown","actual_gpu_allocation_verified":false,"actual_raster_verified":false}
 var viewport:Viewport=v.get_viewport()
 var b:Dictionary=read_canvas()
 var observed:Array=b.get("actualCanvas",[])
 var cap:Dictionary=b.get("cap",{})
 var cfg_ok:bool=b.get("schema","")=="vc-r161-native-canvas-budget/1" and b.get("engineCanvasResizePolicy",-1)==0 and observed.size()==2 and int(observed[0])==backing.x and int(observed[1])==backing.y and int(cap.get("pixels",-1))==BACKING_PIXELS and int(cap.get("width",-1))==BACKING_AXIS and int(cap.get("height",-1))==BACKING_AXIS
 var canvas_ok:bool=cfg_ok and backing.x<=BACKING_AXIS and backing.y<=BACKING_AXIS and backing.x*backing.y<=BACKING_PIXELS
 # Only admit high tier with verified matching canvas budget. Standard
 # defensive bounded render fallback otherwise. Never pretend backing
 # or allocation is measured beyond actual properties.
 var selected:float=select(backing,high_requested and canvas_ok,stage_cap)
 if selected<=0.:return {"schema":"vc-r161-native-adaptive-clarity/1","reason":"actual_backing_exceeds_defensive_supported_scale","actual_canvas_backing":[backing.x,backing.y],"actual_canvas_budget_admitted":false,"actual_gpu_allocation_verified":false,"actual_raster_verified":false}
 viewport.scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
 if not is_equal_approx(viewport.scaling_3d_scale,selected):viewport.scaling_3d_scale=selected
 # UI shows effective render mode, not an aspirational high-quality claim.
 v.realm_high_quality=selected>1.0001
 if is_instance_valid(v.pause_ui):
  v.pause_ui.show_quality(v.realm_high_quality)
  if is_instance_valid(v.pause_ui.quality_button):
   v.pause_ui.quality_button.text="畫質：高清平滑（較耗電）" if v.realm_high_quality else ("畫質：標準（高清準備中）" if high_requested and canvas_ok and stage_cap<MAX_SCALE else ("畫質：清晰（已達上限）" if high_requested and canvas_ok else "畫質：標準"))
 return {"schema":"vc-r161-native-adaptive-clarity/1","actual_canvas_backing":[backing.x,backing.y],"actual_canvas_budget_admitted":canvas_ok,"actual_canvas_budget_readback":b if cfg_ok else {},"actual_high_quality_requested":high_requested,"auto_budget_pixels":INTERNAL_PIXELS,"auto_budget_axis":INTERNAL_AXIS,"candidate_scale":MAX_SCALE,"startup_stage_cap":stage_cap,"auto_selected_scale":selected,"actual_scale_property":viewport.scaling_3d_scale,"actual_mode_property":int(viewport.scaling_3d_mode),"requested_internal_pixel_dimensions":_size(backing,selected),"requested_internal_pixels":_pixels(backing,selected),"native_input_projection_changed":false,"actual_gpu_allocation_verified":false,"actual_raster_verified":false,"physical_phone_verified":false,"reason":"" if canvas_ok else "native_canvas_budget_not_admitted_standard_fallback"}
