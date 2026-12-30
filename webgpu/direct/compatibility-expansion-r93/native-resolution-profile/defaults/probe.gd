extends SceneTree
func _initialize():
 for key in ["rendering/anti_aliasing/quality/msaa_3d","rendering/anti_aliasing/quality/screen_space_aa","rendering/textures/default_filters/anisotropic_filtering_level","rendering/lights_and_shadows/directional_shadow/size","rendering/lights_and_shadows/directional_shadow/size.mobile","rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality","display/window/stretch/mode","display/window/dpi/allow_hidpi","rendering/scaling_3d/scale"]:
  print(key,": ",ProjectSettings.has_setting(key),"=",ProjectSettings.get_setting(key,null))
 print("viewport msaa enum 2x ",Viewport.MSAA_2X)
 quit()
