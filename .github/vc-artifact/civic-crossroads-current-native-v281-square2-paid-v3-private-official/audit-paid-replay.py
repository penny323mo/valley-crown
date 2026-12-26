from pathlib import Path
import sys,json,hashlib,re
D,O,phase=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3];H=lambda b:hashlib.sha256(b).hexdigest()
def proof(n,count):
 d=O/n;assert (d/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(d/'actual.log').read_text(),re.M)
 b=(d/'receipt.json').read_bytes();r=json.loads(b);expected=D/('actual-count2-native-receipt.json' if count==2 else 'actual-count4-parity-receipt.json')
 assert b==expected.read_bytes(),(n,H(b),H(expected.read_bytes()))
 assert r['checks']==(241 if count==2 else 249) and not r['failures']
 assert [q['phase']for q in r['phases']]==[0,1,2,3,4]
 return {'receipt_sha256':H(b),'geometry_sha256':H((d/'actual-count2-paid-barracks-geometry.json').read_bytes()),'packets':[H((d/f'actual-count2-phase-{i}.json').read_bytes())for i in range(5)]}
a=proof('old4',4);b=proof('source4',4);c=proof('source2',2);assert a==b
assert a['geometry_sha256']=='1b0b1218ee6272fa1cc63751ef3d955123ca02d4993da40b17b4aa3ad33cfdb1' and c['geometry_sha256']=='b9e46a6e61489f9595de86290141382257303170982201d296d3db9e0b56e86e'
out={'schema':'vc-official-square2-paid-native-replay/1','source2':c,'source4':b,'old4':a,'actual_source_old4_exact':True,'actual_compiled_pending':phase!='compiled','public':False}
if phase=='compiled':
 d=proof('compiled2',2);e=proof('compiled4',4);assert d==c and e==a;out.update(compiled2=d,compiled4=e,actual_compiled_exact=True)
(O/('actual-'+phase+'-audit.json')).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
