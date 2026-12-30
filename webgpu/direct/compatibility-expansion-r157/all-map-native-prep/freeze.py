from pathlib import Path
import json,hashlib
S=Path('/workspace/scratch/539b1a9434de'); D=Path(__file__).resolve().parent
B=S/'vc-r144-six-hd-paid-growth-native-actual'; P=B/'project'
prev=S/'vc-r144-six-hd-paid-growth-prep'; import_path=S/'vc-r127-four-native-quality-hud-private-source/actual-import-files.json'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
pins={str(B.relative_to(S)/n):v for n,v in {
'actual-art-native-receipt.json':'fe251ae6711f099f5944e76cd0a50a07d3a1fbeb42eda595f22941bd555f3948',
'actual-ai-native-receipt.json':'9734e447fe28e67a4c6d667599d0a1105238f84c2ba7e42a05c320577bc1acca',
'materialization.json':'6857df831d0b118a7c96aae6cea0ff99d7f3f69f0d2852efa94637426534f42a',
'ai-native.log':'2a090c17259854a8b217827154476bbb29657db46826771d713af52742061360'}.items()}
pins[str(prev.relative_to(S)/'expected-source-files.json')]='4bfd16da8b6de28ca837372ee3ea10815141d37367c9a8e145a8f555040b63a7'
pins[str(import_path.relative_to(S))]=sha(import_path)
receipts={'art':('vc-r146-duel-visual-parity-prep','b074e7e642d81044e3107a01818d983354774ffc5c0669b6386ee2599daf9f50','proof_r146_duel_native_art.gd'),'ai':('vc-r152-six-wood-reserve-macro-prep','82fb15bec449a725f76a100dfdb275cf85a39d592f440329b7fac64f986ce1b4','proof_r152_parallel_wood_reserve.gd')}
for _,(f,h,_) in receipts.items():pins[f+'/source-receipt.json']=h
for n,h in pins.items():assert sha(S/n)==h,n
base=json.loads((prev/'expected-source-files.json').read_text()); imports=json.loads(import_path.read_text())
actual={str(p.relative_to(P)):sha(p) for p in P.rglob('*') if p.is_file()}
assert {n:h for n,h in actual.items() if not n.startswith('.godot/')}==base
assert all(actual.get(n)==h for n,h in imports.items())
assert len(base)==2448 and len(imports)==788
overlay={};fixtures={}
for role,(f,_,fixture) in receipts.items():
 r=json.loads((S/f/'source-receipt.json').read_text())
 for n,h in r['base_pins'].items():
  if role=='art' and n=='frontier_r46_parallel_fronts_view.gd':
   assert h=='4f0e3d6ba6629192b04c19c02533df4372446383f6af1c17ead405e100d9e505' and base[n]=='e5d69dee8979db69ab69d7b3e343082c76dc50ca446b89895143cfa3d05e6789'
   continue # R146 baseline six-view informational pin explicitly superseded by verified untouched R144 six art.
  assert base.get(n)==h,(role,n)
 for n,v in r['overlay'].items():
  assert n not in overlay and base.get(n)==v['before_sha256'] and sha(S/f/n)==v['sha256'] and (S/f/n).stat().st_size==v['bytes']
  overlay[n]={'role':role,'folder':f,**v}
 assert sha(S/f/fixture)==r['fixture_sha256']
 fixtures[role]={'folder':f,'name':fixture,'sha256':r['fixture_sha256']}
assert len(overlay)==8
expected={**base,**{n:v['sha256'] for n,v in overlay.items()}};assert len(expected)==2450
def immutable(n,p):return (n.startswith('art/') and p.suffix.lower() in {'.bin','.glb','.jpg','.jpeg','.png','.webp','.gltf','.otf','.ttf','.ogg','.wav'}) or (n.startswith('.godot/imported/') and p.suffix in {'.ctex','.scn','.res','.fontdata'})
files={n:P/n for n in actual if not n.startswith('.godot/exported/')}
forecast=sum(p.stat().st_size for n,p in files.items() if n not in overlay and not immutable(n,p))+sum(v['bytes'] for v in overlay.values())
share=sum(p.stat().st_size for n,p in files.items() if n not in overlay and immutable(n,p))
for n,j in [('base-full-files.json',actual),('expected-source-files.json',expected),('expected-import-files.json',imports)]:save(D/n,j)
save(D/'source-receipt.json',{'schema':'vc-r157-integrated-all-map-native-source-only/1','pins':pins,'overlay':overlay,'fixtures':fixtures,'baseline_files_count':len(actual),'baseline_source_count':len(base),'expected_source_count':len(expected),'expected_import_count':len(imports),'base_full_sha256':sha(D/'base-full-files.json'),'expected_source_sha256':sha(D/'expected-source-files.json'),'expected_import_sha256':sha(D/'expected-import-files.json'),'estimated_independent_copy_bytes':forecast,'estimated_shared_immutable_bytes':share,'six_art_view_preserved_sha256':base['frontier_r46_parallel_fronts_view.gd'],'router_sha256':base['frontier_r121_native_match_router.gd'],'native_admitted':[2,4,6],'web_admitted':[4],'actual_runtime':False,'actual_import':False,'actual_export':False,'actual_browser':False,'public':False})
print('R157 source-only freeze',sha(D/'source-receipt.json'),len(expected),len(imports),forecast,share)
