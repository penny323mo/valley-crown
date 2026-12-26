from pathlib import Path
import json,hashlib,sys,zipfile,io
D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
zpath,out=map(Path,sys.argv[1:]);raw=zpath.read_bytes()
assert len(raw)==723678 and H(raw)=='5846fff526cd29ef20b9ecaf4f85960c9cec97b54d531bdd6d491a201ff3ca1e'
z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
def get(name,sha=None):
 n=[x for x in z.namelist() if x==name or x.endswith('/'+name)];assert len(n)==1,name
 b=z.read(n[0]);assert sha is None or H(b)==sha,name;return b
pins={'native/actual-native-packet.json':'ccbe67d7c8cd828f7e45f257f808f9c0f3a44a1764d0490147f6e12003ac5db9','native/actual-native-same-state.png':'3ad961a5230b739ae50e1f24f2dd8ae90b78e03077b85495a2718cdd4cbbfe19','native/receipt.json':'3b750b4724f9551d4b49ba59446c792fd49be759029a6b7f16d51eeb141391d0','actual/receipt.json':'5b17f1efb09811a94b0ddaa69c490701adf545b67c14d2f1e064a7f338b9fb39','actual/actual-three-new-same-native-state.png':'37cf7ae513c753936b62f4a04f85484e10e86b1367dcea5d7558d6f6a2e54380'}
rows={n:get(n,p) for n,p in pins.items()}
s=json.loads(rows['native/actual-native-packet.json']);n=json.loads(rows['native/receipt.json']);r=json.loads(rows['actual/receipt.json'])
assert n['checks']==190 and not n['failures'] and n['native_only'] and not n['webgpu_rendered'] and s['active'] and s['lineage']==3 and s['tick']==1 and s['session']==1 and s['sequence']==3
assert r['actual_game_renderer_pass'] and not r['errors'] and r['actual_backend']=='webgl2' and r['source_packet_sha256']==pins['native/actual-native-packet.json'] and r['source_view']==s['view'] and not r['public'] and not r['playable'] and not r['live_gameplay']
out.mkdir()
for n,b in rows.items():
 f=out/n;f.parent.mkdir(exist_ok=True);f.write_bytes(b)
(out/'actual-source-packet-pins.json').write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
