from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parent;P=Path(sys.argv[1]);mp=P/'manifest.json';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pin=lambda p:dict(bytes=p.stat().st_size,sha256=H(p))
assert H(mp)=='b942c3853cd4f97d20efc6245a628ebf7eff7aa63fdd64cee588b9d674808582'
assert H(R/'manifest.json')=='0675ac3cb499e92ad87f81cd8070da0cf5f3055beb4881eb33e37f7b9ef5e3f8'
base=json.loads(mp.read_text());m=json.loads((R/'manifest.json').read_text());assert base['file_count']==m['file_count']==837
changes=m['latest_changed'];assert set(changes)=={'vc-launch.js','runtime/battle-console-count-v2.mjs'}
assert set(base['files'])==set(m['files']) and {k for k in base['files'] if base['files'][k]!=m['files'][k]}==set(changes)
for k,v in base['files'].items():assert pin(P/'package'/k)==v,k
for k,x in changes.items():
 src=R/'web-proof-delta'/k;assert pin(src)==x['after']==m['files'][k] and pin(P/'package'/k)==x['before'];(P/'package'/k).write_bytes(src.read_bytes())
for k,v in m['files'].items():assert pin(P/'package'/k)==v,k
mp.write_bytes((R/'manifest.json').read_bytes());print('actual count2 paid proof exact candidate overlay',H(mp))
