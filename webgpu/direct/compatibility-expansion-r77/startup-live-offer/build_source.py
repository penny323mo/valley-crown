from pathlib import Path
import hashlib,json
p=Path('/workspace/scratch/539b1a9434de/vc-r74-four-native-hud-corrected-source/project')
old=Path('/tmp/vc-r69-prep/startup-transition/web')
out=Path(__file__).parent
def save(rel,s):
 (out/rel).write_text(s)
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
s=(p/'frontier_r69_startup_transition_bridge.gd').read_text().replace('R69','R77').replace('r69','r77')
s=s.replace('vc-r77-four-startup-transition/1','vc-r77-four-live-intent-transition/1').replace('vc-r77-frozen-visible-scene/1','vc-r77-atomic-frozen-visible-scene/1')
s=rep(s,'"startup_prepare":fields.append_array(["sequence","tick","token","explicit_user_opt_in"])','"startup_prepare":fields.append("explicit_user_opt_in")')
a=s.index('\t\tif q.explicit_user_opt_in!=true')
b=s.index('\n\t\ttransition_view=',a)
s=s[:a]+'''		var gates:=_startup_eligibility(q)
		if not gates.values().all(func(ok):return ok==true):
			var denied:=_transition_reply(false,"startup_live_intent_ineligible",id)
			denied["startup_eligibility"]=gates
			return denied'''+s[b:]
s=rep(s,'transition_nonce=("%s:%s:%s"%[q.token,id,Time.get_ticks_usec()]).sha256_text()','transition_nonce=("%s:%s:%s:%s"%[transition_session,transition_model,id,Time.get_ticks_usec()]).sha256_text()')
s=rep(s,'\t\toffers.erase(int(q.sequence))\n\t\treturn _transition_reply(true,transition_reason,id)','''		# This capability changes presentation only. The current native scene,
		# not the stale offer, is sampled by the new frozen snapshot below.
		var armed:=_transition_reply(true,transition_reason,id)
		armed["startup_eligibility"]=gates
		# Never report an accepted freeze if snapshot creation restored it.
		if transition_state!="preparing":
			armed["accepted"]=false;armed["reason"]=transition_reason
		return armed''')
mark='func _valid_transition_frame(q:Dictionary)->bool:'
s=rep(s,mark,'''func _startup_eligibility(q:Dictionary)->Dictionary:
	# Native samples these gates synchronously at the transition-only request.
	# No model/game command, stale actor identity, or old frame is attested.
	var g=v()
	var p:=_vp()
	var scoped:=scope()
	var scene_valid:=is_instance_valid(g)
	var clock_valid:=is_instance_valid(transition_clock)
	var gates:Dictionary={
		"explicit_opt_in":q.explicit_user_opt_in==true,
		"native_transition":transition_state=="native",
		"native_lease":state=="native",
		"same_session":int(q.session)==session(),
		"same_model":q.model_instance==_actual_model(),
		"native_scope":scoped,
		"lease_scope":_lease_scope(),
		"native_input_allowed":super.input_allowed(),
		"native_scene_valid":scene_valid,
		"native_viewport_valid":is_instance_valid(p),
		"native_3d_enabled":is_instance_valid(p) and not p.disable_3d,
		"native_can_process":scene_valid and g.can_process(),
		"native_process_not_disabled":scene_valid and g.process_mode!=Node.PROCESS_MODE_DISABLED,
		"watchdog_valid":clock_valid,
		"watchdog_running":clock_valid and not transition_clock.is_stopped(),
		"watchdog_always":clock_valid and transition_clock.process_mode==Node.PROCESS_MODE_ALWAYS,
		"watchdog_root":clock_valid and scene_valid and transition_clock.get_parent()==g.get_tree().root
	}
	if scoped:
		gates["not_orientation_suspended"]=not g.orientation_suspended
		gates["not_match_paused"]=not g.match_paused
		gates["no_debrief"]=g.debrief==null
		gates["no_match_menu"]=not g.match_menu_open()
		gates["no_expanded_map"]=not g.expanded_map_open()
		gates["no_lobby"]=not is_instance_valid(g.realm_lobby.layer)
		gates["no_winner"]=g.sim.winner<0
		gates["seat_live"]=g.sim._live(g.seat)
	return gates

'''+mark)
save('native/frontier_r77_startup_transition_bridge.gd',s)
s=(p/'frontier_r51_spacing_view.gd').read_text().replace('res://frontier_r69_startup_transition_bridge.gd','res://frontier_r77_startup_transition_bridge.gd')
save('native/frontier_r51_spacing_view.gd',s)
for name in ['r69-startup-admission.mjs','r58-four-hd-scene.mjs','r58-four-hd-integrate.mjs','boot-verified-r69-startup.mjs']:
 s=(old/name).read_text().replace('R69','R77').replace('r69','r77').replace('vc-r77-four-startup-transition/1','vc-r77-four-live-intent-transition/1').replace('vc-r77-frozen-visible-scene/1','vc-r77-atomic-frozen-visible-scene/1')
 if name=='r69-startup-admission.mjs':
  s=rep(s,"const o=frame.presentation_lease.offer;\n  return sendRequest({type:'startup_prepare',session:o.session,model_instance:o.model_instance,sequence:o.sequence,tick:o.tick,token:o.token,explicit_user_opt_in:true},true);","const o=frame.presentation_lease.offer;\n  // Transition-only intent, never a stale frame proof or gameplay command.\n  return sendRequest({type:'startup_prepare',session:o.session,model_instance:o.model_instance,explicit_user_opt_in:true},true);")
  s=rep(s,"[HOST,'ValleyCrownR61PresentationBridge'","[HOST,'ValleyCrownR69StartupLeaseBridge','ValleyCrownR61PresentationBridge'")
 if name=='r58-four-hd-integrate.mjs':
  a=s.index('  const prepDeadline=performance.now()+22000;');b=s.index('  freezePending=true;',a)
  s=s[:a]+'''  const prepDeadline=performance.now()+22000;
  let preparedSequence=-1;
  while(performance.now()<prepDeadline){
   assertSameCurrent();const current=client.snapshot;
   if(client.isFresh(1200)&&current.input_allowed&&paidReady(current)){
    preparedSequence=current.sequence;break;
   }
   await sleep();
  }
  if(preparedSequence<0)throw Error('R77 asset preparation HOLD');
  // Expensive paid preparation can block the browser/native loop. Allow
  // genuine subsequent publication, with no more expensive calls in the
  // gap; the actual native request atomically samples its own current scene.
  const intentDeadline=performance.now()+3000;
  let current=null;
  while(performance.now()<intentDeadline){
   assertSameCurrent();const s=client.snapshot;
   if(s.sequence>preparedSequence&&client.isFresh(1200)&&s.input_allowed){current=s;break;}
   await sleep();
  }
  if(!current)throw Error('R77 no fresh native publication after expensive preparation');
'''+s[b:]
  s=rep(s,'{reason:armed?.reason,status:t}','{reason:armed?.reason,gates:armed?.startup_eligibility??null,status:t}')
  # Prepare assets changed by live world? verify on frozen exact state before rendering, with actual bounded freeze; fail closed if unavailable.
  s=rep(s,'   const ready=scene.gpuFrameState(),before=scene.gpuFrameDiagnostics();','   if(!paidReady(frozen))throw Error("R77 actual frozen paid assets not ready");\n   const ready=scene.gpuFrameState(),before=scene.gpuFrameDiagnostics();')
 save('web/'+name.replace('r69','r77'),s)
