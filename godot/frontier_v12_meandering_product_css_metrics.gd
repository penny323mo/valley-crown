extends RefCounted
## Regional Product V3 web UI measurement only. Actual pointer events,
## viewport screen transform, render resolution, model and saves are untouched.
## Native and all other routes receive exactly their previous logical→window scale.
const PRODUCT="res://frontier_v12_meandering_product_landscape_view.gd"
const KEYS=["bw","bh","x","y","w","h","vw","vh","dpr"]
const DOM_SAMPLE="""(function(){const c=document.getElementById('canvas');if(!c||c.tagName!=='CANVAS')return null;const r=c.getBoundingClientRect();return JSON.stringify({bw:c.width,bh:c.height,x:r.left,y:r.top,w:r.width,h:r.height,vw:window.innerWidth,vh:window.innerHeight,dpr:window.devicePixelRatio});})()"""
static func finite_number(x:Variant)->bool:
	return (x is float or x is int) and is_finite(float(x))
static func fail(why:String)->Dictionary:return {"ok":false,"why":why,"mode":"web-css-pending"}
static func validate_sample(stretch:Vector2,bounds:Rect2,window_pixels:Vector2i,text:Variant)->Dictionary:
	# Pure seam for independent headless mathematical contract. DOM metrics
	# are never persisted or accepted from save data; live code calls for_view.
	if not stretch.is_finite() or stretch.x<=0. or stretch.y<=0. or not bounds.has_area() or not bounds.position.is_finite() or not bounds.size.is_finite():return fail("invalid_viewport")
	if window_pixels.x<=0 or window_pixels.y<=0 or window_pixels.x>32768 or window_pixels.y>32768:return fail("invalid_window")
	if not text is String or text.is_empty() or text.length()>1024:return fail("missing_dom_sample")
	var j:Variant=JSON.parse_string(text)
	if not j is Dictionary or j.size()!=KEYS.size():return fail("bad_dom_shape")
	for key:String in KEYS:
		if not j.has(key) or not finite_number(j[key]):return fail("bad_dom_number")
	if not (floorf(j.bw)==j.bw and floorf(j.bh)==j.bh) or j.bw<1. or j.bh<1. or j.bw>32768. or j.bh>32768.:return fail("bad_backing_size")
	var backing:=Vector2i(int(j.bw),int(j.bh))
	if backing!=window_pixels:return fail("backing_resize_not_committed")
	# canvas_items + expand actual visible logical rectangle should map
	# into the measured backing dimensions, allowing normal rounding only.
	var projected:Vector2=bounds.size*stretch
	if absf(projected.x-backing.x)>3. or absf(projected.y-backing.y)>3.:return fail("viewport_resize_not_committed")
	var css:=Vector2(float(j.w),float(j.h));var outer:=Vector2(float(j.vw),float(j.vh));var at:=Vector2(float(j.x),float(j.y))
	if css.x<1. or css.y<1. or css.x>16384. or css.y>16384. or outer.x<1. or outer.y<1. or outer.x>16384. or outer.y>16384.:return fail("bad_css_size")
	# Current exact public v5 loader sets html/body/canvas 100%, no border
	# or margin. Reject a clipped or rotated/transformed unexpected host.
	if absf(at.x)>2. or absf(at.y)>2. or absf(css.x-outer.x)>2. or absf(css.y-outer.y)>2.:return fail("not_full_canvas")
	if j.dpr<.125 or j.dpr>16.:return fail("bad_dpr_diagnostic")
	var ratio:Vector2=css/Vector2(backing)
	# Explicit bounded range: never silently clamp invalid metrics to a
	# plausible hit target. DPR is diagnostic only, not a divisor.
	if not ratio.is_finite() or ratio.x<.125 or ratio.y<.125 or ratio.x>4. or ratio.y>4.:return fail("css_ratio_out_of_range")
	var effective:Vector2=stretch*ratio
	if not effective.is_finite() or effective.x<=0. or effective.y<=0.:return fail("bad_effective_scale")
	return {"ok":true,"mode":"web-css","scale":effective,"backing_scale":stretch,"backing":backing,"css":css,"ratio":ratio,"dpr":float(j.dpr),"logical_bounds":bounds,"signature":[backing,css,bounds,stretch,float(j.dpr)]}
static func for_view(v:Node)->Dictionary:
	if not is_instance_valid(v) or not v.is_inside_tree() or v.get_viewport()==null:return fail("view_not_mounted")
	var vp:Viewport=v.get_viewport();var stretch:Vector2=vp.get_stretch_transform().get_scale().abs()
	if not OS.has_feature("web") or v.get_script()==null or v.get_script().resource_path!=PRODUCT or not v.has_method("_lab_scope") or not v._lab_scope() or v.staff_overview or v.title_active:
		return {"ok":true,"mode":"legacy-native","scale":stretch,"backing_scale":stretch,"signature":[vp.get_visible_rect(),stretch]}
	# Godot root Window.size is the render backing viewport size, not
	# window.innerWidth. DOM sample is read synchronously; no global bridge
	# variable, browser observer, CSS mutation, callbacks or hidden input.
	var text:Variant=JavaScriptBridge.eval(DOM_SAMPLE,true)
	var window:=v.get_window()
	if not is_instance_valid(window):return fail("window_not_mounted")
	return validate_sample(stretch,vp.get_visible_rect(),window.size,text)
