#!/usr/bin/env python3
"""R83 distinct native proof/source recipe. No stage/browser/push/deploy.
Only explicit root --run-proof executes one bounded native fixture; default no runtime."""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path('/workspace/scratch/539b1a9434de')
HERE=Path(__file__).resolve().parent
BASE=ROOT/'vc-r75-six-semantic-native-export-source/project'
BASEREC=Path('/tmp/vc-r75-prep/six-native-export/source-receipt.json')
R75EXPORT=ROOT/'vc-r75-six-semantic-export-run/export-receipt.json'
R75POST=ROOT/'vc-r75-six-semantic-post-export-proof/post-export-native-receipt.json'
R82=ROOT/'vc-r82-exact-six-stage/stage'
PROOF=ROOT/'vc-r83-six-paid-storehouse-native-proof'
EXPORT=ROOT/'vc-r83-six-paid-storehouse-native-export-source'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
PROFILE='vc-r83-six-paid-storehouse-art/1'
STEM='frontier-parallel-r83-paid-storehouse'
CHANGED='frontier_r46_parallel_settlement_authority.gd'
FIXTURE='proof_r83_six_paid_storehouse.gd'
PINS={
 BASEREC:'3397ed136926ca006f032b7ba7a7578daa22b1949325d0b62d6631adb814743a',
 R75EXPORT:'eff9beb2807c3a54be64d4c78296665adae11b394fb238b24111db8a7a5e0d9c',
 R75POST:'66ce6f83adb5d7471407e917c6f2a5c849d9de4ecd1f3e4a95372e3780c99720',
 R82/'parallel-depth-native-first-stage-receipt-r82.json':'14e2ecce00ba0b73a184cf7c388c1c0a458b4332ff5529c84359c23ef7dcba33',
 ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',
 BASE/CHANGED:'b4a1e2e9bae0f6df0c41c4eb4612f2d488bd88cd294b625e78cda38b6811017a',
 BASE/'frontier_compact_storehouse_match.gd':'a76c9cedde3eca5092a9a1ffbab246436b6e0814d025b0e981ec5d3dcefa4a90',
 BASE/'frontier_realm_storehouse_art.gd':'55575247f5eef309c64f995f591d976292a73fc6580abccebc7aeb4d3960d332',
 BASE/'frontier_v45_civic_parallel_fronts_match_candidate.gd':'18572f4dcf3b3efe8863e7cc7222e4db952cada2aaaa33f2f63d8da494bd138e',
 BASE/'art/settlement/storehouse.glb':'8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f',
 BASE/'frontier_r75_six_semantic_context_bridge.gd':'be296e721623ff9121f2f37c0be4fe42f36e4a0d8731f66b863aec9ee0a0ca4d',
 R82/'assets/completed-storehouse/storehouse-source-manifest.json':'d3b582a69d489f29d6953fab6d5fccc22093f1b6f3a28b594819065e2866144c',
 R82/'assets/completed-storehouse/independent-storehouse-source.json':'9c91ce9572297f08aa746e80bafb2db0ee34789a9e1599af8446a28b700dfd22',
 R82/'assets/completed-storehouse/native-license-ASSET-CREDITS.md':'270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e',
 R82/'assets/completed-storehouse/team0.glb':'29b720dfce7542e8d8e388b81b796e715513b41ebfaa3c859f1c5f99debb197c',
 R82/'assets/completed-storehouse/team1.glb':'cefac232d713d23f236b8f66be7e8e8e88414bc0e08aaa4a14c6ce18d61d3a97'}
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
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def audit():
 for p,h in PINS.items():assert sha(p)==h,p
 prior=json.loads(BASEREC.read_text());old=json.loads(R75EXPORT.read_text());post=json.loads(R75POST.read_text())
 pack=R75EXPORT.parent/old['content_dir']/(old['stem']+'.pck')
 assert old['pack_sha256']==sha(pack)=='2afcbb620ca628bd7c73783c1cdd545fa11bf5463a2ac036588ac20260aa1cce' and pack.stat().st_size==58401364
 r82=json.loads((R82/'parallel-depth-native-first-stage-receipt-r82.json').read_text());assert sha(R82/r82['native_pack']['path'])==sha(pack)
 assert post['pass'] and post['pack_sha256']==sha(pack)
 source,imports,allfiles=[rows(BASE,m) for m in ('source','imports','all')]
 assert manifest(source)==prior['source'] and manifest(imports)==prior['imports']
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=HERE,check=True)
 return source,imports,allfiles
def independent_copy(src,dst,expected):
 shutil.copytree(src,dst,copy_function=shutil.copy2)
 assert rows(dst,'all')==expected
 assert all((src/k).stat().st_ino!=(dst/k).stat().st_ino or (src/k).stat().st_dev!=(dst/k).stat().st_dev for k in expected)
def prep_proof():
 assert not PROOF.exists()
 source,imports,allfiles=audit()
 PROOF.mkdir();p=PROOF/'project';independent_copy(BASE,p,allfiles)
 for n in (CHANGED,FIXTURE):shutil.copy2(HERE/'native'/n,p/n)
 candidate=rows(p)
 assert set(candidate)-set(source)=={FIXTURE} and all(candidate[n]==v for n,v in source.items() if n!=CHANGED)
 assert rows(p,'imports')==imports and rows(BASE,'all')==allfiles
 for n in ('cache','config','data'):(PROOF/n).mkdir()
 write(PROOF/'source-files.json',candidate);write(PROOF/'import-files.json',imports)
 write(PROOF/'source-before.json',{'schema':'vc-r83-six-native-paid-storehouse-source/1','candidate':manifest(candidate),'imports':manifest(imports),'parent':manifest(source),'parent_all':manifest(allfiles),'actual_native_run':False,'old_pack_sha256':'2afcbb620ca628bd7c73783c1cdd545fa11bf5463a2ac036588ac20260aa1cce','new_source_sha256':{n:sha(p/n) for n in (CHANGED,FIXTURE)},'licensed_asset_pins':{str(k.relative_to(R82/'assets')):v for k,v in PINS.items() if k.is_relative_to(R82/'assets')}})
 print('PREPARED ONLY',PROOF,sha(PROOF/'source-before.json'))
def valid(a):
 return (a.get('pass') is True and a.get('actual_paid_completed') is True and not a.get('failures') and a.get('no_bank_or_age_mutation_fixture') is True
 and a.get('storehouse',{}).get('cost')==[0,65,10] and len(a['storehouse']['mask'])==31 and a['storehouse']['completed_tick']>a['storehouse']['placement_tick']
 and a['storehouse']['authority']['storehouse_profile']==PROFILE and a['storehouse']['authority']['actual_factory_mesh'] is True and a['storehouse']['authority']['actual_triangles']==2428
 and a['storehouse']['raw']['done'] is True and a['storehouse']['authority']['cells']==a['storehouse']['raw']['footprint']==a['storehouse']['mask'])
def run_proof():
 assert PROOF.exists() and not (PROOF/'native.log').exists(),'one actual run only'
 source,imports,allfiles=audit();p=PROOF/'project';cand=rows(p)
 assert cand==json.loads((PROOF/'source-files.json').read_text()) and rows(p,'imports')==imports
 env=dict(os.environ,XDG_CONFIG_HOME=str(PROOF/'config'),XDG_DATA_HOME=str(PROOF/'data'),XDG_CACHE_HOME=str(PROOF/'cache'))
 begin=time.monotonic()
 with (PROOF/'native.log').open('x') as f:
  run=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--script','res://'+FIXTURE],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=300)
 (PROOF/'native.exit').write_text(str(run.returncode)+'\n')
 log=(PROOF/'native.log').read_text(errors='replace');marks=re.findall(r'^R83_SIX_PAID_STOREHOUSE_PROOF (\{.*\})$',log,re.M);actual=json.loads(marks[0]) if len(marks)==1 else {}
 errors=re.findall(r'(?im)^(?:SCRIPT ERROR|ERROR):.*$',log)
 post=rows(p);unchanged=all(post.get(k)==v for k,v in cand.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in cand for k in set(post)-set(cand)) and rows(p,'imports')==imports and rows(BASE,'all')==allfiles
 result={'schema':'vc-r83-six-native-paid-storehouse-actual/1','pass':run.returncode==0 and not errors and unchanged and valid(actual),'actual_native_run':True,'exit':run.returncode,'errors':errors,'actual':actual,'candidate_source':manifest(post),'candidate_imports':manifest(imports),'source_before_sha256':sha(PROOF/'source-before.json'),'log_sha256':sha(PROOF/'native.log'),'old_pack_unchanged':unchanged,'wall_seconds':round(time.monotonic()-begin,3),'browser':False,'public':False}
 write(PROOF/'actual-native-receipt.json',result);print(json.dumps(result,indent=2));print('RECEIPT_SHA',sha(PROOF/'actual-native-receipt.json'))
 return 0 if result['pass'] else 1
def prep_export():
 assert not EXPORT.exists()
 source,imports,allfiles=audit()
 proof=json.loads((PROOF/'actual-native-receipt.json').read_text());assert proof['pass'] and proof['actual_native_run'] and not proof['errors'] and valid(proof['actual'])
 assert proof['log_sha256']==sha(PROOF/'native.log') and proof['source_before_sha256']==sha(PROOF/'source-before.json')
 assert proof['candidate_source']==manifest(rows(PROOF/'project')) and proof['candidate_imports']==manifest(rows(PROOF/'project','imports'))
 # Fresh independent product copy of frozen native ancestor; only qualified
 # source file changed. No test fixture ever present in product source.
 EXPORT.mkdir();p=EXPORT/'project';independent_copy(BASE,p,allfiles);shutil.copy2(HERE/'native'/CHANGED,p/CHANGED)
 cand=rows(p)
 assert cand[CHANGED]==sha(PROOF/'project'/CHANGED) and set(cand)==set(source) and all(cand[k]==h for k,h in source.items() if k!=CHANGED)
 assert FIXTURE not in cand and rows(p,'imports')==imports and rows(BASE,'all')==allfiles
 write(EXPORT/'source-files.json',cand);write(EXPORT/'import-files.json',imports)
 write(EXPORT/'source-receipt.json',{'schema':'vc-r83-six-native-paid-storehouse-export-source/1','private':True,'public':False,'actual_export':False,'browser':False,'source':manifest(cand),'imports':manifest(imports),'old_r75_pack_sha256':'2afcbb620ca628bd7c73783c1cdd545fa11bf5463a2ac036588ac20260aa1cce','target_native_proof_sha256':sha(PROOF/'actual-native-receipt.json'),'changed_source_sha256':cand[CHANGED],'stem':STEM,'profile':'vc-r46-parallel-fronts-six/1','semanticInputProfile':'vc-r73-six-semantic-context/1','storehouse_profile':PROFILE,'no_fixture':True})
 print('PREPARED DISTINCT EXPORT SOURCE ONLY',EXPORT,sha(EXPORT/'source-receipt.json'))
if __name__=='__main__':
 ap=argparse.ArgumentParser();group=ap.add_mutually_exclusive_group(required=True);group.add_argument('--prepare-proof',action='store_true');group.add_argument('--run-proof',action='store_true');group.add_argument('--prepare-export-source',action='store_true');a=ap.parse_args()
 if a.prepare_proof:prep_proof()
 elif a.run_proof:sys.exit(run_proof())
 else:prep_export()
