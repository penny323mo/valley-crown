#!/usr/bin/env python3
"""Read-only validate exact base; make one detached addition overlay (no stage writes)."""
from pathlib import Path
from PIL import Image
import json,hashlib,os,argparse
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=Path('/tmp/vc-r55-parallel-private/assets'));p.add_argument('--output',type=Path);a=p.parse_args();d=json.loads((ROOT/'source-profile-result.json').read_text()); full=d['profiles']['full-2k']['pins']; bal=d['profiles']['mobile-balanced-2k-diffuse']['pins'];adds=[]
def check(q,r):
 b=q.read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'] and Image.open(q).size==(r['width'],r['height']),str(q)
for r in full:check(a.base/r['file'],r)
for r in bal:
 assert not r['color'] or (a.base/r['file']).is_file()
 if (a.base/r['file']).exists():check(a.base/r['file'],r);continue
 assert r['derived'] and not r['color'];check(Path(r['sourcePath']),r);adds.append(r)
if a.output:
 a.output.mkdir(parents=True,exist_ok=False)
 for r in adds:
  q=a.output/r['file'];q.parent.mkdir(parents=True,exist_ok=True);os.link(r['sourcePath'],q);check(q,r)
result={'scope':'actual source files and proposed additive asset overlay only; no browser or native pack mutation','exactBaseFullRows':len(full),'additions':[{'file':r['file'],'bytes':r['bytes'],'sha256':r['sha256'],'dimensions':[r['width'],r['height']]} for r in adds],'additionBytes':sum(r['bytes'] for r in adds),'outputCreated':bool(a.output)}
print(json.dumps(result,indent=2))
