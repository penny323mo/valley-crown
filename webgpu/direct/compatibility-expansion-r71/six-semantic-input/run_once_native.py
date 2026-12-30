#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, shutil, subprocess, os, time, re
BASE=Path('/tmp/vc-r46-native-route-proof/project')
OUT=Path('/workspace/scratch/539b1a9434de/vc-r71-six-semantic-native-proof')
SRC=Path(__file__).resolve().parent
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
PREVIOUS=Path('/tmp/vc-r46-native-parallel-export/target-native-qualification.json')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  assert not p.is_symlink(),f'unexpected symlink {p}'
  if not p.is_file():continue
  r=p.relative_to(root)
  if mode=='imports' and r.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(q.startswith('.') for q in r.parts):continue
  d[str(r)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
assert not OUT.exists(),'No repeated run'
assert sha(ENGINE)=='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
assert sha(PREVIOUS)=='c34df2b4d426beef6891296dcde611f25e5336ab09fefd0768b8d29797328f5a'
prior=json.loads(PREVIOUS.read_text());assert prior['pass'] and prior['actual_native'] and prior['engine_sha']==sha(ENGINE)
recp=SRC/'source-receipt.json';assert sha(recp)=='fa2979648077b23bd6391286d87693aa861ef13ebd8778e1d0d2865de29a75b2'
rec=json.loads(recp.read_text())
source,imports,allfiles=[rows(BASE,m) for m in ['source','imports','all']]
assert all(source[n]==h for group in ('base_source_sha256','source_sha256') for n,h in prior[group].items())
assert all(source[n]==h for n,h in rec['inputs'].items())
assert all(sha(SRC/n)==h for n,h in rec['outputs'].items())
assert shutil.disk_usage(OUT.parent).free>200*1024**2
OUT.mkdir();project=OUT/'project'
shutil.copytree(BASE,project,copy_function=shutil.copy2)
assert rows(project,'all')==allfiles
for k in allfiles:
 a,b=(BASE/k).stat(),(project/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
for n in rec['outputs']:shutil.copy2(SRC/n,project/n)
# Extend *only* copied proof to observe actual arrival if ordinary native
# movement succeeds. Original immutable fixture and actual shipped source unchanged.
proof=project/'proof_r71_six_semantic_input.gd'
s=proof.read_text();marker='\tfinish({"selected":actor.id,"actual_selected":view.picked_units(),"ground":target.cell,"actual_ordered":marker.get("actual_ordered",[]),"selected_reply_source":selected.get("semantic_input",{}),"move_reply_source":marker})'
assert s.count(marker)==1
s=s.replace(marker,'''	var arrived:=false
	var arrival_tick:=-1
	if motion.accepted:
		for i:int in 120:
			view.sim.advance_ticks(1)
			var moving:Dictionary=view.sim.people[actor.id]
			if moving.pos==Vector2i(target.cell[0],target.cell[1]) and moving.mode=="idle":
				arrived=true;arrival_tick=view.sim.ticks;break
		check(arrived,"actual selected actor arrives through native fixed ticks")
	finish({"selected":actor.id,"actual_selected":view.picked_units(),"ground":target.cell,"actual_ordered":marker.get("actual_ordered",[]),"selected_reply_source":selected.get("semantic_input",{}),"move_reply_source":marker,"arrived":arrived,"arrival_tick":arrival_tick})''')
proof.write_text(s)
candidate=rows(project); delta={k:{'before':source.get(k),'after':candidate.get(k)} for k in source.keys()|candidate.keys() if source.get(k)!=candidate.get(k)}
assert set(delta)==set(rec['outputs']) and rows(project,'imports')==imports
assert all(candidate[n]==h for n,h in rec['outputs'].items() if n!=proof.name)
for n in ['config','data','cache']:(OUT/n).mkdir()
env=dict(os.environ,XDG_CONFIG_HOME=str(OUT/'config'),XDG_DATA_HOME=str(OUT/'data'),XDG_CACHE_HOME=str(OUT/'cache'))
(OUT/'source-before.json').write_text(json.dumps({'base':manifest(source),'candidate':manifest(candidate),'imports':manifest(imports),'delta':delta,'engine_sha':sha(ENGINE),'original_proof_sha':rec['outputs'][proof.name],'arrival_probe_added_to_fixture_only':True},sort_keys=True,indent=2)+'\n')
log=OUT/'native.log';start=time.monotonic();status=-1
with log.open('x') as fh:
 try:
  proc=subprocess.run([str(ENGINE),'--headless','--path',str(project),'-s','res://'+proof.name],stdout=fh,stderr=subprocess.STDOUT,env=env,timeout=180)
  status=proc.returncode
 except subprocess.TimeoutExpired:
  status=124
wall=round(time.monotonic()-start,3)
(OUT/'native.exit').write_text(str(status)+'\n')
t=log.read_text(errors='replace')
lines=[line for line in t.splitlines() if line.startswith('R71_SIX_SEMANTIC_INPUT_PROOF ')]
result=json.loads(lines[0].split(' ',1)[1]) if len(lines)==1 else {}
post=rows(project);post_delta={k:{'before':candidate.get(k),'after':post.get(k)} for k in candidate.keys()|post.keys() if candidate.get(k)!=post.get(k)}
base_unchanged=rows(BASE,'all')==allfiles
imports_unchanged=rows(project,'imports')==imports
source_unchanged=not post_delta
errors=[line for line in t.splitlines() if re.search(r'^(?:SCRIPT ERROR|ERROR):|ObjectDB instances leaked|resources still in use',line,re.I)]
report={'schema':'vc-r71-six-actual-native-semantic-proof/1','actual_native_run':True,'native_runtime_scope':'single headless proof; no browser/physical touch/export/deploy','exit':status,'wall_seconds':wall,'log_sha256':sha(log),'log_bytes':log.stat().st_size,'base_previous_actual_proof_sha256':sha(PREVIOUS),'source_input_receipt_sha256':sha(recp),'base':manifest(source),'candidate':manifest(candidate),'imports':manifest(imports),'base_allfiles_unchanged':base_unchanged,'candidate_source_unchanged':source_unchanged,'candidate_imports_unchanged':imports_unchanged,'source_post_delta':post_delta,'source_delta':delta,'errors':errors,'actual':result,'pass':status==0 and result.get('pass')==True and result.get('arrived')==True and not errors and base_unchanged and source_unchanged and imports_unchanged,'browser':False,'export':False,'deployment':False,'push':False}
(OUT/'actual-native-receipt.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(t[-20000:]);print(json.dumps(report,indent=2));print('RECEIPT_SHA',sha(OUT/'actual-native-receipt.json'))
