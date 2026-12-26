"""Reconstruct actual private Pages-shaped candidate from independently pinned actual transfer.
No deployment and no fetch from an alternate provider. Caller verifies npm lock.
"""
from pathlib import Path
import hashlib,json,sys,re
D=Path(__file__).parent;T=Path(sys.argv[1]);THREE=Path(sys.argv[2]);OUT=Path(sys.argv[3]);assert not OUT.exists();H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes())
m=J(T/'transfer-manifest.json');p=J(D/'static-package-materialization.json');a=J(D/'actual-safe-transfer-audit.json')
assert H((T/'transfer-manifest.json').read_bytes())==a['actual_transfer_manifest_sha256'] and m['actual_pck_sha256']==p['actual_candidate_pck_sha256']==a['actual_pck_sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4' and a['actual_candidate_site_bytes_exact']and a['actual_asset_bytes_exact']and p['actual_no_injection_browser_pending']and not p['public']and not m['public'] and p['payload_file_count']==679
assert J(THREE/'package.json')['version']=='0.188.0'
source_local={'index.html','vc-static-config.js','vc-launch.js','runtime/crossroads-entry-title-host.mjs','runtime/crossroads-title-host.mjs','runtime/crossroads-title.css','runtime/static-loading.css'}
files={}
for k,v in p['files'].items():
 if k=='.nojekyll':b=b''
 elif k in source_local:b=(D/'static-source'/k).read_bytes()
 elif k.startswith('vendor/three/'):b=(THREE/k.removeprefix('vendor/three/')).read_bytes()
 elif k.startswith('runtime/'):
  src='runtime-paid/'+k.removeprefix('runtime/');b=(T/src).read_bytes();assert R(b)==m['files'][src],k
 elif k.startswith('assets/'):b=(T/k).read_bytes();assert R(b)==m['files'][k],k
 else:
  src='site/'+k;b=(T/src).read_bytes();assert R(b)==m['files'][src],k
 assert R(b)==v,k;files[k]=b
assert len(files)==679 and sum(len(v)for v in files.values())==p['payload_total_bytes']==135400388
# Actual inserted static bootstrap only; no route command changed.
html=(T/'site/index-regional-royal.html').read_text();derived=files['index.html'].decode();assert H(html.encode())==p['source_shell_sha256']and H(derived.encode())==p['derived_shell_sha256']and '"args":[]' in html and '"persistentPaths":[]' in html
imports={'imports':{'three':'./vendor/three/build/three.module.js','three/webgpu':'./vendor/three/build/three.webgpu.js','three/tsl':'./vendor/three/build/three.tsl.js','three/addons/':'./vendor/three/examples/jsm/'}}
head='\n<link rel="stylesheet" href="runtime/battle-console.css">\n<link rel="stylesheet" href="runtime/portrait-command-deck.css">\n<link rel="stylesheet" href="runtime/crossroads-title.css">\n<link rel="stylesheet" href="runtime/static-loading.css">\n<script type="importmap">'+json.dumps(imports,separators=(',',':'))+'</script>\n';body='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>\n';assert derived.replace(head,'',1).replace(body,'',1)==html
assert not any('private-' in k or 'extended-roles' in k or 'warhorse' in k.lower() or k.endswith(('.zip','.gd','.cjs','.py')) or 'service-worker' in k.lower()for k in files)
OUT.mkdir(parents=True)
for k,b in files.items():f=OUT/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
assert all(R((OUT/k).read_bytes())==v for k,v in p['files'].items())
receipt={'schema':'vc-r268-safe-actual-pages-shaped-static-transfer-v1','candidate_pck_sha256':m['actual_pck_sha256'],'static_source_manifest_sha256':H((D/'static-package-materialization.json').read_bytes()),'actual_safe_transfer_audit_sha256':H((D/'actual-safe-transfer-audit.json').read_bytes()),'files':679,'bytes':p['payload_total_bytes'],'all_exact':True,'ordinary_assets':94,'actual_browser_pending':True,'public':False}
(OUT.parent/'actual-static-materialization.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(receipt)
