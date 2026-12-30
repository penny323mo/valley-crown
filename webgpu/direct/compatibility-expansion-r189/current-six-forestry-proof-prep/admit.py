from pathlib import Path
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r189-integrated-portal-forestry-private-source';P=B/'project';O=Path(sys.argv[1])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,p
 return json.loads(p.read_text())
def status(p):return int(p.read_text()) if p.exists() else None
def diff(a,b):return sorted(n for n in set(a)|set(b) if a.get(n)!=b.get(n))
A=read(B/'actual-import-receipt.json','21b496c846a85c4ec83e33910edeea336c1f9e45a3c1d1540e078f1dff0288cd')
M=read(O/'preflight.json');assert M['actual_R189_import_receipt_sha256']==sha(B/'actual-import-receipt.json')
s=read(B/'actual-source-files.json',A['source_files_sha256']);i=read(B/'actual-import-files.json',A['import_files_sha256'])
before=read(O/'preflight-current-full-files.json',M['preflight_current_full_sha256'])
assert sha(O/'proof_r186_parallel_paid_forestry.gd')==M['actual_fixture_sha256']
actual={str(f.relative_to(P)):sha(f) for f in P.rglob('*') if f.is_file()}
ss={n:z for n,z in actual.items() if not n.startswith('.godot/')};ii={n:z for n,z in actual.items() if n.startswith('.godot/imported/')}
source_diff=diff(s,ss);import_diff=diff(i,ii)
cache_before={n:z for n,z in before.items() if n.startswith('.godot/') and not n.startswith('.godot/imported/')}
cache_after={n:z for n,z in actual.items() if n.startswith('.godot/') and not n.startswith('.godot/imported/')}
cache_diff=diff(cache_before,cache_after)
log=O/'native.log';ck=O/'check.log';txt=log.read_text() if log.is_file() else ''
records=[json.loads(l[len('R186_ACTUAL '):]) for l in txt.splitlines() if l.startswith('R186_ACTUAL ')]
a=records[0] if len(records)==1 else None;c=status(O/'check.exit');e=status(O/'native.exit')
errors=bool(re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):|Parse Error|Shader compilation failed|Invalid call\. Nonexistent',txt+(ck.read_text() if ck.exists() else ''),re.I))
payments=a.get('actual_paid_native_forestry',[]) if a else [];completed=a.get('actual_completed_native_plantations',[]) if a else [];deliveries=a.get('actual_managed_wood_deposits',[]) if a else []
links=[]
for x in deliveries:
 if x.get('amount',0)<=0 or x.get('seat',0)<=0:continue
 for y in completed:
  if (x['seat'],x['site'],x['generation'],x['paid_tick'],x['node'])!=(y['seat'],y['site'],y['generation'],y['paid_tick'],y['node']):continue
  if not y['paid_tick']<y['completed_tick']<=x['tick']:continue
  for z in payments:
   if (z['seat'],z['site'],z['generation'],z['paid_tick'])!=(y['seat'],y['site'],y['generation'],y['paid_tick']):continue
   p=z['actual_payment'];fee=p['actual_fee'];bank0=p['before'];bank1=p['after'];reserve=p['retained_budget']
   if fee not in ([45,0,8],[20,0,4]) or any(bank0[k]-bank1[k]!=fee[k] or bank1[k]<reserve[k] for k in range(3)):continue
   links.append({'seat':x['seat'],'site':x['site'],'worker':x['worker'],'node':x['node'],'generation':x['generation'],'paid_tick':z['paid_tick'],'completed_tick':y['completed_tick'],'deposit_tick':x['tick'],'deposit_amount':x['amount'],'actual_fee':fee})
good=bool(c==0 and e==0 and not source_diff and not import_diff and not errors and a and a.get('pass') is True and a.get('seed')==6 and a.get('limit')==5600 and not a.get('synthetic_state') and a.get('extra_population_claim') is False and links)
r={'schema':'vc-r189-current-native-six-paid-forestry-receipt/1','verdict':'PASS' if good else 'HOLD','actual_R189_import_receipt_sha256':M['actual_R189_import_receipt_sha256'],'actual_source_sha256':M['actual_source_sha256'],'actual_import_sha256':M['actual_import_sha256'],'R186_source_receipt_sha256':M['R186_source_receipt_sha256'],'preflight_sha256':sha(O/'preflight.json'),'actual_fixture_sha256':M['actual_fixture_sha256'],'check_exit':c,'native_exit':e,'actual_native_runs':int(e is not None),'native_log_sha256':sha(log) if log.is_file() else None,'check_log_sha256':sha(ck) if ck.is_file() else None,'source_diff':source_diff,'import_diff':import_diff,'generated_nonimport_cache_diff':cache_diff,'source_errors':errors,'actual_paid_completion_deposit_links':links,'actual':a,'actual_browser':False,'actual_raster':False,'public':False,'extra_population_claim':False}
p=O/'actual-native-receipt.json';assert not p.exists();p.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(r['verdict'],sha(p));sys.exit(0 if good else 1)
