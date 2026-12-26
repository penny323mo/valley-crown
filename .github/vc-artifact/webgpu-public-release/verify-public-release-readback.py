#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,sys,urllib.request,time
D,T=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((D/'approved-release.json').read_bytes());r=json.loads((T/'actual-release-readback.json').read_bytes())
c=json.loads((T/'actual-tag-commit.json').read_bytes());assert c['sha']==a['source_commit'] and c['commit']['tree']['sha']==a['source_tree']
assert r['tagName']==a['source_release_tag'] and len(r['assets'])==1 and r['assets'][0]['name']==a['source_asset_name'] and r['assets'][0]['size']==a['archive_bytes']
u='https://github.com/penny323mo/valley-crown/releases/download/'+a['source_release_tag']+'/'+a['source_asset_name']
for attempt in range(3):
 try:
  with urllib.request.urlopen(u,timeout=90) as p:
   assert p.status==200 and p.geturl().startswith('https://');b=p.read()
  assert len(b)==a['archive_bytes'] and H(b)==a['archive_sha256'];break
 except Exception:
  if attempt==2:raise
  time.sleep(5)
r['actual_tag_commit']=c['sha'];r['actual_tag_tree']=c['commit']['tree']['sha']
r['independent_public_asset_byte_readback']={'url':u,'bytes':len(b),'sha256':H(b)}
(T/'actual-release-readback.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
