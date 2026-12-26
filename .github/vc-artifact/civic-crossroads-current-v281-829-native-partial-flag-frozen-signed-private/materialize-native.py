from pathlib import Path
import hashlib,json,gzip,base64,sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);H=lambda x:hashlib.sha256(x).hexdigest()
b=gzip.decompress(base64.b64decode(b''.join((p/('actual-native-packet.%s.b64'%i)).read_bytes().strip() for i in range(2)),validate=True));assert len(b)==1256803 and H(b)=='220679e1f419a89a9f2e5fceaf5e680f486271a087cbb556ff6080231254f0a4'
r=(p/'actual-native-receipt.json').read_bytes();assert H(r)=='7d6537570a6d40e68385e83be176a3c15b73a8ab279cc816acbe022195697973';j=json.loads(r);f=j['result']['actual_partial_flag'];s=json.loads(b);assert j['checks']==178 and j['failures']==[] and j['native_only'] and not j['webgpu_rendered'] and f['actual_same_R7_tick'] and f['actual_same_R7_route'] and f['packet_sha']==H(b) and s['tick']==418 and s['sequence']==46 and s['flags']==[f['flag']] and f['flag']['owner']==3 and f['flag']['owner_team']==1
t=s['terrain'];c=base64.b64decode(t['current_b64']);e=base64.b64decode(t['explored_b64']);k=base64.b64decode(t['known_terrain_b64']);cells=[[35,36],[35,37],[36,35],[36,36],[36,37],[37,35],[37,36]];current=[q for q in cells if (lambda i:c[i]>0 and e[i]>0 and k[i] in (1,2,3))((q[1]+128)*257+q[0]+128)];assert current==f['actual_current_support_cells']==[[35,36],[35,37],[36,36],[36,37],[37,36]]
out.write_bytes(b)
