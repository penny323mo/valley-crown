import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();out={}
for count in [2,6]:
 q=p/'actual'/str(count);r=json.loads((q/'receipt.json').read_bytes());x=r['result'];assert (q/'actual.exit').read_text().strip()=='0' and r['schema']=='vc-r274-actual-count-safe-map-authority-v1' and int(r['arm'])==count and not r['failures'] and r['native_only'] and not r['webgpu_rendered'] and not r['public'] and x['actual_count']==count and x['actual_contextual_presentation_command'] and not x['actual_renderer_or_webgpu']
 a=json.loads((q/'actual-count-opening.json').read_bytes());b=json.loads((q/'actual-count-open-deck.json').read_bytes());assert a['lineage']==b['lineage']==3 and a['tick']==b['tick']==1 and a['terrain']==b['terrain'] and a['hud']['bank']==b['hud']['bank'] and any(row['action']=='deck_close' for row in b['hud']['commands'])
 assert x['map_metrics']['routes']==count*3 and x['map_metrics']['team_counts']==[count//2,count//2] and len(x['map_metrics']['homes'])==count
 out[str(count)]={'checks':r['checks'],'native_receipt_sha256':H(q/'receipt.json'),'opening_sha256':H(q/'actual-count-opening.json'),'context_deck_sha256':H(q/'actual-count-open-deck.json'),'map_metrics':x['map_metrics'],'actual_fog':x['actual_fog']}
(p/'actual-native-count-authority-audit.json').write_bytes((json.dumps({'schema':'vc-r274-actual-native-count-scope-audit/1','actual_native_only':True,'actual_counts':[2,6],'actual_geometry_and_context':out,'actual_browser':False,'public':False},sort_keys=True,indent=2)+'\n').encode());print({k:v['checks'] for k,v in out.items()})
