from pathlib import Path
import hashlib,json,sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspace/scratch/539b1a9434de/vc-r74-four-native-hud-corrected-source/project')
out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
pins={'frontier_r67_native_immersive_title.gd':'73e8a194b7da9541a6ecebe3420fb85fc5e7dc9111ce62dd2ca3c8fa8cd88e23','frontier_r51_spacing_view.gd':'865d475fc655a16c2d5fd7d3fd4ef3f40583349dcac7da457a981f56e6112e99','frontier_r70_native_four_hd.gd':'982088d05a5aeb90441e037b89f47f4d6a70a70a2bda9978133a1fdf10f4f088','frontier_r69_startup_transition_bridge.gd':'c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92'}
for f,h in pins.items():assert sha(base/f)==h,(f,'exact R74 source mismatch')
p=base/'frontier_r67_native_immersive_title.gd';s=p.read_text()
s=s.replace('const COURT_SCENE:="res://art/strongholds/stone-keep-compound.glb"','''const COURT_SCENE:="res://art/native-r76-title/tevy-castle-keep-lod1-standard.glb"
const ROYAL_EMBLEM:="res://art/native-r76-title/royal-emblem.png"
const FALLBACK_ART:="res://art/native-r76-title/valley-title-artwork.webp"
const NativeHD=preload("res://frontier_r70_native_four_hd.gd")''',1)
s=s.replace('var artwork_live:=false','''var artwork_live:=false
var artwork_hd_bound:=false
var fallback_art_live:=false
var fallback_source:Texture2D
var fallback_atlas:AtlasTexture''',1)
a=s.index('\tvar castle:=',s.index('func _make_artwork():'));b=s.index('\tshade_texture=',a)
s=s[:a]+'''	var castle:=court.instantiate() as Node3D if court!=null else null
	var hd=NativeHD.new()
	if castle!=null:
		scene.add_child(castle)
		var nodes:=castle.find_children("*","MeshInstance3D",true,false)
		if castle is MeshInstance3D:nodes.push_front(castle)
		# Authored Tevy CC0 LOD1: eight mesh nodes, 15,600 source triangles.
		# Merge the genuine imported mesh AABBs after preserved node transforms.
		var combined:=AABB()
		var has_bounds:=false
		for n:Node in nodes:
			var mi:=n as MeshInstance3D
			if mi==null or mi.mesh==null:continue
			var actual_box:=mi.global_transform*mi.get_aabb()
			if not actual_box.has_volume():continue
			combined=combined.merge(actual_box) if has_bounds else actual_box
			has_bounds=true
		if nodes.size()==8 and has_bounds and combined.size.y>0.:
			var fit:=3.85/combined.size.y
			castle.scale=Vector3.ONE*fit
			var c:=combined.get_center()
			castle.position=Vector3(-c.x,-combined.position.y,-c.z)*fit
			artwork_fit=combined.size*fit
			artwork_live=true
			# Existing exact native 2K stone color and 1K normal/ARM only on
			# the authored structural stone material; preserve actual trim,
			# iron, lead roof and timber materials. Title instance only.
			var diffuse:Texture2D=hd.exact_texture("fort_wall_diff")
			var normal:Texture2D=hd.exact_texture("fort_wall_normal")
			var arm:Texture2D=hd.exact_texture("fort_wall_arm")
			if diffuse!=null and normal!=null and arm!=null:
				for n:Node in nodes:
					var mi:=n as MeshInstance3D
					if mi==null or mi.mesh==null:continue
					for i in mi.mesh.get_surface_count():
						var original:=mi.mesh.surface_get_material(i) as StandardMaterial3D
						if original==null or original.resource_name!="stone_l1":continue
						var m:=original.duplicate() as StandardMaterial3D
						m.albedo_texture=diffuse
						m.albedo_color=Color("#d9d1bf")
						m.normal_enabled=true
						m.normal_texture=normal
						m.normal_scale=.45
						m.roughness=.94
						m.roughness_texture=arm
						m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
						m.ao_enabled=true
						m.ao_texture=arm
						m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
						m.uv1_triplanar=true
						m.uv1_world_triplanar=true
						m.uv1_scale=Vector3.ONE*.58
						m.uv1_triplanar_sharpness=6.
						m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
						mi.set_surface_override_material(i,m)
						artwork_hd_bound=true
	if not artwork_live:
		# Never bring back the raw toy castle. Existing approved decorative
		# title key art is an explicit non-gameplay fallback, no new synthesis.
		stage_view.queue_free()
		stage_view=null
		fallback_source=load(FALLBACK_ART) as Texture2D if ResourceLoader.exists(FALLBACK_ART) else null
		if fallback_source!=null:
			fallback_atlas=AtlasTexture.new()
			fallback_atlas.atlas=fallback_source
			fallback_atlas.region=Rect2(Vector2.ZERO,fallback_source.get_size())
			backdrop=_full_texture(fallback_atlas)
			fallback_art_live=true
	else:
		var ground:=MeshInstance3D.new()
		var plane:=PlaneMesh.new()
		plane.size=Vector2(85.,85.)
		ground.mesh=plane
		var material:=StandardMaterial3D.new()
		var meadow_hd:Texture2D=hd.exact_texture("meadow_diff")
		material.albedo_texture=meadow_hd if meadow_hd!=null else load(MEADOW) as Texture2D
		material.albedo_color=Color("#68755d")
		material.roughness=1.
		material.uv1_scale=Vector3(15.,15.,1.)
		material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		ground.material_override=material
		ground.position.y=-.035
		scene.add_child(ground)
		stage_camera=Camera3D.new()
		stage_camera.projection=Camera3D.PROJECTION_ORTHOGONAL
		stage_camera.keep_aspect=Camera3D.KEEP_HEIGHT
		stage_camera.near=.1
		stage_camera.far=100.
		scene.add_child(stage_camera)
		stage_camera.current=true
		backdrop=_full_texture(stage_view.get_texture())
	# Decorative source art only; future actual title screenshot must verify
	# import, material binding and composition before any release claim.
	set_meta("r76_title_artwork",{"authored_tevy_model":artwork_live,"title_only_hd_stone_bound":artwork_hd_bound,"approved_keyart_fallback":fallback_art_live,"actual_match":false})
'''+s[b:]
s=s.replace('var court:=load(COURT_SCENE) as PackedScene','var court:=load(COURT_SCENE) as PackedScene if ResourceLoader.exists(COURT_SCENE) else null',1)
s=s.replace('env.background_color=Color("#263b34")','env.background_color=Color("#26342d")',1)
s=s.replace('env.ambient_light_color=Color("#bfc8b9")\n\tenv.ambient_light_energy=.68','env.ambient_light_color=Color("#b5c6c7")\n\tenv.ambient_light_energy=.56',1)
s=s.replace('sun.rotation_degrees=Vector3(-42.,-34.,0.)','sun.rotation_degrees=Vector3(-56.,-38.,0.)',1).replace('sun.light_color=Color("#f3d5a3")','sun.light_color=Color("#ffe0b0")',1).replace('sun.light_energy=1.38','sun.light_energy=1.42',1).replace('sun.directional_shadow_max_distance=26.','sun.directional_shadow_max_distance=20.',1)
s=s.replace('rim.light_energy=.42','rim.light_energy=.48',1)
s=s.replace('Color("#101912f8"),Color("#101912eb"),Color("#10191265"),Color("#1019120a")','Color("#0e1815f2"),Color("#0e1815db"),Color("#10191235"),Color("#10191203")',1)
s=s.replace('crest=CrownMark.new()\n\tcrest.mouse_filter=Control.MOUSE_FILTER_IGNORE\n\tadd_child(crest)','''var emblem:=load(ROYAL_EMBLEM) as Texture2D if ResourceLoader.exists(ROYAL_EMBLEM) else null
	if emblem!=null:
		var emblem_view:=TextureRect.new()
		emblem_view.texture=emblem
		emblem_view.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		emblem_view.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		crest=emblem_view
	else:crest=CrownMark.new()
	crest.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(crest)''',1)
s=s.replace('title_new.text="開始戰局  ›"','title_new.text="開始戰局"',1)
s=s.replace('title_new.add_theme_color_override("font_color",Color("#182117"))','title_new.add_theme_color_override("font_color",Color("#fff0cc"))',1)
s=s.replace('title_new.add_theme_color_override("font_hover_color",Color("#101a10"))','title_new.add_theme_color_override("font_hover_color",Color("#fff8de"))',1)
s=s.replace('title_new.add_theme_color_override("font_pressed_color",Color("#0d120d"))','title_new.add_theme_color_override("font_pressed_color",Color("#f2ddad"))',1)
s=s.replace('_button_style(Color("#bda16b"),Color("#f1d698"))','_button_style(Color("#715936"),Color("#e6c78a"))',1).replace('_button_style(Color("#e0bf7d"),Color("#ffe8b3"))','_button_style(Color("#937447"),Color("#ffe8b3"))',1).replace('_button_style(Color("#a68b57"),Color("#e4c785"))','_button_style(Color("#544229"),Color("#e4c785"))',1)
s=s.replace('build_mark=_label("R67  ·  PRIVATE BUILD",Color("#b6b8a3"))\n\tart_mark=_label("開場模型展示 · Vinish.dev · CC BY 4.0",Color("#b6b8a3"))\n\tart_mark.visible=artwork_live','''var actual_build:=str(ProjectSettings.get_setting("application/config/version","")).strip_edges()
	build_mark=_label("版本 "+actual_build if not actual_build.is_empty() and actual_build.length()<=24 else "開發試玩",Color("#bfc2b0"))
	art_mark=_label("開場模型展示 · Tevy · CC0" if artwork_live else "開場美術 · 非實際戰場",Color("#bfc2b0"))
	art_mark.visible=artwork_live or fallback_art_live''',1)
s=s.replace('_font(title_new,clampf(small*1.55,20.,38.));_place(title_new,text_x,at_y,text_w,touch_height);at_y+=touch_height+gap','''var button_width:=minf(text_w,maxf(280.,text_w*.80))
	_font(title_new,clampf(small*1.45,20.,36.));_place(title_new,text_x+(text_w-button_width)*.5 if portrait else text_x,at_y,button_width,touch_height);at_y+=touch_height+gap''',1)
# Existing CSS safety and genuine New unchanged. Improve portrait fallback crop using actual approved poster.
s=s.replace('if artwork_live and is_instance_valid(stage_view):','''if fallback_art_live and fallback_atlas!=null:
		var original_size:=fallback_source.get_size()
		var fit_width:=minf(original_size.x,original_size.y*size.x/size.y)
		var fit_height:=minf(original_size.y,original_size.x*size.y/size.x)
		var center_x:=original_size.x*.76 if portrait else original_size.x*.5
		fallback_atlas.region=Rect2(Vector2(clampf(center_x-fit_width*.5,0.,original_size.x-fit_width),(original_size.y-fit_height)*.5),Vector2(fit_width,fit_height))
	if artwork_live and is_instance_valid(stage_view):''',1)
s=s.replace('var aim:=Vector3(0.,artwork_fit.y*.48,0.)\n\t\tvar offset:=Vector3(6.7,4.8,6.7)','var aim:=Vector3(0.,artwork_fit.y*.53,0.)\n\t\tvar offset:=Vector3(5.5,2.45,7.6)',1)
s=s.replace('var view_height:=artwork_fit.length()*1.54 if not portrait else artwork_fit.length()*2.05','''var view_height:=maxf(artwork_fit.y*1.38,maxf(artwork_fit.x,artwork_fit.z)*1.20)
		if portrait:view_height=maxf(artwork_fit.y*1.65,maxf(artwork_fit.x,artwork_fit.z)*1.17*size.y/size.x)''',1)
(out/p.name).write_text(s)
assets=out/'art/native-r76-title'
assert sha(assets/'tevy-castle-keep-lod1-standard.glb')=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'
assert sha(assets/'royal-emblem.png')=='ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964'
assert sha(assets/'valley-title-artwork.webp')=='5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5'
receipt={'schema':'vc-r76-native-title-refinement-source/1','inputs':{f:{'sha256':h,'bytes':(base/f).stat().st_size} for f,h in pins.items()},'output_title':{'file':p.name,'sha256':sha(out/p.name),'bytes':(out/p.name).stat().st_size},'asset_files':{f.relative_to(out).as_posix():{'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(assets.iterdir()) if f.is_file()},'actual_r74_view_start_callback_unchanged':True,'title_button_identity_unchanged':True,'title_actual_model_genuine_tevy':True,'title_model_asset_format_conversion_not_game_export':True,'native_runtime':False,'native_import':False,'browser':False,'export':False,'push':False,'deployment':False}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt['output_title']))
