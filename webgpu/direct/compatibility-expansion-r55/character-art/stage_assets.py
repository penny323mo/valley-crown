"""Copy only exact new source runtime assets/license to new private stage.
No publish, native export, browser, branch, network. Parent owns composition.
"""
from pathlib import Path
import argparse,json,hashlib,shutil
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('stage',type=Path);a=p.parse_args();stage=a.stage.resolve()
if stage==Path('/tmp/vc-r48-parallel-private'):raise SystemExit('do not mutate frozen R48')
d=json.loads((ROOT/'source-result.json').read_text())
out=[]
for r in d['runtimeMaps']:
 src=ROOT/Path(r['file']).name;dst=stage/'assets'/r['file']
 b=src.read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert dst.read_bytes()==b
 else:shutil.copyfile(src,dst)
 out.append({'path':str(dst.relative_to(stage)),'bytes':len(b),'sha256':r['sha256'],'dimensions':[r['width'],r['height']]})
for src_name,dest in [('LICENSE-R55-LINEN.md','assets/character-r55/LICENSE-R55-LINEN.md'),('compatibility-parallel-worker-linen-r55.mjs','runtime/compatibility-parallel-worker-linen-r55.mjs'),('worker-tunic-pins-r55.mjs','runtime/worker-tunic-pins-r55.mjs')]:
 src=ROOT/src_name;dst=stage/dest;dst.parent.mkdir(parents=True,exist_ok=True);b=src.read_bytes()
 if dst.exists():assert dst.read_bytes()==b
 else:shutil.copyfile(src,dst)
 out.append({'path':dest,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
print(json.dumps({'scope':'new additive runtime source files only; no route or manifest', 'additions':out},indent=2))
