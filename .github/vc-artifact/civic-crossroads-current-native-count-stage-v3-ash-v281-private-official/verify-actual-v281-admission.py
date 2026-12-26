from pathlib import Path
import hashlib,json,sys,re
D,R=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((D/'actual-v281-independent-audit.json').read_bytes());ad=json.loads((D/'actual-v281-independent-admission.json').read_bytes())
assert H((D/'actual-v281-independent-audit.json').read_bytes())==ad['actual_independent_evidence_sha256']['actual-v281-independent-audit.json']
assert a['schema']=='vc-actual-independent-v281-native-only/1' and a['native_only'] and not a['public'] and not a['actual_webgpu']
assert a['actual_independent_native_verifier_sha256']==H(Path(__file__).read_bytes())
assert a['actual_prior_pck_sha256']=='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'
assert a['actual_prior_stage_ash_v3_proof_carried_only'] is True
assert a['actual_basis_prior_independent_pin_sha256']=='2adcc2769f7b10417178854c68dd2f93881ef2ecfe4254c25dfdad2aa4f17718'
assert H((D/'prior-independent-official-pin.json').read_bytes())==a['actual_basis_prior_independent_pin_sha256']
for n,v in a['actual_candidate_source_sha256'].items():
 if n!='frontier_v15_civic_crossroads_product_landscape_view.gd':assert H((D/n).read_bytes())==v
for n,v in a['actual_qa_replay_source_sha256'].items():assert H((D/n).read_bytes())==v
for n,h in ad['actual_independent_evidence_sha256'].items():assert H((D/n).read_bytes())==h
p=a['local_actual_independent_packet_scope'];assert p['wire_checks']==120 and p['count_checks']==48 and p['actual_strict_logs_clean'] and p['actual_zero_engine_exit_all']
assert a['actual_v281_wire_receipt_sha256']==p['wire_receipt']['sha256']=='6a6223f96fe123a47f0ba5e1965518fe1cc072bfd8141ee129dd00c3359b61f9'
assert len(p['wire_raw_packets'])==4 and [x['tick']for x in p['wire_raw_packets']]==[175,181,183,186] and all(x['actual_current_cells_verified'] for x in p['wire_raw_packets'])
for n in ('2','4','6'):
 x=p['counts'][n];assert x['checks']==16 and [r['tick']for r in x['samples']]==[1,20,40]
 assert all(r['actual_off_on_off'] and r['actual_scope_field']==(n=='4') and not r['actual_on_rows'] for r in x['samples'])
assert a['actual_merged_native_default_timber4_parity'] and a['actual_merged_native_count2_pass'] and a['actual_merged_native_count6_pass'] and a['actual_v281_current_outpost_stock_scope']
# Local audit is prior evidence. Hosted actual source-overlay and compiled native replays are both required by build-ci.sh;
# this verifier only checks the local immutable audit binding, never fabricates hosted artifact IDs or claims replay complete.
(R/'actual-v281-local-independent-evidence-pin.json').write_text(json.dumps({'actual_local_audit_sha256':H((D/'actual-v281-independent-audit.json').read_bytes()),'actual_local_wire_checks':120,'actual_local_count_checks':48,'actual_hosted_replay_pending':True,'public':False},sort_keys=True,indent=2)+'\n')
