extends SceneTree
# Render-only experiment: one scene, same world state, no product changes.
const Rules=preload("res://scripts/rules.gd")
var game
var output=""
func _initialize(): call_deferred("run")
func frames(n:int):
	for i in n: await process_frame
func shot(stem:String)->bool:
	await frames(6)
	await RenderingServer.frame_post_draw
	var image:=root.get_texture().get_image()
	if image==null or image.get_size()!=Vector2i(568,320): return false
	return image.save_png(output.path_join(stem+".png"))==OK
func state()->Array:
	return [game.tick_count,game.selected.duplicate(),game.economy.bank_milli(0).duplicate(),game.camera.position,game.camera.rotation,game.camera.size]
func run():
	output=OS.get_environment("VC_LIGHT_OUT")
	if output.is_empty() or Rules.BUILD_ID!="vc-24463f16a20a": quit(2);return
	root.size=Vector2i(568,320)
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	game.camera_zoom=22
	game._camera_update()
	game._update_hud()
	game._layout_ui()
	await frames(8)
	var env:WorldEnvironment
	var sun:DirectionalLight3D
	for child in game.get_children():
		if child is WorldEnvironment: env=child
		if child is DirectionalLight3D: sun=child
	if env==null or sun==null: quit(3);return
	var e:=env.environment
	var controls:=[sun.rotation_degrees,sun.light_color,sun.light_energy,e.ambient_light_color,e.ambient_light_energy]
	var samples:=[]
	for view in ["home","home-close"]:
		if view=="home-close":
			game.camera_zoom=16
			game._camera_update()
		var frozen:=state()
		for role in ["before","warm-side","soft-side"]:
			match role:
				"before":
					sun.rotation_degrees=controls[0];sun.light_color=controls[1];sun.light_energy=controls[2];e.ambient_light_color=controls[3];e.ambient_light_energy=controls[4]
				"warm-side":
					sun.rotation_degrees=Vector3(-36,-48,0);sun.light_color=Color("ffe4be");sun.light_energy=0.98;e.ambient_light_color=Color("c5d5e1");e.ambient_light_energy=0.40
				"soft-side":
					sun.rotation_degrees=Vector3(-42,-48,0);sun.light_color=Color("ffebcf");sun.light_energy=0.94;e.ambient_light_color=Color("c9d6df");e.ambient_light_energy=0.44
			if not await shot(view+"-"+role) or state()!=frozen: quit(4);return
			samples.append({"view":view,"role":role,"state":str(frozen),"draw_calls":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)})
	var f:=FileAccess.open(output.path_join("study.json"),FileAccess.WRITE)
	if f==null: quit(5);return
	f.store_string(JSON.stringify({"build":Rules.BUILD_ID,"width":568,"height":320,"scope":"Native diagnostic lighting only; not live Web or iPhone", "samples":samples},"  "))
	f.close()
	quit()
