"""Only exact original R199 actual paid-completed two browser screenshots and receipts."""
from pathlib import Path
import hashlib,json,zipfile,io,sys
D=Path(__file__).resolve().parent;src,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();A=json.loads((D/'prior-r199-independent-actual-audit.json').read_bytes());M=json.loads((D/'prior-r199-artifact-meta.json').read_bytes());raw=src.read_bytes();assert len(raw)==2801695 and H(raw)==M['digest'][7:]==A['actual_archive_sha256'] and A['actual_four_contexts_rendered'] and A['actual_four_matched'] and not A['public']
out.mkdir(exist_ok=False)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None
 for r in A['arms']:
  if r['tick']!=601:continue
  arm=f'{r["count"]}p-tick-{r["tick"]}';assert int(z.read(arm+'.exit'))==0 and r['diagnostic_rendered'] and not r['full_art_admission'] and r['actual_missing']==[{'id':'site:'+str(1 if r['count']==2 else 5),'kind':'site:barracks:0:complete'}];p=out/arm;p.mkdir();b=z.read(arm+'/receipt.json');assert H(b)==r['receipt_sha256'];j=json.loads(b);assert j['source_packet_sha256']==r['actual_native_packet_sha256'] and j['actual_frozen_diagnostic_rendered'] and not j['live_gameplay'] and not j['public'];(p/'receipt.json').write_bytes(b);b=z.read(r['screenshot']['file']);assert H(b)==r['screenshot']['sha256'];(p/'actual-three-frozen-native-count.png').write_bytes(b)
(out/'exact-original-audit.json').write_bytes((D/'prior-r199-independent-actual-audit.json').read_bytes())
