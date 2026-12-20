extends Node
# Dedicated external fixture. Never import as the production entry point.
const SOURCE="8b2e07a43baf3fdefbfb15bb63b06b5a0a109d93"
const FRAME=Vector2i(844,390)
const ORD=["off1","aa1","aa2","off2"]
const WARM=34
const N=84
const BARRACKS=Vector3(-8,0,2.4)
const COTTAGE=Vector3(-5,0,4)
var study:Dictionary={}
var realm:Node
var state:Dictionary={}

func _ready():call_deferred("run")

func fail(message:String):
	printerr(message)
	if OS.has_feature("web"):
		JavaScriptBridge.eval("window.__vcMsaa={phase:'error',reason:"+JSON.stringify(message)+"}",true)
	else:get_tree().quit(1)

func expose(data:Dictionary):
	JavaScriptBridge.eval("window.__vcMsaa="+JSON.stringify(data),true)

func f2(v:Vector2)->Array:
	return [snappedf(v.x,0.0001),snappedf(v.y,0.0001)]
func f3(v:Vector3)->Array:
	return [snappedf(v.x,0.0001),snappedf(v.y,0.0001),snappedf(v.z,0.0001)]

func plot(kind:String,p:Vector3)->bool:
	realm.arm_building(kind)
	if not realm.placement or not realm.clear_plot(p):return false
	realm.place(p)
	return realm.building_jobs.any(func(job):return job.team==0 and job.kind==kind and job.position==p)

func stable_state()->Dictionary:
	return {"source":SOURCE,"camera_pos":f3(realm.camera.global_position),
		"camera_rotation":f3(realm.camera.rotation),"camera_size":realm.camera.size,
		"clock":snappedf(realm.m.now,0.001),"bank":realm.m.sides[0].bank.duplicate(),
		"troops":realm.m.troops.map(func(u):return [u.kind,u.team,f2(u.pos),f2(u.goal)]),
		"workers":realm.labor.units.map(func(u):return [u.team,f2(u.pos),u.carry]),
		"plots":realm.cottages.map(f3),"selected":realm.selected.duplicate(),
		"placement":realm.placement,"sight":Array(realm.scout.cells).hash()}

func prepare()->bool:
	realm=load("res://realm.tscn").instantiate()
	add_child(realm)
	realm.set_process(false)
	realm.begin("wardens")
	realm.m.ai_enabled=false
	realm.pan=Vector2(-6.7,0.5)
	realm.zoom=11.3;realm.camera.size=realm.zoom;realm.frame_camera()
	realm.to_workers([1,4,0])
	if not plot("barracks",BARRACKS):return false
	for i in 900:realm.m.step(0.05);realm.economy_tick(0.05)
	if not plot("cottage",COTTAGE):return false
	for i in 300:realm.m.step(0.05);realm.economy_tick(0.05)
	realm.scan_front(0.0,true)
	realm.draw_labor();realm.draw_units()
	realm.refresh_hud()
	# Freeze the scene and character animations without pausing the renderer
	# or the fixture driver. Ambient TIME shader pixels are outside the ROI.
	realm.process_mode=Node.PROCESS_MODE_DISABLED
	return true

func after_frames(count:int)->void:
	for i in count:await RenderingServer.frame_post_draw

func native_capture(phase:String,out:String)->bool:
	var target:=out.path_join(phase+".png")
	var code:="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
	return OS.execute("/usr/bin/python3",["-c",code,target])==0

func native_save(out:String)->bool:
	var f:=FileAccess.open(out.path_join("timings.json"),FileAccess.WRITE)
	if f==null:return false
	f.store_string(JSON.stringify(study,"  ")+"\n")
	f.close()
	return true

func run():
	var web:=OS.has_feature("web")
	var native:=DisplayServer.get_name()!="headless"
	var out:=OS.get_environment("VC_MSAA_OUT")
	if not web and OS.get_environment("VC_MSAA_SOURCE")!=SOURCE:fail("Use exact pinned 8b2e source");return
	if not web and not out.is_absolute_path():fail("Set absolute VC_MSAA_OUT scratch dir");return
	if not web and native:
		get_tree().root.size=FRAME
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	OS.low_processor_usage_mode=false
	if not prepare():fail("Deterministic construction fixture failed");return
	await get_tree().process_frame
	state=stable_state()
	study={"adapter":RenderingServer.get_video_adapter_name(),"api":RenderingServer.get_video_adapter_api_version(),
		"version":Engine.get_version_info().string,"state":state,"native":not web,"renderer":"gl_compatibility",
		"visible_size":f2(get_viewport().get_visible_rect().size),"physical_win":f2(Vector2(get_tree().root.size)),"rounds":{}}
	# Headless checks fixture state only. They are not benchmarking evidence.
	if not native and not web:
		study["headless"]=true
		if not native_save(out):fail("Headless state not written");return
		get_tree().quit()
		return

	# Warm both framebuffer paths before recording any sample. ABBA reduces
	# fixed-order bias; all four passes share one identical resident scene.
	for mode in [Viewport.MSAA_DISABLED,Viewport.MSAA_2X]:
		get_viewport().msaa_3d=mode
		await after_frames(WARM)

	for phase in ORD:
		var mode=Viewport.MSAA_2X if phase.begins_with("aa") else Viewport.MSAA_DISABLED
		if web:
			JavaScriptBridge.eval("window.__vcMsaaPhase="+JSON.stringify(phase),true)
		get_viewport().msaa_3d=mode
		if get_viewport().msaa_3d!=mode:fail("Viewport rejected requested 3D AA setting");return
		await after_frames(WARM)
		if state!=stable_state():fail("A/B world or camera changed");return
		var timestamps:PackedInt64Array=[]
		for i in N+1:
			await RenderingServer.frame_post_draw
			timestamps.append(Time.get_ticks_usec())
		var ms:Array=[]
		for i in range(1,timestamps.size()):ms.append(float(timestamps[i]-timestamps[i-1])/1000.0)
		study.rounds[phase]={"requested_mode":int(mode),"ms":ms}
		if web:
			JavaScriptBridge.eval("window.__vcMsaaAck=''",true)
			expose({"phase":phase,"status":"capture-ready","study":study})
			var ready_tick:=Time.get_ticks_msec()
			while str(JavaScriptBridge.eval("window.__vcMsaaAck",true))!=phase:
				if Time.get_ticks_msec()-ready_tick>60000:fail("Playwright capture acknowledgement missing");return
				await after_frames(1)
		elif not native_capture(phase,out):fail("Actual X11 fullscreen capture failed");return
	if state!=stable_state():fail("Fixture changed during capture");return
	if web:
		expose({"phase":"done","status":"complete","study":study})
	else:
		if not native_save(out):fail("Actual timing data not written");return
		get_tree().quit()
