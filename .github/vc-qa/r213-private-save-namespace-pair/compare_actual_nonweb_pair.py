import hashlib,json,sys
from pathlib import Path
D=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
def J(path):return json.loads(path.read_bytes())
a,b=[J(D/x/'receipt.json') for x in ['legacy','candidate']]
for arm,r in [('legacy',a),('candidate',b)]:
 assert r['schema']=='vc-r213-actual-native-nonweb-slot-parity-v1' and r['arm']==arm and r['actual_nonweb'] and r['checks']>=27 and not r['failures'] and (D/arm/'exit').read_text().strip()=='0'
 assert len(r['state']['rows'])==6 and len(r['state']['final_profile'])==6
 assert all(row['native_bytes_sha256']==row['input_sha256'] and row['native_path'].startswith('user://realm-session-civic-crossroads-') for row in r['state']['rows'])
assert a['state']==b['state'] and a['checks']==b['checks']
out={'schema':'vc-r213-actual-native-nonweb-slot-independent-v1','actual_exact_native_transport_parity':True,'actual_row_count':6,'checks_each':a['checks'],'actual_receipt_sha256':{arm:H((D/arm/'receipt.json').read_bytes()) for arm in ['legacy','candidate']},'actual_logs_sha256':{arm:H((D/arm/'actual.log').read_bytes()) for arm in ['legacy','candidate']},'actual_web_namespace_verified':False,'public':False}
(D/'independent-native-parity.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
