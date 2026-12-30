from pathlib import Path
import hashlib,json
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent
A=W/'vc-r165-six-native-economy-diagnosis';B=W/'vc-r165-six-ordinary-paid-growth-actual';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
r=read(A/'source-receipt.json','94a53ceffcf98eafe4e22b4b31a7b749b8dde57452d59542a20753e4114a5eb5')
a=read(B/'actual-native-receipt.json','fde8759e5f4d9c85e8ee250fa681de7a5e5958a72ecb4123df750b12f520eee3')
assert a['verdict']=='PASS' and a['actual']['ticks']==2810 and a['actual']['pass']
assert sha(B/'native.log')=='47a5e1c9d0ef613951d0edfebbd7f1ef815add97e975391254988f9c6ab4888b'
actual=a['actual']
assert [x['workers'] for x in actual['end'] if x['seat']>0]==[8,8,8,9,8]
events=actual['actual_planned_civilian_events']
assert any(x['action']=='plan_end' and x['seat']==2 and x['started']==2237 and x['tick']==2289 and x['deadline']==2367 and x['reason']=='existing_idle_home_worker_priority' for x in events)
assert any(x['action']=='plan_end' and x['seat']==3 and x['started']==2549 and x['tick']==2562 and x['deadline']==2679 and x['reason']=='ordinary_not_reached' for x in events)
assert any(x['worker']==117 and x['seat']==4 and x['material']==1 and x['amount']==8 and x['tick']==2810 and x['planned'] for x in actual['actual_new_worker_deposits'])
assert actual['actual_first_ordinary_gate_counts_by_seat']['1']['minimum_field_or_guard_cover']==157 and actual['actual_first_ordinary_gate_counts_by_seat']['2']['minimum_field_or_guard_cover']==151
n='frontier_r46_parallel_fronts_ai.gd';old=r['overlay'][n]['sha256'];assert sha(A/n)==old and sha(P/n)==old
s=(A/n).read_text()
def sub(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1)
# Only plan lifecycle/diagnostic evidence changes. Existing hard context,
# native fees, other model sources and actual eligibility remain exact.
sub('''	_r165_record(seat,"plan_end",{"reason":why,"started":row.started,"deadline":row.until,"bank":match_state.bank(seat)})''','''	_r165_record(seat,"plan_end",{"reason":why,"started":row.started,"deadline":row.until,"bank":match_state.bank(seat),"pause_count":int(row.get("pause_count",0)),"resume_count":int(row.get("resume_count",0))})''')
anchor='func _r165_result(reason:String,details:Dictionary={})->Dictionary:'
sub(anchor,'''## R176: a temporary interruption is not a failed investment. Keep the
## original unextended deadline only as inactive intent, never a locked
## bank or a spend while ordinary/current eligibility is absent.
const R176_TRANSIENT_CONTEXT=["existing_idle_home_worker_priority","actual_recruit_queue_active"]
func _r176_pause_intent(seat:int,why:String,current:Dictionary)->bool:
	if not r165_plan.has(seat):return false
	var g=match_state
	var plan:Dictionary=r165_plan[seat]
	if g.ticks>=int(plan.until):
		_r165_release(seat,"deadline_while_paused")
		return false
	# Only already authenticated current context or two explicitly
	# temporary reasons after hard scope, guard, counter and civic checks.
	# No authority can be inferred from a previous frame or saved plan.
	if current.get("reason","")!="eligible" and current.get("reason","") not in R176_TRANSIENT_CONTEXT:
		_r165_release(seat,String(current.get("reason","hard_context_lost")))
		return false
	if not plan.get("paused",false) or plan.get("pause_reason","")!=why:
		plan["paused"]=true
		plan["pause_reason"]=why
		plan["pause_count"]=int(plan.get("pause_count",0))+1
		plan["last_pause_tick"]=g.ticks
		r165_plan[seat]=plan
		_r165_record(seat,"plan_pause",{"reason":why,"context_reason":current.reason,"started":plan.started,"deadline":plan.until,"pause_count":plan.pause_count,"bank":g.bank(seat),"native_worker_ready":g.players[seat].worker_ready,"inactive_intent_only":true})
	return true

func _r176_pause_without_ordinary(seat:int,p:Dictionary,why:String,ordinary:Dictionary)->bool:
	if not r165_plan.has(seat):return false
	# Re-check actual fresh hard gates but do NOT create a plan, defer a
	# recruit or make a payment outside an actual ordinary callback.
	var current:Dictionary=_r165_context(seat,p,_owned_facility(seat,"barracks"),ordinary.kind,false)
	return _r176_pause_intent(seat,why,current)

func _r176_resume_intent(seat:int,current:Dictionary):
	if not r165_plan.has(seat):return
	var g=match_state
	var plan:Dictionary=r165_plan[seat]
	if not plan.get("paused",false):return
	# Caller has just revalidated every original hard gate and deadline
	# on a genuine ordinary (or full-army) decision. No payment implied.
	if current.reason!="eligible" or g.ticks>=int(plan.until):return
	plan["paused"]=false
	plan["resume_count"]=int(plan.get("resume_count",0))+1
	r165_plan[seat]=plan
	_r165_record(seat,"plan_resume",{"prior_pause_reason":plan.get("pause_reason",""),"started":plan.started,"deadline":plan.until,"resume_count":plan.resume_count,"pause_count":int(plan.get("pause_count",0)),"bank":g.bank(seat),"native_worker_ready":g.players[seat].worker_ready,"fresh_ordinary_context":true})

'''+anchor)
sub('''	if row.reason!="eligible":
		_r165_release(seat,row.reason)
		return row''','''	if row.reason!="eligible":
		if row.reason in R176_TRANSIENT_CONTEXT:
			if _r176_pause_intent(seat,row.reason,row):row["r176_intent_paused"]=true
		else:_r165_release(seat,row.reason)
		return row''')
sub('''	if not r165_plan.has(seat):
		r165_plan[seat]={"started":g.ticks,"until":g.ticks+R165_WINDOW_TICKS}
		_r165_record(seat,"plan_start",row)
	return row''','''	if not r165_plan.has(seat):
		r165_plan[seat]={"started":g.ticks,"until":g.ticks+R165_WINDOW_TICKS,"paused":false,"pause_count":0,"resume_count":0}
		var start_row:Dictionary=row.duplicate(true)
		start_row["started"]=g.ticks;start_row["deadline"]=g.ticks+R165_WINDOW_TICKS
		_r165_record(seat,"plan_start",start_row)
	_r176_resume_intent(seat,row)
	return row''')
sub('''	if current.reason!="eligible":
		_r165_release(seat,current.reason)
		_r165_note(seat,current.reason,current)
		return''','''	if current.reason!="eligible":
		if current.reason in R176_TRANSIENT_CONTEXT:
			if _r176_pause_intent(seat,current.reason,current):current["r176_intent_paused"]=true
		else:_r165_release(seat,current.reason)
		_r165_note(seat,current.reason,current)
		return''')
sub('''	if not r165_plan.has(seat) or g.ticks>=int(r165_plan[seat].until):
		_r165_release(seat,"deadline")
		_r165_note(seat,"plan_deadline",current)
		return''','''	if not r165_plan.has(seat) or g.ticks>=int(r165_plan[seat].until):
		_r165_release(seat,"deadline")
		_r165_note(seat,"plan_deadline",current)
		return
	if r165_plan[seat].get("paused",false):
		_r165_note(seat,"inactive_intent_cannot_commit",current)
		return''')
sub('''	var before:Array=g.bank(seat)
	var pop:int=g.worker_population(seat)
	if not g.hire_worker(seat):''','''	var before:Array=g.bank(seat)
	var pop:int=g.worker_population(seat)
	var plan:Dictionary=r165_plan[seat].duplicate(true)
	if not g.hire_worker(seat):''')
sub('''"r165_actual_wood_collectors":current.actual_wood_collectors})''','''"r165_actual_wood_collectors":current.actual_wood_collectors,"r176_plan_started":plan.started,"r176_plan_deadline":plan.until,"r176_pause_count":int(plan.get("pause_count",0)),"r176_resume_count":int(plan.get("resume_count",0))})''')
sub('''"ready":p.worker_ready,"field":current.field})
	_r165_release(seat,"paid_worker")''','''"ready":p.worker_ready,"field":current.field,"r176_plan_started":plan.started,"r176_plan_deadline":plan.until,"r176_resume_count":int(plan.get("resume_count",0))})
	_r165_release(seat,"paid_worker")''')
sub('''	if not unchanged_spend or not unchanged_outer:
		_r165_release(seat,"inherited_priority")
		_r165_note(seat,"inherited_paid_priority" if not unchanged_spend else "inherited_outer_work_priority",{"bank_before":before,"bank_after":g.bank(seat),"field":ordinary.field,"age":p.age,"initial_ordinary_gate":r165_candidate.get("reason","not_reached")})
	elif r165_candidate.is_empty():
		_r165_release(seat,"ordinary_not_reached")
		_r165_note(seat,"ordinary_not_reached",{"bank":g.bank(seat),"field":ordinary.field,"age":p.age})''','''	if not unchanged_spend or not unchanged_outer:
		# An actual higher-priority payment always ends the plan. An
		# inherited no-fee outer action may suspend only an existing
		# plan if all other current hard gates still allow it.
		var paused:bool=false
		if not unchanged_spend:_r165_release(seat,"inherited_priority")
		else:paused=_r176_pause_without_ordinary(seat,p,"inherited_outer_work_priority",ordinary)
		_r165_note(seat,"inherited_paid_priority" if not unchanged_spend else "inherited_outer_work_priority",{"bank_before":before,"bank_after":g.bank(seat),"field":ordinary.field,"age":p.age,"initial_ordinary_gate":r165_candidate.get("reason","not_reached"),"r176_intent_paused":paused})
	elif r165_candidate.is_empty():
		var paused:bool=_r176_pause_without_ordinary(seat,p,"ordinary_not_reached",ordinary)
		_r165_note(seat,"ordinary_not_reached",{"bank":g.bank(seat),"field":ordinary.field,"age":p.age,"r176_intent_paused":paused})''')
# Explicit no old-logic changes to R165 current authority function.
prior=(A/n).read_text();key='func _r165_context(';end='func _r165_prepare_decision('
assert prior[prior.index(key):prior.index(end)]==s[s.index(key):s.index(end)]
assert 'const R165_WINDOW_TICKS:=130' in s and 'const R165_COOLDOWN_TICKS:=260' in s and s.count('g.hire_worker(seat)')==1
(D/n).write_text(s)
print('R176 source',sha(D/n))
