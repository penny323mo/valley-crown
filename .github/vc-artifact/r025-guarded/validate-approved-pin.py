from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
want={'schema': 'vc-r025-guarded-artifact-only-v1', 'source_commit': 'cd02ce64d6d4cffb9d6417deed6943f41a5c812f', 'source_tree': '3db97479eccdddf22fffd4a47762f4c095d0a28e', 'pins_sha256': '075efea98a05c8ee01e1e939b61f6c37397bcce639f225c35a50370bad3888a0', 'local_fixed_pack_sha256': 'e81a95bbf527f2655dbc6ac8781740a39fb65174e87bf83cb22c8b5542ec31e7', 'actual_local_guarded_browser_receipt_sha256': '5cf8e34989db636f72e83b907c9fb8cdd305ec42e37901ed47d31be96db1ed75', 'actual_browser_proof_sha256': '392300456ae707a6c6b214fc30f09037afd74cb5f780e45b21427e801c9e6b49', 'artifact_only': True, 'publish': False, 'generated_scene_reuse_explicit': True, 'bounded_notice_container_proof_required': True, 'no_current_ci_raw_browser_claim': True}
assert json.loads((D/'approved.json').read_text())==want
assert H(D/'pins.json')==want['pins_sha256'] and H(D/'actual-guarded-browser-proof.json')==want['actual_browser_proof_sha256']
r=json.loads((D/'actual-guarded-browser-proof.json').read_text())
assert r['receipt_sha256']==want['actual_local_guarded_browser_receipt_sha256'] and r['pack_sha256']==want['local_fixed_pack_sha256'] and r['completed'] and r['errors']==0 and r['raw_gather'] and r['saved_ticks']>r['prior_ticks'] and r['second_cold_natural_bank_progress']
print('Exact reviewed guarded R025 artifact pin; local browser proof bound; no actual CI Web or publication claim.')
