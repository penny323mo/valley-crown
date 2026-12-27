from pathlib import Path
import sys,hashlib,json,gzip,base64
p,o=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=gzip.decompress(base64.b64decode(b''.join((p/('actual-native-packet.%s.b64'%i)).read_bytes().strip() for i in range(2)),validate=True));assert len(b)==1270728 and H(b)=='0aba126bbbf30c15090d667f5fd6332c033323dec02c0bfef54f66f21abd6ba9'
rb=(p/'actual-native-receipt.json').read_bytes();assert H(rb)=='680129b7d9a0b363463f88d6e3b9cf6e4e8bdf8aa53be49e4c2e0d2bffbd44cf';r=json.loads(rb);f=r['result']['ridge-revealed'];s=json.loads(b);assert r['checks']==533 and r['failures']==[] and r['native_only'] and not r['webgpu_rendered'] and f['packet_sha']==H(b) and f['tick']==s['tick']==64 and s['sequence']==8 and f['cells']==s['native_ridge_art_current']['current_cells']==68 and s['view']['orthographic_size']==29
o.write_bytes(b)
