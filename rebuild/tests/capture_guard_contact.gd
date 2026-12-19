extends SceneTree
## Live Wardens troop. Exact game camera for the normal sequence; separate
## labelled, shield-following rear-oblique camera only for the detail sequence.
## Xvfb 844×390 fullscreen, Python Pillow. Output: VC_GUARD_OUT existing folder.
const G=preload("res://frontier_guard.gd")
const SIZE=Vector2i(844,390)
const SAMPLES=[
	["idle",0.17],["idle",0.65],
	["walk",0.15],["walk",0.61],
	["attack",0.24],["attack",0.52],
]

func _initialize():
	call_deferred("capture")

func fail(why:String):
	printerr(why)
	quit(1)

func vec(v:Vector3)->Array:
	return [snappedf(v.x,0.00001),snappedf(v.y,0.00001),snappedf(v.z,0.00001)]

func actual_grip(mesh:ArrayMesh)->AABB:
	# Locate the rectangular wooden inner handle, not its attachment origin
	# or the much larger shield body. All eight real mesh corners must exist.
	var nominal=AABB(G.GRIP_CENTER-G.GRIP_SIZE/2.0,G.GRIP_SIZE)
	var verts:PackedVector3Array=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for i in 8:
		var vertex=nominal.get_endpoint(i)
		var present=false
		for v in verts:
			if v.distance_to(vertex)<0.00005:present=true;break
		if not present:return AABB()
	return nominal

func skin_probe(model:MeshInstance3D,skeleton:Skeleton3D,shield:MeshInstance3D,grip:AABB)->Dictionary:
	var inv=shield.global_transform.affine_inverse()
	var arrays=model.mesh.surface_get_arrays(0)
	var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var bind_indices:PackedInt32Array=arrays[Mesh.ARRAY_BONES]
	var weights:PackedFloat32Array=arrays[Mesh.ARRAY_WEIGHTS]
	if weights.size()!=vertices.size()*4 or bind_indices.size()!=weights.size():return {}
	var transforms:Array[Transform3D]=[]
	var hand_bind=-1
	for i in model.skin.get_bind_count():
		var name=model.skin.get_bind_name(i)
		var bone=skeleton.find_bone(name)
		if bone<0:return {}
		transforms.append(inv*skeleton.global_transform*skeleton.get_bone_global_pose(bone)*model.skin.get_bind_pose(i))
		if name=="hand_l":hand_bind=i
	if hand_bind<0:return {}
	var nearest=INF
	var enclosed=0
	var covered=0
	var thumb_side=false
	var fingers_side=false
	var minx=INF
	var maxx=-INF
	for i in vertices.size():
		var hand_weight=0.0
		for j in 4:
			if bind_indices[i*4+j]==hand_bind:hand_weight+=weights[i*4+j]
		if hand_weight<0.72:continue
		var local=Vector3.ZERO
		for j in 4:
			var q=i*4+j
			var w=weights[q]
			if w>0.00001:local+=(transforms[bind_indices[q]]*vertices[i])*w
		var clamped=local.clamp(grip.position,grip.end)
		nearest=minf(nearest,local.distance_to(clamped))
		if grip.has_point(local):enclosed+=1
		if local.distance_to(clamped)<0.010:
			covered+=1
			minx=minf(minx,local.x)
			maxx=maxf(maxx,local.x)
			if local.z>G.GRIP_CENTER.z:thumb_side=true
			else:fingers_side=true
	return {"closest_m":snappedf(nearest,0.00001),"in_prism":enclosed,"within_10mm":covered,
		"along_handle_m":snappedf(maxx-minx,0.00001),"both_depth_sides":thumb_side and fingers_side}

func rear_camera(focus:Vector3,basis:Basis)->Vector3:
	# In animated attacks the prop can become almost horizontal. Orbit choice
	# is constrained to stay above ground while remaining genuinely rear-facing.
	var best=Vector3.INF
	var score=-INF
	for i in 32:
		var azimuth=TAU*float(i)/32.0
		for y in [-0.42,-0.29,-0.17,0.00,0.17,0.29,0.39]:
			var offset=Vector3(cos(azimuth)*0.72,y,sin(azimuth)*0.72)
			var pos=focus+offset
			if pos.y<0.16:continue
			var side=basis.inverse()*offset.normalized()
			if side.z> -0.30:continue
			# Prefer the outer shoulder side, with enough angle to reveal the
			# inner plate and glove instead of examining the edge-on profile.
			var quality=side.x*0.47+(-side.z)*0.54-absf(y-0.12)*0.26
			if quality>score:
				best=pos
				score=quality
	return best

func screenshot(path:String)->bool:
	if DisplayServer.get_name()=="headless":return true
	await process_frame
	await RenderingServer.frame_post_draw
	await process_frame
	await RenderingServer.frame_post_draw
	if root.size!=SIZE:return false
	var command="from PIL import ImageGrab; import os,sys; im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']); assert im.size==(844,390), im.size; im.save(sys.argv[1])"
	var output:Array=[]
	if OS.execute("/usr/bin/python3",["-c",command,path],output,true)!=0:
		printerr("Native display grab error: ",output)
		return false
	return true

func capture():
	var out=OS.get_environment("VC_GUARD_OUT")
	if out.is_empty():
		fail("VC_GUARD_OUT must name an existing folder");return
	root.size=SIZE
	for i in 3:await process_frame
	var realm=load("res://realm.tscn").instantiate()
	root.add_child(realm)
	realm.set_process(false)
	realm.begin("wardens")
	realm.m.ai_enabled=false
	var troop=realm.m.troops[0]
	realm.selected=[troop.id]
	realm.scan_front(0.0,true)
	realm.draw_units()
	realm.draw_labor()
	realm.refresh_hud()
	var view=realm.unit_views.get(troop.id)
	if view==null or not view.visible:
		fail("Opening Guard not visible");return
	var attach=view.find_child("WardensHeaterShield",true,false) as BoneAttachment3D
	if attach==null:
		fail("Exact candidate shield is missing");return
	var shield=attach.get_child(0) as MeshInstance3D
	var skeleton=attach.get_parent() as Skeleton3D
	var body:MeshInstance3D
	for child in skeleton.find_children("*","MeshInstance3D",true,false):
		if child.skin!=null:body=child;break
	if body==null:
		fail("Exact imported rig is missing");return
	var grip=actual_grip(shield.mesh)
	if not grip.has_volume():
		fail("Could not resolve actual generated handle corners");return
	var anim=view.get_meta("rig_anim") as AnimationPlayer
	var normal_transform=realm.camera.global_transform
	var normal_zoom=realm.camera.size
	var records:Array=[]
	for i in SAMPLES.size():
		var clip:String=SAMPLES[i][0]
		if not anim.has_animation(clip):
			fail("Missing live animation "+clip);return
		var t=anim.get_animation(clip).length*float(SAMPLES[i][1])
		anim.play(clip)
		anim.seek(t,true)
		anim.pause()
		for j in 2:await process_frame
		skeleton.force_update_all_bone_transforms()
		var test=skin_probe(body,skeleton,shield,grip)
		if test.is_empty() or test.closest_m>0.004 or test.in_prism<2 or test.within_10mm<7 or test.along_handle_m<0.055 or not test.both_depth_sides:
			fail("No palm contact in clip "+clip+" phase "+str(t)+": "+str(test));return
		realm.camera.global_transform=normal_transform
		realm.camera.size=normal_zoom
		var suffix="%02d-%s.png"%[i+1,clip]
		if not await screenshot(out.path_join("normal-"+suffix)):
			fail("Could not capture the actual normal game framebuffer");return
		# Separate detail camera: behind the shield face (-Z in grip space),
		# looking in from the shield arm's unobstructed outer, upper quarter.
		var focus=shield.to_global(G.GRIP_CENTER+Vector3(0.007,0.018,0))
		var basis=shield.global_basis.orthonormalized()
		var position=rear_camera(focus,basis)
		if not position.is_finite():
			fail("No true rear angle above ground in "+clip);return
		var rear_dot=(position-focus).normalized().dot(basis.z)
		realm.camera.global_position=position
		realm.camera.look_at(focus,Vector3.UP)
		realm.camera.size=0.78
		if not await screenshot(out.path_join("detail-rear-"+suffix)):
			fail("Could not capture the actual rear detail framebuffer");return
		records.append({"clip":clip,"time_s":snappedf(t,0.0001),"body_pos":vec(view.global_position),
			"grip_world":vec(shield.to_global(G.GRIP_CENTER)),"detail_camera":vec(position),"detail_rear_dot":snappedf(rear_dot,0.0001),"actual_skinned_hand_vs_modelled_grip":test})
	var evidence={"scenario":"staged Wardens opening with real idle/walk/attack clip poses; no human playthrough",
		"frame_px":[SIZE.x,SIZE.y],"normal_zoom":normal_zoom,"detail_zoom":0.78,
		"frames_written":DisplayServer.get_name()!="headless","samples":records}
	var result=FileAccess.open(out.path_join("grip-sequence.json"),FileAccess.WRITE)
	if result==null:fail("Cannot write sequence metadata");return
	result.store_string(JSON.stringify(evidence,"  ")+"\n")
	result.close()
	print(JSON.stringify(evidence))
	quit(0)
