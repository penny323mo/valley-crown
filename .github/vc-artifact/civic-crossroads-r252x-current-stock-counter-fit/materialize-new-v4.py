from pathlib import Path,PurePosixPath
from zipfile import ZipFile
import hashlib,json,io,sys,shutil,subprocess
NQ=Path(__file__).resolve().parent;Q=NQ.parent/"civic-crossroads-r252e-v4-private-live-cold"
T,O,N,F,D=map(Path,sys.argv[1:]);assert not D.exists();D.mkdir()
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:dict(bytes=len(b),sha256=H(b));J=lambda p:json.loads(p.read_bytes())
def archive(p,n,h):
 b=p.read_bytes();assert row(b)=={'bytes':n,'sha256':h};z=ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 assert all(not PurePosixPath(k).is_absolute() and '..' not in PurePosixPath(k).parts for k in z.namelist())
 return z
z=archive(T,88303086,'1d74c61bf3c49c067a867f0368880b2b9e5e535cbbd36bb4e1618f7c6265e901')
raw=z.read('transfer-manifest.json');assert H(raw)=='a8e941ab8d3239f782adbf2a5474ca656ca48076f55b2cf3fec0f632af4edc47'
m=json.loads(raw);assert {k:row(z.read(k)) for k in z.namelist() if k!='transfer-manifest.json'}==m['files']
z.extractall(D/'transfer')
pin=J(NQ/'actual-new-v4-official-pin.json');eq=J(NQ/'actual-prior-v4-two-gdc-comparison-proof.json');assert pin['actual_independent_artifact_pass'] and pin['actual_workflow_completed_success'] and not pin['actual_browser_qualified'] and not pin['public'] and eq['changed_only']==['frontier_v15_civic_crossroads_product_landscape_view.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'] and eq['exact_other_prior_raw_entries']==1775 and eq['actual_private_v4_native_and_import_proof'] and eq['actual_title_and_save_source_unchanged'] and eq['actual_r252k_prior_pack']['sha256']=='2b8176dbdba5b251f87103d8898d44c69a1cd9d8abafcb05fec2e9c0d36763fe' and eq['all_857_uid_cache_raw_exact'] and eq['all_46_raw_scenes_exact'] and eq['prior_pack']['sha256']=='97e50e56c0c63f5d4a3e96639ad28487e7845742b784fc126b63b752ebc34c22' and eq['new_pack']==pin['pack']
v=archive(O,pin['outer']['bytes'],pin['outer']['sha256'])
ref=v.read('reference/reference-audit.json');assert H(ref)==pin['reference_audit_sha256'];a=json.loads(ref)
b=v.read('reference/reference.zip');assert row(b)==pin['inner']
with ZipFile(io.BytesIO(b)) as f:
 assert f.testzip() is None and {k:row(f.read(k)) for k in f.namelist()}==a['files'] and row(f.read('index.pck'))==pin['pack']
 assert all(not PurePosixPath(k).is_absolute() and '..' not in PurePosixPath(k).parts for k in f.namelist())
 f.extractall(D/'site-v4')
(D/'site-v4-manifest.json').write_text(json.dumps(a['files'],sort_keys=True,indent=2)+'\n')
n=archive(N,1258183,'ca2910bcfadc2ca94af1cdb45d5d72b8711e7f33ede6a4fb8f58e068cee38ee9')
seed={}
for variant,version,h in [('product',1,'ac19cc11ae0b4df11076de2c96411dee85e477c4ee883b8d5bcf5b70522ac19f'),('product',2,'990b32cbf1a62059e93a7c45e6ddcffb5f1ce638bf941901e709dee6c02b155d'),('timber',1,'f90e5b4fdb16f66aee21369082a8d7eb79b962c124c40529e08246929e1756eb'),('riverwood',1,'9333c27a772e7c3b3ba453398f26b8c537396a157dfdcfe35f0f20308ceed3f2')]:
 fn=f'realm-session-civic-crossroads-{variant}-v{version}-4.json'
 warm=n.read('results/actual-844/warm/disposable-slots/'+fn);cold=n.read('results/actual-844/cold/disposable-slots/'+fn);assert warm==cold and H(warm)==h
 k=f'valley-crown.realm.session.civic-crossroads-{variant}.v{version}.4'
 seed['valley-crown.three.v1.'+k.removeprefix('valley-crown.')]=warm.decode()
 if variant!='riverwood':seed[k]=warm.decode()
(D/'exact-disposable-native-seeds.json').write_text(json.dumps(seed,sort_keys=True,separators=(',',':'))+'\n')
prior=n.read('results/actual-844/warm/actual-riverwood-live-village-river-corridor-packet.json');assert H(prior)=='17e25d344c16514aafd7c77e838a158ba43a82ecb072f0d9a2191458ac4b97bb';(D/'actual-prior-v4-native-authority-packet.json').write_bytes(prior)
source=J(Q/'source-manifest.json');assert source['official_v4_pck']==eq['prior_pack']['sha256'];shutil.copyfile(NQ/'actual-new-v4-official-pin.json',D/'actual-new-v4-official-pin.json');shutil.copyfile(NQ/'actual-prior-v4-two-gdc-comparison-proof.json',D/'actual-prior-v4-two-gdc-comparison-proof.json')
for k,r in source['runtime'].items():
 f=Q/'runtime'/k;assert row(f.read_bytes())==r
 shutil.copyfile(f,D/'transfer/runtime'/k)
subprocess.check_call([sys.executable,str(Q/'materialize_riverwood_flags.py'),str(Q),str(D/'transfer/assets'),str(F)])
# Exact own safe-host and actual renderer health-only addition; preserve all rich v4 source assets.
local=J(NQ/'safe-runtime-source-pins.json')
for k,r in local.items():
 f=NQ/k;assert row(f.read_bytes())==r;shutil.copyfile(f,D/'transfer/runtime'/k)

anchor=b''.join((Q/k).read_bytes() for k in ['known-native-anchors-844.part-00', 'known-native-anchors-844.part-01', 'known-native-anchors-844.part-02']);assert H(anchor)=='bd5109be1a66842c3a12d3952b652584a213675162d07c0303dff090fc55cbeb';(D/'known-native-anchors-844.json').write_bytes(anchor)
# Intentionally use separate v4 site, no transfer-site overwrites.
print(json.dumps({'scope':'private exact v4 browser materialization, actual runtime execution pending','v4_pack':pin['pack'],'source_manifest_sha256':H((Q/'source-manifest.json').read_bytes()),'seed_keys':len(seed),'old_namespace_three_exact':True,'seed_v4_native_raw_sha256':'9333c27a772e7c3b3ba453398f26b8c537396a157dfdcfe35f0f20308ceed3f2','public':False}))
