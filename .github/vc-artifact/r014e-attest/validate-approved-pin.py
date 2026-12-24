import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
want={'schema': 'vc-r014e-exact-observed-attestation-only-v1', 'source_commit': '4d13807fed986363512cb03bf8ca315501613791', 'source_tree': 'b6cdb85a13bb3604453902def0a409a56c19f5a8', 'original_failed_run': 51681968615, 'original_failed_job': 159759346093, 'actual_failed_artifact_id': 17807830252, 'actual_failed_artifact_sha256': '7a9883c4fb2d5109cfb54614c21814d477664b9cc2f84f4b3534453b1264d33e', 'actual_pack_sha256': 'c676bbe00fff1593379dca86585d4fdb2fa475932f2748c5f649f2ef734e2b05', 'prior_exact_pack_sha256': '69ec6b6cf5bb5b4bee74361844abf7ab5448dcf88127245aac7992e2166ba580', 'container_proof_sha256': 'f6379b281491c7b3f966445a0d0ab6258181a702dae1751eb5ab6cd414e6d125', 'actual_local_attestation_proof_sha256': 'b36d4c8dcdec40919c1d2dfd053393893d2d3269f4841f299daf4516eb7497e8', 'prior_failure_preserved': True, 'no_new_export': True, 'artifact_only': True, 'publish': False}
assert json.loads((D/'approved.json').read_text())==want
assert H(D/'container-proof.json')==want['container_proof_sha256']
assert H(D/'actual-local-attestation-proof.json')==want['actual_local_attestation_proof_sha256']
p=json.loads((D/'actual-local-attestation-proof.json').read_text())
assert p['actual_pack']['sha256']==want['actual_pack_sha256'] and p['all_1021_entry_payloads_exact'] and p['all_81_ids_strict_reference_gate'] and p['uid_488_exact'] and p['all_8_shells_exact'] and p['original_failure_preserved']
print('Explicit exact observed actual artifact attestation pin; no new export or publication.')
