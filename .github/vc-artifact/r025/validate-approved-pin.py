from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
want={'schema': 'vc-r025-reviewed-artifact-only-v1', 'source_commit': 'fee1a00f9e9089c98b24726f15fcfec4d67e1d22', 'source_tree': '859438992cbe6d938d4f2f80f73d224e13667f74', 'pins_sha256': '8b611993e89060c2305fa92fc46cbf42cde32af3d484eb2dfd3118d738c806f7', 'source_patch_sha256': '290014ab4a9ff64d5f815d885a3f229447544a034df731b4fab74299a5b42a15', 'local_fixed_pack_sha256': '89bd4b8eff8d79dacbf72b30f901afa9afabe3dbaa070152f8fe617233a771b3', 'actual_native_natural_resume_proof_sha256': '43012bf3474dc636343a36949eb1c3c0633b6591b3f73cc8a4630ea29f7718a8', 'actual_native_natural_resume_receipt_sha256': '4ad00107711ee6637a943ba4f88d07c6e67c5b03955f9eaa98209223d0c6c440', 'artifact_only': True, 'publish': False, 'generated_scene_reuse_explicit': True, 'bounded_notice_container_proof_required': True, 'no_current_raw_mobile_web_claim': True}
assert json.loads((D/'approved.json').read_text())==want
assert H(D/'pins.json')==want['pins_sha256']
assert H(D/'actual-r025-natural-resume-proof.json')==want['actual_native_natural_resume_proof_sha256']
r=json.loads((D/'actual-r025-natural-resume-proof.json').read_text())
assert r['receipt_sha256']==want['actual_native_natural_resume_receipt_sha256'] and r['actual_exit']==0 and r['actual_checks']==28 and r['actual_failures']==0
assert r['actual_first_natural_tick']['process_enabled'] and r['actual_first_natural_tick']['after']>r['actual_first_natural_tick']['before'] and r['actual_second_natural_tick']['after']>r['actual_second_natural_tick']['before'] and r['new_target_slot_only_changed']
print('Exact R025 reviewed artifact pin; natural headless Resume evidence bound; not raw Web or publication.')
