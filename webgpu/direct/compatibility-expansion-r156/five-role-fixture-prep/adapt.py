from pathlib import Path
import json,hashlib,sys
R155=Path('vc-r155-woven-source-prep/r153-plus-woven')
TARGET=Path('vc-r156-five-role-fixture-prep')
receiptfile=Path(sys.argv[1]); ledgerfile=Path(sys.argv[2])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=json.loads((R155/'expected-source-files.json').read_text())
current=json.loads(ledgerfile.read_text())
src=(R155/'proof_r155_native_five_role_current.gd').read_text()
# Five-role source proof fixture is unchanged except exact final cross-lane pins.
changed={k:(base.get(k),v) for k,v in current.items() if base.get(k)!=v}
missing=set(base)-set(current)
assert not missing,missing
allowed={'frontier_r51_spacing_view.gd','frontier_r118_spacing_records_title.gd','frontier_r121_native_save_observer.gd'}
assert set(changed)==allowed,changed
for key,(old,new) in changed.items():
 if key=='frontier_r51_spacing_view.gd':
  assert src.count(old)==1;src=src.replace(old,new)
 else:
  src=src.replace('const R153_PINS={','const R153_PINS={"'+key+'":"'+new+'",',1)
# Verify all existing fixture resource path+sha pairs remain exact current source.
import re
pins=dict(re.findall(r'"([^"\n]+\.(?:gd|gdshader|bin|json|glb|md))":"([0-9a-f]{64})"',src))
assert len(pins)>=27
assert all(current.get(key)==val for key,val in pins.items()),[(key,val,current.get(key)) for key,val in pins.items() if current.get(key)!=val]
src=src.replace('R155_NATIVE_CURRENT_FIVE_ROLE_PROOF','R156_NATIVE_CURRENT_FIVE_ROLE_PROOF').replace('R155_WOVEN_ORIGINAL','R156_WOVEN_ORIGINAL').replace('R155_WOVEN_CURRENT','R156_WOVEN_CURRENT').replace('vc-r155-native-current-five-role/1','vc-r156-native-current-five-role/1').replace('exact R155 source','exact R156 source').replace('exact R153 concurrent source','exact R156 concurrent source')
fix=TARGET/'proof_r156_native_five_role_current.gd'
fix.write_text(src)
r={'schema':'vc-r156-source-only-five-role-fixture/1','exact_final_merged_receipt_sha256':sha(receiptfile),'exact_final_source_ledger_sha256':sha(ledgerfile),'exact_final_view_sha256':current['frontier_r51_spacing_view.gd'],'prior_r155_fixture_sha256':sha(R155/'proof_r155_native_five_role_current.gd'),'changed_only_pins_and_labels':True,'exact_changed_source_since_r155':changed,'all_fixture_source_pins_exact_current':pins,'fixture_sha256':sha(fix),'fixture_flags':['--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot'],'scope':'One native seeded opening actual own spear8 only. No save/continue action, no extra gameplay, no forest/ore/roof replay. Actual native existing idle actor + all 5 surfaces, original current query/25 skin/rig/animation/hands/props, prior and new texture object identity, exact reset, authority model state unchanged during probe. Bounded 16 iterations. No render, browser, phone, public claim.','success_marker':'R156_NATIVE_CURRENT_FIVE_ROLE_PROOF','actual_runtime':False,'actual_import':False}
out=TARGET/'receipt.json';out.write_text(json.dumps(r,indent=2)+'\n')
print('fixture',sha(fix),'receipt',sha(out),'pins',len(pins))
