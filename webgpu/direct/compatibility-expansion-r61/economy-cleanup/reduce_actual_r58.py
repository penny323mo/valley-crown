#!/usr/bin/env python3
"""Reduce original actual evidence; never modifies run logs or emits PASS receipt."""
from pathlib import Path
import hashlib,json
src=Path('/tmp/vc-r58-prep/native-economy-route/attempt')
runtime=(src/'runtime.log').read_bytes()
imp=(src/'import.log').read_bytes()
assert hashlib.sha256(runtime).hexdigest()=='2c709ae0e5cbdf5ed1f82348a9706e9850131bec6932f74fb632943216f0d4d0'
assert hashlib.sha256(imp).hexdigest()=='706a6548360271a48c65489161abef7a177c11a354871b15fc108f647b8204b6'
lines=runtime.decode().splitlines()
assert lines[0].startswith("Godot Engine v4.6.3.stable")
pfx="R58_SIX_ECONOMY_ACTUAL "
receipts=[json.loads(l[len(pfx):]) for l in lines if l.startswith(pfx)]
assert len(receipts)==1
r=receipts[0]
assert r['pass'] is True and r['hold']==''
errors=[l for l in lines if l.startswith("ERROR:") or l.startswith("WARNING: ObjectDB")]
assert errors==["WARNING: ObjectDB instances leaked at exit (run with --verbose for details).","ERROR: 10 resources still in use at exit (run with --verbose for details)."]
assert not (src/'receipt.json').exists()
def fee(row,cost):
 assert [a-b for a,b in zip(row['before'],row['after'])]==cost
fee(r['worker_order'],[35,15,0]); fee(r['barracks_order'],[0,70,0]);fee(r['age2_payment'],[80,60,30]);fee(r['housing_order'],[0,45,0])
assert len(r['opening_seats'])==6 and all(row['seat']==i and row['bank']==[115,110,24] and row['home_stocks']==[660,840,240] and row['workers']==7 and row['troops']==2 for i,row in enumerate(r['opening_seats']))
a=r['alternate_haul'];p=a['policy'];assert a['old_kind']==0 and a['new_kind']==1 and a['old_node']!=a['new_node'] and a['native_steps']==5
assert p['accepted'] and p['bank_before']==p['bank_after']==[80,25,24] and p['quota']['pressure']==[0,35,6]
deposits=r['actual_deposits']
assert all(d['worker']==a['worker'] and d['amount']>0 for d in deposits)
assert len(deposits)==15 and sum(x['amount'] for x in deposits)==120 and deposits[0]['tick']==39 and deposits[-1]['tick']==515
assert r['age']==2 and r['progression_tick']==204 and r['age2_payment']['ready_tick']==384 and r['housing_order']['radial_steps']==20 and r['housing_order']['reserved_cells']==13 and r['housing_complete']['actual_cap_after']==[15,20]
report={
 "evidence_kind":"actual native runtime log reduction; not formal proof receipt",
 "overall":"HOLD_CLEANUP_FAILURE","gameplay_line_pass":True,"cleanup_pass":False,
 "godot":lines[0],"source_log_sha256":hashlib.sha256(runtime).hexdigest(),"import_log_sha256":hashlib.sha256(imp).hexdigest(),
 "formal_receipt_emitted":False,"cleanup_errors":errors,
 "actual_openings":{"count":6,"per_seat_stocks":[660,840,240],"per_seat_bank":[115,110,24],"per_seat_workers":7,"per_seat_troops":2},
 "actual_paid_hire":r['worker_order'],"actual_paid_barracks":r['barracks_order'],
 "actual_alternate":{"worker":a['worker'],"old_food_node":a['old_node'],"new_wood_node":a['new_node'],"native_path_steps":a['native_steps'],"bank_before_after":p['bank_before'],"wood_deficit":p['quota']['pressure'][1]},
 "actual_wood_deposits":{"count":len(deposits),"total":sum(x['amount'] for x in deposits),"before_age_payment":sum(d['amount'] for d in deposits if d['tick']<=r['progression_tick']),"first_tick":deposits[0]['tick'],"last_tick":deposits[-1]['tick']},
 "actual_paid_age2":r['age2_payment'],"actual_age":r['age'],"actual_paid_house":r['housing_order'],"actual_house_completed":r['housing_complete'],
 "scope":"controlled seat-1 proof; not autonomous full-match, balancing beyond equal opening stock, rendering, web, iPhone, deployment or screenshot"
}
print(json.dumps(report,indent=2))
