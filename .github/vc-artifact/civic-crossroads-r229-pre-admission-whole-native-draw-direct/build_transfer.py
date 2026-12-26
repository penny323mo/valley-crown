"""Hosted only. Exact prior actual R221 transfer and new independently admitted R236 site."""
from pathlib import Path
import hashlib,json,zipfile,io,subprocess,sys,os
D=Path(__file__).resolve().parent;out=Path(sys.argv[1]);assert os.environ.get('GITHUB_ACTIONS')=='true' and not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'bytes':len(b),'sha256':H(b)}
def gh(k):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+k])
def read_artifact(id,runid,jobid,head,name,size,sha,jobname=None):
 a=json.loads(gh('actions/artifacts/'+str(id)));r=json.loads(gh('actions/runs/'+str(runid)));j=json.loads(gh('actions/jobs/'+str(jobid)))
 assert a['id']==id and a['name']==name and not a['expired'] and a['size_in_bytes']==size and a['digest']=='sha256:'+sha and a['workflow_run']['id']==runid and a['workflow_run']['head_sha']==head
 assert r['id']==j['run_id']==runid and r['head_sha']==head and r['status']=='completed' and j['id']==jobid and j['status']=='completed' and j['conclusion']=='success' and (jobname is None or j['name']==jobname)
 # R221 direct gameplay terminal HOLD is NOT transferred as success. Only materialization succeeded.
 b=gh('actions/artifacts/'+str(id)+'/zip');assert R(b)=={'bytes':size,'sha256':sha}
 return b
def zip_files(b):
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  assert z.testzip() is None
  fs=[x.filename for x in z.infolist() if not x.is_dir()];assert len(fs)==len(set(fs))
  assert all(not n.startswith('/') and chr(92) not in n and ':' not in n and '..' not in n.split('/') for n in fs)
  return {n:z.read(n) for n in fs}
old=zip_files(read_artifact(17898335287,51911541591,160497751006,'635bf9efdc750001703ca65deb4efa2c4f3c8159','civic-crossroads-r221-exact-current-whole-direct-transfer-private',88267520,'f353cc0194e1a44de374c8102daeff695840481bee53f5a1ff3c88aa0e485efd','actual-materialize'))
m=old.pop('transfer-manifest.json');assert H(m)=='16ef58e5fc9b2a81920bdd173b97a938fde2ba2268b0fb02cffc4a38ea7b3194';q=json.loads(m);assert q['schema']=='vc-r221-private-whole-webgpu-direct-exact-transfer-v1' and q['direct_only'] and not q['public'] and not q['gameplay'] and {k:R(v) for k,v in old.items()}==q['files']
p=J(D/'actual-private-candidate-pin.json');a=J(D/'independent-actual-candidate-byte-audit.json');n=J(D/'actual-native-whole-art-pre-admission.json');assert a['actual_independent_candidate_byte_proof_pass'] and a['actual_native_headless_admission_pending'] and not a['actual_official_or_release_admitted'] and not p['publish'] and not p['releaseReady'] and p['entryCount']==1753 and p['uidCount']==845 and p['actualPrivatePreAdmissionExportCandidateOnly'] and not p['actualNativeExternalDrawHeadlessModelColdParityVerified'] and not p['actualCurrentNewEngineBrowserNamespaceVerified'] and H((D/'independent-actual-candidate-byte-audit.json').read_bytes())==p['independentActualAuditSha256']
new=zip_files(read_artifact(p['artifactId'],p['runId'],p['jobId'],p['activation'],p['artifactName'],p['outerBytes'],p['outerSha256']))
assert set(new)=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
assert H(new['cache-application.json'])==p['cacheAuditSha256'] and H(new['pack-audit.json'])==p['packAuditSha256'] and H(new['reference/reference-audit.json'])==p['referenceAuditSha256'] and R(new['reference/reference.zip'])==a['inner']
r=json.loads(new['reference/reference-audit.json']);assert r['source_overlay_binding']==p['sourceOverlayBinding'] and r['files']==a['files'] and r['pack']==a['pack'] and r['source_count']==1760 and r['ordinary_primary_args']==[] and not r['publish']
site=zip_files(new['reference/reference.zip']);assert len(site)==60 and {k:R(v) for k,v in site.items()}==r['files'] and H(site['index.pck'])==p['pckSha256']
assert n['schema']=='vc-r229-current-native-draw-whole-pre-admission-v1' and n['pck_sha256']==p['pckSha256'] and n['actual_native_headless_cold_pending'] and not n['actual_native_headless_draw_model_cold_parity_verified'] and not n['actual_current_pack_namespace_browser_verified']
manifest=J(D/'runtime-changes.json');assert manifest['schema']=='vc-r229-exact-current-runtime-replacements-v1'
files=dict(old);assert {k[5:] for k in old if k.startswith('site/')}==set(site)
files.update({'site/'+k:v for k,v in site.items()})
for k,x in manifest['changes'].items():
 assert (R(old[k]) if k in old else None)==x['actual_prior']
 b=(D/x['source']).read_bytes();assert R(b)==x['candidate'];files[k]=b
assert all(files[k]==v for k,v in old.items() if not k.startswith('site/') and k not in manifest['changes'] and k not in ['runtime/actual-private-candidate-pin.json','runtime/independent-actual-candidate-byte-audit.json','runtime/actual-native-whole-art-pre-admission.json'])
assert set(files)-set(old)=={k for k,x in manifest['changes'].items() if x['actual_prior'] is None}
assert H(files['site/index.pck'])==p['pckSha256']
out.mkdir()
for k,v in files.items():
 f=out/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
res={'schema':'vc-r229-private-current-whole-native-draw-pre-admission-transfer-v1','files':{k:R(v) for k,v in sorted(files.items())},'actual_pck_sha256':p['pckSha256'],'actual_candidate_pin_sha256':H((D/'actual-private-candidate-pin.json').read_bytes()),'actual_native_whole_art_pre_admission_sha256':H((D/'actual-native-whole-art-pre-admission.json').read_bytes()),'actual_prior_transfer_sha256':H(m),'direct_only':True,'actual_current_namespace_browser_pending':True,'public':False,'gameplay':False}
(out/'transfer-manifest.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
print('EXACT CURRENT R229 PRIVATE TRANSFER',len(files),sum(len(v) for v in files.values()),H((out/'transfer-manifest.json').read_bytes()))
