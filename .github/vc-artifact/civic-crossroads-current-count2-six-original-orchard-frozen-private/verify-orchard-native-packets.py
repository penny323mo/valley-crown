#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,zipfile,io
o=Path(sys.argv[1]);count=int(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
p={2:{'actual':(17943441304,160868321505,1666378,'971f20a7da65edc77bca7e2a5e7284510a51f8dc6efc3bc943cced5198e98cb2','c85e1914a995b0f88a0d1c835b48ee148fdb7222918e6967947e8b2d12289261','5591ec178b0fcfba9368609b38d1b56cc33de4a2ff5500d98e16f4c522fe875e'),'native':(17928112288,160740164874,3101753,'57eb2fc30e1d958478c6969a78c8bb935350dfbcb77b87c867abd460914e0a9b',818838,'26d8daf51a00b68d07d2a304739fba83de195231ba65cb3c5958d2a80de025f3','bf8530d7c75245627468714ca502f636febfc97367e99d1c04075522e37d21e4',0,2)},6:{'actual':(17942794419,160868321156,1559781,'f1d6b16a04a8bbe61e710d6306a44a5b97d02795ba5b7d10bafa673dc97b1dfa','a019a40d84cb740fd6876be581c61bb1d2c6767375f55cc1a5633bc417e12af1','63e5ea7af95388ccb4b0b30baae3602c3445ad2babd73ba8e0988711b0f4c2be'),'native':(17928385411,160740164568,2825151,'e1ab9394480f601432af3125b7e52c7e32fba1fb855311155fdfb0df5b054538',1638132,'0faed0c10520fa89c3c779c4741057c61410cdac5e1b9328dd3e42ebca67c891','256e7e65293d1613fa8d75d43f5423e90d8889cb76ba4100706b75814fce72db',1,3)}}[count]
for label,run,head in [('actual',52026914049,'eb63f36a4c56e2b0c1311a6eaf593bb4a8055c83'),('native',51988224508,'3966b5cd7a5befb1a317288058d77faacdabf766')]:
 aid,jid,size,sha,*rest=p[label];m=json.loads((o/(label+'-meta.json')).read_bytes());j=json.loads((o/(label+'-job.json')).read_bytes());raw=(o/(label+'.zip')).read_bytes()
 assert m['id']==aid and m['size_in_bytes']==len(raw)==size and m['digest']=='sha256:'+sha and H(raw)==sha and m['workflow_run']['id']==j['run_id']==run and m['workflow_run']['head_sha']==head and j['id']==jid and j['status']=='completed' and j['conclusion']=='success' and not m['expired']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist()) and z.read('actual.exit').strip()==b'0'
  receipt=z.read('actual/receipt.json');r=json.loads(receipt)
  assert r['complete'] and r['count']==count and not r['public'] and not r['errors']
  if label=='actual':
   assert H(receipt)==rest[0] and H(z.read('actual/actual-count-static-live-opening.png'))==rest[1] and H(z.read('actual-844-decoder-pool/manifest.json'))=='b0804d858b5e6b8504937851ec33d467b0b07e15c4a9e7b93b83269afc88a447'
   assert r['actualDecoderTransport']['actualBackend']=='webgpu' and len(r['checks'])==16 and all(x['ok']for x in r['checks'])
  else:
   n,h,rh,tick,seq=rest;b=z.read('actual/actual-native-snapshot.json');s=json.loads(b);assert len(b)==n and H(b)==h and H(receipt)==rh and s['tick']==tick and s['sequence']==seq and s['session']==1 and s['active'] and s['seat']==0 and s['lineage']==3 and s['terrain_art_current']['actual_map_count']==count and r['snapshot']['sha256']==h and r['actual_three_renderer'] and r['actual_native_opening'] and r['actual_opening_render_and_raw_resume'] and r['actual_saves_unmodified'] and not r['playable']
   (o/'actual-frozen-count-packet.json').write_bytes(b)
  (o/(label+'-receipt.json')).write_bytes(receipt)
print('PASS exact signed current decoder opening and genuine immutable native source packet',count)
