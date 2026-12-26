"""Bind exact prior actual private envelope pair to already materialized source. No deployment."""
import sys,json,hashlib,zipfile
from pathlib import Path
Q,Z,ASSETS=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
proof=J(Q/'actual-r196e-envelope-pair-admission.json')
assert H((Q/'actual-r196e-envelope-pair-admission.json').read_bytes())=='759b25d57029c8188d43310011fcc8998436d7ae736bbb705ca67aa6dac8f45d'
assert proof['actual_visual_pair_pass'] and proof['actual_both_full_current_triangle_sat'] and proof['actual_source_geometry_unchanged'] and proof['actual_same_paid_model_source'] and proof['actual_same_shadow_fit'] and proof['actual_same_draws'] and proof['actual_before_scale']==1 and proof['actual_after_scale']==1.15 and proof['actual_source_site_id']==3 and proof['actual_source_current_cells']==21 and proof['actual_source_triangles']==4856 and not proof['actual_live_browser_input'] and not proof['actual_product_visual_admission'] and not proof['public']
raw=Z.read_bytes();assert len(raw)==proof['actual_outer_bytes']==1343705 and H(raw)==proof['actual_outer_sha256']=='9ec639661658c78a94e05b10c148b2eaadfd7103299e4041ad893fbf7d1d8887'
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 pair_raw=z.read('pair-comparison.json');assert H(pair_raw)==proof['actual_pair_receipt_sha256']=='09d74e1d6853007bd8e3af82e2c175e3aaef90c0b1ea60dbe8bde7dd901fa8b3'
 pair=json.loads(pair_raw);assert pair['actual_visual_pair_pass'] and pair['actual_geometry_only_private_candidate'] and pair['actual_same_native_packet'] and pair['actual_same_draws'] and pair['actual_shadow_fit_before']==pair['actual_shadow_fit_after'] and pair['actual_meaningful_inside_pixels']==1214 and pair['actual_meaningful_outside_pixels']==11 and not pair['public'] and not pair['live_browser_input']
 assert H(z.read('archived/native/actual-native-packet.json'))==pair['source_packet_sha256']==proof['actual_source_packet_sha256']
 for arm,scale in [('baseline',1),('enlarged',1.15)]:
  p=proof['actual_original_pair'][arm];rr=z.read(arm+'/receipt.json');assert H(rr)==p['actual_receipt_sha256'];r=json.loads(rr)
  assert r['actual_game_renderer_pass'] and r['actual_barracks_envelope_verified'] and r['requested_barracks_scale']==scale and r['actual_backend']=='webgl2' and r['actual_paid_completed_barracks_present'] and not r['errors'] and r['source_packet_sha256']==proof['actual_source_packet_sha256']
  png=z.read(arm+'/actual-three-new-same-native-state.png');assert H(png)==p['png_sha256'] and len(png)==p['png_bytes']
v=J(ASSETS/'verified-assets.json');assert not v['public'] and v['actual_r196b_barracks_source_manifest_sha256']==proof['actual_source_manifest_sha256']=='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'
assert 'actual_r196e_envelope_pair_verified' not in v
v['actual_r196e_envelope_pair_verified']=True;v['actual_r196e_envelope_pair_sha256']=proof['actual_pair_receipt_sha256'];v['actual_r196e_independent_pair_audit_sha256']=H((Q/'actual-r196e-envelope-pair-admission.json').read_bytes());v['actual_r196e_envelope_scope']='actual frozen same packet paid site3 visual and current SAT only; no live input or product admission'
(ASSETS/'verified-assets.json').write_text(json.dumps(v,indent=2)+'\n')
print('actual exact private R196e envelope pair bound; runtime per-site SAT still required')
