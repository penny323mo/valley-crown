#!/usr/bin/env python3
"""Run ONE independently staged actual Godot 4.6.3 native R53/R50 route proof.
Not called by preparation. Never retries; a HOLD requires a new reviewed candidate."""
from pathlib import Path
import argparse,json,os,re,subprocess,time
from prepare_target import BASE,OUT,ENGINE,ENGINE_SHA,MODEL_SHA,R49_SHA,PROOF,audit,rows,manifest,sha,claim,need
MARK='R55_SPACING_THREE_NATIVE_PROOF '
def verify_actual(q):
 need(q.get('pass') is True and q.get('failures')==[],'actual native proof failed')
 m=q.get('mount',{});need(all(m.get(x) is True for x in ('entry','controller','precinct','grand_controls','storehouse','rebuild','pause_mount','bound_controller','view_scope','no_legacy_save_button')) and m.get('error')=='','actual native mount')
 op=q.get('opening',{});need(op.get('actors',0)>0 and op.get('stocks',0)>0 and op.get('keeps',0)>0 and op.get('map_violations')==0,'actual initial current entities')
 for label in ('opening','paid_start','paid_complete'):
  a=q.get(label+'_art',{});need(a.get('current',0)>0 and a.get('reserved',0)>0 and a.get('gate',0)>0 and (label=='opening' or a.get('paid',0)>0) and a.get('terrain_errors')==a.get('entity_errors')==0 and a.get('keep_rows',0)>0,'actual current-only '+label+' art')
  need(set(a.get('channel_sha256',{}))=={'design','authority','road','court'} and all(re.fullmatch('[a-f0-9]{64}',h) for h in a['channel_sha256'].values()),'actual source channel hashes')
  need(all(a.get('stock_rows',{}).get(str(t),0)>0 for t in (0,1,2)),'actual positive finite all stock kinds')
 p=q.get('paid',{});before=p.get('before',[]);after=p.get('after',[]);need(len(before)==3 and after==[before[0],before[1]-70,before[2]] and p.get('spawned',-1)>=0 and p.get('owned_overlap_ticks')==0,'actual paid barracks/training birth')
 st=q.get('construction_stage',{});need(st.get('form')=='own_native_stage' and st.get('native_footprint_cells')==21 and st.get('native_layer_triangles')==[84,288,72] and st.get('native_halted') is False,'actual native paid construction source')
 cargo=q.get('cargo',{});need(cargo.get('cargo',0)>0 and cargo.get('material') in (0,1,2) and cargo.get('id',-1)>=0,'actual cargo witness')
 move=q.get('move',{});need(move.get('actual')==move.get('goal') and move.get('actual')!=move.get('from') and move.get('owned_overlap_ticks')==0,'actual arrival and no owned overlap')
def qualify(base,target):
 original,imports,patch,expected=audit(base);project=target/'project'
 receipt=target/'target-receipt.json';stage=json.loads(receipt.read_text())
 need(stage.get('schema')=='vc-r55-native-spacing-three-overlay/1' and stage.get('actual_stage') is True and stage.get('native_run') is False and stage.get('target_source')==list(manifest(expected)) and stage.get('patch')==patch,'exact staged source receipt')
 need(rows(project)==expected and rows(project,True)==imports,'target exact staged source/import mismatch')
 run=target/'native-qualification';need(not run.exists(),'one-shot native proof already attempted, no retry');run.mkdir()
 for n in ('data','cache','config'):(run/n).mkdir()
 env=dict(os.environ,XDG_DATA_HOME=str(run/'data'),XDG_CACHE_HOME=str(run/'cache'),XDG_CONFIG_HOME=str(run/'config'))
 log=run/'native.log';t=time.monotonic();exit_code=-999;error=None
 cmd=[str(ENGINE),'--headless','--path',str(project),'--script','res://'+PROOF]
 try:
  with log.open('x') as f:r=subprocess.run(cmd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=300);exit_code=r.returncode
 except subprocess.TimeoutExpired:error='bounded timeout, no retry'
 except Exception as exc:error=str(exc)
 record={'schema':'vc-r55-actual-spacing-three-native-qualification/1','pass':False,'native_run':True,'browser':False,'export':False,'engine':'Godot 4.6.3.stable.official.7d41c59c4','engine_sha256':ENGINE_SHA,'target_receipt_sha256':sha(receipt),
  'target_source':list(manifest(expected)),'target_imports':list(manifest(imports)),'model_source_sha256':MODEL_SHA,'traffic_source_sha256':R49_SHA,
  'source_patch':patch,'process_exit':exit_code,'elapsed_seconds':round(time.monotonic()-t,3),'run_log_sha256':sha(log),'log_marker':MARK,'error':error}
 try:
  need(error is None and exit_code==0,'one actual native engine invocation did not exit successfully')
  txt=log.read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in txt,'exact actual engine banner')
  need(not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',txt),'native script/runtime error in real log')
  lines=[line.split(MARK,1)[1] for line in txt.splitlines() if line.startswith(MARK)]
  need(len(lines)==1,'actual route marker absent or duplicated')
  q=json.loads(lines[0]);record['route']=q;verify_actual(q)
  after=rows(project)
  need(all(after.get(k)==v for k,v in expected.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in expected for k in set(after)-set(expected)) and rows(project,True)==imports,'native proof changed project/imports beyond fresh UID sidecars')
  need(rows(base)==original and rows(base,True)==imports,'original R51 source/imports changed')
  # No meaningful old user storage mounted; isolated XDG tree never
  # reuses earlier games. File outputs are recorded, not deleted.
  files=[str(p.relative_to(run/'data')) for p in (run/'data').rglob('*') if p.is_file()]
  record['fresh_xdg_files']=files
  need(all('/logs/' in '/'+p for p in files),'unexpected fresh native storage payload')
  record['pass']=True
 except Exception as exc:record['error']=str(exc)
 (run/'actual-native-route-proof.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:record[k] for k in ('pass','process_exit','elapsed_seconds','target_source','run_log_sha256','error')},indent=2))
 return record['pass']
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--base',type=Path,default=BASE);a.add_argument('--target',type=Path,default=OUT);q=a.parse_args()
 raise SystemExit(0 if qualify(q.base,q.target) else 1)
