#!/usr/bin/env python3
"""Only exact R012d candidate artifact arm; this never grants publication."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(D/'pins.json')=='fc6b5f6677461027bf66dad0853506685c94fff8ab117c73176663f5d41b4427'
a=json.loads((D/'approved.json').read_text())
want={'schema':'vc-r012d-artifact-build-only-v1','source_commit':'be123780394215a93f7909404eabb1e95d5c056b','source_tree':'c8b26d6da8a665b201bfa39729c1774a6dc24217','pins_sha256':'fc6b5f6677461027bf66dad0853506685c94fff8ab117c73176663f5d41b4427','prior_actual_pack_sha256':'45238421e5852ac52e82a11b722ca793ad2e1da549a3a2d0831d3545450697f5','prior_actual_bounded_browser_receipt_sha256':'6368a23468e18e5d4d7ec3c7b8f30f23d261a9bcf6c149bdbb3af1a7d1591aa7','artifact_only':True,'publish':False}
assert a==want,'wrong or unapproved artifact revision'
print('Exact R012d artifact build pin; publication explicitly false.')

retry=D/'retry-auth-v1.json'
if retry.exists():
 r=json.loads(retry.read_text())
 expected={'schema':'vc-r012d-compare-auth-retry-v1','source_commit':want['source_commit'],'previous_failed_run':51677796290,'previous_failed_job':159745529731,'failure':'initial public unauthenticated compare HTTP 403 before source fetch','artifact_only':True,'publish':False,'authentication':'ephemeral same-repository built-in token contents:read only'}
 assert r==expected,'wrong retry pin'
 print('Exact reviewed source-only compare authentication retry; publication explicitly false.')

diagnostic=D/'retry-diagnostic-v2.json'
if diagnostic.exists():
 assert retry.exists(),'prior authenticated retry pin missing'
 x=json.loads(diagnostic.read_text())
 expected={'schema':'vc-r012d-failed-pack-diagnostic-retry-v2','source_commit':want['source_commit'],'previous_failed_run':51678254879,'previous_failed_job':159747064536,'failure':'actual fresh official pack canonical mismatch at covered-ram-game imported scene','artifact_only':True,'publish':False,'retain_failed_pack_diagnostic_only':True,'strict_audit_unchanged':True}
 assert x==expected,'wrong diagnostic retry pin'
 print('Exact reviewed FAILED diagnostic retry; strict gate unchanged and publication explicitly false.')

profile=D/'retry-exact-profile-v3.json'
if profile.exists():
 assert diagnostic.exists() and retry.exists(),'prior reviewed retry pins missing'
 x=json.loads(profile.read_text())
 expected={'schema': 'vc-r012d-reviewed-exact-profile-retry-v3', 'source_commit': 'be123780394215a93f7909404eabb1e95d5c056b', 'previous_failed_run': 51678772086, 'previous_failed_job': 159748775642, 'failed_diagnostic_artifact_sha256': 'fb101ba8fe6d3c07c89e79078f231899b9ef921972292c29a8d764a3633e233d', 'exact_profile_sha256': '45428fb5fe1a5e92a81cd420330996371bfe69ead613610c5c058a0c944f32fd', 'actual_decode_receipt_sha256': '722b89433077839a91b017ed30b4d518a5a5e690b3344fef655d595998949859', 'actual_native_render_receipt_sha256': '5e3a619157be4ac5ca1193d11ada16d4b77beb301e184e83ddcefd163e2d1214', 'actual_diagnostic_raw_web_receipt_sha256': 'aae81bb708b5dca904120e3c7e843bfd807925b5005fb161b73cc70f6d102403', 'strict_id_collision_gate_unchanged': True, 'artifact_only': True, 'publish': False}
 assert x==expected,'wrong reviewed exact profile retry pin'
 assert H(D/'exact-profile.json')==x['exact_profile_sha256']
 print('Exact reviewed complete canonical profile retry; original ID/reference gate and publication false unchanged.')
