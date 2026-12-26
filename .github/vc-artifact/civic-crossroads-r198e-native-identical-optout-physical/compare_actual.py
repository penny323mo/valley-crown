"""Compare two independent actual noargs native engines; exact semantic
opt-out packet parity, except known instance IDs, sequence, visual phase."""
from pathlib import Path
import json,hashlib,sys
D=Path(sys.argv[1]);J=lambda p:json.loads(p.read_bytes());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows={}
for arm in ['old','new-optout','new']:
 d=D/arm;assert (d/'actual.exit').read_text().strip()=='0';r=J(d/'receipt.json');assert r['arm']==arm and not r['failures'] and r['native_only'] and not r['webgpu_rendered'];rows[arm]=r
for arm in rows:
 m=rows[arm]['result']['matched_opening'];assert m['frozen_tick']==1 and m['initial_tick'] in (0,1) and m['original_native_advance_steps']==1-m['initial_tick'] and m['actual_common_model_clock']
 assert all(x['tick_before']==x['tick_after']==1 for x in rows[arm]['trace'])
for arm in ('old','new-optout'):
 assert rows[arm]['result']['old_optout_raw_arm_cancel'] and rows[arm]['result']['optout_same_physical_paid'] and rows[arm]['actual_paid']
assert rows['new']['result']['wire_arm_cancel'] and rows['new']['actual_paid']
assert rows['new']['result']['actual_presentation_wire']['close'] and rows['new']['result']['actual_presentation_wire']['open'] and rows['new']['result']['actual_presentation_wire']['hidden_grand_denied']
assert all(rows['new']['result'][k] for k in ['old_arm_rejected_in_cancel_context','old_cancel_rejected_in_arm_context','request_replay_denied'])
def norm(s):
 s.pop('sequence')
 for row in s['actors']:
  if 'visual' in row:row['visual'].pop('phase',None)
 for k in ['commands','lifecycle_commands']:
  for row in s['hud'][k]:row.pop('token')
  s['hud'][k]=sorted(s['hud'][k],key=lambda x:json.dumps(x,sort_keys=True))
 return s
pair={}
for f in ['actual-optout-selected.json','actual-optout-armed.json','actual-optout-cancelled.json','actual-paid-housing.json']:
 a,b=(J(D/arm/f) for arm in ['old','new-optout'])
 assert all(row.get('method') not in ('presentation_control','grand_slot') for ss in (a,b) for k in ('commands','lifecycle_commands') for row in ss['hud'][k])
 assert norm(a)==norm(b),f
 pair[f]={arm:H(D/arm/f) for arm in ['old','new-optout']}
wire={}
for label in ('armed','cancelled'):
 n='actual-wire-'+label;pa=D/'new'/(n+'-settled-a.json');pb=D/'new'/(n+'-settled-b.json');a,b=J(pa),J(pb);ra=[r for r in a['hud']['commands'] if r.get('method')=='grand_slot'];rb=[r for r in b['hud']['commands'] if r.get('method')=='grand_slot']
 assert ra and ra==rb and norm(a)==norm(b),label
 wire[label]={'actual_immediate_sha256':H(D/'new'/(n+'-immediate.json')),'actual_settled_a_sha256':H(pa),'actual_settled_b_sha256':H(pb),'actual_stable':True}
for arm in rows:
 p=rows[arm]['result'];assert p['fee']==[0,45,0] and p['bank_after']==[p['bank_before'][0],p['bank_before'][1]-45,p['bank_before'][2]] and p['site']>=0
 assert len([x for x in rows[arm]['trace'] if x['site_count_after']>x['site_count_before']])==1
 assert all(x['tick_before']==x['tick_after']==1 for x in rows[arm]['trace'])
out={'schema':'vc-r198e-identical-optout-physical-and-settled-wire-v1','actual_optout_semantic_packets_equal':True,'normalization':'only sequence, volatile button token, rendered actor animation phase; optout new rows explicitly absent; all remaining fields exact','actual_native_paid_all_three':True,'actual_fee':[0,45,0],'actual_model_tick_unchanged_during_routes':True,'actual_unique_native_grand_context':True,'actual_stable_wire_hud':wire,'actual_old_physical_vs_candidate_optout_same_route':True,'actual_old_physical_vs_optin_wire_cross_route_parity_claim':False,'prior_r198d_strict_cross_route_hold_preserved':True,'actual_packet_sha256':pair,'receipt_sha256':{arm:H(D/arm/'receipt.json') for arm in rows},'actual_browser':False,'actual_webgpu':False,'public':False}
(D/'actual-comparison.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
