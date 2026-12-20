extends SceneTree
## Render the real shader on a flat, brightly lit, untextured surface.
const Ground=preload("res://frontier_team_terrain.gdshader")
const RES:=Vector2i(384,384)
const ATLAS:=Vector2i(11,11)
const CELL:=0.85

func _initialize():call_deferred("run")

func nearest(p:Vector2,hex:bool)->Vector2i:
	var world:=p/CELL
	if not hex:return Vector2i(round(world))
	var r:=world.y/0.8660254038
	var q:=world.x-r*0.5
	var cube:=Vector3(q,r,-q-r)
	var snapped:=round(cube) as Vector3
	var dd:Vector3=abs(snapped-cube)
	if dd.x>dd.y and dd.x>dd.z:snapped.x=-snapped.y-snapped.z
	elif dd.y>dd.z:snapped.y=-snapped.x-snapped.z
	return Vector2i(snapped.x,snapped.y)

func raster(view:SubViewport)->Image:
	for frame in 3:
		await process_frame
		await RenderingServer.frame_post_draw
	return view.get_texture().get_image()

func run():
	var viewport=SubViewport.new()
	viewport.size=RES
	viewport.own_world_3d=true
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var env=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color.WHITE
	env.environment.ambient_light_energy=1.0
	viewport.add_child(env)
	var cam=Camera3D.new()
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.size=3.4
	viewport.add_child(cam)
	cam.position=Vector3(0.143,4,0.092)
	cam.look_at(Vector3(0.143,0,0.092),Vector3(0,0,-1))
	var floor_mesh=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(5,5)
	floor_mesh.mesh=plane
	var material:=ShaderMaterial.new()
	material.shader=Ground
	floor_mesh.material_override=material
	viewport.add_child(floor_mesh)
	var black:=Image.create_empty(ATLAS.x,ATLAS.y,false,Image.FORMAT_R8)
	var hard:=ImageTexture.create_from_image(black)
	# Separate GPU texture objects are intentional; distinct filtering must
	# stay independent even on renderers binding filter state per texture.
	var soft:=ImageTexture.create_from_image(black)
	material.set_shader_parameter("sight_cells",hard)
	material.set_shader_parameter("sight_soft",soft)
	material.set_shader_parameter("fog_enabled",true)
	material.set_shader_parameter("atlas_radius",5.0)
	material.set_shader_parameter("cell_size",CELL)
	var baseline:=await raster(viewport)
	for hex in [false,true]:
		for offset in [Vector2i.ZERO,Vector2i(1,-1)]:
			material.set_shader_parameter("hex_layout",hex)
			var sight:=black.duplicate() as Image
			sight.set_pixelv(Vector2i(5,5)+offset,Color.RED)
			hard.update(sight)
			soft.update(sight)
			var after:=await raster(viewport)
			var outside:=0
			var leaked:=0
			var lit:=0
			for y in range(90,294):
				for x in range(90,294):
					var point:Vector3=cam.project_ray_origin(Vector2(x+0.5,y+0.5))
					var p:=Vector2(point.x,point.z)
					var seen:bool=nearest(p,hex)==offset
					var old:=baseline.get_pixel(x,y)
					var now:=after.get_pixel(x,y)
					var delta:=maxf(absf(old.r-now.r),maxf(absf(old.g-now.g),absf(old.b-now.b)))
					# Ignore projections within one physical pixel of an exact
					# legal boundary, where raster interpolation can round a tie.
					var margin:float=cam.size/RES.y*1.05
					var neighbors=[Vector2(1,0),Vector2(-1,0),Vector2(0,1),Vector2(0,-1),Vector2(1,1),Vector2(1,-1),Vector2(-1,1),Vector2(-1,-1)]
					if not seen and not neighbors.any(func(n): return nearest(p+n*margin,hex)==offset):
						outside+=1
						if delta>1.0/255.0:leaked+=1
					elif seen and delta>0.12:lit+=1
			print("FOG_PIXELS hex=%s tile=%s outside=%d leaked=%d lit=%d" % [hex,offset,outside,leaked,lit])
			assert(outside>10000 and leaked==0 and lit>300)
	quit()
