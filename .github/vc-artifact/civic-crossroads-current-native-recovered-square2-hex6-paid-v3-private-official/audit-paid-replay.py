from pathlib import Path
import sys,json,hashlib,re
D,O,phase=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3];H=lambda b:hashlib.sha256(b).hexdigest()
def proof(n,count,old=False):
 d=O/n;assert (d/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(d/'actual.log').read_text(),re.M)
 b=(d/'receipt.json').read_bytes();r=json.loads(b);expected=D/({2:'actual-count2-native-receipt.json',4:'actual-count4-parity-receipt.json',6:'actual-count6-baseline-receipt.json' if old else 'actual-count6-native-receipt.json'}[count])
 assert b==expected.read_bytes(),(n,H(b),H(expected.read_bytes()))
 assert r['checks']=={2:241,4:249,6:238}[count] and not r['failures'] and [q['phase']for q in r['phases']]==[0,1,2,3,4]
 raw_packets=[];semantic=[];stripped=[];ids={};token_map=[]
 for i in range(5):
  p='6' if count==6 else '2';raw=(d/f'actual-count{p}-phase-{i}.json').read_bytes();raw_packets.append(H(raw));v=json.loads(raw)
  for field,prefix in [('commands','button'),('lifecycle_commands','lifecycle')]:
   for row in v['hud'][field]:
    orig=row['token'];m=re.fullmatch(r'(button|lifecycle):([1-9][0-9]*)(:presentation:[0-9a-f]{64})?',orig);assert m and m[1]==prefix and (prefix=='button' or m[3] is None)
    identity=(prefix,int(m[2]));ids.setdefault(identity,len(ids)+1);row['token']=prefix+':'+str(ids[identity])+(m[3] or '')
  semantic.append(H(json.dumps(v,sort_keys=True,separators=(',',':')).encode()))
  if count==6:
   for x in v['sites']:x.pop('construction_art_pose',None)
  stripped.append(H(json.dumps(v,sort_keys=True,separators=(',',':')).encode()))
 token_map=[{'type':k[0],'actual_numeric_instance_id':k[1],'canonical_first_observed_id':v}for k,v in ids.items()]
 g=(d/f'actual-count{p}-paid-barracks-geometry.json').read_bytes();mesh=json.loads(g)
 if count==6:mesh['site_wire'].pop('construction_art_pose',None)
 return {'receipt_sha256':H(b),'geometry_sha256':H(g),'geometry_without_new_pose_sha256':H(json.dumps(mesh,sort_keys=True,separators=(',',':')).encode()),'raw_packets':raw_packets,'semantic_packets':semantic,'without_new_pose_packets':stripped,'token_instance_map':token_map}
def eq(a,b,hex6_old=False):
 assert a['geometry_without_new_pose_sha256']==b['geometry_without_new_pose_sha256']
 assert a['without_new_pose_packets']==b['without_new_pose_packets']
 if not hex6_old:assert a['receipt_sha256']==b['receipt_sha256'] and a['geometry_sha256']==b['geometry_sha256'] and a['semantic_packets']==b['semantic_packets']
 assert [(x['type'],x['canonical_first_observed_id']) for x in a['token_instance_map']]==[(x['type'],x['canonical_first_observed_id']) for x in b['token_instance_map']]
out={'schema':'vc-official-hex6-paid-native-replay/1','actual_compiled_pending':phase!='compiled','public':False}
for count in [2,4,6]:
 a=proof(f'old{count}',count,True);b=proof(f'source{count}',count);eq(a,b,count==6);out[f'old{count}']=a;out[f'source{count}']=b
 if phase=='compiled':
  c=proof(f'compiled{count}',count);eq(c,b);out[f'compiled{count}']=c
out.update(actual_source_model_or_geometry_change_excluded=False,actual_source_2_4_semantic_exact_excluding_process_instance_ids=True,actual_source_6_semantic_exact_excluding_new_pose_and_process_instance_ids=True,actual_source_6_geometry_arrays_exact=True)
if phase=='compiled':out['actual_compiled_semantic_exact_excluding_process_instance_ids']=True
(O/('actual-'+phase+'-audit.json')).write_bytes((json.dumps(out,sort_keys=True,indent=2)+'\n').encode())
