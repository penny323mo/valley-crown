from pathlib import Path
import hashlib,difflib
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r258-integrated-private-source/project';V=P/'frontier_r51_spacing_view.gd';B=P/'frontier_r83_startup_transition_bridge.gd';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V)=='774d2b0206c985c6747aae1caba20c730e95cf052fd71beb82098f39957e1a5b' and sha(B)=='c1ed1275212f19e47047e3d220dd7407b20fd3146b263c79775125190130b25d'
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def patch_view(s):
 anchor='func _r255_extended_loading_requested()->bool:\n'
 return one(s,anchor,'''# R261 compact current IBL receipt: not the heavy full-art timer. It is
# sampled exactly once beside the real existing native host packet on its
# own root pulse. No new Timer, renderer, data refresh, commands or frame.
func r261_native_ibl_pulse_receipt(bridge,packet:Dictionary)->Dictionary:
	if not _r255_extended_loading_requested() or not SpacingScope.active_view(self) or not is_instance_valid(bridge) or not is_same(bridge,spacing_render_bridge) or not bridge.passive_native_readback or not bridge._clock_live():return {}
	if not packet.get("active",false) or packet.get("schema","")!="vc-r83-four-watchdog-pulse-transition/1" or not packet.get("input_allowed",false) or packet.get("paused",true) or transition_pending or title_active or not is_processing() or r252_loading:return {}
	var model_id:int=sim.get_instance_id()
	var lease:Dictionary=packet.get("presentation_lease",{})
	var transition:Dictionary=packet.get("startup_transition",{})
	var offer:Dictionary=lease.get("offer",{})
	var sid:int=int(packet.get("session",0))
	var sequence:int=int(packet.get("sequence",0))
	var tick:int=int(packet.get("tick",-1))
	if sid<=0 or sequence<=0 or tick<0 or tick!=sim.ticks or bridge.last_model_id!=model_id or int(bridge.epoch)!=sid or lease.get("state","")!="native" or lease.get("actual_viewport_disable_3d",true) or transition.get("state","")!="native" or transition.get("native_changed_process",true) or str(offer.get("model_instance",""))!=str(model_id) or int(offer.get("session",0))!=sid or int(offer.get("sequence",0))!=sequence or int(offer.get("tick",-1))!=tick:return {}
	var viewport:Viewport=get_viewport()
	if viewport.disable_3d or viewport.gui_disable_input:return {}
	# Live property reads only. The loading receipt is historical once-off
	# evidence, clearly separate from current actual environment binding.
	var sky_now:Dictionary=r220_ibl.receipt(self)
	return {"schema":"vc-r261-native-current-ibl-pulse/1","active":true,"actual_session":sid,"actual_sequence":sequence,"actual_tick":tick,"actual_model_instance":str(model_id),"actual_native_pulse":bridge.transition_clock_pulses,"actual_native_pulse_ms":bridge.transition_last_pulse_ms,"actual_native_packet_offer_bound":true,"actual_current_scene_scope":true,"actual_process_running":is_processing(),"actual_input_released":not viewport.gui_disable_input,"actual_native_msaa_property":int(viewport.msaa_3d),"actual_native_render_scale":viewport.scaling_3d_scale,"actual_camera_instance":str(camera.get_instance_id()),"actual_live_ibl":sky_now,"actual_loading_receipt_historical":r252_load_receipt.duplicate(true),"actual_observation_only":true,"actual_no_full_art_claim":true,"actual_gpu_sample_verified":false,"actual_raster_verified":false,"actual_phone_verified":false}

'''+anchor)
def patch_bridge(s):
 s=one(s,'var passive_native_readback:bool=false\n', 'var passive_native_readback:bool=false\nvar r261_compact_ibl_published:=false\n')
 s=one(s,'\tlast_publish_ms=now\n\t_send({"schema":R83_WIRE,"type":"snapshot","snapshot":snapshot()})','''	last_publish_ms=now
	var packet:Dictionary=snapshot()
	# Same original packet and pulse, never a second snapshot/session call.
	# It is observed before ordinary host transport; a browser witness must
	# require exact accepted host session/sequence/tick/model identity.
	_r261_publish_compact_ibl(packet)
	_send({"schema":R83_WIRE,"type":"snapshot","snapshot":packet})

func _r261_clear_compact_ibl()->void:
	if not r261_compact_ibl_published:return
	r261_compact_ibl_published=false
	if OS.has_feature("web"):JavaScriptBridge.eval("window.ValleyCrownR261NativeSkyReadback=null;",true)

func _r261_publish_compact_ibl(packet:Dictionary)->void:
	var g=v()
	if not passive_native_readback or not is_instance_valid(g) or not g.has_method("r261_native_ibl_pulse_receipt"):
		_r261_clear_compact_ibl();return
	var row:Dictionary=g.r261_native_ibl_pulse_receipt(self,packet)
	if row.is_empty():
		_r261_clear_compact_ibl();return
	# Bounded small object, no hidden scene data, no host wire change. The
	# JS timestamp is set at actual publication, not copied from full art.
	var encoded:String=JSON.stringify(row)
	if encoded.to_utf8_buffer().size()>8192:
		_r261_clear_compact_ibl();return
	JavaScriptBridge.eval("window.ValleyCrownR261NativeSkyReadback="+encoded+";window.ValleyCrownR261NativeSkyReadback.actual_browser_published_ms=performance.now();",true)
	r261_compact_ibl_published=true''')
 s=one(s,'func dispose():\n\t_clear_pending_startup()', 'func dispose():\n\t_r261_clear_compact_ibl()\n\t_clear_pending_startup()')
 return s
if __name__=='__main__':
 for p,f in [(V,patch_view),(B,patch_bridge)]:
  o=p.read_text();n=f(o);(D/p.name).write_text(n);(D/(p.stem+'.patch')).write_text(''.join(difflib.unified_diff(o.splitlines(True),n.splitlines(True),fromfile=p.name,tofile=p.name)));print(p.name,sha(D/p.name))
