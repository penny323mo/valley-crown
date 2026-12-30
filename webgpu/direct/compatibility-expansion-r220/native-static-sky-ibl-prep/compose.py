#!/usr/bin/env python3
"""Source-only R214 native static radiance, additive R217-safe anchors."""
import pathlib,hashlib,json,difflib
W=pathlib.Path('/workspace/scratch/539b1a9434de')
O=pathlib.Path(__file__).resolve().parent
S=W/'vc-r214-integrated-private-source'
V='frontier_r51_spacing_view.gd'
BASE='0f2e2e267774021983abbf392dff9354359408afb4754f4a38d8d14482ca97cd'
R217=W/'vc-r217-keep-logistics-ridge-source-prep'/V
BASE217='9cd6e5b65bef6b804048abe1b370d069f2f3deff66169f2d42e985f1dce9b4f6'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError(m)
def rep(t,a,b):
 need(t.count(a)==1,'unique exact native IBL anchor '+a[:70]);return t.replace(a,b,1)
def patch(t):
 t=rep(t,'func _r174_quality_post_draw()->void:\n\tif not R161NativeQuality.enabled() or not _r126_quality_enabled() or r174_quality_model==0:return\n\tif not r161_high_requested or r174_stage_cap>=1.4 or r174_quality_reason in ["target_budget_limit","promotion_deferred","r210_msaa_deferred"]:return\n\tif not SpacingScope.active_view(self) or sim.get_instance_id()!=r174_quality_model:return\n\tvar now:=Time.get_ticks_msec()\n\tif r210_owned:_r210_monitor(now);return',
'''func _r174_quality_post_draw()->void:
	if not R161NativeQuality.enabled() or not _r126_quality_enabled() or r174_quality_model==0:return
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=r174_quality_model:return
	var now:=Time.get_ticks_msec()
	# Passive monitor only if our explicit real radiance resource is bound.
	# Keep monitoring even after the existing real quality ramp is complete.
	if r220_ibl.sky!=null and r220_ibl.monitor(now):
		call_deferred("_r220_retire_ibl",r174_quality_model,"slow_native_postdraw_gaps")
		return
	if not r161_high_requested or r174_stage_cap>=1.4 or r174_quality_reason in ["target_budget_limit","promotion_deferred","r210_msaa_deferred","r220_ibl_deferred"]:return
	if r210_owned:_r210_monitor(now);return''')
 t=rep(t,'\tif not bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)):return\n\tif _r210_try_request(r174_quality_backing,late_base_reassessment):return',
'''	if not bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)):return
	# Explicit IBL candidate waits for actual native tick40 and the same
	# original steady-frame/actual pointer gate. Never concurrent with R210.
	if r220_ibl.should_wait(self):return
	if r220_ibl.try_queue(self,r174_quality_backing):
		if late_base_reassessment:r202_late_reassessment_used=true
		r174_quality_reason="r220_ibl_deferred"
		call_deferred("_r220_commit_ibl",r174_quality_model,r174_quality_backing)
		return
	if _r210_try_request(r174_quality_backing,late_base_reassessment):return''')
 t=rep(t,'const R130_LIGHTING_PROFILE="vc-r130-native-directional-depth/1"','''# R220 genuine native static hemispherical radiance. Default off.
const R220SkyIBL=preload("res://frontier_r220_native_sky_ibl.gd")
var r220_ibl=R220SkyIBL.new()
func _r220_commit_ibl(model_id:int,backing:Vector2i)->void:
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or r174_quality_reason!="r220_ibl_deferred":
		r220_ibl.cancel_queue("native_model_or_backing_changed");return
	var b:Dictionary=R161NativeQuality.read_canvas()
	if not r161_high_requested or b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true) or _r126_actual_canvas_backing()!=backing or get_viewport().msaa_3d!=Viewport.MSAA_DISABLED or not is_equal_approx(get_viewport().scaling_3d_scale,1.):
		r220_ibl.cancel_queue("deferred_native_input_or_quality_held")
		_r174_begin_stage("r220_base_released");return
	var ok:bool=r220_ibl.commit(self)
	# This one-time native radiance request is never combined with an
	# immediate SSAA allocation. Existing ramp earns a fresh steady gate.
	_r174_begin_stage("r220_native_ibl_bound_new_quality_window" if ok else "r220_base_released")
func _r220_retire_ibl(model_id:int,reason:String)->void:
	if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r220_ibl.model_id!=model_id:return
	r220_ibl.retire(reason)
const R130_LIGHTING_PROFILE="vc-r130-native-directional-depth/1"''')
 t=rep(t,'func _r130_reset_lighting():\n\tr130_sun=null;','func _r130_reset_lighting():\n\tr220_ibl.reset()\n\tr130_sun=null;')
 t=rep(t,'\t\tr126_quality_manual=true\n\t\t# Deliberate native quality toggle','\t\tr126_quality_manual=true\n\t\tif not r161_high_requested and r220_ibl.sky!=null:r220_ibl.retire("manual_quality_changed")\n\t\t# Deliberate native quality toggle')
 t=rep(t,'\t\tresult["r130_native_lighting"]=_r130_current_lighting_receipt()','\t\tresult["r130_native_lighting"]=_r130_current_lighting_receipt()\n\t\tif R220SkyIBL.requested():result["r220_native_static_ibl"]=r220_ibl.receipt(self)')
 t=rep(t,'func _exit_tree():\n\tif RenderingServer.frame_post_draw.is_connected(_r174_quality_post_draw):RenderingServer.frame_post_draw.disconnect(_r174_quality_post_draw)\n\t_r174_reset_quality()','func _exit_tree():\n\tif RenderingServer.frame_post_draw.is_connected(_r174_quality_post_draw):RenderingServer.frame_post_draw.disconnect(_r174_quality_post_draw)\n\tr220_ibl.reset()\n\t_r174_reset_quality()')
 return t
def main():
 b=(S/'project'/V).read_bytes();need(sha(b)==BASE,'exact actual R214 view')
 a=patch(b.decode()).encode();(O/V).write_bytes(a)
 (O/'view-additive.patch').write_text(''.join(difflib.unified_diff(b.decode().splitlines(True),a.decode().splitlines(True),fromfile='a/'+V,tofile='b/'+V)))
 b17=R217.read_bytes();need(sha(b17)==BASE217,'exact R217 forward source-only')
 a17=patch(b17.decode()).encode();(O/'r217-forward-view.gd').write_bytes(a17)
 files=['frontier_r220_native_sky_ibl.gd','frontier_r220_native_sky_ibl.gdshader']
 r={'schema':'vc-r220-native-static-hemisphere-radiance-ibl-source/1','actual_base_source_receipt_sha256':'ab203b958ab66d1485d193233d5d798d5866baf173156669d01d2628a225b48e','actual_base_import_sha256':'cdd21ca22b9761ffb5c901fa7e27b838a8bcdbade00423b80d964d08d4f92600','actual_base_view_sha256':BASE,'new_view_sha256':sha(a),'R217_forward_source_sha256':BASE217,'R217_forward_overlay_view_sha256':sha(a17),'new_resource_files':{n:sha((O/n).read_bytes()) for n in files},'private_opt_in':'--r220-native-static-sky-ibl-private','default_off':True,'no_simultaneous_R210_option':True,'native_sky_radiance_pixels_each_face':64,'nominal_two_cubemap_full_mip_payload_upper_bytes':262144,'actual_current_R130_original_ambient_color_energy_background_direct_sun_retained':True,'changed_ambient_source_to_sky_mix_025_explicit_optional':True,'native_authority_camera_fog_material_nodes_unchanged':True,'actual_R197_genuine_raster_receipt_sha256':'0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d','official_engine_sources':['https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/drivers/gles3/rasterizer_scene_gles3.cpp','https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/drivers/gles3/shaders/scene.glsl','https://docs.godotengine.org/en/4.6/classes/class_environment.html','https://docs.godotengine.org/en/4.6/classes/class_sky.html','https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/sky_shader.html'],'actual_runtime':False,'actual_browser':False,'actual_gpu_cubemap':False,'actual_pbr_raster':False,'public':False}
 (O/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
