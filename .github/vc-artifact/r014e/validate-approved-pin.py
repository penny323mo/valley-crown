from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
want={'schema': 'vc-r014e-deterministic-artifact-build-only-v1', 'source_commit': '4d13807fed986363512cb03bf8ca315501613791', 'source_tree': 'b6cdb85a13bb3604453902def0a409a56c19f5a8', 'source_pin_sha256': 'bc266b556c1dc70499895644d3d362a3b1ff39d2e452e6718d0baa031908434e', 'prior_exact_pack_sha256': '69ec6b6cf5bb5b4bee74361844abf7ab5448dcf88127245aac7992e2166ba580', 'prior_actual_saved_browser_receipt_sha256': '6f672f6e461b4e878639acc219c5050c259e1a36ba263f06164cf1788a0e42d8', 'exact_scene_cache_manifest_sha256': 'e0be3f8ca92db7f42cb07642d860f159878cdff03822cea21567af92dd601f9f', 'actual_local_deterministic_proof_sha256': 'ffd54d7c29e7d7d3ff2172e343c78f1106f4d7bfd453148e537e84d0e736031b', 'scene_cache_count': 31, 'generated_scene_reuse_explicit': True, 'fresh_first_official_export_required': True, 'second_official_export_exact_prior_raw_required': True, 'artifact_only': True, 'publish': False}
assert json.loads((D/'approved.json').read_text())==want
assert H(D/'pins.json')==want['source_pin_sha256']
assert H(D/'exact-scene-cache-manifest.json')==want['exact_scene_cache_manifest_sha256']
assert H(D/'actual-local-deterministic-proof.json')==want['actual_local_deterministic_proof_sha256']
p=json.loads((D/'actual-local-deterministic-proof.json').read_text())
assert p['source_1030_exact'] and p['exact_prior_raw_pck'] and p['actual_final_1021_entries_exact'] and p['all_31_scene_cache_entries_exact'] and p['reference_gate_81_ids_exact'] and p['uid_488_raw_exact'] and p['all_8_shell_hashes_reconstructed_exact'] and not p['publication']
print('Exact reviewed R014e deterministic artifact pin; generated reuse explicit, publication false.')
