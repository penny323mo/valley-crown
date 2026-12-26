set -euo pipefail
D=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-private
X=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-r2-private
Q=.github/vc-artifact/civic-crossroads-current-native-stage-actual-live-717-r4-utf8-private
F=.github/vc-artifact/civic-crossroads-current-six-flag-actual-live-724-private
M=.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-private
C=.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-cold-private
N=.github/vc-artifact/civic-crossroads-current-native-v25-ash-800-scout-retreat-private
V=.github/vc-artifact/civic-crossroads-current-native-v3-ash-800-single-paid-private
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '.files[].filename')" == ".github/vc-artifact/civic-crossroads-current-811-warehouse-import-resave-physical-cold-private/approved.json" ]]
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
python - "$W" <<'PY_WAREHOUSE'
from pathlib import Path
import hashlib,json,sys
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((d/'approved-warehouse-age2.json').read_bytes());assert r=={'schema': 'vc-private-current-811-actual-age2-warehouse-warm-activation/1', 'private': True, 'public': False, 'publish': False, 'actual_warehouse_live_pending': True, 'actual_physical_cold_claim': False, 'actual_previous_811_physical_cold_pending_separate': True, 'actual_manifest_sha256': '74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873', 'actual_expected_warehouse_fee': [0, 65, 10], 'actual_expected_age2_fee': [80, 60, 30], 'actual_expected_prior_barracks_fee': [0, 70, 0], 'prior_download_retry_marker_sha256': 'c7a3069eeb5486fbf9fbd2eed33bb33a9a927970dd8c7e38c82c601c5873f321', 'prior_workflow_sha256': 'ad3eccbc13743299f785bc22a5f5ae48ba30d3f8b43b7b5818cfbc5b38f7ee39', 'actual_warehouse_helper_sha256': 'e078eff68dc3e3fbc5f43926513d4bb19f2f8cf1d991572d449cc1109d93c9e0', 'actual_warehouse_driver_sha256': '77e2210edc21c12b8b091ee6201c610277a5c377cb0d63c889bc2218f6d1680f'}
assert H((d/'approved-download-retry.json').read_bytes())==r['prior_download_retry_marker_sha256']
assert H((d/'actual-warehouse-ordinary-age2.cjs').read_bytes())==r['actual_warehouse_helper_sha256'] and H((d/'run-static-actual-warehouse-age2.cjs').read_bytes())==r['actual_warehouse_driver_sha256']
PY_WAREHOUSE
python - "$W" <<'PY_WAREHOUSE_UTF8'
from pathlib import Path
import hashlib,json,sys
assert sys.flags.utf8_mode==1
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((d/'approved-warehouse-age2-utf8.json').read_bytes());assert r=={'schema': 'vc-private-current-811-warehouse-age2-utf8-no-repeat-retry/1', 'private': True, 'public': False, 'publish': False, 'actual_warehouse_live_pending': True, 'prior_warehouse_approved_sha256': '9f1a717044bc13f05541b803f7e6f389923863f8663e5cc761b10a95d5f188cd', 'prior_workflow_sha256': 'ef2066272c395e04fdc5e67e32e816f789c1af7cb48ca56dc5398311d61a1e3c', 'actual_prior_prebrowser_hold': {'run': 51999482334, 'job': 160776075079, 'artifact': 17932307051, 'bytes': 363695, 'sha256': 'aef56c753c302876dd4d47368cafa3c5aa7ac8f09b66facb09bc757e499742bd', 'actual_browser_attempted': False, 'actual_evidence_transfers_pass': True, 'actual_cause': 'UnicodeDecodeError Windows default charmap codec reading UTF-8 runtime overlay source; exact generate-runtime.py read_text'}, 'prior_helper_sha256': 'e078eff68dc3e3fbc5f43926513d4bb19f2f8cf1d991572d449cc1109d93c9e0', 'actual_strict_no_repeat_helper_sha256': '07f6557f035ba3b519224dc6f97cb626a924794d6b78fe0f37cde343ba8cb65c', 'actual_warehouse_driver_sha256': '77e2210edc21c12b8b091ee6201c610277a5c377cb0d63c889bc2218f6d1680f'}
assert H((d/'approved-warehouse-age2.json').read_bytes())==r['prior_warehouse_approved_sha256'] and H((d/'actual-warehouse-ordinary-age2.cjs').read_bytes())==r['prior_helper_sha256'] and H((d/'actual-warehouse-ordinary-age2-STRICT-NO-REPEAT.cjs').read_bytes())==r['actual_strict_no_repeat_helper_sha256']
PY_WAREHOUSE_UTF8
A=.github/vc-artifact/civic-crossroads-current-811-full-paid-age2-local-pager-private
python - "$W" "$A" <<'PY_NEW_PAGER_MARK'
from pathlib import Path
import hashlib,json,sys
w,a=map(Path,sys.argv[1:]); H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(a/'approved.json')=='8e5b985dc7228f274a33c3f18576f06d092191559ebb6e2fe28c49cbfcc11d4c'
q=json.loads((a/'approved.json').read_bytes());assert q=={'schema': 'vc-private-current-811-full-paid-age2-local-pager/1', 'private': True, 'public': False, 'publish': False, 'actual_fresh_new_not_seeded': True, 'actual_warehouse_live_pending': True, 'prior_workflow_sha256': '3c667f6af5f12eef5edfa1d4cca2d0bf99971126b7b1c891d5dd844c34190725', 'prior_warehouse_utf8_approved_sha256': '4adf06ecb3deea6f92189bacc6eae7c0938e399aff1501b4e601048a3ca0a264', 'actual_driver_sha256': '77e2210edc21c12b8b091ee6201c610277a5c377cb0d63c889bc2218f6d1680f', 'actual_helper_sha256': 'bb56dd3d30c031a741ade0c3a193957d62291619c07eac4d16de87f07f86c088', 'actual_readonly_diag': {'id': 17934013291, 'run': 52005256337, 'job': 160794618604, 'head': '49df4243d73a375a2a69cac85e9dd788b2343279', 'bytes': 1395931, 'sha256': 'e385ab7b35cedfd82e1b9eec4b2debb6435e595164be3659134875c390264293', 'receipt_sha256': 'ea2ca127cd5d63d50c27537ce1f37c8ff1fd2ba485c29078d20cf996996c15b1', 'seed_readonly_only': True, 'actual_page_2_visible_same_authority': True, 'actual_strict_pager_witness_hold': True, 'actual_paid_age2_or_warehouse': False}}
assert H(w/'approved-warehouse-age2-utf8.json')==q['prior_warehouse_utf8_approved_sha256']
assert H(w/'run-static-actual-warehouse-age2.cjs')==q['actual_driver_sha256'] and H(a/'actual-warehouse-ordinary-age2-FRESH-CDP-PAGER.cjs')==q['actual_helper_sha256']
PY_NEW_PAGER_MARK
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

RESTORE=.github/vc-artifact/civic-crossroads-current-811-warehouse-import-resave-physical-cold-private
echo "79370d3a44f82f2610e69923d2b19b23866cba342c19f6c1a6bed127a9d87907  $RESTORE/approved.json" | sha256sum -c -
echo "d444cf91739f564ddbd346c39810fce322116d7f11150118a5121f6b89dce105  $RESTORE/run-static-actual-imported-warehouse-resave-physical-cold.cjs" | sha256sum -c -
echo "f0156787c1955fc8c9c9517ddc6f042103d16080948b83d7ac9447a1f6b7369d  $RESTORE/independent-actual-warm-paid-warehouse-native-threshold-scoped-pass.json" | sha256sum -c -
