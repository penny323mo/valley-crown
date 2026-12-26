"""Extract only four genuine native count packets, exact receipt and original source pins; no state generation."""
from pathlib import Path
import hashlib,sys,json,io,zipfile
Q=Path(__file__).resolve().parent;src,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();M=json.loads((Q/'actual-native-packet-pins.json').read_bytes());raw=src.read_bytes();assert len(raw)==92325 and H(raw)==M['artifact_sha256']=='5e9dfc30244e88a8aa4009ac280d609647a00e092560b6a72d19689b81b9a1e2'
out.mkdir(exist_ok=False)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None
 for row in M['rows']:
  prefix=f'count-{row["count"]}/';assert int(z.read(prefix+'actual.exit'))==0
  rec=z.read(prefix+'receipt.json');assert H(rec)==row['original_native_receipt_sha256'];r=json.loads(rec);assert r['checks']=={2:153,6:171}[row['count']] and r['native_only'] and not r['webgpu_rendered'] and r['failures']==[]
  b=z.read(row['source_member']);assert len(b)==row['bytes'] and H(b)==row['sha256'];j=json.loads(b);assert j['tick']==row['tick'] and j['terrain_art_current']['actual_map_count']==row['count']
  (out/row['file']).write_bytes(b)
(out/'manifest.json').write_bytes((Q/'actual-native-packet-pins.json').read_bytes())
