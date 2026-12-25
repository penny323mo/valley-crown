#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r049-d41164b4-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'4f4cf19818fa2442ab43cb3037d11be9283250d1','base_tree':'c250a22593b2681a4cb9bc94f0f268d79db12a2a'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# Exact scoped separate local actual paid mixed4/direct move HOLD and
# genuine survival save/cold PASS; no all-four-survive or public/phone claim.
expected_local_browser = {'all_four_survive': False, 'all_one_run': False, 'arms': {'first_hold': {'scope': 'prior exact cold, operator prompt HOLD', 'sha256': 'b9ed5545a6053220de2e22144f10a5f124942b7986c3350595c450108194f287'}, 'mixed_four_movement_hold': {'actual_direct_group_move': True, 'actual_paid_spear_bow': True, 'actual_selected_count': 4, 'cancel_exact': True, 'confirm_committed': True, 'retained_transport_aborts': 2, 'scope': 'genuine natural hostile loss before saving, all-four survival gate HOLD', 'sha256': '84f425d8031eafd4229fe2d6e34c4b0aec421d099f1b1a3d95ca5bf567fad734', 'shots': {'006-actual-training-batch-1.png': 'ddb432754b988c58dc2ba0b123f09df2d8b774598eb0feb15b64e6f8d684bf43', '012-actual-idle-military-actual-card.png': '0160ee5888fb8aaf8a212528482f0e2a7c991199a83ee27bd236e5d940d83e29', '013-actual-direct-formation-ground.png': '95923a3ff5d14e4b53ebf3e92d034b61257a72529f089017da01c782976e9e68', '014-actual-Pause.png': 'b812bdf2ea79067d051e646816f99f86a11f749d607bbcb6949eaebc8ff155a2', '016-actual-overwrite-cancel.png': 'b812bdf2ea79067d051e646816f99f86a11f749d607bbcb6949eaebc8ff155a2', '017-actual-overwrite-second.png': '30cf8972106e25f8cfe3199a499e2f561a374d55c3d84eef3d30b0b8389d54ab'}}, 'six_recruited_hold': {'scope': 'real four paid recruits, army six, operator measured pager too small HOLD', 'sha256': 'b0d85503c118662a59457171ff7cdc553bc4958cf05f1d8361ef927dbf5c8740'}, 'survival_cold': {'actual_all_four_recorded_goal_cells_distinct': True, 'actual_confirmed_slot_sha256': 'db87ef79679e34e1bdda1561133b861fc40dfb67308b8e91e77bf7026c08f990', 'bank': [537, 133, 264], 'cold_exact_same_slot': True, 'live_two_original_and_paid_reached_distinct_goals': True, 'prior_tick': 1117, 'raw_resume_live_field': True, 'recorded_troops': [{'goal': [65, 6], 'hp': 0.0, 'id': 8, 'kind': 'spear', 'mode': 'move', 'pos': [60, 2]}, {'goal': [64, 5], 'hp': 14.0, 'id': 9, 'kind': 'bow', 'mode': 'idle', 'pos': [64, 5]}, {'goal': [66, 5], 'hp': 0.0, 'id': 25, 'kind': 'spear', 'mode': 'idle', 'pos': [66, 5]}, {'goal': [65, 4], 'hp': 18.0, 'id': 26, 'kind': 'bow', 'mode': 'idle', 'pos': [65, 4]}], 'retained_transport_aborts': 1, 'saved_tick': 1697, 'sha256': '05be2f25b22bfdb5ee552bd79c818a06c740c987681d289b9717041296c06175', 'shots': {'001-actual-survival-cold-title.png': 'db01c6983e7705b4ec8d2167dad682ae8bf3e0be008836995a51cdb04333674e', '002-actual-cold-Continue.png': 'd56c369630f02b3d69275f641df4c88c26f681ada3934739d3ef81fe2e1c3dd0', '003-actual-cold-paused.png': 'd56c369630f02b3d69275f641df4c88c26f681ada3934739d3ef81fe2e1c3dd0', '004-actual-cold-Resume.png': '2813bc694d2b871fe5b1a26286fdd3c447bbca500ac17b3e52136404d1bde99a'}, 'terminal_scope_complete': True}}, 'artifact_id': 17824949596, 'exact_web_paid_fee_claim': False, 'full_natural_match': False, 'local_browser_only': True, 'native_actual': {'close_pair': '74fcfe1e0b28821059e4998f4c277cdac89febb1a40da94e3cb8a7f9e7c22a56', 'hostile_scope': 'd01129cbe214ebeea52dc0b88a42380fa53385c0cd16781689eea269165e8199', 'model_checks': 661, 'model_matrix': 'c1ef106af5afd2ff2d8107f7a41fdea3b876afe81a106558a5a93a9256be95fe', 'native_matched_pair_checks': 220, 'normal_pair': '1b845e5a8b1bbf87febe7725fd92ae93b2e80a592565bff11bc22e5686557d4b'}, 'one_existing_key_only': True, 'physical_iphone_claim': False, 'post_resume_decoded_tick_claim': False, 'pristine_transport': False, 'public_network_pending': True, 'raw_pck_sha256': 'd41164b4f7c36b8e84b95887f933739367ed2eb988d2e541c0ebfab9ea1d78df', 'scope': 'Exact separate local raw Web paid mixed4 selection/direct move, post-battle genuine save and cold surviving two (all4 recorded distinct goal cells, two alive arrival). Original 3 HOLDs retained; native matched8 formation only separate. No public or full survival.', 'source_commit': '728e740a5d74d5ce0c05b113aed11bc5eac42d52'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='87a67e7df2782d24d762ecb38394dfaece3101bff0c60b7fc0881c50c7f6026f'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r049-d41164b4-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Only two review files differ from the exact fresh dormant Main;
# all other original runtime, old/public and independent paths preserved.
install_files={'.github/vc-artifact/r049-d41164b4-raw-asset/'+k for k in ['verify_activation.py','SHA256SUMS']}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='modified' for r in parent['files'])
assert parent['parents'][0]['sha']=='4f4cf19818fa2442ab43cb3037d11be9283250d1'
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
