from pathlib import Path
import hashlib,json,re
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent
B=W/'vc-r157-all-map-native-actual';P=B/'project';R=W/'vc-r157-all-map-native-prep';C=W/'vc-r164-duel-shader-helper-fix-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,p
 return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
old=read(B/'actual-ai-native-receipt.json','c106dc063c2fc4027cfe2f2bbc7084949db7a2eb0cc43c6da09843475061b374')
assert old['verdict']=='HOLD' and not old['source_errors'] and old['native_exit']==1 and old['actual']['ticks']==3600
assert sha(B/'ai-native.log')=='15ffd3eff6bf574e1a68c00a30c075a994c0b44f7a389491d6ec0e5a8c824ed5'
assert old['actual']['actual_capital_window_events']==[] and old['actual']['actual_spawned_paid_workers']==[] and old['actual']['actual_new_worker_deposits']==[]
assert [x['bank'][1] for x in old['actual']['end'] if x['seat']>0]==[33,36,41,44,34]
assert all(x['age']==3 and x['workers']==8 for x in old['actual']['end'] if x['seat']>0)
base=read(R/'expected-source-files.json','9959edabd25fa7627330a02644b8ebae4af74533cf629676b68bb840505fc177')
n='frontier_r46_parallel_fronts_ai.gd';assert base[n]=='6ff1612bc8d78e51898ff403c852ceb29918d418f4ae659c1057f6a9177d6bf3' and sha(P/n)==base[n]
# Exact actual inherited order chain, and relevant model/geometry/growth sources.
pins={};q=n
while q not in pins:
 assert sha(P/q)==base[q],q;pins[q]=base[q]
 m=re.search(r'^extends "res://([^"]+)"$',(P/q).read_text(),re.M)
 if not m:break
 q=m.group(1)
for q in ('frontier_r135_parallel_growth.gd','frontier_r76_competitive_growth.gd','frontier_team_match.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_r46_parallel_fronts_private.gd','frontier_r46_parallel_fronts_scope.gd'):
 assert sha(P/q)==base[q];pins[q]=base[q]
new=sha(D/n);assert new!=base[n]
assert 'func _try_recruit' in (D/n).read_text() and 'g.hire_worker(seat)' in (D/n).read_text() and 'r165_gate_counts' in (D/n).read_text()
c=read(C/'receipt.json','120ab67cea7fdfd5458712670c32a2776b8a2014edc659d045d89fb902f71581')
assert n not in c['new_overlay']
variants={}
for label,path,expect in [('r157',R/'expected-source-files.json',sha(R/'expected-source-files.json'))]+[(k+'_r164',C/(k+'-corrected-source-files.json'),v['source_sha256']) for k,v in c['variants'].items()]:
 ledger=read(path,expect)
 for x,z in pins.items():assert ledger.get(x)==z,(label,x)
 out=D/(label+'-R165-source-files.json');save(out,{**ledger,n:new});row={'source_count':len(ledger),'source_sha256':sha(out)}
 if label.startswith(('r162_','r163_')):
  key=label.split('_')[0];v=c['variants'][key]
  full=read(C/(key+'-corrected-pre-import-full-files.json'),v['full_sha256']);out=D/(label+'-R165-pre-import-full-files.json');save(out,{**full,n:new});row.update({'full_count':len(full),'full_sha256':sha(out)})
 variants[label]=row
fixture=D/'proof_r165_parallel_ordinary_growth.gd'
save(D/'source-receipt.json',{'schema':'vc-r165-six-ordinary-planned-paid-civilian-source-only/1','prior_actual_ai_hold_sha256':sha(B/'actual-ai-native-receipt.json'),'prior_actual_ai_raw_sha256':sha(B/'ai-native.log'),'prior_source_sha256':sha(R/'expected-source-files.json'),'prior_r164_source_receipt_sha256':sha(C/'receipt.json'),'base_pins':pins,'overlay':{n:{'before_sha256':base[n],'sha256':new,'bytes':(D/n).stat().st_size}},'variants':variants,'fixture_sha256':sha(fixture),'native_worker_fee':[35,15,0],'native_claim_reserve':[15,25,0],'plan_actual_payment_after_all_inherited_priority_actions':True,'native_existing_prices_unchanged':True,'actual_runtime':False,'actual_import':False,'actual_browser':False,'public':False})
print('R165',sha(D/'source-receipt.json'),new,sha(fixture),variants)
