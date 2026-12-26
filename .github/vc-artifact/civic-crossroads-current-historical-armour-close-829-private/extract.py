import hashlib,json,sys,zipfile,pathlib
o=pathlib.Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((o/'historical-armour-meta.json').read_bytes());j=json.loads((o/'historical-armour-job.json').read_bytes())
assert a['id']==17901153176 and a['size_in_bytes']==2772020 and a['digest']=='sha256:f0401a679a33046824b569b94bfb9b3ed5790d9b95e4a78af124ffe9e4e43404' and a['workflow_run']['id']==51921455727 and a['workflow_run']['head_sha']=='2944ee0cc359b68d64855a03389bdf515da6b47c' and not a['expired']
assert j['id']==160529414084 and j['run_id']==51921455727 and j['status']=='completed' and j['conclusion']=='success'
b=(o/'historical-armour.zip').read_bytes();assert len(b)==2772020 and H(b)=='f0401a679a33046824b569b94bfb9b3ed5790d9b95e4a78af124ffe9e4e43404'
p='results/actual-4/'
with zipfile.ZipFile(o/'historical-armour.zip') as z:
 assert z.testzip() is None and z.read(p+'actual.exit')==b'0\n'
 pins=[('paid-armour.json',535697,'ef841543921bb059bcfdb4824c0968a1b9711fcb5dcc7bff9e6cee917034f448'),('paid-armour.png',487320,'7f5a025b4d0e4411bdb90d0d6277fc9839b43411426109e4925a76b3cb37e0da'),('actual-armour-stage.json',804,'f4a227c23056a9705091b7c20dc32fab63c29ed57dd749dfd7e3a6e752a77675'),('actual-armour-packet.json',1246904,'35a45fcb80bc6f73c4a53e0a8c19ef04f51de6fe8f298a923d68d20f1853cc49'),('receipt.json',48517,'30d0d0172cf1fe960bd5f61f3e4424c259c52dcf338dfe5b6f73ede62bc32a3e')]
 for n,size,h in pins:
  raw=z.read(p+n);assert len(raw)==size and H(raw)==h
  (o/('historical-armour-native-'+n)).write_bytes(raw)
 s=json.loads(z.read(p+'paid-armour.json'));prior=json.loads(z.read(p+'actual-armour-packet.json'));r=json.loads(z.read(p+'receipt.json'))
 assert not r['failures'] and r['checks']==68 and s['tick']==prior['tick']==866 and s['sequence']==5 and prior['sequence']==2 and s['view']['orthographic_size']==12 and s['session']==prior['session']==1
 assert set(k for k in s if s[k]!=prior[k])=={'actors','sequence','terrain_art_current','view'}
 assert [{k:v for k,v in x.items() if k!='visual'} for x in s['actors']]==[{k:v for k,v in x.items() if k!='visual'} for x in prior['actors']]
 stage=next(q for q in r['actual_close_stages'] if q['name']=='paid-armour')
 assert stage['actual_native_frame'] and stage['actual_same_authority'] and stage['actual_model_tick']==866 and stage['actual_session']==1 and stage['id']==37 and stage['packet_sha256']==pins[0][2] and stage['original_native_png_sha256']==pins[1][2] and stage['view']==s['view']
 assert [q['request_id'] for q in stage['actual_authorized_camera_actions']]==[1,2,3] and all(q['accepted'] for q in stage['actual_authorized_camera_actions'])
print('Exact original paid native close packet, accepted camera-only controls, same authority and original PNG')
