"""Exact independent R88 source model-only candidate; no engine or export.
Copies full raw source manifest (~52 MB), intentionally no .godot imports.
External model fixture resolves only 51 inherited GD files, no art preload.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,re
D=Path(__file__).resolve().parent
W=D.parent
B=W/'vc-r88-six-integrated-native-export-source'
P=B/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
target=a.destination.resolve()
require(target.parent.parent==W and target.name=='project' and target.parent.name.startswith('vc-r102-'),'new isolated R102 project directory required')
require(not target.exists(),'new target must not already exist')
require(sha(B/'source-receipt.json')=='39c2213d888bd0ff5357384cd50c4e1b391320120840fa88a439753b1a52958b','exact R88 source receipt')
require(sha(B/'source-files.json')=='c7f5753429d55a95d85ee27439425c391f6dfbe37b2ead7218e3c66073dbc643','exact R88 file manifest')
base=json.loads((B/'source-files.json').read_text());r=json.loads((D/'source-receipt.json').read_text())
require(len(base)==1852 and digest(base)=='91fb62770b3865624c12640dd7569badeb80a90dc8e5817f9040a5b512db0393','exact canonical R88 source list')
for n,h in base.items():
 p=P/n
 require(Path(n).parts[0]!='.godot' and not Path(n).is_absolute() and '..' not in Path(n).parts and p.is_file() and not p.is_symlink() and sha(p)==h,'actual original source '+n)
for n,h in r['input_pins'].items():require(base.get(n)==h,'R102 base pin '+n)
for n,h in r['output_pins'].items():require(sha(D/n)==h,'R102 output pin '+n)
merged=dict(base);merged.update(r['output_pins'])
# Exact model dependency graph. The external proof uses the normal entry
# and scope, not the view, imported textures or a fake renderer.
seen=set();todo=['frontier_r46_parallel_fronts_private.gd']
while todo:
 n=todo.pop()
 if n in seen:continue
 seen.add(n)
 require(n in merged and n.endswith('.gd'),'model has an unexpected non-GD dependency '+n)
 text=(D/n if n in r['output_pins'] else P/n).read_text()
 todo+=re.findall(r'preload\("res://([^"]+)"\)',text)+re.findall(r'extends "res://([^"]+)"',text)
logical=sum((D/n if n in r['output_pins'] else P/n).stat().st_size for n in merged)
require(logical<80*1024*1024,'source only exceeds 80 MiB')
require(len(merged)==1853 and 'proof_r102_native_fair_fronts_external.gd' not in merged,'external fixture must remain outside source')
# Exact wire source unchanged: the model row schema matches prior renderer
# input, and the original current-only stock/visibility conversion remains.
wire_names=['frontier_v21_crossroads_webgpu_bridge.gd','frontier_r46_parallel_stock_authority.gd','frontier_r75_six_semantic_context_bridge.gd','frontier_r46_parallel_fronts_ai.gd','frontier_r46_parallel_fronts_view.gd','frontier_r46_parallel_fronts_private.gd','frontier_r46_parallel_fronts_slot_fence.gd']
wire={n:base[n] for n in wire_names}
require(all(merged[n]==h for n,h in wire.items()),'unexpected input/AI/view/slot source change')
if a.apply:
 require(shutil.disk_usage(W).free>logical+12*1024*1024,'not enough free scratch to copy independently')
 target.mkdir(parents=True)
 for n,h in merged.items():
  q=target/n;q.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(D/n if n in r['output_pins'] else P/n,q)
  require(q.stat().st_nlink==1 and sha(q)==h,'independent copy exact '+n)
 require(not (target/'.godot').exists(),'no imported/cache data expected')
 require(all(sha(P/n)==h for n,h in base.items()),'R88 original source preservation')
 (target.parent/'source-files.json').write_text(json.dumps(merged,sort_keys=True,indent=2)+'\n')
receipt={'schema':'vc-r102-model-only-materialization/1','applied':a.apply,'candidate':str(target),'model_dependencies':len(seen),'model_dependencies_gd_only':True,'source_count':len(merged),'logical_bytes':logical,'source_manifest_sha256_canonical':digest(merged),'base_source_manifest_sha256_canonical':digest(base),'source_recipe_sha256':sha(D/'source-receipt.json'),'external_fixture_sha256':sha(D/'proof_r102_native_fair_fronts_external.gd'),'original_resource_wire_source_pins':wire,'actual_render':False,'actual_web_wire':False,'actual_imports':False,'actual_runtime':False,'fresh_only':True,'old_pack_not_admitted':True}
if a.apply:(target.parent/'materialization-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
