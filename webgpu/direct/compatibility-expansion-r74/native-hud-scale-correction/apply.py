from pathlib import Path
import hashlib,json,sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspace/scratch/539b1a9434de/vc-r72-four-native-product-source/project')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
pins={'frontier_r51_spacing_view.gd':'a12883640b4aad10711c40795f9c92912ed7bd18b5729a6deb826e62f37ab58a','frontier_r70_native_battle_hud_layout.gd':'5500c27743358bf5bd6de42e934792b316744eeb3962a5673b1d6ac495d8ca6b','frontier_r69_startup_transition_bridge.gd':'c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92','frontier_r70_native_four_hd.gd':'982088d05a5aeb90441e037b89f47f4d6a70a70a2bda9978133a1fdf10f4f088','frontier_r67_native_immersive_title.gd':'73e8a194b7da9541a6ecebe3420fb85fc5e7dc9111ce62dd2ca3c8fa8cd88e23','frontier_team_view.gd':'e85ca39cdc6df323a5f4a3184d7b2bac2fa8c144a3963d49fa8a28b201220046'}
for f,h in pins.items():assert sha(base/f)==h,(f,'exact held R72 source mismatch')
p=base/'frontier_r70_native_battle_hud_layout.gd'
s=p.read_text()
s=s.replace('var cached_css_scale:=1.','''# Layout reference is deliberately not a CSS measurement when headless or
# when physical window/canvas metrics cannot actually be read.
var cached_css_scale:=1.
var cached_css_measured:=false
var cached_scale_source:="native_logical_reference"
var cached_device_size:=Vector2.ZERO
var cached_css_viewport:=Vector2.ZERO
var viewport_signal:Viewport
var top_geometry_hold:=false
var touch_reference_hold:=false
var nav_row:BoxContainer
''',1)
s=s.replace('nav=d\n\thome=hb','nav=d\n\tnav_row=hb.get_parent() as BoxContainer\n\thome=hb',1)
s=s.replace('if l==null or c==null or hb==null or mb==null or pb==null or c.get_parent()!=l or v.resource_values.size()!=3:return false','if l==null or c==null or hb==null or mb==null or pb==null or c.get_parent()!=l or v.resource_values.size()!=3:return false\n\tif not hb.get_parent() is BoxContainer or hb.get_parent()!=mb.get_parent():return false',1)
s=s.replace('root.resized.connect(_invalidate,CONNECT_DEFERRED)','''root.resized.connect(_invalidate,CONNECT_DEFERRED)
	viewport_signal=root.get_viewport()
	viewport_signal.size_changed.connect(_invalidate,CONNECT_DEFERRED)
	root.tree_exiting.connect(_detach_viewport_signal,CONNECT_ONE_SHOT)''',1)
a=s.index('func _safe(v)->Rect2:'); b=s.index('\nfunc _button_touch(',a)
old=s[a:b]
js=old[old.index('JavaScriptBridge.eval('):old.index('\n\t\tif raw is String:')]
new='''func _detach_viewport_signal():
	if is_instance_valid(viewport_signal) and viewport_signal.size_changed.is_connected(_invalidate):
		viewport_signal.size_changed.disconnect(_invalidate)

func _valid_measurement(p:Vector2)->bool:
	return p.is_finite() and p.x>0. and p.y>0.

func _safe(v)->Rect2:
	var device_size:=Vector2.ZERO
	if DisplayServer.get_name()!="headless" and is_instance_valid(root.get_window()):device_size=Vector2(root.get_window().size)
	if not safe_dirty and root.size==cached_size and device_size==cached_device_size:return cached_safe
	cached_size=root.size
	cached_device_size=device_size
	cached_css_scale=1.
	cached_css_measured=false
	cached_scale_source="native_logical_reference_headless" if DisplayServer.get_name()=="headless" else "native_logical_reference_invalid_window"
	cached_css_viewport=Vector2.ZERO
	# Never interpret a headless stretch transform (actual R72 value 0.1)
	# as physical CSS scale, and never apply two 80px insets to that viewport.
	# The native/invalid-measurement reference is a logical 1.0, not a device
	# claim; all safe bounds are intersected with the actual viewport/root.
	var bounds:Rect2=v.get_viewport().get_visible_rect()
	var actual_root:=root.get_global_rect()
	if actual_root.has_area() and actual_root.intersects(bounds):bounds=bounds.intersection(actual_root)
	var safe:=bounds
	if DisplayServer.get_name()!="headless" and not OS.has_feature("web") and _valid_measurement(device_size) and device_size.x>=44. and device_size.y>=44. and _valid_measurement(bounds.size):
		var measured:=minf(device_size.x/root.size.x,device_size.y/root.size.y)
		if is_finite(measured) and measured>0.:
			cached_css_scale=measured
			cached_scale_source="native_window_pixels"
			if OS.get_name() in ["iOS","Android"]:
				var native:=DisplayServer.get_display_safe_area()
				var inv:Transform2D=v.get_viewport().get_screen_transform().affine_inverse()
				var a:=inv*Vector2(native.position)
				var z:=inv*Vector2(native.end)
				var native_safe:=Rect2(a,z-a)
				if native_safe.has_area() and native_safe.intersects(safe):safe=safe.intersection(native_safe)
	# Actual Web CSS measurement takes precedence over native window scaling.
	# Read only canvas bounds and env insets on resize; no match or storage.
	if OS.has_feature("web") and DisplayServer.get_name()!="headless":
		cached_scale_source="web_logical_reference_invalid_canvas"
		var raw='''+js+'''
		if raw is String:
			var values=JSON.parse_string(raw)
			if values is Array and values.size()==6 and values.all(func(x):return (typeof(x) in [TYPE_INT,TYPE_FLOAT]) and is_finite(float(x)) and float(x)>=0.) and float(values[0])>0. and float(values[1])>0. and _valid_measurement(root.size):
				var rx:=root.size.x/float(values[0])
				var ry:=root.size.y/float(values[1])
				var actual_scale:=1./maxf(rx,ry)
				var l:=float(values[5])*rx
				var t:=float(values[2])*ry
				var r:=float(values[3])*rx
				var b:=float(values[4])*ry
				var css:=Rect2(actual_root.position+Vector2(l,t),Vector2(root.size.x-l-r,root.size.y-t-b))
				if is_finite(actual_scale) and actual_scale>0. and css.has_area() and safe.intersects(css):
					cached_css_scale=actual_scale
					cached_css_measured=true
					cached_scale_source="actual_web_canvas_css"
					cached_css_viewport=Vector2(float(values[0]),float(values[1]))
					safe=safe.intersection(css)
	# Reference margin is explicit logical units; measured Web/native margins
	# use scale but are bounded to the *actual* remaining safe rectangle.
	var inset:=14. if cached_scale_source.begins_with("native_logical_reference") or cached_scale_source=="web_logical_reference_invalid_canvas" else 6.+8./cached_css_scale
	inset=minf(inset,minf(safe.size.x,safe.size.y)*.075)
	cached_safe=safe.grow(-inset) if safe.size.x>inset*2. and safe.size.y>inset*2. else safe
	safe_dirty=false
	return cached_safe
'''
s=s[:a]+new+s[b:]
# Logical target only with measured physical scale; never claim invalid headless measurement.
s=s.replace('var target:=ceilf(maxf(54.,44./cached_css_scale))','''var desired_target:=ceilf(maxf(54.,44./cached_css_scale))
	# A physically impossibly small viewport is a real HOLD, not a silently
	# reduced touch-target claim or a negative/off-screen control rect.
	touch_reference_hold=desired_target>minf(safe.size.x,safe.size.y)
	var target:=minf(desired_target,floorf(minf(safe.size.x,safe.size.y)))''',1)
# Reflow header using measured button minimums, vertical nav if even two
# actual controls in a single row exceed available width. Keep real parent and signals.
a=s.index('func _top_layout(safe:Rect2)->float:');b=s.index('\nfunc _grid_minimum',a)
s=s[:a]+'''func _top_layout(safe:Rect2)->float:
	var hm:=_minimum(header)
	var sm:=_minimum(status_dock)
	var home_min:=_minimum(home)
	var menu_min:=_minimum(menu)
	var pm:=_minimum(pause)
	var nav_skin:Vector2=nav.get_theme_stylebox("panel").get_minimum_size()
	var nav_gap:=float(nav_row.get_theme_constant("separation"))
	var vertical_nav:=home_min.x+menu_min.x+nav_gap+nav_skin.x>safe.size.x
	if nav_row.vertical!=vertical_nav:nav_row.vertical=vertical_nav
	var nm:=Vector2(maxf(home_min.x,menu_min.x),home_min.y+menu_min.y+nav_gap)+nav_skin if vertical_nav else Vector2(home_min.x+menu_min.x+nav_gap,maxf(home_min.y,menu_min.y))+nav_skin
	nm=nm.ceil()
	top_geometry_hold=maxf(maxf(hm.x,sm.x),maxf(nm.x,pm.x))>safe.size.x
	var right_w:=nm.x+GAP+pm.x
	var right_h:=maxf(nm.y,pm.y)
	var left_w:=hm.x
	var left_h:=hm.y
	var y:=safe.position.y
	_place(header,Rect2(Vector2(safe.position.x,y),hm))
	# Real extremely narrow Web safe width: separate Pause below nav; never
	# position the nav at a negative x, never hide either command.
	if right_w>safe.size.x:
		var ny:=y+left_h+GAP
		var right_x:=maxf(safe.position.x,safe.end.x-nm.x)
		_place(nav,Rect2(Vector2(right_x,ny),nm))
		var py:=ny+nm.y+GAP
		_place(pause,Rect2(Vector2(maxf(safe.position.x,safe.end.x-pm.x),py),pm))
		var sy:=py+pm.y+GAP
		_place(status_dock,Rect2(Vector2(safe.position.x,sy),sm))
		return sy+sm.y
	var right_x:=safe.end.x-right_w
	var same_right:=left_w+GAP+right_w<=safe.size.x
	var ry:=y if same_right else y+left_h+GAP
	_place(nav,Rect2(Vector2(right_x,ry),nm))
	_place(pause,Rect2(Vector2(safe.end.x-pm.x,ry),pm))
	var status_x:=safe.position.x+left_w+GAP
	if same_right and status_x+sm.x+GAP<=right_x:
		_place(status_dock,Rect2(Vector2(status_x,y),sm))
		return y+maxf(maxf(left_h,right_h),sm.y)
	if not same_right and safe.position.x+sm.x+GAP<=right_x:
		_place(status_dock,Rect2(Vector2(safe.position.x,ry),sm))
		return ry+maxf(right_h,sm.y)
	var sy:=maxf(y+left_h,ry+right_h)+GAP
	_place(status_dock,Rect2(Vector2(safe.position.x,sy),sm))
	return sy+sm.y
'''+s[b:]
# Extreme width: map and expand can stack with actual button rect outside map; still no change transform or signal.
s=s.replace('var dock_w:=map_size.x+GAP+expand_size.x\n\tvar dock_h:=maxf(map_size.y,expand_size.y)','''var vertical_dock:=map_size.x+GAP+expand_size.x>safe.size.x
	var dock_w:=maxf(map_size.x,expand_size.x) if vertical_dock else map_size.x+GAP+expand_size.x
	var dock_h:=map_size.y+GAP+expand_size.y if vertical_dock else maxf(map_size.y,expand_size.y)''',1)
s=s.replace('var expand_r:=Rect2(Vector2(mx+map_size.x+GAP,my+dock_h-expand_size.y),expand_size)','var expand_r:=Rect2(Vector2(mx,my),expand_size) if vertical_dock else Rect2(Vector2(mx+map_size.x+GAP,my+dock_h-expand_size.y),expand_size)',1)
s=s.replace('"width_ok":ds.x<=safe.size.x and fs.x<=safe.size.x','"width_ok":ds.x<=safe.size.x and fs.x<=safe.size.x and dock_w<=safe.size.x',1)
s=s.replace('var map_dock_width:=map_size.x+GAP+expand_size.x','var map_dock_width:=maxf(map_size.x,expand_size.x) if map_size.x+GAP+expand_size.x>safe.size.x else map_size.x+GAP+expand_size.x',1)
s=s.replace('root.set_meta("r70_hud_geometry_hold",not plan.width_ok or float(plan.clear_y)<top_bottom+GAP)','''root.set_meta("r70_hud_geometry_hold",top_geometry_hold or touch_reference_hold or not plan.width_ok or float(plan.clear_y)<top_bottom+GAP)
	root.set_meta("r74_layout_scale_source",cached_scale_source)
	root.set_meta("r74_layout_css_measured",cached_css_measured)
	root.set_meta("r74_layout_scale",cached_css_scale)
	root.set_meta("r74_touch_target_logical",touch_min)''',1)
(out/p.name).write_text(s)
# Diagnostic-only change: preserve actual R72 receipt schema and all actual
# rect/identity predicates, explicitly distinguish CSS vs reference scale.
p=base/'frontier_r51_spacing_view.gd';s=p.read_text()
marker='"actual_css_scale":float(h.cached_css_scale),"actual_controls":rows'
assert s.count(marker)==1
s=s.replace(marker,'"actual_css_scale":float(h.cached_css_scale) if h.cached_css_measured else null,"actual_css_scale_measured":h.cached_css_measured,"actual_layout_scale":float(h.cached_css_scale),"actual_layout_scale_source":h.cached_scale_source,"actual_web_css_viewport":[h.cached_css_viewport.x,h.cached_css_viewport.y] if h.cached_css_measured else [],"actual_touch_min_logical":h.touch_min,"actual_touch_reference_hold":h.touch_reference_hold,"actual_controls":rows',1)
(out/p.name).write_text(s)
assert s.replace('"actual_css_scale":float(h.cached_css_scale) if h.cached_css_measured else null,"actual_css_scale_measured":h.cached_css_measured,"actual_layout_scale":float(h.cached_css_scale),"actual_layout_scale_source":h.cached_scale_source,"actual_web_css_viewport":[h.cached_css_viewport.x,h.cached_css_viewport.y] if h.cached_css_measured else [],"actual_touch_min_logical":h.touch_min,"actual_touch_reference_hold":h.touch_reference_hold,"actual_controls":rows',marker,1)==p.read_text()
receipt={'schema':'vc-r74-native-hud-scale-correction-source/1','inputs':{f:{'sha256':h,'bytes':(base/f).stat().st_size} for f,h in pins.items()},'outputs':{f:{'sha256':sha(out/f),'bytes':(out/f).stat().st_size} for f in [p.name,'frontier_r70_native_battle_hud_layout.gd']},'held_r72_native_log_sha256':'9cccb0818fbf5ab4f3f5365568cb4b15de259a31e6a6541d5ce7962a4a552f06','held_actual_css_scale':0.1,'held_actual_safe':[126,126,708,708],'held_home_width':440,'headless_reference_scale':1.0,'headless_claim_css_measurement':False,'old_native_hud_rect_and_identity_predicates_unchanged':True,'browser':False,'native_game_runtime':False,'export':False,'push':False,'deployment':False}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt['outputs']))
