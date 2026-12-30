extends SceneTree
## Supplied native proof, NOT executed. No disk slot/user data or live apply.
const Entry=preload("res://frontier_r51_spacing_entry.gd")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Ext=preload("res://frontier_r67_four_policy_checkpoint.gd")
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish(detail:Dictionary):
	detail.merge({"pass":failures.is_empty(),"failures":failures,"scope":"pure model/AI-bound policy extension only; no base restore, fog, slot IO, browser or save button","public":false})
	print("R67_FOUR_POLICY_EXTENSION_PROOF ",JSON.stringify(detail));quit(0 if failures.is_empty() else 1)
func with_policy(text:String,policy:Dictionary)->String:
	var env:Dictionary=JSON.parse_string(text)
	var b:Dictionary=JSON.parse_string(env.body)
	var encoded:=Ext._pack(policy)
	if not encoded.ok:return ""
	b.policy=encoded.text;env.body=JSON.stringify(b);env.sha256=env.body.sha256_text()
	return JSON.stringify(env)
func run():
	var initial:=Entry.start(Scope.PRESET,4,1)
	if not check(initial.get("ok",false),"real exact R50/R66 controller"):finish({});return
	var g=initial.model;var ai=initial.bot
	g.traffic_trace_enabled=true
	for i:int in 80:
		g.advance_ticks(1);ai.update()
	var core:=Ext.base_fingerprint(g,ai)
	var cap:=Ext.capture(g,ai)
	if not check(cap.ok,"actual policy extension capture "+cap.get("error","")):finish({"tick":g.ticks});return
	var read:=Ext.decode(g,ai,cap.text)
	if not check(read.ok,"actual typed decode "+read.get("error","")):finish({"tick":g.ticks});return
	check(read.policy.traffic_states==g.traffic_states and not g.traffic_states.is_empty(),"actual traffic waiting/replan state exactly preserved")
	check(read.policy.traffic_idle_yields==g.traffic_idle_yields and read.policy.traffic_events==g.traffic_events,"exact traffic cooldown and receipts")
	check(read.policy.throughput_plans==g.throughput_plans and read.policy.throughput_counts==g.throughput_counts and read.policy.throughput_hold_samples==g.throughput_hold_samples,"exact R50 reservation observations")
	check(read.policy.tactical_plans==ai.tactical_reform.plans and read.policy.tactical_cooldown==ai.tactical_reform.cooldown and read.policy.reform_visited==ai._reform_visited,"exact R66 tactical state data")
	check(Ext.base_fingerprint(g,ai)==core,"codec does not mutate actual model or inherited AI")
	var wrong:Dictionary=read.policy.duplicate(true)
	wrong.tactical_cooldown[0]=g.ticks+1
	check(not Ext.decode(g,ai,with_policy(cap.text,wrong)).ok,"valid SHA but forbidden human AI seat rejected")
	if not g.traffic_states.is_empty():
		wrong=read.policy.duplicate(true);wrong.traffic_states[wrong.traffic_states.keys()[0]].attempts=g.MAX_REPLANS+1
		check(not Ext.decode(g,ai,with_policy(cap.text,wrong)).ok,"valid SHA but illegal replan budget rejected")
	check(not Ext.decode(g,ai,cap.text.replace(Ext.FORMAT,"valley-crown-match-civic-crossroads-timber-v1")).ok,"legacy format rejected")
	check(not Ext.decode(g,ai,cap.text+" ").ok,"noncanonical header rejected")
	var captured_tick:int=g.ticks
	var plans:int=read.policy.tactical_plans.size()
	g.advance_ticks(1);ai.update()
	check(not Ext.decode(g,ai,cap.text).ok,"actual advanced native model not allowed as previous core")
	finish({"capture_tick":captured_tick,"next_tick":g.ticks,"policy_bytes":cap.text.to_utf8_buffer().size(),"capture_sha256":cap.text.sha256_text(),"actual_reform_plans":plans,"detached_apply_supported":false})
