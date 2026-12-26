from pathlib import Path
import sys,json,gzip,base64,hashlib
p,o=map(Path,sys.argv[1:3]);n=sys.argv[3];assert n in ('2','6')
m=json.loads((p/'native-provenance-pins.json').read_bytes());assert m['schema']=='vc-actual-local-native-727-ridge-scout-R3-source-pins/1' and m['actual_native_headless_no_png'] and not m['public']
o.mkdir()
for k,row in m['parts'][n].items():
 b=gzip.decompress(base64.b85decode(b''.join((p/a).read_bytes()for a in row['parts'])))
 assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 (o/k).write_bytes(b)
