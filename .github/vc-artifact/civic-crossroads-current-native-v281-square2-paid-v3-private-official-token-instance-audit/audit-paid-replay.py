from pathlib import Path
import sys,json,hashlib,re
D,O,phase=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3];H=lambda b:hashlib.sha256(b).hexdigest()
def proof(n,count):
 d=O/n;assert (d/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(d/'actual.log').read_text(),re.M)
 b=(d/'receipt.json').read_bytes();r=json.loads(b);expected=D/('actual-count2-native-receipt.json' if count==2 else 'actual-count4-parity-receipt.json')
 assert b==expected.read_bytes(),(n,H(b),H(expected.read_bytes()))
 assert r['checks']==(241 if count==2 else 249) and not r['failures']
 assert [q['phase']for q in r['phases']]==[0,1,2,3,4]
 # Godot instance IDs are process-local. Preserve exact command/lifecycle
 # token type, presentation signature, full row and stable one-to-one numeric
 # identity mapping across the entire five-packet series; no other exclusion.
 raw_packets=[];semantic=[];ids={};token_map=[]
 for i in range(5):
  raw=(d/f'actual-count2-phase-{i}.json').read_bytes();raw_packets.append(H(raw));v=json.loads(raw)
  for field,prefix in [('commands','button'),('lifecycle_commands','lifecycle')]:
   for row in v['hud'][field]:
    old=row['token'];m=re.fullmatch(r'(button|lifecycle):([1-9][0-9]*)(:presentation:[0-9a-f]{64})?',old);assert m and m[1]==prefix and (prefix=='button' or m[3] is None)
    number=int(m[2]);identity=(prefix,number)
    if identity not in ids:ids[identity]=len(ids)+1
    row['token']=prefix+':'+str(ids[identity])+(m[3] or '')
  semantic.append(H(json.dumps(v,sort_keys=True,separators=(',',':')).encode()))
 token_map=[{'type':k[0],'actual_numeric_instance_id':k[1],'canonical_first_observed_id':v}for k,v in ids.items()]
 return {'receipt_sha256':H(b),'geometry_sha256':H((d/'actual-count2-paid-barracks-geometry.json').read_bytes()),'raw_packets':raw_packets,'semantic_packets':semantic,'token_instance_map':token_map}
def equivalent(a,b):
 assert a['receipt_sha256']==b['receipt_sha256'] and a['geometry_sha256']==b['geometry_sha256'] and a['semantic_packets']==b['semantic_packets']
 assert [(x['type'],x['canonical_first_observed_id']) for x in a['token_instance_map']]==[(x['type'],x['canonical_first_observed_id']) for x in b['token_instance_map']]
 return True
a=proof('old4',4);b=proof('source4',4);c=proof('source2',2);assert equivalent(a,b)
assert a['geometry_sha256']=='1b0b1218ee6272fa1cc63751ef3d955123ca02d4993da40b17b4aa3ad33cfdb1' and c['geometry_sha256']=='b9e46a6e61489f9595de86290141382257303170982201d296d3db9e0b56e86e'
out={'schema':'vc-official-square2-paid-native-replay/1','source2':c,'source4':b,'old4':a,'actual_source_old4_semantic_exact_excluding_process_instance_ids':True,'actual_compiled_pending':phase!='compiled','public':False}
if phase=='compiled':
 d=proof('compiled2',2);e=proof('compiled4',4);assert equivalent(d,c) and equivalent(e,a);out.update(compiled2=d,compiled4=e,actual_compiled_semantic_exact_excluding_process_instance_ids=True)
(O/('actual-'+phase+'-audit.json')).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
