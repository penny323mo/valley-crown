from pathlib import Path
import sys,hashlib,json,gzip,base64
p,o=map(Path,sys.argv[1:3]);mode=sys.argv[3];assert mode in ('cluster','market')
H=lambda b:hashlib.sha256(b).hexdigest();rb=(p/'native-receipt.json').read_bytes();assert H(rb)=='00d5134bc9b5bb63d8439a87a6fe39aab54f82ae2df3050a543d5b625dbceeeb';receipt=json.loads(rb);assert receipt['checks']==392 and receipt['failures']==[] and receipt['actual_paid'] and receipt['native_only'] and not receipt['webgpu_rendered'] and receipt['result']['actual_native_authorized_camera_route'] and receipt['result']['actual_same_native_model_fog_save'] and receipt['result']['actual_finite_resource_conservation']['actual_exact_cluster_fees']==[80,265,55]
out={}
for n,h,sz,zoom,seq in [('local','78941d17b461afa67f35526d4b52932245c23ea26f1e7e78fc5089010b4ca5d5',888571,22,8),('market-close','3b1b4ae6ecec7b664ab4db9af9df8a0b75388bce4211f0a73a50fb85cd851ce7',535718,12,17)]:
 b=gzip.decompress(base64.b64decode(b''.join((p/('native-'+n+'.%s.b64'%i)).read_bytes().strip() for i in range(2)),validate=True));assert len(b)==sz and H(b)==h and receipt['result']['warden-cluster-'+n]['packet_sha']==h
 s=json.loads(b);assert s['tick']==752 and s['session']==1 and s['sequence']==seq and s['view']['orthographic_size']==zoom and s['native_ridge_art_current']['eligible'] and s['native_ridge_art_current']['current_cells']==0
 assert all(any(r['key']==key and r['kind']==kind and r['team']==0 and r['complete'] and len(r['cells'])==cells for r in s['settlement_authority']['rows']) for key,kind,cells in [('keep:0','town_center',81),('site:3','housing',9),('site:4','barracks',21),('site:5','market',21)])
 out[n]=s
 if n==('local' if mode=='cluster' else 'market-close'):o.write_bytes(b)
assert all(out['local']['terrain'][n]==out['market-close']['terrain'][n]for n in ['current_b64','explored_b64','known_terrain_b64'])
photo=base64.b64decode(b''.join((p/('forest-ground-photo.%d.b64'%i)).read_bytes().strip() for i in range(8)),validate=True);assert len(photo)==92849 and H(photo)=='31180ca68182b7c367536e0f5fd42b4a5049c8525f73ccc433f232a610f8f94d'
f=p/'overlay/assets/forest-floor/forest.jpg';f.parent.mkdir(parents=True,exist_ok=True);assert not f.exists();f.write_bytes(photo)
