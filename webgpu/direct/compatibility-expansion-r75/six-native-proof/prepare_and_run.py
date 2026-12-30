#!/usr/bin/env python3
"""Materialize exact isolated proof only; --run executes once by root."""
from pathlib import Path
import hashlib,json,shutil,sys,subprocess,os,re,time
ROOT=Path('/workspace/scratch/539b1a9434de')
BASE=ROOT/'vc-r71-six-semantic-native-export-source/project'
PRIOR=ROOT/'vc-r71-six-semantic-native-proof'
OUT=ROOT/'vc-r75-six-semantic-context-native-proof'
HERE=Path(__file__).resolve().parent
RECIPE=HERE.parent/'six-semantic-context'
R71RECEIPT=Path('/tmp/vc-r71-prep/six-native-export/source-receipt.json')
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
R71PROOF='a84db562105bf4392c88a97a72754c187ca51d4dd966246847de326b3e8f4a52'
R71SOURCE='59da022bee501fb9ddd652efba7e5faab4927aaf0efdb5b0b066907d90726cc0'
R73SOURCE='173ef779d482cc3f2b889edd4f6335eb6fe562c7d24bba8fd1987d729509d680'
FIXTURE='proof_r75_six_semantic_context.gd'
VIEW='frontier_r46_parallel_fronts_view.gd'
BRIDGE='frontier_r75_six_semantic_context_bridge.gd'
PROFILE='vc-r73-six-semantic-context/1'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  assert not p.is_symlink(),p
  if not p.is_file():continue
  r=p.relative_to(root)
  if mode=='imports' and r.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(q.startswith('.') for q in r.parts):continue
  d[str(r)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def audit():
 assert sha(ROOT/'vc-r73-six-semantic-context-native-proof/native.log')=='fd973c56576d26a4b4899c0b3cc833ec9cf412e2215a7624b69b8df88285299d'
 assert sha(ROOT/'vc-r73-six-semantic-context-native-proof/actual-native-receipt.json')=='6510bae6296bca72638b80672a6818a00017c1fea08e8c4501c0f8218257f079'
 for p,h in [(ENGINE,ENGINE_SHA),(PRIOR/'actual-native-receipt.json',R71PROOF),(R71RECEIPT,R71SOURCE),(RECIPE/'source-receipt.json',R73SOURCE)]:assert sha(p)==h,p
 old=json.loads((PRIOR/'actual-native-receipt.json').read_text());a=old['actual']
 assert old['pass'] and old['actual_native_run'] and old['exit']==0 and not old['errors'] and a['arrived'] and a['actual_selected']==[1] and a['actual_ordered']==[1] and a['ground']==[47,-129] and a['arrival_tick']==20
 assert sha(PRIOR/'native.log')==old['log_sha256'] and manifest(rows(PRIOR/'project'))==old['candidate']
 parent=json.loads(R71RECEIPT.read_text());new=json.loads((RECIPE/'source-receipt.json').read_text())
 source,imports,allfiles=[rows(BASE,m) for m in ['source','imports','all']]
 assert manifest(source)==parent['source'] and manifest(imports)==parent['imports']
 assert all(source[n]==v for n,v in new['inputs'].items())
 assert all(sha(RECIPE/n)==v for n,v in new['outputs'].items() if n!=VIEW)
 return source,imports,allfiles,new
def prepare():
 assert not OUT.exists()
 source,imports,allfiles,new=audit()
 OUT.mkdir();project=OUT/'project'
 shutil.copytree(BASE,project,copy_function=shutil.copy2)
 assert rows(project,'all')==allfiles
 for n in allfiles:
  a,b=(BASE/n).stat(),(project/n).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
 for n in (BRIDGE,FIXTURE):shutil.copy2(RECIPE/n,project/n)
 p=project/VIEW;s=p.read_text();marker='const ParallelBridge=preload("res://frontier_r71_six_semantic_render_bridge.gd")'
 assert s.count(marker)==1;p.write_text(s.replace(marker,'const ParallelBridge=preload("res://'+BRIDGE+'")'))
 candidate=rows(project);delta={k:{'before':source.get(k),'after':candidate.get(k)} for k in source.keys()|candidate.keys() if source.get(k)!=candidate.get(k)}
 assert set(delta)=={VIEW,BRIDGE,FIXTURE} and all(candidate[k]==new['outputs'][k] for k in delta)
 assert rows(project,'imports')==imports and rows(BASE,'all')==allfiles
 assert [k for k in candidate if k.startswith('proof') and k.endswith('.gd')]==[FIXTURE]
 for n in ('config','data','cache'):(OUT/n).mkdir()
 receipt={'schema':'vc-r75-six-semantic-native-proof-source/1','scope':'fixture-only; own/enemy native spawn solely for controlled attack, no browser/phone/runtime/export/push/deploy claimed','actual_native':False,'native_runtime':False,'engine_sha':ENGINE_SHA,'prior_actual_native_proof_sha256':R71PROOF,'prior_actual_scope':'R71 real native select+ground arrival only','prior_source_receipt_sha256':R71SOURCE,'recipe_receipt_sha256':R73SOURCE,'parent_source':manifest(source),'parent_all':manifest(allfiles),'parent_imports':manifest(imports),'candidate_source':manifest(candidate),'candidate_all':manifest(rows(project,'all')),'candidate_imports':manifest(imports),'delta':delta,'fixture_excluded_from_future_product_required':True,'fixture':FIXTURE,'semantic_profile':PROFILE,'parent_unchanged':True,'private':True}
 write(OUT/'source-before.json',receipt);write(OUT/'source-files.json',candidate);write(OUT/'import-files.json',imports)
 print('SOURCE_RECEIPT_SHA',sha(OUT/'source-before.json'));print(json.dumps(receipt,indent=2))
def run():
 assert not (OUT/'native.log').exists(),'No retries'
 source,imports,allfiles,new=audit();project=OUT/'project';p=OUT/'source-before.json';r=json.loads(p.read_text());candidate=rows(project)
 assert r['schema']=='vc-r75-six-semantic-native-proof-source/1' and r['candidate_source']==manifest(candidate) and r['candidate_all']==manifest(rows(project,'all')) and r['parent_all']==manifest(allfiles) and r['candidate_imports']==manifest(imports)
 assert all(candidate[n]==h for n,h in new['outputs'].items())
 env=dict(os.environ,XDG_CONFIG_HOME=str(OUT/'config'),XDG_DATA_HOME=str(OUT/'data'),XDG_CACHE_HOME=str(OUT/'cache'))
 start=time.monotonic();log=OUT/'native.log'
 with log.open('x') as f:
  try:status=subprocess.run([str(ENGINE),'--headless','--path',str(project),'-s','res://'+FIXTURE],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=180).returncode
  except subprocess.TimeoutExpired:status=124
 (OUT/'native.exit').write_text(str(status)+'\n');t=log.read_text(errors='replace')
 lines=[x for x in t.splitlines() if x.startswith('R75_SIX_SEMANTIC_CONTEXT_PROOF ')]
 a=json.loads(lines[0].split(' ',1)[1]) if len(lines)==1 else {}
 errors=[x for x in t.splitlines() if re.search(r'^(?:SCRIPT ERROR|ERROR):|ObjectDB instances leaked|resources still in use',x,re.I)]
 post=rows(project);delta={k:{'before':candidate.get(k),'after':post.get(k)} for k in candidate.keys()|post.keys() if candidate.get(k)!=post.get(k)}
 g=a.get('gather',{});attack=a.get('attack',{});box=a.get('box',{});multi=a.get('multi_box',{})
 def exact_order(v,mode,kind):
  ids=v.get('actual_selected',[]);target=v.get('target_id')
  expected=[{'actor_id':i,'mode':mode,'target_kind':kind,'target_id':target,**({'material':v['material']} if kind=='stock' else {})} for i in ids]
  return bool(ids and v.get('actual_ordered')==ids and target is not None and v.get('actual_orders')==expected)
 proof_pass=(status==0 and a.get('pass')==True and a.get('native_target_hp_unchanged_before_tick')==True and all(v.get('schema')==PROFILE for v in (multi,box,g,attack)) and len(multi.get('actual_selected',[]))>=2 and len(box.get('actual_selected',[]))==1 and exact_order(g,'gather','stock') and exact_order(attack,'attack','unit') and not errors and not delta and rows(BASE,'all')==allfiles and rows(project,'imports')==imports)
 report={'schema':'vc-r75-six-actual-native-semantic-context-proof/1','source_before_sha256':sha(p),'prior_actual_native_proof_sha256':R71PROOF,'candidate_source':manifest(candidate),'candidate_imports':manifest(imports),'semantic_profile':PROFILE,'actual_native_run':True,'scope':'fixture-only, box selection and accepted native raw gather and unit attack order. Own/enemy military spawned via native fixture; no arrival, delivery, damage, browser, phone or physical touch claim','exit':status,'wall_seconds':round(time.monotonic()-start,3),'log_sha256':sha(log),'log_bytes':log.stat().st_size,'errors':errors,'source_post_delta':delta,'parent_all_unchanged':rows(BASE,'all')==allfiles,'candidate_imports_unchanged':rows(project,'imports')==imports,'actual':a,'pass':proof_pass,'browser':False,'physical_touch':False,'export':False,'push':False,'deploy':False}
 write(OUT/'actual-native-receipt.json',report);print(t[-20000:]);print(json.dumps(report,indent=2));print('RECEIPT_SHA',sha(OUT/'actual-native-receipt.json'));return 0 if proof_pass else 1
if __name__=='__main__':
 assert len(sys.argv)==2 and sys.argv[1] in ('--prepare','--run')
 if sys.argv[1]=='--prepare':prepare()
 else:sys.exit(run())
