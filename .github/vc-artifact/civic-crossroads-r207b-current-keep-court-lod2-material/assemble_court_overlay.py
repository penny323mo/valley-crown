from pathlib import Path
import hashlib,json,sys,shutil
S,Q,O=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base={'tevy-catalog-loader.mjs':'373b9ebfbadda2140440463cefe5cd259b7e463450269d7129582a14d03c5e62','tevy-pilot.mjs':'f42b8b852547800ad8a29af46945ec9c4d04bd80dbdd3e09972290d51d418866','dynamic-battle-scene.mjs':'01815346ba86e0846c90e0f81c8bcd8a75ead7d2a0f950c99508c8d2b6ccc9b7'}
assert not O.exists();assert all(H(S/n)==x for n,x in base.items());assert not (S/'keep-court-architecture.mjs').exists();shutil.copytree(S,O)
for n in [*base,'keep-court-architecture.mjs']:shutil.copyfile(Q/n,O/n)
assert len(list(O.rglob('*')))==len(list(S.rglob('*')))+1
for n in S.iterdir():
 if n.is_file() and n.name not in base:assert H(n)==H(O/n.name)
print(json.dumps({'base':base,'overlay':{n:H(O/n) for n in [*base,'keep-court-architecture.mjs']},'source_only':True,'public':False}))
