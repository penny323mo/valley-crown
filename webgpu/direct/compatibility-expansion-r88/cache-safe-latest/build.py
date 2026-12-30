from pathlib import Path
import hashlib,json
p=Path(__file__).parent;d=p/'dist';(d/'play').mkdir(parents=True,exist_ok=True)
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
live=Path('/tmp/vc-r72-prep/qualified-pages-release-plan/actual-live-pages-readonly-20261230.json')
prev=json.loads(live.read_text());assert prev['root']['observed_build']=='R15'
four=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-browser-proof/receipt.json');assert json.loads(four.read_text())['pass'] is False
duel=Path('/workspace/scratch/539b1a9434de/vc-r80-duel-web-actual/receipt.json');assert json.loads(duel.read_text())['pass'] is False
six=Path('/workspace/scratch/539b1a9434de/vc-r78-six-environment-browser-actual/receipt.json');assert json.loads(six.read_text())['pass'] is False
src=(p/'gate.mjs').read_text()+'\n'+(p/'runtime.js.part').read_text()
assert '</script' not in src.lower()
t=(p/'index.template.html').read_text()
for dest,rel in [(d/'index.html','./'),(d/'play/index.html','../')]:
 dest.write_text(t.replace('__ROOT__',rel).replace('__INLINE_GATE__',src))
hold={'schema':'vc-latest-pointer/2','state':'hold','last_known_public_release':'r15','candidate':'r88','reason':'No exact new independently qualified actual browser build with approved release closure. Source-only fixture; do not publish.'}
(d/'latest.json').write_text(json.dumps(hold,separators=(',',':'))+'\n')
receipt={'schema':'vc-r88-latest-gate-source/1','public_write':False,'browser':False,'export':False,'deploy':False,'input_live_historical':{'sha256':sha(live),'observed_r15':prev['root']['sha256'],'observed_at':'2026-12-30T10:40Z','current_settings_verified':False},'held_receipts':{str(x):sha(x) for x in (four,duel,six)},'dist':{str(f.relative_to(d)):{'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(d.rglob('*')) if f.is_file()}}
(p/'source-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
