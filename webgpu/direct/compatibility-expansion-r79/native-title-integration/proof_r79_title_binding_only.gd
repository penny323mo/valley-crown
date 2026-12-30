extends SceneTree
## Mount actual title helper only. No simulated match, native game, input, GPU or screenshot.
const Title=preload("res://frontier_r67_native_immersive_title.gd")
const Locale=preload("res://frontier_locale.gd")
func _initialize():
	_run.call_deferred()
func _run():
	var owner:=Node3D.new()
	root.add_child(owner)
	var layer:=CanvasLayer.new()
	owner.add_child(layer)
	var title=Title.new()
	var controls:Dictionary=title.mount(layer,owner,Locale.new())
	await process_frame
	await process_frame
	var rows:Array=[]
	var source_nodes:=0
	var authored_triangles:=0
	if is_instance_valid(title.stage_view):
		for n:Node in title.stage_view.find_children("*","MeshInstance3D",true,false):
			var mi:=n as MeshInstance3D
			if mi==null or mi.mesh==null or not String(mi.name).begins_with("body_") and not String(mi.name).begins_with("portcullis_"):continue
			source_nodes+=1
			for i in mi.mesh.get_surface_count():
				var a:Array=mi.mesh.surface_get_arrays(i)
				var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
				authored_triangles+=idx.size()/3
				var source=mi.mesh.surface_get_material(i)
				var bound=mi.get_active_material(i)
				if not source is StandardMaterial3D or source.resource_name!="stone_l1" or not bound is StandardMaterial3D:continue
				var d:Vector2=bound.albedo_texture.get_size() if bound.albedo_texture!=null else Vector2.ZERO
				var nm:Vector2=bound.normal_texture.get_size() if bound.normal_texture!=null else Vector2.ZERO
				var arm:Vector2=bound.roughness_texture.get_size() if bound.roughness_texture!=null else Vector2.ZERO
				rows.append({"node":String(mi.name),"source_material":source.resource_name,"actual_override":bound!=source,"actual_color_pixels":[d.x,d.y],"actual_normal_pixels":[nm.x,nm.y],"actual_arm_pixels":[arm.x,arm.y],"actual_ao_same_arm":bound.ao_texture==bound.roughness_texture})
	var b:=controls.new_button as Button
	var meta:Dictionary=title.get_meta("r76_title_artwork",{})
	var result:Dictionary={"schema":"vc-r79-native-title-binding-only/1","actual_title_helper_mount":true,"actual_authored_mesh_nodes":source_nodes,"actual_authored_triangles":authored_triangles,"actual_title_artwork_readback":meta,"actual_structural_material_binding":rows,"actual_new_button_name":String(b.name),"actual_new_button_text":b.text,"actual_build_label":title.build_mark.text,"actual_title_logo_texture":title.crest is TextureRect and title.crest.texture!=null,"actual_native_game":false,"actual_gpu":false,"actual_pixels":false,"actual_browser":false}
	result["pass"]=source_nodes==8 and authored_triangles==15600 and bool(meta.get("authored_tevy_model",false)) and bool(meta.get("title_only_hd_stone_bound",false)) and not bool(meta.get("approved_keyart_fallback",true)) and rows.size()==1 and rows[0].actual_override and rows[0].actual_color_pixels==[2048.0,2048.0] and rows[0].actual_normal_pixels==[1024.0,1024.0] and rows[0].actual_arm_pixels==[1024.0,1024.0] and rows[0].actual_ao_same_arm and b.name=="NewSpacingFour" and b.text=="開始戰局" and title.build_mark.text=="開發試玩" and result.actual_title_logo_texture
	print("R79_TITLE_BINDING_ONLY "+JSON.stringify(result))
	owner.queue_free()
	quit(0 if result.pass else 1)
