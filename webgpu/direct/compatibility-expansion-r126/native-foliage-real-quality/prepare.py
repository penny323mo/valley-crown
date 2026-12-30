from pathlib import Path
import hashlib,json
P=Path('/workspace/scratch/539b1a9434de/vc-r124-four-cinematic-ore-forge-private-source/project')
O=Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
rows={}
def base(n,h):
 b=(P/n).read_bytes();assert H(b)==h;rows[n]={'before':h};return b.decode()
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def out(n,s):
 b=s.encode();p=O/n;assert not p.exists();p.write_bytes(b);rows[n]['after']=H(b)
n='frontier_r82_native_environment.gd'
s=base(n,'b7617e9f39e71dc425c426c229d3e7bb92b261f4d68dbad2bdb4fd7e8861e863')
s=once(s,'const FOREST_QUALITY_HOLD="r114_six_source_supported_tiny_mip_alpha_threshold_correction_private_pending_matched_real_raster_and_pan"','const FOREST_QUALITY_HOLD="r126_source_leaf_wrap_lighting_private_pending_matched_real_raster_and_pan"')
s=once(s,'const FOREST_PROFILE="vc-r114-native-tiny-mip-coverage-derivative-private/1"','const FOREST_PROFILE="vc-r126-native-original-leaf-wrap-lighting-private/1"\nconst R126_LEAF_WRAP_PROFILE="vc-r126-original-leaf-material-lighting/1"')
s=once(s,'\tleaf.metallic=0.;leaf.metallic_specular=.04;leaf.roughness=.94\n\tleaf.normal_scale=.18','''\t# R126: native GLES3 implements Lambert wrap in 4.6.3. Two-sided
\t# foliage gets a broad direct-light lobe without false alpha coverage,
\t# additional geometry, or pretending Compatibility supports real SSS.
\t# Moderate roughness preserves directional crown contrast and suppresses
\t# specular glitter; same original tangent-space normal texture retained.
\tleaf.diffuse_mode=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
\tleaf.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL
\tleaf.metallic=0.;leaf.metallic_specular=.025;leaf.roughness=.76
\tleaf.normal_scale=.32''')
s=once(s,'\tleaf.emission_energy_multiplier=.36','\t# Lower constant emission so actual direct light can articulate volume.\n\tleaf.emission_energy_multiplier=.23')
s=once(s,'\t\tbeech_shade.emission_energy_multiplier=.30','\t\tbeech_shade.emission_energy_multiplier=.19')
# Native live readback checks actual material flags, not config claim.
s=once(s,'\tvar bark_groups:Dictionary={"beech":0,"spruce":0}','\tvar bark_groups:Dictionary={"beech":0,"spruce":0}\n\tvar wrap_rows:Array=[]')
anchor='\t\t\tif t!=null and m.albedo_texture==t and t.get_width()==2048 and t.get_height()==2048 and m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and absf(m.alpha_scissor_threshold-LEAF_CUTOFF)<.0001:leaf_groups[role]+=1'
s=once(s,anchor,anchor.replace(':leaf_groups[role]+=1',':')+'''
\t\t\t\tleaf_groups[role]+=1
\t\t\t\tif m.diffuse_mode==BaseMaterial3D.DIFFUSE_LAMBERT_WRAP and m.shading_mode==BaseMaterial3D.SHADING_MODE_PER_PIXEL and m.cull_mode==BaseMaterial3D.CULL_DISABLED and is_equal_approx(m.roughness,.76) and is_equal_approx(m.normal_scale,.32) and is_equal_approx(m.metallic_specular,.025) and m.emission_enabled and m.emission_texture==t and (is_equal_approx(m.emission_energy_multiplier,.23) or (role=="beech" and is_equal_approx(m.emission_energy_multiplier,.19))):
\t\t\t\t\twrap_rows.append({"role":role,"slot":slot,"actual_diffuse_mode":int(m.diffuse_mode),"actual_per_pixel_shading":true,"actual_roughness":m.roughness,"actual_normal_scale":m.normal_scale,"actual_normal_map_bound":m.normal_enabled and m.normal_texture!=null,"actual_normal_source_pixels":[m.normal_texture.get_width(),m.normal_texture.get_height()] if m.normal_enabled and m.normal_texture!=null else [],"actual_emission_energy":m.emission_energy_multiplier,"actual_alpha_threshold":m.alpha_scissor_threshold})''')
s=once(s,'return {"leaf_groups":leaf_groups,"bark_groups":bark_groups,"actual_all_bound":leaf_groups=={"beech":2,"spruce":1} and bark_groups=={"beech":1,"spruce":2}}','return {"leaf_groups":leaf_groups,"bark_groups":bark_groups,"actual_all_bound":leaf_groups=={"beech":2,"spruce":1} and bark_groups=={"beech":1,"spruce":2},"actual_r126_leaf_wrap_materials_bound":wrap_rows.size()==3,"actual_r126_leaf_wrap_rows":wrap_rows}')
# Keep exact original source dimensions/geometry/coverage fields.
s=once(s,'"authored_forest_profile":FOREST_PROFILE,','"authored_forest_profile":FOREST_PROFILE,"r126_leaf_lighting_profile":R126_LEAF_WRAP_PROFILE,"actual_r126_current_wrap_bound":not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_r126_leaf_wrap_materials_bound),"r126_alpha_to_coverage_claimed":false,')
out(n,s)
n='frontier_r51_spacing_view.gd'
s=base(n,'3a4d1fbf899627acd0426046bcd8df8451837e0cf9b8adaefcc077f5cefebe7e')
s=once(s,'var r86_tactical_camera_receipt:Dictionary={}','$R126_ANCHOR') if False else s
s=once(s,'var r86_tactical_camera_receipt:Dictionary={}','''var r86_tactical_camera_receipt:Dictionary={}
# Explicit private Web quality candidate only. Existing native quality menu
# can still be toggled deliberately. Never modify physical input or logical
# viewport coordinates, native canvas backing or render engine selection.
const R126_SSAA_ARG="--r126-native-quality-private"
const R126_SSAA_SCALE:=1.25
const R126_SSAA_MAX_RENDER_PIXELS:=850000
var r126_quality_manual:bool=false
var r126_quality_receipt:Dictionary={}
func _r126_quality_enabled()->bool:
 return OS.has_feature("web") and R126_SSAA_ARG in OS.get_cmdline_user_args()
func _r126_actual_canvas_backing()->Vector2i:
 if not _r126_quality_enabled():return Vector2i.ZERO
 var raw:Variant=JavaScriptBridge.eval("(function(){var c=document.getElementById('canvas');return c&&c.isConnected&&Number.isInteger(c.width)&&Number.isInteger(c.height)?JSON.stringify([c.width,c.height]):'';})()",true)
 var pair:Variant=JSON.parse_string(str(raw))
 if not pair is Array or pair.size()!=2:return Vector2i.ZERO
 var w:float=float(pair[0]);var h:float=float(pair[1])
 if not is_finite(w) or not is_finite(h) or w!=floorf(w) or h!=floorf(h) or w<=0. or h<=0. or w>8192. or h>8192.:return Vector2i.ZERO
 return Vector2i(int(w),int(h))
func _r126_apply_default_render_quality()->void:
 if not _r126_quality_enabled() or not SpacingScope.active_view(self) or r126_quality_manual:return
 var backing:=_r126_actual_canvas_backing()
 if backing==Vector2i.ZERO:return
 var pixels:int=ceili(backing.x*R126_SSAA_SCALE)*ceili(backing.y*R126_SSAA_SCALE)
 var selected_scale:float=R126_SSAA_SCALE if pixels<=R126_SSAA_MAX_RENDER_PIXELS else 1.0
 var v:=get_viewport()
 v.scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
 if not is_equal_approx(v.scaling_3d_scale,selected_scale):v.scaling_3d_scale=selected_scale
 realm_high_quality=is_equal_approx(v.scaling_3d_scale,R126_SSAA_SCALE)
 if is_instance_valid(pause_ui):pause_ui.show_quality(realm_high_quality)
 r126_quality_receipt={"schema":"vc-r126-bounded-native-ssaa/1","actual_canvas_backing":[backing.x,backing.y],"candidate_scale":R126_SSAA_SCALE,"candidate_render_pixels":pixels,"auto_budget_pixels":R126_SSAA_MAX_RENDER_PIXELS,"auto_selected_scale":selected_scale,"actual_scale_property":v.scaling_3d_scale,"actual_mode_property":int(v.scaling_3d_mode),"requested_internal_pixel_dimensions":[ceili(backing.x*selected_scale),ceili(backing.y*selected_scale)],"actual_gpu_allocation_verified":false,"actual_raster_verified":false,"native_input_projection_changed":false}
func _r126_quality_resize()->void:
 # At most one deferred native viewport size event; no per-frame JS poll.
 call_deferred("_r126_apply_default_render_quality")
func toggle_realm_render_quality():
 var before:float=get_viewport().scaling_3d_scale
 super.toggle_realm_render_quality()
 if _r126_quality_enabled() and not is_equal_approx(before,get_viewport().scaling_3d_scale):
  r126_quality_manual=true
  r126_quality_receipt["actual_manual_override"]=true
func _r126_current_quality_receipt()->Dictionary:
 var row:Dictionary=r126_quality_receipt.duplicate(true)
 row["explicit_private_mode"]=_r126_quality_enabled()
 row["actual_manual_override"]=r126_quality_manual
 row["actual_scale_property"]=get_viewport().scaling_3d_scale
 row["actual_msaa_property"]=int(get_viewport().msaa_3d)
 row["actual_logical_viewport"]=[get_viewport().get_visible_rect().size.x,get_viewport().get_visible_rect().size.y]
 row["actual_gpu_allocation_verified"]=false
 return row''')
# Actual callback native root resize after rendering; no automatic native source fallback if headless.
s=once(s,'\tif OS.has_feature("web"):\n\t\tweb_readback_timer=Timer.new()','\tif _r126_quality_enabled():get_viewport().size_changed.connect(_r126_quality_resize)\n\tif OS.has_feature("web"):\n\t\tweb_readback_timer=Timer.new()')
s=once(s,'func _show_lab_menu():\n\tr118_last_manual.clear()','func _show_lab_menu():\n\t# Reset only the explicit automatic quality candidate on the fresh title.\n\tif _r126_quality_enabled():\n\t\tr126_quality_manual=false;r126_quality_receipt.clear();realm_high_quality=false\n\t\tget_viewport().scaling_3d_scale=1.0\n\tr118_last_manual.clear()')
s=once(s,'\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n\tset_process(true)','\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n\t_r126_apply_default_render_quality()\n\tset_process(true)')
s=once(s,'\t\tresult["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)','\t\tresult["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)\n\t\tresult["r126_native_render_quality"]=_r126_current_quality_receipt()')
out(n,s)
(O/'source-receipt.json').write_text(json.dumps({'schema':'vc-r126-private-foliage-real-quality-source/1','source_only':True,'base_project_godot_sha256':'2ffbdb43878d530ebecd59cd1e59020f5ea2ddacf4c6cb01d5b8720f7d534d42','project_godot_unchanged':True,'entries':rows,'actual_browser':False,'actual_gpu':False,'actual_phone':False,'actual_raster_improvement':False,'physical_input_projection_unchanged':True,'actual_alpha_source_unchanged_from_r124':True,'native_geometry_authority_unchanged':True,'explicit_quality_arg':'--r126-native-quality-private','auto_ssaa_max_pixels':850000,'official_exact_compatibility_sources':['https://docs.godotengine.org/en/4.6/tutorials/rendering/renderers.html','https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/gles3/shaders/scene.glsl','https://docs.godotengine.org/en/4.6/tutorials/3d/standard_material_3d.html']},sort_keys=True,indent=2)+'\n')
