from pathlib import Path
import hashlib,json,os,shutil,sys
S=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent
B=S/'vc-r128-current-R127-combined-native-actual';P=B/'project';O=Path(sys.argv[1]).resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(p,j):p.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n')
def check(p,h):assert sha(p)==h,p
assert O.is_relative_to(S) and not O.exists()
check(B/'actual-native-receipt.json','37e40f5337900898ee53339a1ed9141194e2e4f55091f28b1a75bb18134bd0dc')
check(B/'materialization.json','d8ef80480785b9b2a85a26d26924bf1725bdd3f530153d618e6bb06f461874a1')
old=json.loads((B/'actual-native-receipt.json').read_text());assert old['verdict']=='PASS' and old['source_unchanged'] and old['imports_unchanged'] and old['web_admitted']==[4] and not old['public']
R=Path('/tmp/vc-r128-prep/combined-current-import-native');M=R/'expected-private-native-source-files.json';check(M,'45055d74b16deb1517d9cd10befb3a5c8e298d942351c99425c65f7997b613d7')
source=json.loads(M.read_text())
I=S/'vc-r127-four-native-quality-hud-private-source'/'actual-import-files.json';check(I,'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b');imports=json.loads(I.read_text())
allfiles={str(p.relative_to(P)):p for p in P.rglob('*') if p.is_file()}
assert {n for n in allfiles if not n.startswith('.godot/')}==set(source)
for n,h in {**source,**imports}.items():check(P/n,h)
router='frontier_r121_native_match_router.gd'
check(P/router,'609ce0387f9c3da20f80c45788f89c7962b468e38bd68c616771d7d9fea4f132')
new=D/router;check(new,'830db7219e29c5bc3fe909728b23a1049ffd9a017bad9115e831816e273b0a27')
source[router]=sha(new)
def immutable(n,p):return (n.startswith('art/') and p.suffix.lower() in {'.bin','.glb','.jpg','.jpeg','.png','.webp','.gltf','.otf','.ttf','.ogg','.wav'})
for n in list(allfiles):
 if n.startswith('.godot/exported/'):del allfiles[n] # reject stale export caches
forecast=sum(p.stat().st_size for n,p in allfiles.items() if n!=router and not immutable(n,p))+new.stat().st_size
assert forecast<=110_000_000
O.mkdir();project=O/'project';project.mkdir()
for n,p in allfiles.items():
 q=project/n;q.parent.mkdir(parents=True,exist_ok=True)
 if n==router:shutil.copyfile(new,q)
 elif immutable(n,p):os.link(p,q)
 else:shutil.copy2(p,q)
for n,h in {**source,**imports}.items():check(project/n,h)
for n in ['cache','config','data','tmp','output']: (O/n).mkdir()
t=S/'vc-r127-native-only-export/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip'
d=O/'data/godot/export_templates/4.6.3.stable'/t.name;d.parent.mkdir(parents=True);os.link(t,d)
emit(O/'source-files.json',source);emit(O/'import-files.json',imports)
emit(O/'materialization.json',{'schema':'vc-r132-private-combined-web-materialization/1','native_proof_sha256':sha(B/'actual-native-receipt.json'),'source_manifest_sha256':sha(O/'source-files.json'),'import_manifest_sha256':sha(O/'import-files.json'),'router_sha256':sha(new),'source_count':len(source),'import_count':len(imports),'copied_bytes':forecast,'native_admitted':[2,4,6],'web_admitted':[2,4,6],'private':True,'public':False,'actual_export':False,'actual_browser':False})
print('R132 exact isolated materialization, no runtime',len(source),len(imports),forecast)
