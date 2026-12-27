from pathlib import Path
import sys,hashlib,json,gzip,base64
p,o=map(Path,sys.argv[1:3]);mode=sys.argv[3];assert mode=='garrison'
H=lambda b:hashlib.sha256(b).hexdigest();rb=(p/'native-receipt.json').read_bytes();assert H(rb)=='c5f15618bc43eb06e0525a4130a37bc3e490c70b47a72fd4ab6452cfbf4153c6';receipt=json.loads(rb);assert receipt['checks']==400 and receipt['failures']==[] and receipt['actual_paid'] and receipt['native_only'] and not receipt['webgpu_rendered'] and receipt['result']['actual_native_authorized_camera_route'] and receipt['result']['actual_same_native_model_fog_save'] and receipt['result']['actual_finite_resource_conservation']['actual_exact_cluster_fees']==[80,265,55]
b=gzip.decompress(base64.b64decode(b''.join((p/('native-barracks.%s.b64'%i)).read_bytes().strip() for i in range(2)),validate=True));assert len(b)==535805 and H(b)=='1f30c0fc505664f9e1f47bb83ed69e7b50608fe8f6d73bf8d2d9ea8c2f1e4611' and receipt['result']['warden-cluster-barracks-close']['packet_sha']==H(b)
s=json.loads(b);assert s['tick']==752 and s['session']==1 and s['sequence']==21 and s['view']['orthographic_size']==12 and s['native_ridge_art_current']['eligible'] and s['native_ridge_art_current']['current_cells']==0
assert any(r['key']=='site:4' and r['kind']=='barracks' and r['team']==0 and r['complete'] and len(r['cells'])==21 for r in s['settlement_authority']['rows']);o.write_bytes(b)
photo=base64.b64decode(b''.join((p/('forest-ground-photo.%d.b64'%i)).read_bytes().strip() for i in range(8)),validate=True);assert len(photo)==92849 and H(photo)=='31180ca68182b7c367536e0f5fd42b4a5049c8525f73ccc433f232a610f8f94d'
f=p/'overlay/assets/forest-floor/forest.jpg';f.parent.mkdir(parents=True,exist_ok=True);assert not f.exists();f.write_bytes(photo)
