extends SceneTree
const Locale=preload("res://frontier_locale.gd")
func _initialize():call_deferred("run")
func run():
	var l=Locale.new()
	assert(ResourceLoader.exists(Locale.BODY) and ResourceLoader.exists(Locale.DISPLAY),"export must include both fonts")
	for src in ["res://realm.gd","res://frontier_locale.gd"]:
		var t=FileAccess.get_file_as_string(src)
		for i in t.length():
			var cp=t.unicode_at(i)
			if cp>127:assert(l.body.has_char(cp) and l.display.has_char(cp),"missing glyph "+t[i])
	var s=load("res://realm.tscn").instantiate()
	root.add_child(s)
	await process_frame
	assert(s.title.text.begins_with("霧谷王旗"))
	assert(s.mobile.actions["horse"].text=="騎兵")
	assert(s.start_menu.size.x<640 and s.start_menu.position.y>=105)
	assert(s.treasury.position.x+s.treasury.get_minimum_size().x<790)
	s.begin("riders")
	assert(s.focus.text.begins_with("灰原騎盟"))
	assert(s.objective.text.begins_with("據點計時"))
	s.m.winner=1;s.m.victory_reason="keep";s.check_session_result()
	assert(s.results_title.text=="渡口失利" and s.results_menu.visible)
	print("FRONTIER_LOCALE_OK")
	quit()
