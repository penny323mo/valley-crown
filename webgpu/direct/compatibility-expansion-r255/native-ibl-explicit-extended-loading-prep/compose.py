from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent;V=W/'vc-r253-integrated-private-source/project/frontier_r51_spacing_view.gd';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V)=='8edb9f0dfa4ca63c86450bba32b8d26e13ee84055343b9f903e0ec6c5547c910'
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def patch_view(s):
 s=one(s,'const R252_LOAD_LIMIT_MS:=1500\nvar r252_loading', '''const R252_LOAD_LIMIT_MS:=1500
# R255 separate deliberate private quality/loading tradeoff, grounded in the
# actual R254 one-time 6136ms CPU-observed loading draw; no active retry.
const R255_EXTENDED_LOAD_ARG="--r255-native-sky-extended-loading-private"
const R255_EXTENDED_LOAD_LIMIT_MS:=8000
var r252_load_limit_ms:int=R252_LOAD_LIMIT_MS
var r252_loading''')
 s=one(s,'func _r252_prepare_fresh_loading()->bool:\n\tif not R220SkyIBL.loading_requested():return false\n\tvar backing', '''func _r255_extended_loading_requested()->bool:
	return R220SkyIBL.loading_requested() and R255_EXTENDED_LOAD_ARG in OS.get_cmdline_user_args()
func _r252_prepare_fresh_loading()->bool:
	if not R220SkyIBL.loading_requested():return false
	var extended:bool=_r255_extended_loading_requested()
	# Freeze budget once for this actual model; ordinary R252 retains 1500ms.
	r252_load_limit_ms=R255_EXTENDED_LOAD_LIMIT_MS if extended else R252_LOAD_LIMIT_MS
	var before_request_ms:int=Time.get_ticks_msec()
	var backing''')
 s=one(s,'"actual_no_new_3d_viewport":true}\n\tif not r220_ibl.try_loading', '"actual_no_new_3d_viewport":true,"actual_loading_soft_limit_ms":r252_load_limit_ms,"actual_extended_loading_explicit":extended,"actual_extended_timer_includes_native_mount_request":extended,"actual_hard_deadline_guaranteed":false}\n\tif not r220_ibl.try_loading')
 s=one(s,'r252_load_started=Time.get_ticks_msec();r252_loading=true','r252_load_started=before_request_ms if extended else Time.get_ticks_msec();r252_loading=true')
 s=one(s,'var text:=Label.new();text.text="正在載入戰場光影…";', 'var text:=Label.new();text.text="正在準備高清戰場光影…" if extended else "正在載入戰場光影…";')
 s=one(s,'\tget_tree().create_timer(float(R252_LOAD_LIMIT_MS)/1000.,true,false,true).timeout.connect(_r252_loading_deadline.bind(r252_load_model,r252_load_world),CONNECT_ONE_SHOT)', '''	# The extended budget includes the real native environment request, not
	# just the first draw. Main/render thread stalls cannot be preempted by
	# a scene timer; actual elapsed is still checked before retention.
	var remaining_ms:int=maxi(1,r252_load_limit_ms-(Time.get_ticks_msec()-r252_load_started)) if extended else r252_load_limit_ms
	get_tree().create_timer(float(remaining_ms)/1000.,true,false,true).timeout.connect(_r252_loading_deadline.bind(r252_load_model,r252_load_world),CONNECT_ONE_SHOT)''')
 s=one(s,'\tvar elapsed:int=Time.get_ticks_msec()-r252_load_started\n\tvar backing', '\tvar elapsed:int=Time.get_ticks_msec()-r252_load_started\n\tvar limit_ms:int=r252_load_limit_ms\n\tvar backing')
 s=one(s,'and elapsed<=R252_LOAD_LIMIT_MS','and elapsed<=limit_ms')
 s=one(s,'func request_lab_new(count:int,wide:bool):\n\tif r148_continue_busy:return\n\tsuper.request_lab_new(count,wide)', '''func request_lab_new(count:int,wide:bool):
	if r148_continue_busy:return
	var show_extended_hint:bool=_r255_extended_loading_requested() and count==4 and wide and title_active and not lab_new_pending and not transition_pending and is_instance_valid(lab_status)
	super.request_lab_new(count,wide)
	# Existing native title callback already holds through the next process
	# frame, so give genuine loading status before the expensive build. No
	# promise that the browser compositor has painted this particular label.
	if show_extended_hint and lab_new_pending and is_instance_valid(lab_status):
		lab_status.text="正在準備高清光影 · 首次載入需數秒"''')
 return s
if __name__=='__main__':
 o=V.read_text();n=patch_view(o);(D/V.name).write_text(n);(D/'view-additive.patch').write_text(''.join(difflib.unified_diff(o.splitlines(True),n.splitlines(True),fromfile=V.name,tofile=V.name)));print(sha(D/V.name))
