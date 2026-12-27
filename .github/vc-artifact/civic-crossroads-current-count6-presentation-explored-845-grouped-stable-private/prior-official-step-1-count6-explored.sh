set -euo pipefail
D=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-private
X=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-r2-private
Q=.github/vc-artifact/civic-crossroads-current-native-stage-actual-live-717-r4-utf8-private
F=.github/vc-artifact/civic-crossroads-current-six-flag-actual-live-724-private
M=.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-private
C=.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-cold-private
N=.github/vc-artifact/civic-crossroads-current-native-v25-ash-800-scout-retreat-private
V=.github/vc-artifact/civic-crossroads-current-native-v3-ash-800-single-paid-private
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '.files[].filename')" == ".github/vc-artifact/civic-crossroads-current-count6-presentation-explored-845-grouped-stable-private/approved.json" ]]
(cd "$V";sha256sum -c SHA256SUMS)
W=.github/vc-artifact/civic-crossroads-current-native-v3-ash-811-single-paid-physical-cold-private
(cd "$W";sha256sum -c SHA256SUMS)
python "$W/verify-811-marker.py" "$W"
python - "$W" <<'PY_DOWNLOAD_RETRY'
from pathlib import Path
import hashlib,json,sys
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((d/'approved-download-retry.json').read_bytes());assert r=={'schema': 'vc-private-current-811-physical-cold-download-gate-retry/1', 'private': True, 'public': False, 'publish': False, 'actual_live_pending': True, 'prior_workflow_sha256': 'ee9dda63124809b4d082e24e3db56711492a3c8b06e117fc2020e80bcc791bc5', 'prior_approved_sha256': 'c977ed1d09789a79f707e481088200d3e7dc57ef0964c60c77ce50189bb735ef', 'prior_checksum_manifest_sha256': 'b332a574d03d7634cdad2bf33347443ac1fcdb3a609a1582aa058a475ffdcb30', 'actual_prior_prebrowser_hold': {'run': 51998851889, 'job': 160774056693, 'artifact': 17931247833, 'bytes': 25838, 'sha256': '836b05e4b59451c8257e0586904a4d836268bf50635815a2fbebf805234c5390', 'actual_browser_attempted': False, 'actual_stage': 'first warehouse native archive download or shell byte/hash comparison, silent exit1; first exact metadata fetched, no next artifact metadata'}}
assert H((d/'approved.json').read_bytes())==r['prior_approved_sha256'] and H((d/'SHA256SUMS').read_bytes())==r['prior_checksum_manifest_sha256']
PY_DOWNLOAD_RETRY
python - "$W" <<'PY_UTF8_RETRY'
from pathlib import Path
import hashlib,json,sys
assert sys.flags.utf8_mode==1
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((d/'approved-utf8-retry.json').read_bytes());assert r=={'schema': 'vc-private-current-811-physical-cold-utf8-retry/1', 'private': True, 'public': False, 'publish': False, 'actual_live_pending': True, 'prior_download_retry_marker_sha256': 'c7a3069eeb5486fbf9fbd2eed33bb33a9a927970dd8c7e38c82c601c5873f321', 'prior_workflow_sha256': 'ad3eccbc13743299f785bc22a5f5ae48ba30d3f8b43b7b5818cfbc5b38f7ee39', 'actual_prior_prebrowser_hold': {'run': 51999196307, 'job': 160775154822, 'artifact': 17932215611, 'bytes': 363697, 'sha256': '183522e400ad95a543a151b59f00e11e177e2c62d56d62bf891481e230a83c0c', 'actual_browser_attempted': False, 'actual_evidence_transfers_pass': True, 'actual_cause': 'UnicodeDecodeError Windows default charmap codec reading UTF-8 runtime overlay source; exact generate-runtime.py read_text'}}
assert H((d/'approved-download-retry.json').read_bytes())==r['prior_download_retry_marker_sha256']
PY_UTF8_RETRY
P=.github/vc-artifact/civic-crossroads-current-native-v3-ash-811-count-product-opening-private
python - "$P" <<'PYCURRENTCOUNTMARK'
from pathlib import Path
import hashlib,json,sys
d=Path(sys.argv[1]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes())
assert a=={'schema':'vc-811-count-private-opening-activation/1','private':True,'public':False,'publish':False,'actual_live_pending':True,'actual_manifest_sha256':'2f8a69e8e9fcfcf6cd3b39bae538d3d0d5d4ad19511119e75c32a59c4fd08ae8','checksum_manifest_sha256':H(d/'SHA256SUMS')}
assert H(d/'manifest.json')==a['actual_manifest_sha256']
PYCURRENTCOUNTMARK
(cd "$P"; sha256sum -c SHA256SUMS)
python - ".github/vc-artifact/civic-crossroads-current-native-v3-ash-811-count-product-opening-private-title-fresh-retry" "$P" <<'PYFRESH'
from pathlib import Path
import hashlib,json,sys
d,p=map(Path,sys.argv[1:]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes())
assert H(d/'approved.json')== "186066ebb80ef20cd02f8b60c189f1351e9b05adde859e6fb849320711227578" and a['actual_only_fixture_changed'] is True and a['private'] is True and a['public'] is False and a['publish'] is False
assert H(p/'manifest.json')==a['prior_manifest_sha256'] and H(p/'run-static-count-811.cjs')==a['prior_runner_sha256'] and H(p/'SHA256SUMS')==a['prior_checksum_sha256'] and H(d/'run-static-count-811-title-fresh.cjs')==a['current_runner_sha256']
PYFRESH
python - ".github/vc-artifact/civic-crossroads-current-native-v3-ash-811-count-product-opening-private-title-fresh-retry-generation" ".github/vc-artifact/civic-crossroads-current-native-v3-ash-811-count-product-opening-private-title-fresh-retry" <<'PYGENERATION'
from pathlib import Path
import hashlib,json,sys
d,p=map(Path,sys.argv[1:]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes())
assert H(d/'approved.json')=="3302cb417cd82608d1fa45fcc38381bfe4eaabbd8687d43e03f4c4a5f73c619e" and a['actual_only_fixture_changed'] is True and a['private'] is True and a['public'] is False and a['publish'] is False
assert H(p/'approved.json')==a['prior_retry_marker_sha256'] and H(p/'run-static-count-811-title-fresh.cjs')==a['prior_retry_runner_sha256'] and H(d/'run-static-count-811-title-generation.cjs')==a['actual_new_runner_sha256']
PYGENERATION
python - "$V" "$N" <<'PYV3MARK'
from pathlib import Path
import json,hashlib,sys
v,n=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=json.loads((v/'approved.json').read_bytes())
retry=json.loads((v/'approved-retry.json').read_bytes())
assert H(v/'approved.json')=='81cc86d71ea6f545dcaae56d6a46377d6adc566b0c4399df375a15ed301e082a'
assert retry=={'schema':'vc-private-v3-ash-800-single-paid-quote-retry/1','private':True,'public':False,'publish':False,'actual_live_pending':True,'prior_approved_sha256':H(v/'approved.json'),'prior_workflow_sha256':'167d62a65f2500ca80ba69d3974d5759c775a5b74abc32799d0f9d8ab06bfeaf','checksum_manifest_sha256':H(v/'SHA256SUMS'),'actual_prior_prebrowser_failure':{'run':51991646163,'job':160751035705,'artifact':17928658153,'bytes':22533,'sha256':'5298b3291f5525d85595aef95d6cd9d583c859619a89249bd398205fa2ebab9a','actual_browser_attempted':False,'cause':'missing PowerShell closing single quote'}}
assert H(v/'approved-retry.json')=='c0e72de4b5aed29acba431e6f7d813b4eb934393387bcd8779b77cc42aa472f4'
title_refresh=json.loads((v/'approved-title-refresh.json').read_bytes())
assert title_refresh=={'schema': 'vc-private-v3-ash-800-single-paid-title-refresh-retry/1', 'private': True, 'public': False, 'publish': False, 'actual_live_pending': True, 'prior_quote_retry_sha256': 'c0e72de4b5aed29acba431e6f7d813b4eb934393387bcd8779b77cc42aa472f4', 'prior_driver_sha256': '96939b9eb65a6d221f03806ebe69c603ff86cc3762aae700f5cb011d74aede4b', 'actual_title_refresh_driver_sha256': 'b12e8f84a2c729f3e8c8dfda024caef689e4a7ee34c238f1f4c1b04442ff5da2', 'actual_prior_browser_hold': {'run': 51992388113, 'job': 160753402410, 'artifact': 17929641120, 'bytes': 346438, 'sha256': '83fe737daa1bf45bd9b546e64fc46546d1166673446639f80473f11e06b82ea1', 'receipt_sha256': 'ff60226e880d306b69859230d9f2d8f7c0c9e88f395fb8367bcf82f7018cbc34', 'actual_new_game': False, 'actual_title_accepted_actions': 4, 'cause': 'Actual title observation stale; no physical tap'}}
assert H(v/'run-static-actual-three-build-cold-title-refresh.cjs')==title_refresh['actual_title_refresh_driver_sha256']
assert a['schema']=='vc-private-actual-native-v3-ash-800-single-paid-warm-activation/1' and a['private'] is True and a['public'] is False and a['publish'] is False and a['actual_live_v3_milestones_pending'] and a['actual_single_paid_warm_scope_only'] and not a['actual_cold_claim'] and not a['actual_three_paid_claim']
assert a['checksum_manifest_sha256']==H(v/'SHA256SUMS') and H(v/'bind-v3.py')=='9d7b5dc719735c55c5c13865434773133b17ce47b7863e6537b535bcc506670b' and H(v/'independent-v3-pin.json')=='2adcc2769f7b10417178854c68dd2f93881ef2ecfe4254c25dfdad2aa4f17718'
assert H(n/'approved-retry.json')=='97c07cf8f84ff78c3edbf17eb6f969766bb6ff815789219131585c1268ea6ebe' and H(n/'SHA256SUMS')=='06ac09831b4e3f0a74db5c67eb3ef21ca8ae49b3d4855a078bf50ac9469b590c'
assert a['actual_manifest_sha256']==H(v/'actual-v3-ash-800-candidate-manifest.json')=='66093cd865173a8fd78374afb4ce5fceb783eea43a9f03a6c7302bec325efc7b' and a['actual_pck_sha256']=='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'
assert H(v/'actual-three-build.cjs')==a['actual_helper_sha256'] and H(v/'run-static-actual-three-build-cold.cjs')==a['actual_driver_sha256']
PYV3MARK
(cd "$N";sha256sum -c SHA256SUMS)
python - "$N" <<'PY800MARK'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();a=json.loads((p/'approved-retry.json').read_bytes())
assert H(p/'approved.json')=='16830de18f4c6d11eef18fc645dbedf34580f0ef264a26a0ddecbf897ac8bb94'
assert a['actual_prior_prebrowser_failure']=={'run':51990160827,'job':160746311424,'artifact':17927749299,'bytes':18006,'sha256':'2dc0bf5a205afcb723055b9f6a96f8780eeca10535424dcc79cf205744a0fe33','actual_browser_attempted':False,'cause':'missing PowerShell closing single quote'}
assert a['schema']=='vc-private-v25-ash-800-live-scout-retreat-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_live_current_ash_pending'] and a['actual_v3_progress_profile_disabled']
assert a['checksum_manifest_sha256']==H(p/'SHA256SUMS') and a['actual_manifest_sha256']=='4ed968dc40cc015e146c7192f249884b539c507e6f226bf40c13d2e57355c1db'
assert H(p/'independent-pin.json')=='0443c15b791b2c720d159e843fb655d721aa80fe9e291e6970e3547083dd5bf3'
PY800MARK
python - "$M" "$C" <<'PY727COLD'
from pathlib import Path
import hashlib,json,sys
m,c=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=json.loads((c/'approved.json').read_bytes())
assert a['schema']=='vc-private-actual-native-two-source-727-single-paid-cold-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_single_paid_cold_scope_only'] and not a['actual_three_paid_regression_claim']
assert H(m/'approved.json')==a['prior_727_approved_sha256']=='27fd7a456ff60b6a2f541122e630426458f697a52860a9762c19164e887fe6d9' and H(m/'SHA256SUMS')==a['prior_727_checksum_sha256']=='16345e13207ffd561c8ab379c5d4bcc1955a7ba5e9fd97f204a70946133295c5'
assert a['prior_actual_717_single_artifact']==17926388660 and a['prior_actual_717_single_archive_sha256']=='2f854d166c8e7c0b55407458136f69be3c0305d6e2340640018a682a17d49400' and a['prior_actual_717_single_receipt_sha256']=='be0ee0119e27f8533c9a445fd5b00f50f953fff6992fe022836721844d9d98f0'
assert H(c/'SHA256SUMS')==a['checksum_manifest_sha256']=='260e7edeaa040486500da38628d599e9f2b5e312ddbcd8c863b9cf22bb5a70d4' and H(c/'run-static-actual-three-build-cold.cjs')==a['actual_cold_driver_sha256']=='15ca993a86bd02a80e484a4b3ed63a361fd722354440ad6c86f3f0f7019a8477' and H(m/'actual-three-build.cjs')==a['actual_single_helper_sha256']=='bb8874fc71427639ea5c55a4c24b0792509f1717a4df9599c5cad30d59a0a470'
assert a['actual_final_727_manifest_sha256']=='aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796' and a['actual_new_native_pck_sha256']=='0c770e83a76771b2a86d6c932cc982b9468904ccf11fc5eb14a6bad5f056b910'
PY727COLD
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

(cd ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private";sha256sum -c SHA256SUMS)
python - ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private" <<'PYPAID'
from pathlib import Path
import sys,hashlib,json
d=Path(sys.argv[1]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(d/'approved.json')=='7124d172a02510298df4c115e68c041bf217da17e4240727ab6f58086fd16a5a' and H(d/'SHA256SUMS')=='220e8d27d6e62f16e708d0c01a1a42ef972319c3e63e1fbf0857196592ccf823'
m=json.loads((d/'approved.json').read_bytes());assert m['private'] and not m['public'] and not m['publish'] and m['actual_pending'] and m['checksum_manifest_sha256']==H(d/'SHA256SUMS') and m['actual_candidate_manifest']==H(d/'manifest.json')
PYPAID
O="$RUNNER_TEMP/integrated-727-source-art-single-windows"
mkdir -p "$O/square2-reference"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17938341918" >"$O/square2-reference/meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/runs/52015483337" >"$O/square2-reference/run.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160827425465" >"$O/square2-reference/job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67075960 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17938341918/zip" -o "$O/square2-reference/outer.zip"
python - "$O/square2-reference" <<'PYREF'
from pathlib import Path
import sys,json,hashlib
d=Path(sys.argv[1]);a,r,j=[json.loads((d/n).read_bytes())for n in ['meta.json','run.json','job.json']];b=(d/'outer.zip').read_bytes()
assert a['id']==17938341918 and a['name']=='square2-paid-v3-exact-actual-pck-metadata-recovered-reference-NOT-PUBLIC' and a['workflow_run']['id']==r['id']==j['run_id']==52015483337 and j['id']==160827425465 and a['workflow_run']['head_sha']==r['head_sha']=='b5203f228b795af5c82e03a5e11004f1bb65dd86' and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success' and not a['expired']
assert len(b)==a['size_in_bytes']==67075960 and hashlib.sha256(b).hexdigest()==a['digest'][7:]=='4bb409d30ab37184003495d6e04407f42c5c030edc88e3e67d43d4f00526a18c'
PYREF

python - ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private-lf-manifest-retry" ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private" <<'PYLF'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert H(d/'approved.json')=='948ef53fcfb0a1efe1443201b41801d8755068fdb1154c702fd58d7a103cfbbd' and a['private'] and not a['publish'] and not a['public'] and a['actual_no_browser_or_paid_dispatch'] and a['actual_windows_normalized_exact']
assert H(p/'approved.json')==a['prior_marker_sha256'] and H(p/'SHA256SUMS')==a['prior_checksum_manifest_sha256'] and H(p/'run-static-square2-paid-cold.cjs')==a['prior_exact_runner_sha256'] and H(p/'manifest.json')==a['actual_candidate_manifest'] and H(d/'bind-paid-product-recovered-lf.py')==a['new_lf_binder_sha256']
PYLF

python - ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private-current-worker-retry" ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private" ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private-lf-manifest-retry" <<'PYWORKER'
from pathlib import Path
import sys,hashlib,json
d,p,l=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert H(d/'approved.json')=='a4d9118e4c91e580896962d069ad5a97bb9288e9574fac4e34cdaae42f056d81' and a['private'] and not a['publish'] and not a['public'] and a['prior_14_pass_no_worker_dispatch'] and a['actual_paid_semantics_unchanged']
assert H(l/'approved.json')==a['prior_lf_marker_sha256'] and H(p/'run-static-square2-paid-cold.cjs')==a['prior_source_runner_sha256'] and H(p/'manifest.json')==a['actual_candidate_manifest'] and H(d/'run-static-square2-paid-current-worker.cjs')==a['actual_new_runner_sha256']
for name,sha in {'actual-integrated-native-controls-2p.cjs': 'caba0ebe7c462036d2f76be1e6dbd093c3f428ee8d33aa1357e45061eef4d50e', 'crossroads-slot-inspect.cjs': '41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902'}.items():
 f=p/name;assert H(f)==sha;dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYWORKER

python - ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private-paused-resume-transport-retry" ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private-current-worker-retry" ".github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private" <<'PYRESUME'
from pathlib import Path
import sys,hashlib,json
d,w,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert H(d/'approved.json')=='12a0a584bc0ce43d7576266b83ce032897622cb1ac8f1e7331ee4c017238b98b' and a['private'] and not a['publish'] and not a['public'] and a['actual_product_unchanged'] and a['prior_actual_resume_native_requests']==0 and a['prior_actual_resume_frozen_exact']
assert H(w/'approved.json')==a['actual_prior_marker_sha256'] and H(w/'run-static-square2-paid-current-worker.cjs')==a['actual_current_worker_runner_sha256'] and H(p/'manifest.json')==a['actual_candidate_manifest'] and H(d/'actual-integrated-native-controls-2p.cjs')==a['actual_new_helper_sha256'] and H(d/'qa-actual-resume-transport-receipt.json')==a['actual_fixture_unit_receipt_sha256']
for src,name,sha in [(w,'run-static-square2-paid-current-worker.cjs',a['actual_current_worker_runner_sha256']),(p,'crossroads-slot-inspect.cjs','41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902')]:
 f=src/name;assert H(f)==sha;dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYRESUME

HX=".github/vc-artifact/civic-crossroads-current-native-hex6-paid-v3-webgpu-physical-cold-private"
(cd "$HX";sha256sum -c SHA256SUMS)
python - "$HX" <<'PYHEXMARK'
from pathlib import Path
import hashlib,json,sys
d=Path(sys.argv[1]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=json.loads((d/'approved.json').read_bytes())
assert a['schema']=='vc-private-actual-843-hex6-paid-cold/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_paid_cold_pending']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(d/'independent-official-proof.json')==a['native_official_proof_sha256'] and H(d/'run-static-hex6-paid-cold.cjs')==a['actual_runner_sha256'] and H(d/'manifest.json')==a['actual_candidate_manifest']
PYHEXMARK
mkdir -p "$O/hex6-reference"
gh api "repos/$GITHUB_REPOSITORY/actions/runs/52019735714" >"$O/hex6-reference/run.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160841047881" >"$O/hex6-reference/job.json"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17939997184" >"$O/hex6-reference/reference-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67477276 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17939997184/zip" -o "$O/hex6-reference/reference.zip"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17939294034" >"$O/hex6-reference/logs-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1925832 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17939294034/zip" -o "$O/hex6-reference/logs.zip"
python - "$O/hex6-reference" <<'PYHEXREF'
from pathlib import Path
import sys,json,hashlib
d=Path(sys.argv[1]);r,j=[json.loads((d/n).read_bytes()) for n in ['run.json','job.json']]
assert r['id']==j['run_id']==52019735714 and j['id']==160841047881 and r['head_sha']=='22aa4ddf3c923040f908e6367040e3aedc484e20' and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
for n,i,b,h,name in [('reference', 17939997184, 67477276, 'f8035c151a65fa8c02c28221d10aad159f23f1850dd0de505798a90015e893b2', 'civic-crossroads-current-native-recovered-square2-hex6-paid-v3-private-official-exact-reference-NOT-PUBLIC'), ('logs', 17939294034, 1925832, '90ab7e6cafee6505842b79ba336983f39d34e5a580807bf78cfcef2182220f1d', 'civic-crossroads-current-native-recovered-square2-hex6-paid-v3-private-official-reference-actual-logs')]:
 a=json.loads((d/(n+'-meta.json')).read_bytes());data=(d/(n+'.zip')).read_bytes()
 assert a['id']==i and a['name']==name and a['workflow_run']['id']==r['id'] and a['workflow_run']['head_sha']==r['head_sha'] and not a['expired'] and len(data)==a['size_in_bytes']==b and hashlib.sha256(data).hexdigest()==a['digest'][7:]==h
PYHEXREF

POOL=".github/vc-artifact/civic-crossroads-current-count2-six-verified-decoder-pool-844-opening-private"
(cd "$POOL";sha256sum -c SHA256SUMS)
python - "$POOL" ".github/vc-artifact/civic-crossroads-current-native-hex6-paid-v3-webgpu-physical-cold-private" <<'PYDECODEPOOL'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count2-6-verified-decoder-pool-844-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_tally_pending'] and a['actual_paid_cold_pending']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-exact-decoder-pool-receipt.json')==a['actual_cpu_http_receipt_sha256'] and H(d/'run-count-decoder-pool-tally.cjs')==a['actual_runner_sha256']
PYDECODEPOOL

GROUP=".github/vc-artifact/civic-crossroads-current-count2-six-grouped-decoder-844-native-rails-private"
(cd "$GROUP";sha256sum -c SHA256SUMS)
python - "$GROUP" ".github/vc-artifact/civic-crossroads-current-count2-six-verified-decoder-pool-844-opening-private" <<'PYGROUPED'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count2-6-grouped-decoder-844-native-rails-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_grouped_pending'] and a['actual_paid_cold_pending']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-count-grouped-native-inventory-receipt.json')==a['actual_cpu_native_inventory_receipt_sha256'] and H(d/'run-count-grouped-native-rails.cjs')==a['actual_runner_sha256'] and H(d/'independent-qualified-prior-proof.json')==a['actual_qualified_prior_proof_sha256']
q=json.loads((d/'independent-qualified-prior-proof.json').read_bytes());assert q['actual_decoder_full_two_count_success'] and q['actual_four_grouped_full_pair_success'] and q['actual_decoder_manifest']==a['actual_prior_manifest']
PYGROUPED

STABLE=".github/vc-artifact/civic-crossroads-current-count2-six-grouped-stable-compact-decoder-844-private"
(cd "$STABLE";sha256sum -c SHA256SUMS)
python - "$STABLE" ".github/vc-artifact/civic-crossroads-current-count2-six-grouped-decoder-844-native-rails-private" <<'PYSTABLE'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count2-six-grouped-stable-compact-decoder-844-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_grouped_stable_pending'] and a['actual_paid_cold_pending']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-compact-native-layout-receipt.json')==a['actual_cpu_compact_receipt_sha256'] and H(d/'run-count-grouped-stable-compact-native-rails.cjs')==a['actual_runner_sha256'] and H(d/'prior-actual-grouped-matrix-proof.json')==a['actual_prior_grouped_matrix_proof_sha256']
q=json.loads((d/'prior-actual-grouped-matrix-proof.json').read_bytes());assert q['actual_all_four_prior_arms_terminal'] and q['actual_prior_product_manifest']==a['actual_prior_manifest']
assert H(d/'actual-integrated-native-controls-2p.cjs')=='e91a0b076869aaee700554be2f7812ef0bcaf8e942e83083a50c83e4520fe6d4' and H(d/'actual-integrated-native-controls-6p.cjs')=='6cd6f89728c07bacd22ba90a1cba2ae0abd8cffb55825aa035d32108806bcd90' and H(d/'qa-presentation-reground-receipt.json')=='7e3f7f2f8087efa99774ca49beb3170e7d7ae5c6609f61a6143dd48a1ef887fe'
name='crossroads-slot-inspect.cjs';f=p/name;assert H(f)=='41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902';dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYSTABLE

SIX=".github/vc-artifact/civic-crossroads-current-count6-presentation-explored-845-grouped-stable-private"
(cd "$SIX";sha256sum -c SHA256SUMS)
python - "$SIX" ".github/vc-artifact/civic-crossroads-current-count2-six-grouped-stable-compact-decoder-844-private" <<'PYSIXEXPLORED'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count6-presentation-explored-845-grouped-stable-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_grouped_pending'] and a['actual_paid_cold_pending'] and a['actual_count2_source_unchanged']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-physical-explored-context-receipt.json')==a['actual_cpu_context_receipt_sha256'] and H(d/'run-count6-physical-explored-grouped.cjs')==a['actual_runner_sha256'] and H(d/'prior-actual-six-explored-hold-proof.json')==a['actual_prior_hold_proof_sha256']
q=json.loads((d/'prior-actual-six-explored-hold-proof.json').read_bytes());assert q['actual_both_6_arms_terminal'] and q['actual_manifest']==a['actual_prior_manifest']
name='crossroads-slot-inspect.cjs';f=p/name;assert H(f)=='41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902';dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYSIXEXPLORED
