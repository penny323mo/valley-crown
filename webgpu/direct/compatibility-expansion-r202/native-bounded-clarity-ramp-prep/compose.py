#!/usr/bin/env python3
"""Exact R196 private native 3D incremental quality source-only overlay."""
import pathlib,hashlib,json,difflib
W=pathlib.Path('/workspace/scratch/539b1a9434de')
O=pathlib.Path(__file__).resolve().parent
S=W/'vc-r196-integrated-field-roof-wool-helmet-private-source'
V='frontier_r51_spacing_view.gd'
H='frontier_r161_native_render_quality.gd'
BASE='20b408f38dc22585a8191395430e80b81c0254f4655e8c13dff3d93de76c5c79'
HH='c2f1397d4009380a33cf9d88c2f328e94982f3ce84736255794368a7e4934fb0'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def rep(t,a,b):
 need(t.count(a)==1,'unique exact quality anchor '+a[:90]);return t.replace(a,b,1)
def patch(t):
 t=rep(t,'const R174_STAGE_DEADLINE_MS:=45000\n','''const R174_STAGE_DEADLINE_MS:=45000
# R202: smaller real 3D target allocation steps. Same R161 axis/pixel cap,
# same original post-draw stability, same native camera/input coordinates.
const R202_QUALITY_STEPS:Array[float]=[1.05,1.15,1.25,1.30,1.40]
var r202_late_reassessment_used:=false
var r202_quality_prior_cap:=1.0
var r202_late_steady_frames:int=0
var r202_late_steady_start_ms:int=0
var r202_late_last_frame_ms:int=0
''')
 t=rep(t,'\tr174_quality_reason="title_or_unmounted"\nfunc _r174_begin_stage','''\tr174_quality_reason="title_or_unmounted"
 r202_late_reassessment_used=false;r202_quality_prior_cap=1.0
 r202_late_steady_frames=0;r202_late_steady_start_ms=0;r202_late_last_frame_ms=0
func _r174_begin_stage'''.replace('\n ','\n\t'))
 start=t.index('func _r174_quality_post_draw()->void:')
 end=t.index('func _r174_promote_quality(',start)
 old=t[start:end]
 need(old.count('R174_STEADY_MAX_GAP_MS')==1 and old.count('held_stage_deadline')==2 and old.count('var next_cap:=1.25 if r174_stage_cap<1.25 else 1.4')==1,'exact original current quality flow')
 new='''func _r174_quality_post_draw()->void:
 if not R161NativeQuality.enabled() or not _r126_quality_enabled() or r174_quality_model==0:return
 if not r161_high_requested or r174_stage_cap>=1.4 or r174_quality_reason in ["target_budget_limit","promotion_deferred"]:return
 if not SpacingScope.active_view(self) or sim.get_instance_id()!=r174_quality_model:return
 var now:=Time.get_ticks_msec()
 var late_base_reassessment:bool=r174_quality_reason=="held_stage_deadline"
 if late_base_reassessment:
  # Initial boot can be busy while real native art is loaded. A held base
  # is not an allocation failure. Permit one later opportunity, ONLY if
  # still at 1x and the SAME genuine stability gate actually becomes true.
  # No timer retry, no forced action, no late promotion after a raised stage.
  if r202_late_reassessment_used or not is_equal_approx(r174_stage_cap,1.0):return
  if r202_late_last_frame_ms==0 or now-r202_late_last_frame_ms>R174_STEADY_MAX_GAP_MS:
   r202_late_steady_start_ms=now;r202_late_steady_frames=0
  r202_late_last_frame_ms=now;r202_late_steady_frames+=1
  if r202_late_steady_frames<R174_STARTUP_MIN_FRAMES or now-r202_late_steady_start_ms<R174_STARTUP_MIN_MS:return
 else:
  if now-r174_stage_started_ms>R174_STAGE_DEADLINE_MS:
   r174_quality_reason="held_stage_deadline"
   r202_late_steady_frames=0;r202_late_steady_start_ms=0;r202_late_last_frame_ms=0
   if is_instance_valid(pause_ui) and is_instance_valid(pause_ui.quality_button):
    pause_ui.quality_button.text="畫質：維持目前（未達穩定）"
   return
  if r174_last_frame_ms==0 or now-r174_last_frame_ms>R174_STEADY_MAX_GAP_MS:
   r174_steady_start_ms=now;r174_steady_frames=0
  r174_last_frame_ms=now;r174_steady_frames+=1;r174_total_frames+=1
  if r174_steady_frames<R174_STARTUP_MIN_FRAMES or now-r174_steady_start_ms<R174_STARTUP_MIN_MS:return
 # Existing actual canvas and native input safety gate. No active-pointer
 # resize, no logical viewport, light, texture LOD, or command changes.
 var b:Dictionary=R161NativeQuality.read_canvas()
 if b.get("schema","")!="vc-r161-native-canvas-budget/1" or int(b.get("activePointerCount",-1))!=0 or b.get("pendingResize",true):return
 if _r126_actual_canvas_backing()!=r174_quality_backing:
  _r126_apply_default_render_quality();return
 if not bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)):return
 # Choose the smallest strictly larger real scale that fits the existing
 # exact budget. Never spend a stage on a same-size or unsupported target.
 var next_cap:=0.0
 var live_scale:float=get_viewport().scaling_3d_scale
 for step:float in R202_QUALITY_STEPS:
  if step<=r174_stage_cap+0.0001:continue
  var selected:float=R161NativeQuality.select(r174_quality_backing,true,step)
  if selected>live_scale+0.0001:
   next_cap=step;break
 if next_cap<=0.0:
  r174_quality_reason="target_budget_limit";return
 if late_base_reassessment:r202_late_reassessment_used=true
 r202_quality_prior_cap=r174_stage_cap
 r174_stage_cap=next_cap
 _r174_begin_stage("promotion_deferred")
 call_deferred("_r174_promote_quality",r174_quality_model,r174_quality_backing,next_cap)
'''
 # Translate leading 1-space units from local literal to existing tabs.
 def tabs(line):
  n=len(line)-len(line.lstrip(' '));return '\t'*n+line[n:]
 new='\n'.join(tabs(l) for l in new.split('\n'))
 t=rep(t,old,new)
 t=rep(t,'\t\tr174_stage_cap=1.0 if cap==1.25 else 1.25\n\t\t_r174_begin_stage("promotion_deferred_for_touch");return','''\t\tr174_stage_cap=r202_quality_prior_cap
\t\t_r174_begin_stage("promotion_deferred_for_touch");return''')
 # Real property after apply: only a strictly larger actual configured
 # scale makes a new target stage. No attempt to claim GPU attachment.
 t=rep(t,'\t_r174_begin_stage("high_target_selected" if cap>=1.4 else "intermediate_stage_selected")','''\tif get_viewport().scaling_3d_scale<=r202_quality_prior_cap+0.0001:
\t\tr174_quality_reason="target_budget_limit";return
\t_r174_begin_stage("high_target_selected" if cap>=1.4 else "intermediate_stage_selected")''')
 t=rep(t,'\t\tr174_stage_cap=1.0\n\t\t_r174_begin_stage("manual_high_requested" if r161_high_requested else "manual_standard_requested")','''\t\tr174_stage_cap=1.0
\t\tr202_quality_prior_cap=1.0;r202_late_reassessment_used=false
\t\tr202_late_steady_frames=0;r202_late_steady_start_ms=0;r202_late_last_frame_ms=0
\t\t_r174_begin_stage("manual_high_requested" if r161_high_requested else "manual_standard_requested")''')
 t=rep(t,'\treturn row\n# R130 private native light rig.','''\tif R161NativeQuality.enabled():
\t\trow["r202_incremental_clarity"]={"schema":"vc-r202-native-small-step-clarity/1","actual_stage_steps":R202_QUALITY_STEPS.duplicate(),"actual_previous_stage_cap":r202_quality_prior_cap,"actual_late_reassessment_used":r202_late_reassessment_used,"actual_late_steady_post_draw_count":r202_late_steady_frames,"actual_late_steady_window_ms":maxi(0,r202_late_last_frame_ms-r202_late_steady_start_ms) if r202_late_steady_start_ms>0 else 0,"actual_original_stability_gate_preserved":true,"actual_render_target_setting":get_viewport().scaling_3d_scale,"actual_gpu_completion_verified":false,"physical_phone_verified":false}
\treturn row
# R130 private native light rig.''')
 return t
def main():
 b=(S/'project'/V).read_bytes();h=(S/'project'/H).read_bytes()
 need(sha(b)==BASE and sha(h)==HH,'exact R196 frozen view/helper')
 a=patch(b.decode()).encode()
 (O/V).write_bytes(a)
 (O/'view-additive.patch').write_text(''.join(difflib.unified_diff(b.decode().splitlines(True),a.decode().splitlines(True),fromfile='a/'+V,tofile='b/'+V)))
 r={'schema':'vc-r202-native-small-step-clarity-source/1','actual_base_source_receipt_sha256':'9961d981822f0ae88fd7bad8c4c51b1eb529bb1e75acd2dea204372da7e0daf4','actual_base_import_sha256':'78d5403ae96a3ab5956ba9174b8d4c1b283b7f3af8394dca3753c55e2fa11e44','base_view_sha256':BASE,'new_view_sha256':sha(a),'unchanged_r161_helper_sha256':HH,'changed_source_paths':[V],'actual_stage_steps':[1.05,1.15,1.25,1.30,1.40],'original_max_gap_ms':500,'original_minimum_steady_post_draws':8,'original_minimum_steady_ms':2000,'original_stage_deadline_ms':45000,'single_late_base_reassessment_only':True,'retained_exact_native_pixel_budget':1050000,'retained_exact_axis_budget':1440,'no_camera_input_msaa_texture_or_gameplay_changes':True,'actual_Godot_runtime':False,'actual_browser':False,'actual_raster':False,'public':False}
 (O/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
