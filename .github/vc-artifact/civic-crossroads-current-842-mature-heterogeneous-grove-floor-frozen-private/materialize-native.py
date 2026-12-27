from pathlib import Path
import sys,hashlib,json,gzip,base64
p,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();r=p/'native-receipt.json';assert H(r.read_bytes())=='d9784bb9d740041a9c1a09e4f21489d7739197ae960036806fa8bb43a6cb88fb';receipt=json.loads(r.read_bytes());assert receipt['checks']==43 and receipt['failures']==[] and receipt['native_only'] and not receipt['webgpu_rendered'] and receipt['result']['actual_native_authorized_camera_route'] and receipt['result']['actual_same_native_model_fog_save']
out={}
for n,h,sz,zoom,seq in [('close','73b7339062376d994ba798a66bd83da90379446d338356b070f38a2abd3e1ca1',533282,12,9),('home-wide','685b12d24f744af4f7b762d0df8828a5fe9cba98300b4592f9941f34e8286cc8',1244749,29,3)]:
 b=gzip.decompress(base64.b64decode(b''.join((p/('native-'+n+'.%s.b64'%i)).read_bytes().strip() for i in range(2)),validate=True));assert len(b)==sz and H(b)==h and receipt['result']['warden-'+n]['packet_sha']==h
 s=json.loads(b);assert s['tick']==1 and s['session']==1 and s['sequence']==seq and s['view']['orthographic_size']==zoom and s['native_ridge_art_current']['eligible'] and s['native_ridge_art_current']['current_cells']==0 and any(x['key']=='keep:0' and x['team']==0 and x['complete'] and len(x['cells'])==81 for x in s['settlement_authority']['rows']);out[n]=s
 if n=='home-wide':o.write_bytes(b)
assert all(out['close']['terrain'][n]==out['home-wide']['terrain'][n]for n in ['current_b64','explored_b64','known_terrain_b64'])
photo=base64.b64decode(b''.join((p/('forest-ground-photo.%d.b64'%i)).read_bytes().strip() for i in range(8)),validate=True);assert len(photo)==92849 and H(photo)=='31180ca68182b7c367536e0f5fd42b4a5049c8525f73ccc433f232a610f8f94d'
f=p/'overlay/assets/forest-floor/forest.jpg';f.parent.mkdir(parents=True,exist_ok=True);assert not f.exists();f.write_bytes(photo)
