#!/usr/bin/env python3
import sys,json,hashlib
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest();P=lambda b:{'bytes':len(b),'sha256':H(b)}
q,base,prior,out=map(Path,sys.argv[1:]);m=json.loads((q/'manifest-corrected.json').read_bytes());old=json.loads(prior.read_bytes())
assert H(prior.read_bytes())=='54c56418871b42b4c80ec9a7cebffa668ab5edd636435a3c57df0fa197f70771' and H((q/'manifest-corrected.json').read_bytes())=='891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb'
marker=json.loads((q/'approved.json').read_bytes())
for n,h in marker['source_files'].items():assert H((q/n).read_bytes())==h,n
assert set(old['files'])==set(m['files']) and {n for n,p in old['files'].items() if m['files'][n]!=p}=={'vc-launch.js'}
for n,p in old['files'].items():assert P((base/n).read_bytes())==p,n
raw=(q/'vc-launch.js').read_bytes();path='market/ACTUAL-DETACHED-MARKET-PROOF.json';p=P((base/'assets'/path).read_bytes());assert p==m['files']['assets/'+path] and p['sha256']=='22543f77120bf4866fe01926184fbcc6af58f2856b27ee4cc1d8ca7d2b4bcab6'
cfg=(base/'vc-static-config.js').read_text(encoding='utf-8');c=json.loads(cfg[cfg.index('{',cfg.index('const q=')):cfg.index('};',cfg.index('const q='))+1]);assert c['assets'][path]==p and c['private_actual_current_trade_market_opt_in'] is True
assert ('exactJSON("'+path+'")').encode() in raw and P(raw)==m['files']['vc-launch.js']
oldl=(base/'vc-launch.js').read_bytes();assert oldl.count(b'market/ACTUAL-DETACHED-MARKET-22543f77120bf4866fe01926184fbcc6af58f2856b27ee4cc1d8ca7d2b4bcab6.json')==1
assert oldl.replace(b'market/ACTUAL-DETACHED-MARKET-22543f77120bf4866fe01926184fbcc6af58f2856b27ee4cc1d8ca7d2b4bcab6.json',path.encode())==raw
(base/'vc-launch.js').write_bytes(raw)
for n,p in m['files'].items():assert P((base/n).read_bytes())==p,n
assert not out.exists();out.write_bytes((q/'manifest-corrected.json').read_bytes())
print('Exact one literal market proof path correction on 833; source hashes and cfg route verified.')
