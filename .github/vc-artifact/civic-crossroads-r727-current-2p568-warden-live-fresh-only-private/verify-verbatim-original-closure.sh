set -euo pipefail
D=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-private
X=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-r2-private
Q=.github/vc-artifact/civic-crossroads-current-native-stage-actual-live-717-r4-utf8-private
F=.github/vc-artifact/civic-crossroads-current-six-flag-actual-live-724-private
M=.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-private
Z=.github/vc-artifact/civic-crossroads-r727-current-2-6-opening-private
N=.github/vc-artifact/civic-crossroads-r727-current-2-6-opening-marker-retry-private
P=.github/vc-artifact/civic-crossroads-r727-current-2-6-five-canopy-frozen-pair-private
R=.github/vc-artifact/civic-crossroads-r727-current-2-6-five-canopy-step-limit-retry-private
S=.github/vc-artifact/civic-crossroads-r727-current-2-6-mature-canopy-live-opening-private
U=.github/vc-artifact/civic-crossroads-r727-current-2-6-combined-canopy-road-compact844-private
C=.github/vc-artifact/civic-crossroads-r727-current-count-compact-console-private
RD=.github/vc-artifact/civic-crossroads-r727-current-2-6-connected-road-continuity-frozen-private

(cd "$U";sha256sum -c SHA256SUMS)
(cd "$C";sha256sum -c SHA256SUMS)
(cd "$RD";sha256sum -c SHA256SUMS)
python - "$U" "$C" "$RD" <<'PYCOMBINEDCOUNTMARK'
import json,hashlib,sys
from pathlib import Path
p,c,r=map(Path,sys.argv[1:]);h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();a=json.loads((p/'approved.json').read_bytes())
assert a['schema']=='vc-r727-count-combined-canopy-road-compact844-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['actual_combined_opening_context_pending'] and a['actual_844_only'] and a['no_paid_save_cold_claim']
assert a['checksum_manifest_sha256']==h(p/'SHA256SUMS') and a['count_receipt_sha256']=='4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' and a['ui_receipt_sha256']=='070ed69981c3c385498c4d3bd0f95df4b1c84ce50abb3bd98dd8a4e989b88fbd' and a['runner_sha256']=='bc40e792a12bcf3c7f091c06c48edcc2610729105466061c8a692dc5491e3713'
assert a['prior_actual_live_canopy_run']==51992501943 and a['prior_actual_connected_road_run']==51994849695 and a['prior_actual_compact844_run']==51990857617 and h(p/'bind-combined.py')==a['materializer_sha256'] and h(p/'generate-combined-runner.py')==a['runner_generator_sha256']
assert h(c/'console-source-receipt.json')=='78ef63df11d479617593149c73c34036f12af942e40fffacace735cbd369dc6f' and h(c/'run-actual-count-console-ab.cjs')=='d9d8df2a22253aceddbf00638dbebe9607b210f99dc916d9934b2669f49005da' and h(r/'approved.json')=='f6fcc29cc6a0c2cd7b9953eda57c8d24dd80a6bdb2c01fe5e3ba6ec547c93134'
PYCOMBINEDCOUNTMARK
(cd "$S";sha256sum -c SHA256SUMS)
python - "$S" <<'PYLIVEMARK'
import json,hashlib,sys
from pathlib import Path
s=Path(sys.argv[1]);h=lambda n:hashlib.sha256((s/n).read_bytes()).hexdigest();a=json.loads((s/'approved.json').read_bytes())
assert a['schema']=='vc-r727-count-mature-canopy-live-opening-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['actual_live_opening_pending'] and a['no_paid_save_cold_claim']
assert a['checksum_manifest_sha256']==h('SHA256SUMS') and a['source_receipt_sha256']=='f736edcc7d05beab446354b9f2df4e79975cb1af6dae08b575e601eef2800710' and a['overlay_receipt_sha256']=='f85cddaa5c0a6abff32f93c28390fd6d461d41277550a62dcf6a969e87adc971' and a['runner_sha256']=='1c8a0ce1dfd5bbd17ca65ddf2898dddcd1d7b64626c0fc8304798a587b1b1f2f'
assert a['prior_actual_opening_run']==51988224508 and a['prior_actual_frozen_canopy_run']==51990754174 and h('generate-live-canopy.py')==a['live_generator_sha256'] and h('bind-live-overlay.py')==a['overlay_generator_sha256'] and h('generate-live-runner.py')==a['runner_generator_sha256']
PYLIVEMARK
[[ "$(sha256sum "$P/approved.json" | cut -d' ' -f1)" == "d302da4a95c53ab0559bd6fc885835d12c71b5b67333b3fc2e02326a166f49dd" ]]
[[ "$(sha256sum ".github/vc-artifact/civic-crossroads-r727-current-2-6-five-canopy-step-limit-retry-private/original-invalid-workflow.yml" | cut -d' ' -f1)" == "c1be678673f7fb40f33b059d2d1f4455f4766a795c97b9ebd3b460e22f3b06b6" ]]
python - "$R" <<'PYRETRYMARK'
import json,sys
from pathlib import Path
a=json.loads((Path(sys.argv[1])/'approved.json').read_bytes())
assert a['schema']=='vc-r727-count-five-canopy-step-limit-retry/1' and a['private'] and not a['public'] and not a['publish'] and not a['live'] and not a['playable'] and a['actual_pair_pending']
assert a['actual_prior_activation']=='6e68a7943d7297dc9bac965e048344d8a7ad12c0' and a['actual_prior_run']==51990290698 and a['actual_prior_job_count']==0
assert a['prior_workflow_sha256']=='c1be678673f7fb40f33b059d2d1f4455f4766a795c97b9ebd3b460e22f3b06b6' and a['prior_marker_sha256']=='d302da4a95c53ab0559bd6fc885835d12c71b5b67333b3fc2e02326a166f49dd'
assert a['actual_previous_first_run_chars']==24869 and a['documented_max_run_chars']==21000 and a['candidate_sha256']=='0b9fa5a01d58dd22a1de9f6fcc97250a2634927eabfaa061ec4b9c200c21eb2e' and a['runner_sha256']=='f598020d0c71101fd2db0bd6d763c69c58fd4e870136194fb18719368a0af7d6'
PYRETRYMARK
(cd "$P";sha256sum -c SHA256SUMS)
python - "$P" <<'PYMATUREMARK'
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);h=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest();a=json.loads((p/'approved.json').read_bytes())
assert a['schema']=='vc-r727-frozen-current-count-five-canopy-pair-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['live'] and not a['playable'] and a['actual_pair_pending']
assert a['checksum_manifest_sha256']==h('SHA256SUMS') and a['candidate_sha256']=='0b9fa5a01d58dd22a1de9f6fcc97250a2634927eabfaa061ec4b9c200c21eb2e'
assert a['runner_sha256']==h('run-frozen-pair.cjs')=='f598020d0c71101fd2db0bd6d763c69c58fd4e870136194fb18719368a0af7d6' and a['generator_sha256']==h('generate-mature-count.py')
assert a['prior_actual_run']==51988224508 and a['prior_actual_activation']=='3966b5cd7a5befb1a317288058d77faacdabf766'
PYMATUREMARK
(cd "$N";sha256sum -c SHA256SUMS)
python - "$N" "$Z" <<'PY_COUNT_MARKER_RETRY'
from pathlib import Path
import hashlib,json,sys
n,z=map(Path,sys.argv[1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=json.loads((n/'approved.json').read_bytes());r=json.loads((n/'prior-actual-count-timing-hold.json').read_bytes())
assert a['schema']=='vc-r727-current-count-marker-timing-retry-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['actual_native_profile_rebase_attested_not_webgpu'] and a['actual_three_renderer_pending']
assert a['checksum_manifest_sha256']==h(n/'SHA256SUMS')=='92b3d06111fe485e9d31e2f4c8b344ed650e33032c49e4dae592f3d6af05e173' and a['prior_count_source_manifest_sha256']==h(z/'SHA256SUMS')=='df4318ed0e32dba13155581faee179bcbe360b07f6f6eac533778a1848c5dd41' and a['prior_count_approved_sha256']==h(z/'approved.json')=='5aff88e9343938ef3fa32320c609677765d1f910b304c5cfc138f417c3922959'
assert h(n/'prior-actual-count-timing-hold.json')==a['prior_actual_timing_hold_sha256']=='55e24ba9d5a95f74acf3d854d0725d6804f49738bfc28be6e5f553d6361f9a2b' and h(n/'run-actual-current-count-opening.cjs')==a['new_runner_sha256']=='e0045baa7124e15f0c705c4c025964779fbdcad6838046ab486fc06cc5437e9a'
assert h(z/'run-actual-current-count-opening.cjs')==r['actual_previous_source_sha256']=='c20b6141b7e666a08cda3152700dab1941223e486e7288e269b72313259a27c7' and h(n/'exact-marker-timing-only.diff')==r['actual_exact_timing_diff_sha256']=='d74462808edac550bdc38f3616696cd1bafd3c9000f833fb8479c45748fd4d73'
assert r['actual_both_source_native_leases_present'] and r['actual_previous_marker_asynchronous_attribution_only'] and r['actual_renderer_pending'] and r['actual_new_source_sha256']==a['new_runner_sha256'] and not r['public'] and sorted(x['count'] for x in r['arms'])==[2,6]
PY_COUNT_MARKER_RETRY
(cd "$Z";sha256sum -c SHA256SUMS)
python - "$Z" <<'PY_COUNT_727'
from pathlib import Path
import hashlib,json,sys
z=Path(sys.argv[1]);h=lambda n:hashlib.sha256((z/n).read_bytes()).hexdigest();a=json.loads((z/'approved.json').read_bytes());r=json.loads((z/'count-renderer-source-receipt.json').read_bytes())
assert a['schema']=='vc-r727-native-count-private-opening-activation/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['actual_count_opening_pending']
assert a['checksum_manifest_sha256']==h('SHA256SUMS')=='df4318ed0e32dba13155581faee179bcbe360b07f6f6eac533778a1848c5dd41' and a['source_receipt_sha256']==h('count-renderer-source-receipt.json')=='89f261421257ee36ba8115bb155a1e29c8b5d0ceee944a4a2dfb3fd0b97e7be7'
assert r['actual_727_manifest_sha256']==a['actual_727_manifest_sha256']=='aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796' and r['actual_727_native_pck']['sha256']==a['actual_727_pck_sha256']=='0c770e83a76771b2a86d6c932cc982b9468904ccf11fc5eb14a6bad5f056b910' and r['changed']=={} and len(r['added'])==15 and r['all_existing_package_bytes_unchanged'] and not r['public']
PY_COUNT_727
(cd "$F";sha256sum -c SHA256SUMS)
python - "$F" "$Q" <<'PYFLAGMARK'
from pathlib import Path
import hashlib,json,sys
f,q=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((f/'approved.json').read_bytes())
assert m['schema']=='vc-private-current-six-flag-724-live-activation/1' and m['private'] is True and m['public'] is False and m['publish'] is False and m['actual_current_flag_ownership_pending'] is True
assert m['checksum_manifest_sha256']==H(f/'SHA256SUMS') and H(q/'approved.json')=='9a5b711c44c4b67b77293b29b5a6e4fd9614e870ed1c96d2502a802512cc27a6'
assert m['prior_717_manifest_sha256']=='40677241fbfeac19b79980784aa3b8bdba04ce7d5c39c43e1de5f849e2de89ae' and m['actual_final_724_manifest_sha256']=='fecde45e468e47bc70bb48952c7fa2a0bc06bd7584fdfc229867809545d4e32a' and m['native_pck_sha256']=='8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d'
assert H(f/'generate.py')=='34a92fadec799f812917e2150c287f39fa44830985602138e7ae628f143fc28e' and H(f/'bind-prospective-724.py')=='5a86c771571fdc2ae1f28ad4087efca420c3d3c643e9a4a585a17f932b4aea94' and H(f/'prospective-source-manifest.json')=='094d779ab79a098efa459d82faba166529c4b275169bf23edb1e61db68fe6430'
assert H(f/'actual-six-flag-factory-audit.json')=='cbba65482f32ee5a2917e3fe34088557f477140e498f233be41589734678a91a' and H(f/'current-flag-family.mjs')=='5c0c72de861fa7d7ae5dea4337efa90eab18073725dd616c70079e69999d0b8f' and H(f/'frontier_team_landmark.gd')=='bf98686dfbfecc850610823c9a91368f162b7b64725f4ca8e7ae129efb279ca2'
assert H(f/'actual-flag-ownership.cjs')=='645cc8942a45d77c78abd3118f5f5fb0747d9b9dd9cf9f4d4ec10f61a1b9e491' and H(f/'actual-flag-roi.cjs')=='bc6574f10ee75eedd9ddd16ea2f4c56eb65994c05326f999a10c478e2b08613b' and H(f/'run-static-actual-flag.cjs')=='5bb28873a5c4b245584dbb8b56e08e6f8a25cdd20f412185d1414177370e3b13'
PYFLAGMARK
python - "$F" "$M" <<'PY727MARK'
from pathlib import Path
import hashlib,json,sys
f,m=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=json.loads((m/'approved.json').read_bytes())
assert a['schema']=='vc-private-actual-native-two-source-727-single-paid-mature-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_single_paid_scope_only'] and not a['actual_three_paid_regression_claim'] and not a['actual_cold_claim'] and a['checksum_manifest_sha256']==H(m/'SHA256SUMS')
assert H(f/'approved.json')==a['prior_724_approved_sha256']=='e8875fda774d8391c27d11ddee1bb371211be9a0c87e33ed6cdb2f7e5d24d57d' and H(f/'SHA256SUMS')==a['prior_724_checksum_sha256']=='8b61787ad3ac32ba68c926f83635cfc32eec4e76762546fb4d64966cbc7bdce3'
for line in (m/'SHA256SUMS').read_bytes().decode('ascii').splitlines():
 h,n=line.split('  ',1);assert len(h)==64 and not n.startswith('/') and '..' not in n.split('/') and H(m/n)==h,n
assert H(m/'bind-two-source-private-product.py')=='3ad08bf74454f6183b98c667333705f62cd33a2dc2f337717fb4707d99dba65a' and H(m/'independent-two-source-official-pin.json')=='00b09bcd2d85c29a9ef0d34b915a2b36b8cfcb7a87bb20302cfc0e5b246bb294'
assert H(m/'actual-three-build.cjs')==a['actual_single_fixture_helper_sha256']=='bb8874fc71427639ea5c55a4c24b0792509f1717a4df9599c5cad30d59a0a470' and H(m/'run-static-actual-three-build-cold.cjs')==a['actual_single_fixture_driver_sha256']=='81c9c55a7dfbe7b68d3a58afe1b33160024a604cded2cb689c10eeaf893dac8c'
assert a['actual_final_727_manifest_sha256']=='aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796' and a['actual_new_native_pck_sha256']=='0c770e83a76771b2a86d6c932cc982b9468904ccf11fc5eb14a6bad5f056b910' and a['actual_new_native_artifact_sha256']=='f7625ea19bfc9b2b0eaec5b517b8adf3375e7e12cf301465958859790b637a25'
PY727MARK
(cd "$D";sha256sum -c SHA256SUMS)
(cd "$X";sha256sum -c SHA256SUMS)
python - "$X" "$D" <<'PYR2MARK'
from pathlib import Path
import json,hashlib,sys
x,d=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=json.loads((x/'approved.json').read_bytes());p=json.loads((x/'prior-actual-scoped-hold.json').read_bytes())
assert m['schema']=='vc-current-integrated-706-three-paid-cold-r2-activation/1' and m['private'] and not m['public'] and not m['publish'] and m['actual_product_bytes_unchanged'] and m['checksum_manifest_sha256']==H(x/'SHA256SUMS')
assert m['prior_checksum_manifest_sha256']==H(d/'SHA256SUMS')=='b38a257646588ff2c76f7c608a959e7e07bb263a6e1b7be457504c954541279e' and m['prior_approved_marker_sha256']==H(d/'approved.json')=='8cc67974fbc0f66489a9dcbd6081f9e8e304b496e5780f68f23a4ca2a2e77f66'
assert m['prior_actual_scoped_hold_sha256']==H(x/'prior-actual-scoped-hold.json')=='ca8819890538b08c97530d6be38986c0e64a86de23afcb4775a501857a74dddb' and p['actual_hosted_all_706_exact'] and p['actual_webgpu_opening'] and p['actual_strict_worker_endpoint'] and p['actual_no_paid_placement'] and p['actual_cold_not_tested'] and not p['actual_complete'] and not p['public'] and len(p['actual_three_native_red_preview_proofs'])==3
assert m['actual_fixture_helper_sha256']==H(x/'actual-three-build.cjs')=='73bc832ff0fbb7c76fea41d57e55d5b96d3f9797c9415396e6646812191bc543' and p['actual_archive']['id']==17918414864 and p['actual_archive']['sha256']=='c10df04c9a49b5a5acf98322e949f24a08d40b78ec12cf28ab1abf34d5d5f205' and p['actual_receipt_sha256']=='e3e3e37dbc0e51348d016abbe5f7077c783961557ab3d031cf887760c89513fd'
old=json.loads((d/'approved.json').read_bytes());assert m['actual_final_manifest_sha256']==old['actual_final_manifest_sha256']==p['actual_manifest_sha256']=='9c925a91a084f51d3133f53328e5284e88f6f24cf9a120300600777aeb5365b5' and m['actual_final_pck_sha256']==old['actual_final_pck_sha256']==p['actual_pck']['sha256']=='8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d'
PYR2MARK
(cd "$Q";sha256sum -c SHA256SUMS)
python - "$Q" <<'PYR4MARK'
from pathlib import Path
import hashlib,json,sys
q=Path(sys.argv[1]);H=lambda n:hashlib.sha256((q/n).read_bytes()).hexdigest();m=json.loads((q/'approved.json').read_bytes())
assert m['schema']=='vc-private-actual-native-stage-717-live-activation/1' and m['private'] and not m['public'] and not m['publish'] and m['checksum_manifest_sha256']==H('SHA256SUMS')
assert m['actual_final_manifest_sha256']=='40677241fbfeac19b79980784aa3b8bdba04ce7d5c39c43e1de5f849e2de89ae' and m['actual_new_native_pck_sha256']=='8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d'
assert H('independent-actual-native-paid-stage-transport-official-pin.json')=='2ca89e51fb8b6b066b3819917070ca575a36402a2c9b71e159322ede72dd0473' and H('actual-three-build.cjs')=='cfd5695259b8c693fcfdb71546fbdbb2041ac0b39eba0dba58eb84b3b1874020' and H('run-static-actual-three-build-cold.cjs')=='b2f4edfdac98ac8a1fd779a0fb9781d7e612b4ea1c47498dbba27b178220f33f'
assert m['actual_frozen_receipt_sha256']=='4a01d5b606b882fe014a11d8d0327cf43830b9c0603c831709e0292af1087203' and m['actual_frozen_artifact_sha256']=='0e52b286714d0c1252f7cfd38b2986822f7d532fe6a339a1e222d5399452de62'
PYR4MARK
python - "$D" <<'PYMARK'
from pathlib import Path
import json,hashlib,sys
d=Path(sys.argv[1]);a=json.loads((d/'approved.json').read_bytes());H=lambda n:hashlib.sha256((d/n).read_bytes()).hexdigest()
assert a['schema']=='vc-current-integrated-706-three-paid-cold-activation/1' and a['checksum_manifest_sha256']==H('SHA256SUMS') and a['actual_final_donor_admission_sha256']==H('final-donor-admission.json') and a['actual_native_paid_audit_sha256']==H('final-native-paid-audit.json') and a['actual_native_official_pin_sha256']==H('final-native-official-pin.json') and a['private'] and not a['public'] and not a['publish']
z=json.loads((d/'final-donor-admission.json').read_bytes());assert z['actual_native_paid_route_subtype_admitted'] and z['actual_final_pck_sha256']==a['actual_final_pck_sha256'] and z['actual_expected_final_manifest_sha256']==a['actual_final_manifest_sha256']
PYMARK
B=.github/vc-artifact/civic-crossroads-safe-verified-art-selected-static-direct-endpoint-private
[[ "$(sha256sum "$B/SHA256SUMS" | cut -d' ' -f1)" == "60ab8841b3ee9e7f5d56bf4a4328107b9b07f98b751fb648f124a3692ba0d3d7" ]]
(cd "$B";sha256sum -c SHA256SUMS)
G=.github/vc-artifact/civic-crossroads-r272-premium-current-iron-gather-private
[[ "$(sha256sum "$G/SHA256SUMS" | cut -d' ' -f1)" == "fb97ec0ab797fd8c1c5ede3d20ed9241d48874f84aaab2ec8fa3bc077d60edff" ]]
(cd "$G";sha256sum -c SHA256SUMS)
