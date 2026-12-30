#!/usr/bin/env python3
"""Pure additive terrain preparation on exact R48 parallel scene.
No staging into the existing package, native change, export, browser or push.
Parent can compose transform_scene after an independently owned keep change.
"""
from pathlib import Path
import argparse, hashlib, json, subprocess, difflib
HERE=Path(__file__).resolve().parent
PINS={
 "runtime/compatibility-parallel-scene-r48-masonry.mjs":"5f71de5a97185a7c4f34c21bf2608cc046d110fd5c43e3e7209e01153114e04a",
 "runtime/parallel-ground-r46.mjs":"bf0ad3ed22fcf3225715cb5555d7520909f3b0dc0e6e6073197ea83371d82455",
 "runtime/compatibility-parallel-authority-r46.mjs":"02317e05ed68a92fba2926bf41e275cd8139344e6fca4645699a1fc698ec48ac",
 "runtime/compatibility-six-art-r41.mjs":"f1b5a69588522ddeec2fc9481374b1bafd2aba85cf35ffd59c769b0a96a13498",
 "runtime/compatibility-r20-native-ground-cache.mjs":"e26a6c135c4853a7e880ea5dba84511cac0f2fe4f7d500d75e773d54133c8b9c",
 "parallel-pilot-manifest-r46.json":"2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3",
}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def once(source,old,new):
 if source.count(old)!=1:raise ValueError("HOLD nonunique R53 independent ground anchor "+old)
 return source.replace(old,new,1)
def transform_scene(source):
 """Use only these six anchors; do not rewrite another lane's keep/HUD code."""
 source=once(source,"import {gradeParallelGround} from './parallel-ground-r46.mjs';","import {gradeParallelGroundR53,createParallelGroundAppearanceCacheR53} from './parallel-ground-r53.mjs';")
 source=once(source,"function geo(a){","function geo(a,worldAppearanceCache){")
 source=once(source,"const art=gradeParallelGround(a,g,sixGroundPigments(a,g));","const art=gradeParallelGroundR53(a,g,sixGroundPigments(a,g),worldAppearanceCache);")
 source=once(source,"const contactGrade=createSixContactGrade(T);","const contactGrade=createSixContactGrade(T);\n const worldAppearanceCache=createParallelGroundAppearanceCacheR53();")
 source=once(source,"contactGrade.clear();stockFitCache.clear();","contactGrade.clear();worldAppearanceCache.clear();stockFitCache.clear();")
 source=once(source,"const g=geo(a);ground.geometry.dispose();","const g=geo(a,worldAppearanceCache);ground.geometry.dispose();")
 return source
def compose(base,out):
 base,out=Path(base),Path(out)
 assert not out.resolve().is_relative_to(base.resolve())
 assert not out.exists()
 for p,d in PINS.items():assert sha(base/p)==d,p
 m=json.loads((base/'parallel-pilot-manifest-r46.json').read_text())
 assert m['profile']=='vc-r46-parallel-fronts-six/1' and m['geometry']=='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1' and m['model']=='v45_civic_parallel_fronts_6p_native_model_candidate_v1' and m['pack']['sha256']=='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'
 prior=(base/'runtime/compatibility-parallel-scene-r48-masonry.mjs').read_text()
 new=transform_scene(prior)
 out.mkdir(parents=True)
 mod=HERE/'parallel-ground-r53.mjs'
 # Detached reference only. Parent integrates the source module and six exact
 # anchor edits into its own combined scene rather than replacing R48.
 files={"parallel-ground-r53.mjs":mod.read_text(),"compatibility-parallel-scene-r53-terrain.mjs":new}
 for n,v in files.items():
  q=out/n;q.write_text(v);subprocess.run(['node','--check',str(q)],check=True)
 patch=''.join(difflib.unified_diff(prior.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='runtime/compatibility-parallel-scene-r48-masonry.mjs',tofile='runtime/compatibility-parallel-scene-r53-terrain.mjs',n=2))
 (out/'independent-terrain.patch').write_text(patch)
 return {"schema":"vc-r53-parallel-terrain-detached-compose/1","scope":"Exact source-only R48 private parallel variant; no browser, native, export, stage or deployment","base_source_pins":PINS,"manifest_unchanged":PINS["parallel-pilot-manifest-r46.json"],"native_pack_sha256":m['pack']['sha256'],"source_module":"parallel-ground-r53.mjs","combined_parent_use":"apply transform_scene to combined text with independent keep edits and stage new module in separate runtime. Bounded scene-local appearance cache reset with native world. Marker renderer.actualR41SixArt.ground.actualR53ParallelGround. Keep existing host/boot/authority, new route/version owned by parent.","reference_scene_not_shared_stage":True,"new_files":{k:{"sha256":sha(out/k),"bytes":(out/k).stat().st_size} for k in [*files,"independent-terrain.patch"]},"base_unchanged":all(sha(base/p)==d for p,d in PINS.items())}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');a=p.parse_args()
 result=compose(a.base,a.out);Path(a.out,'compose-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
