#!/usr/bin/env python3
import sys,json,hashlib
from pathlib import Path
q,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads((q/'approved.json').read_bytes())
assert m['private'] and not m['public'] and not m['publish'] and not m['actual_live']
for n,h in m['source_files'].items():assert H((q/n).read_bytes())==h,n
assert (o/'actual.exit').read_text().strip()=='0'
log=(o/'actual.log').read_text(encoding='utf-8');assert 'ERROR:' not in log and 'R185_NATIVE_RESULT ' in log
r0=(o/'receipt.json').read_bytes();assert H(r0)==m['actual_local_native_receipt_sha256']
r=json.loads(r0);assert r['checks']==155 and r['failures']==[] and r['actual_current_native_paid_market_before_advanced_training'] and r['native_only'] and not r['webgpu_rendered'] and r['lineage']==3
assert r['market_facts']['ticks']==751 and not r['advanced_facts']
assert len(r['market_facts']['orders'])==4 and all(x['accepted'] and [a-b for a,b in zip(x['pre_bank'],x['post_bank'])]==[0,90,25] for x in r['market_facts']['orders'])
a={}
for n,p in m['actual_native_camera_packets'].items():
 raw=(o/(n+'.json')).read_bytes();assert len(raw)==p['bytes'] and H(raw)==p['sha256']
 s=a[n]=json.loads(raw);assert s['tick']==751 and s['sequence']==p['sequence'] and s['view']['orthographic_size']==p['camera'] and s['active'] and s['lineage']==3 and s['seat']==0 and all(x['kind'] in ['worker','spear','bow'] for x in s['actors'])
 assert [[x['key'],x['team'],x['complete'],len(x['cells'])] for x in s['settlement_authority']['rows'] if x['kind']=='market']==[['site:8',0,True,21],['site:9',0,True,21]]
 assert r['actual_market_camera_pair'][n]['sha256']==p['sha256']
for k in ('tick','session','sites','keeps','stocks','flags','settlement_authority','stock_art_current','nonwood_stock_art_current','terrain'):assert a['normal'][k]==a['close'][k],k
print('Exact current compiled native actual paid market pair, 155/155, 751, same local true camera packets and no advanced roles.')
