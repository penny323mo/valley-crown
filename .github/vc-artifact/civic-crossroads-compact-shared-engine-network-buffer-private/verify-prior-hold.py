from pathlib import Path
import json,hashlib,zipfile,sys
D=Path(__file__).resolve().parent;p=json.loads((D/'prior-actual-hold-pin.json').read_bytes());z=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
assert z.stat().st_size==p['outer_bytes'] and H(z.read_bytes())==p['outer_sha256']
with zipfile.ZipFile(z) as f:
 assert f.testzip() is None
 rb=f.read('actual/receipt.json');assert H(rb)==p['actual_receipt_sha256'];r=json.loads(rb)
 assert not r['complete'] and r['actual_opening'] and not r['denied'] and len(r['errors'])==1 and 'actual browser response body mismatch' in r['errors'][0]
 assert H(f.read('actual/01-actual-static-new-three-opening.png'))==p['actual_opening_png_sha256'];mb=f.read('compact-private/compact-manifest.json');assert H(mb)==p['actual_compact_manifest_sha256'];m=json.loads(mb)
 required=[m['route_prefix']+'index.pck']+[m['engine_donor_prefix']+n for n in ('index.js','index.wasm','index.audio.worklet.js','index.audio.position.worklet.js')]
 assert all(any(x['path']==n and x['bytes']==m['files'][n]['bytes'] and x['sha256']==m['files'][n]['sha256'] for x in r['finished']) for n in required)
 assert not any(x['path']==m['old_pck_negative_only']['path'] for x in r['served'])
 for n in required[:3]:
  x=next(x for x in r['netResponses'] if x['path']==n);assert x['status']==200 and int(x['headers']['content-length'])==m['files'][n]['bytes'];assert x.get('exact') or 'evicted from inspector cache' in x.get('bodyError','')
 print('ACTUAL PRIOR COMPACT OPENING/EXACT SERVER TRANSPORT/INSPECTOR CACHE HOLD VERIFIED',H(rb))
