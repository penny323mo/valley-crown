from pathlib import Path
import sys,hashlib,json,gzip,base64
p,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();r=p/'native-receipt.json';assert H(r.read_bytes())=='5e1a85ab9070fa91ad35aeed40f5ba136eb1efa4e0c4be6c8c390af0f5c2733d';receipt=json.loads(r.read_bytes());assert receipt['checks']==316 and receipt['actual_paid'] and receipt['result']['actual_paid_housing']['orders'][0]['post_bank']==[115,65,24] and receipt['result']['actual_finite_resource_conservation']['actual_harvest_depletion']==[112,160,88] and receipt['failures']==[] and receipt['native_only'] and not receipt['webgpu_rendered'] and receipt['result']['actual_native_authorized_camera_route'] and receipt['result']['actual_same_native_model_fog_save']
out={}
for n,h,sz,zoom,seq in [('close','4b2bd0fdbaadf27635bbd029937eb19db165c5d4803800348152ab5ca2c42879',535265,12,9),('wide','5d4c09ac00130fc1e8762114e7ae4fb1bbbe49905bb9c4420f50e4cf85f383d3',1246602,29,3)]:
 b=gzip.decompress(base64.b64decode(b''.join((p/('native-'+n+'.%s.b64'%i)).read_bytes().strip() for i in range(2)),validate=True));assert len(b)==sz and H(b)==h and receipt['result']['warden-house-'+n]['packet_sha']==h
 s=json.loads(b);assert s['tick']==130 and s['session']==1 and s['sequence']==seq and s['view']['orthographic_size']==zoom and s['native_ridge_art_current']['eligible'] and s['native_ridge_art_current']['current_cells']==0 and any(x['key']=='site:3' and x['team']==0 and x['complete'] and len(x['cells'])==9 for x in s['settlement_authority']['rows']);out[n]=s
 if n=='close':o.write_bytes(b)
assert all(out['close']['terrain'][n]==out['wide']['terrain'][n]for n in ['current_b64','explored_b64','known_terrain_b64'])
