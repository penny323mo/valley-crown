#!/usr/bin/env python3
"""Optional native 2x polygon-edge AA, exact R204/R202 additive source."""
import pathlib,hashlib,json,difflib
W=pathlib.Path('/workspace/scratch/539b1a9434de')
O=pathlib.Path(__file__).resolve().parent
S=W/'vc-r204-integrated-private-source'
V='frontier_r51_spacing_view.gd'
BASE='4671b9bf1e092a36d64df4ca1b77954dff964afc328031942e891efaa1d269c0'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def rep(t,a,b):
 need(t.count(a)==1,'unique exact native AA anchor '+a[:80]);return t.replace(a,b,1)
def patch(t):
 addition='''const R202_QUALITY_STEPS:Array[float]=[1.05,1.15,1.25,1.30,1.40]
# R210 optional native WebGL2 polygon AA. Explicit private flag only.
# No simultaneous SSAA + MSAA, no new render/draw/texture code.
const R210_MSAA_ARG="--r210-native-msaa2-private"
const R210_MAX_COVERAGE_SLOTS:=1050000
const R210_MAX_MSAA_TARGET_BYTES:=8400000
var r210_attempted:=false
var r210_owned:=false
var r210_retire_pending:=false
var r210_pending_reason:=""
var r210_retire_retry_after_ms:int=0
var r210_reason:="not_requested"
var r210_capability:Dictionary={}
var r210_last_frame_ms:int=0
var r210_grace_draws:int=0
var r210_slow_draw_gaps:int=0
func _r210_requested()->bool:
 return R161NativeQuality.enabled() and _r126_quality_enabled() and R210_MSAA_ARG in OS.get_cmdline_user_args()
func _r210_release_owned(reason:String)->void:
 if r210_owned and get_viewport().msaa_3d==Viewport.MSAA_2X:
  get_viewport().msaa_3d=Viewport.MSAA_DISABLED
 r210_owned=false;r210_retire_pending=false;r210_pending_reason="";r210_retire_retry_after_ms=0;r210_reason=reason
 r210_last_frame_ms=0;r210_grace_draws=0;r210_slow_draw_gaps=0
func _r210_reset()->void:
 _r210_release_owned("awaiting_base_stability" if _r210_requested() else "not_requested")
 r210_attempted=false;r210_capability.clear()
func _r210_read_capability(backing:Vector2i)->Dictionary:
 # Called only after a real same-model native post-draw. The connected
 # engine's existing WebGL2 context is read, no test alloc or GL mutation.
 var raw:Variant=JavaScriptBridge.eval("(function(){try{var c=document.getElementById('canvas');if(!c||!c.isConnected)return '';var g=c.getContext('webgl2');if(!g||g.isContextLost())return '';var f=function(x){return Array.from(g.getInternalformatParameter(g.RENDERBUFFER,x,g.SAMPLES)||[]);};return JSON.stringify({schema:'vc-r210-webgl2-sample-capability/1',drawing:[g.drawingBufferWidth,g.drawingBufferHeight],maxSamples:g.getParameter(g.MAX_SAMPLES),maxRenderbuffer:g.getParameter(g.MAX_RENDERBUFFER_SIZE),rgb8:f(g.RGB8),rgba8:f(g.RGBA8),depth24Stencil8:f(g.DEPTH24_STENCIL8),defaultContextAntialias:g.getContextAttributes()?.antialias===true});}catch(e){return '';}})()",true)
 if not raw is String or str(raw).is_empty():return {}
 var q:Variant=JSON.parse_string(str(raw))
 if not q is Dictionary or q.get("schema","")!="vc-r210-webgl2-sample-capability/1":return {}
 var d:Array=q.get("drawing",[])
 if d.size()!=2 or int(d[0])!=backing.x or int(d[1])!=backing.y:return {}
 return q
func _r210_try_request(backing:Vector2i,late_base:bool)->bool:
 if not _r210_requested() or r210_attempted or r210_owned:return false
 r210_attempted=true
 var viewport:=get_viewport()
 if not is_equal_approx(r174_stage_cap,1.0) or not is_equal_approx(viewport.scaling_3d_scale,1.0) or viewport.msaa_3d!=Viewport.MSAA_DISABLED or viewport.use_hdr_2d or viewport.use_xr:
  r210_reason="base_topology_not_eligible";return false
 var pixels:int=backing.x*backing.y
 if pixels<=0 or pixels*2>R210_MAX_COVERAGE_SLOTS or pixels*16>R210_MAX_MSAA_TARGET_BYTES:
  # No reduced backing or forced higher budget. R202 remains available.
  r210_reason="coverage_or_attachment_budget_held";return false
 r210_capability=_r210_read_capability(backing)
 if r210_capability.is_empty() or int(r210_capability.get("maxSamples",0))<2 or int(r210_capability.get("maxRenderbuffer",0))<maxi(backing.x,backing.y):
  r210_reason="actual_context_capability_unavailable";return false
 # Require exact 2 in both 8-bit color formats and D24S8 sample lists,
 # rather than trusting MAX_SAMPLES alone or accepting a 4x round-up.
 for key:String in ["rgb8","rgba8","depth24Stencil8"]:
  var samples:Variant=r210_capability.get(key,[])
  if not samples is Array or not (2 in samples):
   r210_reason="exact_two_sample_formats_unavailable";return false
 if late_base:r202_late_reassessment_used=true
 r174_quality_reason="r210_msaa_deferred";r210_reason="one_request_deferred"
 call_deferred("_r210_apply_requested",r174_quality_model,backing)
 return true
func _r210_apply_requested(model_id:int,backing:Vector2i)->void:
 if not _r210_requested() or not r161_high_requested or not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or r174_quality_reason!="r210_msaa_deferred" or not r210_attempted:return
 var b:Dictionary=R161NativeQuality.read_canvas()
 if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true) or _r126_actual_canvas_backing()!=backing:
  r210_reason="deferred_input_or_resize_hold";_r174_begin_stage("r210_base_released");return
 var v:=get_viewport()
 if not is_equal_approx(v.scaling_3d_scale,1.0) or v.msaa_3d!=Viewport.MSAA_DISABLED or v.use_hdr_2d or v.use_xr:
  r210_reason="deferred_native_setting_changed";_r174_begin_stage("r210_base_released");return
 v.msaa_3d=Viewport.MSAA_2X
 r210_owned=v.msaa_3d==Viewport.MSAA_2X
 if not r210_owned:
  r210_reason="native_property_request_held";_r174_begin_stage("r210_base_released");return
 r210_reason="native_property_2x_requested_actual_gpu_unverified"
 r174_quality_reason="r210_msaa_active_no_ssaa"
 r210_last_frame_ms=0;r210_grace_draws=0;r210_slow_draw_gaps=0
 realm_high_quality=true
 if is_instance_valid(pause_ui):
  pause_ui.show_quality(true)
  if is_instance_valid(pause_ui.quality_button):pause_ui.quality_button.text="畫質：2倍邊緣平滑（待確認）"
func _r210_queue_retire(reason:String)->void:
 if r210_retire_pending:return
 r210_retire_pending=true;r210_pending_reason=reason;r210_retire_retry_after_ms=Time.get_ticks_msec()+500
 call_deferred("_r210_retire",r174_quality_model,r174_quality_backing,reason)
func _r210_monitor(now:int)->void:
 if not r210_owned:return
 if r210_retire_pending:
  # Wait for real no-contact geometry before the one requested retirement.
  if now>=r210_retire_retry_after_ms:
   r210_retire_retry_after_ms=now+500
   call_deferred("_r210_retire",r174_quality_model,r174_quality_backing,r210_pending_reason)
  return
 if get_viewport().msaa_3d!=Viewport.MSAA_2X:
  _r210_queue_retire("native_property_changed");return
 if r210_last_frame_ms==0:r210_last_frame_ms=now;return
 var gap:int=now-r210_last_frame_ms
 r210_last_frame_ms=now
 # Two post-draw intervals allow the one requested allocation to settle.
 if r210_grace_draws<2:r210_grace_draws+=1;return
 if gap>R174_STEADY_MAX_GAP_MS:r210_slow_draw_gaps+=1
 else:r210_slow_draw_gaps=0
 if r210_slow_draw_gaps>=3:
  _r210_queue_retire("slow_native_postdraw_gaps")
func _r210_retire(model_id:int,backing:Vector2i,reason:String)->void:
 if not SpacingScope.active_view(self) or sim.get_instance_id()!=model_id or r174_quality_model!=model_id or r174_quality_backing!=backing or not r210_retire_pending or r210_pending_reason!=reason:return
 # A resize/input event may have happened since the post-draw; avoiding
 # render-target reallocation under live contacts applies to rollback too.
 var b:Dictionary=R161NativeQuality.read_canvas()
 if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true):return
 _r210_release_owned(reason)
 if reason=="manual_quality_changed":
  r161_high_requested=false;r126_quality_manual=true
 # One attempt was consumed; ordinary R202 ramp can earn its own new
 # stable window, never re-enable MSAA for this same model/backing.
 r174_stage_cap=1.0
 _r174_begin_stage("r210_base_released")
 _r126_apply_default_render_quality()
'''
 # Literal is written with one leading space per nesting depth; normalize.
 lines=[]
 for line in addition.splitlines(True):
  n=len(line)-len(line.lstrip(' '));lines.append('\t'*n+line[n:])
 t=rep(t,'const R202_QUALITY_STEPS:Array[float]=[1.05,1.15,1.25,1.30,1.40]\n',''.join(lines))
 t=rep(t,'func _r174_reset_quality()->void:\n\tr174_quality_model','func _r174_reset_quality()->void:\n\t_r210_reset()\n\tr174_quality_model')
 t=rep(t,'if not r161_high_requested or r174_stage_cap>=1.4 or r174_quality_reason in ["target_budget_limit","promotion_deferred"]:return','if not r161_high_requested or r174_stage_cap>=1.4 or r174_quality_reason in ["target_budget_limit","promotion_deferred","r210_msaa_deferred"]:return')
 t=rep(t,'\tvar now:=Time.get_ticks_msec()\n\tvar late_base_reassessment','\tvar now:=Time.get_ticks_msec()\n\tif r210_owned:_r210_monitor(now);return\n\tvar late_base_reassessment')
 t=rep(t,'\tif not bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)):return\n\t# Choose the smallest','\tif not bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)):return\n\tif _r210_try_request(r174_quality_backing,late_base_reassessment):return\n\t# Choose the smallest')
 t=rep(t,'\t\tr126_quality_receipt=R161NativeQuality.apply(self,backing,r161_high_requested,r174_stage_cap)\n\t\treturn','''\t\tr126_quality_receipt=R161NativeQuality.apply(self,backing,r161_high_requested,r174_stage_cap)
\t\tif r210_owned and get_viewport().msaa_3d==Viewport.MSAA_2X:
\t\t\trealm_high_quality=true
\t\t\tif is_instance_valid(pause_ui):
\t\t\t\tpause_ui.show_quality(true)
\t\t\t\tif is_instance_valid(pause_ui.quality_button):pause_ui.quality_button.text="畫質：2倍邊緣平滑（待確認）"
\t\treturn''')
 t=rep(t,'\t\tr161_high_requested=true if r174_quality_reason=="held_stage_deadline" else not r161_high_requested','\t\tif r210_owned:\n\t\t\t_r210_queue_retire("manual_quality_changed");return\n\t\tr161_high_requested=true if r174_quality_reason=="held_stage_deadline" else not r161_high_requested')
 t=rep(t,'\treturn row\n# R130 private native light rig.','''\tif _r210_requested():
\t\trow["r210_native_msaa"]={"schema":"vc-r210-exclusive-bounded-native-msaa2/1","actual_explicit_private_request":true,"actual_request_attempted":r210_attempted,"actual_native_property_owned":r210_owned and get_viewport().msaa_3d==Viewport.MSAA_2X,"actual_native_property":int(get_viewport().msaa_3d),"actual_native_scale":get_viewport().scaling_3d_scale,"actual_capability_query":r210_capability.duplicate(true),"max_coverage_slots":R210_MAX_COVERAGE_SLOTS,"max_attachment_payload_bytes":R210_MAX_MSAA_TARGET_BYTES,"actual_requested_coverage_slots":r174_quality_backing.x*r174_quality_backing.y*2 if r210_owned else 0,"actual_requested_color_depth_attachment_payload_bytes":r174_quality_backing.x*r174_quality_backing.y*16 if r210_owned else 0,"actual_reason":r210_reason,"actual_gpu_attachment_samples_verified":false,"actual_gpu_completion_verified":false,"actual_phone_verified":false}
\treturn row
# R130 private native light rig.''')
 return t
def main():
 b=(S/'project'/V).read_bytes();need(sha(b)==BASE,'exact R204/R202 base view')
 a=patch(b.decode()).encode();(O/V).write_bytes(a)
 (O/'view-additive.patch').write_text(''.join(difflib.unified_diff(b.decode().splitlines(True),a.decode().splitlines(True),fromfile='a/'+V,tofile='b/'+V)))
 r={'schema':'vc-r210-exclusive-bounded-native-msaa2-source/1','actual_base_source_receipt_sha256':'a4f0f17a16a4ffd9dfb938aaee45aaf1312ee091ea3722f0952a87e2f19e0a0e','actual_base_import_sha256':'a0616314a576d7d46ceb9771904287d5084f08450c3c0f4707f03d4103e1f6ef','base_view_sha256':BASE,'new_view_sha256':sha(a),'changed_source_paths':[V],'private_opt_in':'--r210-native-msaa2-private','default_off':True,'same_original_R202_SSAA_no_combine':True,'max_coverage_slots':1050000,'max_attachment_payload_bytes':8400000,'actual_r197_receipt_sha256':'0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d','engine_docs':['https://docs.godotengine.org/en/4.6/tutorials/rendering/renderers.html','https://docs.godotengine.org/en/4.6/tutorials/export/exporting_for_web.html','https://docs.godotengine.org/en/4.6/tutorials/3d/3d_antialiasing.html','https://docs.godotengine.org/en/4.6/classes/class_viewport.html','https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/gles3/storage/render_scene_buffers_gles3.cpp'],'actual_runtime':False,'actual_browser':False,'actual_gpu_samples':False,'actual_raster':False,'public':False}
 (O/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
