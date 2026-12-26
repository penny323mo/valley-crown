"""Compare two independent actual noargs native engines; exact semantic
opt-out packet parity, except known instance IDs, sequence, visual phase."""
from pathlib import Path
import json,hashlib,sys
D=Path(sys.argv[1]);J=lambda p:json.loads(p.read_bytes());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows={}
for arm in ['old','new']:
 d=D/arm;assert (d/'actual.exit').read_text().strip()=='0';r=J(d/'receipt.json');assert r['arm']==arm and not r['failures'] and r['native_only'] and not r['webgpu_rendered'];rows[arm]=r
for arm in rows:
 m=rows[arm]['result']['matched_opening'];assert m['frozen_tick']==1 and m['initial_tick'] in (0,1) and m['original_native_advance_steps']==1-m['initial_tick'] and m['actual_common_model_clock']
 assert all(x['tick_before']==x['tick_after']==1 for x in rows[arm]['trace'])
assert rows['old']['result']['old_optout_raw_arm_cancel'] and not rows['old']['actual_paid'] and rows['new']['result']['wire_arm_cancel'] and rows['new']['actual_paid']
assert rows['new']['result']['actual_presentation_wire']['close'] and rows['new']['result']['actual_presentation_wire']['open'] and rows['new']['result']['actual_presentation_wire']['hidden_grand_denied']
assert all(rows['new']['result'][k] for k in ['old_arm_rejected_in_cancel_context','old_cancel_rejected_in_arm_context','request_replay_denied'])
def norm(s):
 s.pop('sequence')
 for row in s['actors']:
  if 'visual' in row:row['visual'].pop('phase',None)
 for k in ['commands','lifecycle_commands']:
  s['hud'][k]=[row for row in s['hud'][k] if row.get('method') not in ('presentation_control','grand_slot')]
  for row in s['hud'][k]:row.pop('token')
  s['hud'][k]=sorted(s['hud'][k],key=lambda x:json.dumps(x,sort_keys=True))
 return s
pair={}
for f in ['actual-optout-selected.json','actual-optout-armed.json','actual-optout-cancelled.json']:
 a,b=(J(D/arm/f) for arm in ['old','new'])
 assert norm(a)==norm(b),f
 pair[f]={arm:H(D/arm/f) for arm in ['old','new']}
p=rows['new']['result'];assert p['fee']==[0,45,0] and p['bank_after']==[p['bank_before'][0],p['bank_before'][1]-45,p['bank_before'][2]] and p['site']>=0
assert len([x for x in rows['new']['trace'] if x['site_count_after']>x['site_count_before']])==1
assert all(x['tick_before']==x['tick_after'] for x in rows['new']['trace'])
out={'schema':'vc-r198-actual-native-grand-wire-comparison-v1','actual_optout_semantic_packets_equal':True,'normalization':'only sequence, volatile button token, rendered actor animation phase, newly opt-in presentation/grand rows; all remaining current fields exact','actual_native_paid_wire':True,'actual_fee':[0,45,0],'actual_site':p['site'],'actual_model_tick_unchanged_during_routes':True,'actual_unique_native_grand_context':True,'actual_native_presentation_wire':p['actual_presentation_wire'],'old_arm_rejected_cancel_context':True,'old_cancel_rejected_arm_context':True,'actual_request_id_replay_denied':True,'same_equivalent_arm_context_token_reused':p['same_context_token_reused'],'actual_packet_sha256':pair,'receipt_sha256':{arm:H(D/arm/'receipt.json') for arm in ['old','new']},'actual_browser':False,'actual_webgpu':False,'public':False}
(D/'actual-comparison.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
