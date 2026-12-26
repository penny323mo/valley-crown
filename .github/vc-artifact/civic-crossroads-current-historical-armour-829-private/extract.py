import hashlib,json,sys,zipfile,pathlib
o=pathlib.Path(sys.argv[1])
H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((o/'historical-armour-meta.json').read_bytes());j=json.loads((o/'historical-armour-job.json').read_bytes())
assert a['id']==17900775422 and a['size_in_bytes']==1239902 and a['digest']=='sha256:71bd9b8caa125fdcda8b12d5545031bfaf6ddf70db5d93cb4bac94c64337cbd8' and a['workflow_run']['id']==51917737333 and not a['expired']
assert j['id']==160517491435 and j['run_id']==51917737333 and j['status']=='completed' and j['conclusion']=='success'
b=(o/'historical-armour.zip').read_bytes();assert len(b)==1239902 and H(b)=='71bd9b8caa125fdcda8b12d5545031bfaf6ddf70db5d93cb4bac94c64337cbd8'
p='results/actual-4/'
with zipfile.ZipFile(o/'historical-armour.zip') as z:
    assert z.testzip() is None
    for member,n,h in [('actual-armour-packet.json',1246898,'53bc0b591d9b100d9c45637dddf973acb920f25e86cda256fa6099debb27a3f5'),('actual-armour-stage.json',803,'e0e63093f8b2e2aed448d0d498afbc5119611f53b38e4f80fdf57aa7b1fa6cfc'),('receipt.json',79820,'283d9bc5c0cd00e0959ee5e87df41dc8cbfdd1f7c030ea1dbd2b1c4a6cbaa603')]:
        v=z.read(p+member);assert len(v)==n and H(v)==h
        (o/('historical-armour-native-'+member)).write_bytes(v)
print('Exact native paid historical packet/stage/receipt ZIP verified')
