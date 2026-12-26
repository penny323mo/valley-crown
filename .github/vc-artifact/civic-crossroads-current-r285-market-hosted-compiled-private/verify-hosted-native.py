#!/usr/bin/env python3
import sys,json,hashlib,zipfile,io,copy
from pathlib import Path
q,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
S=lambda x:H(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())
m=json.loads((q/'approved.json').read_bytes());assert m['private'] and not m['public'] and not m['publish'] and not m['actual_live']
for n,h in m['source_files'].items():assert H((q/n).read_bytes())==h,n
old=Path(m['exact_prior_source_prefix'])
raw=(old/'approved.json').read_bytes();assert H(raw)==m['prior_approved_sha256']
for n,h in json.loads(raw)['source_files'].items():assert H((old/n).read_bytes())==h,n
a=json.loads((o/'hosted-native-meta.json').read_bytes());j=json.loads((o/'hosted-native-job.json').read_bytes());p=m['actual_hosted_native_archive']
assert a['id']==p['artifact'] and a['size_in_bytes']==p['bytes'] and a['digest']=='sha256:'+p['sha256'] and not a['expired'] and a['workflow_run']['head_sha']==p['head'] and a['workflow_run']['id']==j['run_id']==p['run'] and j['id']==p['job'] and j['status']=='completed' and j['conclusion']=='failure'
b=(o/'hosted-native.zip').read_bytes();assert len(b)==p['bytes'] and H(b)==p['sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and set(z.namelist())==set(m['actual_archive_files']) and len(z.namelist())==len(m['actual_archive_files'])
 for n,h in m['actual_archive_files'].items():
  raw=z.read(n);assert H(raw)==h,n;(o/n).write_bytes(raw)
assert (o/'actual.exit').read_bytes()==b'0\n'
log=(o/'actual.log').read_text(encoding='utf-8');assert 'ERROR:' not in log and 'R185_NATIVE_RESULT ' in log
r0=json.loads((o/'receipt.json').read_bytes());assert r0['checks']==155 and r0['failures']==[] and r0['actual_current_native_paid_market_before_advanced_training'] and r0['native_only'] and not r0['webgpu_rendered'] and r0['lineage']==3
assert r0['market_facts']['ticks']==751 and not r0['advanced_facts'] and len(r0['market_facts']['orders'])==4
assert all(x['accepted'] and [a-b for a,b in zip(x['pre_bank'],x['post_bank'])]==[0,90,25] for x in r0['market_facts']['orders'])
raws={}
for n,p in m['actual_native_camera_packets'].items():
 raw=(o/(n+'.json')).read_bytes();assert len(raw)==p['bytes'] and H(raw)==p['sha256']
 s=raws[n]=json.loads(raw);assert s['tick']==751 and s['sequence']==p['sequence'] and s['view']['orthographic_size']==p['camera'] and s['active'] and s['lineage']==3 and s['seat']==0 and all(x['kind'] in ['worker','spear','bow'] for x in s['actors'])
 assert [[x['key'],x['team'],x['complete'],len(x['cells'])] for x in s['settlement_authority']['rows'] if x['kind']=='market']==[['site:8',0,True,21],['site:9',0,True,21]]
 assert r0['actual_market_camera_pair'][n]['sha256']==p['sha256']
 # Only compare the separately witnessed local semantic fingerprint. Original bytes stay unmodified for A/B.
 t=copy.deepcopy(s);assert len(t['actors'])==18 and len(t['hud']['lifecycle_commands'])==3
 for x in t['actors']:del x['visual']['phase']
 for x in t['hud']['lifecycle_commands']:del x['token']
 assert S(t)==p['normalized_sha256']
for k in ('tick','session','sites','keeps','stocks','flags','settlement_authority','stock_art_current','nonwood_stock_art_current','terrain'):assert raws['normal'][k]==raws['close'][k],k
for n in ('normal','close'):
 for k in ('bytes','sha256'):del r0['actual_market_camera_pair'][n][k]
assert S(r0)==m['normalized_native_receipt_sha256']
print('Exact archived real hosted native exit0,155/155; prior strict wall-clock token mismatch preserved; semantic local parity and unchanged actual hosted pair.')
