#!/usr/bin/env python3
"""Create only a small exact-source detached R53 route overlay. No export."""
import argparse, hashlib, json
from pathlib import Path
BASE_PINS={
'frontier_r47_duel_pause.gd':'c4ffd99efe8eb8a7b5051b5f78c2d0105942ad8504cb6be839a895fc231de134',
'frontier_r47_duel_private.gd':'b50d78aec12b71aa3f823d58334c081e9c8e208e8e333b441b3db44a3a6e7832',
'frontier_r47_duel_render_bridge.gd':'524dacc3e8544f9a788fdecd5fc74e77d4315aa754efabf930da5e38d9da5e64',
'frontier_r47_duel_scope.gd':'100b689f450a654fd08cce41af0745872f9dd9bd219edba816910107fe90813d',
'frontier_r47_duel_slot_fence.gd':'fa4ce3473936af6cab89fc11e780b6f950584c1c29b2b1053e3769c8e2ff2ec8',
'frontier_r47_duel_view.gd':'d2a3bc676e2f9c01aaf16d8dfbf1615f4d5406e5a7f74065eddf9425079f6458',
'frontier_r47_duel_view.tscn':'1a1e4a937b9741f0a753dae091a7b6c6f98767b564f3fa638ff760720218d4f4',
'proof_duel_native.gd':'0e70ff2e62d7c5ed1d487abe6c805ea9192d7af69cfa408151d6cca46fd52ee9'}
PRIOR_NATIVE='3696b323853fa2880c067edde256a29a8c77c07d89fc3a9721dfd0cbd0041e77'
OLD_PCK='7ff3dd7c7700c6b46437df9caa151c28500b78f11cf2275f8e502278a2eb4c93'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def assert_file(p,d):
    if p.is_symlink() or sha(p)!=d:raise ValueError("exact SHA mismatch "+str(p))
def main():
    a=argparse.ArgumentParser();a.add_argument('r47',type=Path);a.add_argument('output',type=Path);ns=a.parse_args()
    here=Path(__file__).resolve().parent;r47=ns.r47.resolve();out=ns.output.absolute()
    if out.exists() or out==r47 or r47 in out.parents:raise ValueError("fresh independent output only")
    for n,d in BASE_PINS.items():assert_file(r47/n,d)
    assert_file(r47/'actual-native-route-qualification.json',PRIOR_NATIVE)
    report=here/'static-result.json';check=json.loads(report.read_text())
    if not check.get('pass') or check.get('checks')<43 or len(check['source_sha256'])!=3 or check.get('actual_native_prior_sha256')!=PRIOR_NATIVE:raise ValueError("static source scope")
    for n,d in check['source_sha256'].items():assert_file(here/n,d)
    names=list(BASE_PINS)+['frontier_r53_duel_orders.gd']; pins=dict(BASE_PINS)
    for n in ['frontier_r47_duel_view.gd','frontier_r53_duel_orders.gd']:pins[n]=check['source_sha256'][n]
    out.mkdir(parents=True)
    for n in names:
        src=(here if n in ['frontier_r47_duel_view.gd','frontier_r53_duel_orders.gd'] else r47)/n
        with (out/n).open('xb') as f:f.write(src.read_bytes())
        assert_file(out/n,pins[n])
    receipt={"schema":"vc-r53-duel-native-ops-source-overlay/1","source_only":True,"native_parsed":False,"native_run":False,"web_export":False,"browser":False,"public":False,"profile":"vc-r47-crossroads-duel-two/1","geometry":"v15_civic_crossroads_2p_geometry_v1","model":"v17_civic_crossroads_timber_model_2p_v1","save_mode":"fresh_only_codec_unqualified","previous_native_proof_sha256":PRIOR_NATIVE,"previous_native_proof_only_for_prior_unmodified_source":True,"static_report_sha256":sha(report),"source_pins":pins,"future_exact_export":{"main_scene":"res://frontier_r47_duel_view.tscn","stem":"frontier-duel-r53","route":"frontier-two-r53-duel-ops-pilot.html","required_new_compiled_script":"frontier_r53_duel_orders.gd","prior_pack_forbidden":OLD_PCK,"new_pack_sha256":None,"require_one_new_actual_target_engine_core_proof":True,"require_new_stage_and_manifest":True,"require_real_native_input_hud_proof_in_browser":True}}
    (out/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
