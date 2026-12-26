#!/usr/bin/env python3
from pathlib import Path
import sys,json,hashlib
H=lambda b:hashlib.sha256(b).hexdigest();P=lambda p:{'bytes':p.stat().st_size,'sha256':H(p.read_bytes())}
q,base,bm,out=map(Path,sys.argv[1:]);old=json.loads(bm.read_bytes());assert H(bm.read_bytes())=='a732bde5ec3c565d38181db9acb3a5424ed57c15cc57f42f72b3b7687ea9672d'
m=json.loads((q/'prospective-source-manifest.json').read_bytes());assert H((q/'prospective-source-manifest.json').read_bytes())=='54c56418871b42b4c80ec9a7cebffa668ab5edd636435a3c57df0fa197f70771' and m['actual_market_opt_in'] and m['file_count']==833 and not m['public']
marker=json.loads((q/'approved.json').read_bytes())
for n,h in marker['source_files'].items():assert H((q/n).read_bytes())==h,n
assert {x.relative_to(base).as_posix() for x in base.rglob('*') if x.is_file()}==set(old['files'])
for n,p in old['files'].items():assert P(base/n)==p,n
assert set(m['changed'])=={'runtime/tevy-pilot.mjs','runtime/dynamic-battle-scene.mjs','runtime/hosted-integrate.mjs','vc-launch.js','vc-static-config.js','assets/verified-assets.json'}
assert set(m['added'])=={'runtime/current-warden-market-authority.mjs','runtime/r285-market-exchange.mjs','runtime/r285-market-geometry.mjs','assets/market/ACTUAL-DETACHED-MARKET-PROOF.json'}
assert not set(m['added'])&set(old['files']);assert {n for n in old['files'] if old['files'][n]!=m['files'][n]}==set(m['changed']);assert set(m['files'])-set(old['files'])==set(m['added'])
for n,row in m['changed'].items():assert row['before']==old['files'][n] and row['after']==m['files'][n]
assert m['files']['index.pck']==old['files']['index.pck']=={'bytes':57964884,'sha256':'391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0'}
assert not out.exists()
# Apply only to the disposable, completely verified hosted 829 reconstructed package. No duplicate huge source pack.
for n in set(m['changed'])|set(m['added']):
 p=q/'overlay'/n;assert P(p)==m['files'][n];target=base/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes());assert P(target)==m['files'][n]
assert {x.relative_to(base).as_posix() for x in base.rglob('*') if x.is_file()}==set(m['files'])
for n,p in m['files'].items():assert P(base/n)==p,n
out.write_bytes((q/'prospective-source-manifest.json').read_bytes())
print('Exact 833 enabled actual private market package, no PCK or other runtime modifications')
