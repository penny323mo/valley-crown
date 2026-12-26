from pathlib import Path
import json,hashlib,sys,zipfile,io,shutil,subprocess
D=Path(__file__).resolve().parent;T,Z,F,CAT,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'bytes':len(b),'sha256':H(b)}
m=J(T/'transfer-manifest.json');p=J(D/'actual-r268d-safe-admission-pin.json');q=J(D/'independent-actual-count-official-pin.json');a=J(D/'outer-actual-artifact-0-meta.json')
assert H((T/'transfer-manifest.json').read_bytes())=='18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb' and m['actual_pck_sha256']==p['actual_candidate_pck_sha256']==q['prior_pack']['sha256'] and p['actual_real_new_webgpu_opening_verified'] and p['actual_real_gpu_device_loss_verified']
assert q['actual_independent_artifact_pass'] and q['actual_workflow_completed_success'] and q['actual_native_count_checks']==70 and q['actual_only_changed_gdc']=='frontier_v15_civic_crossroads_product_landscape_view.gdc' and q['actual_other_raw_entries_exact']==1756 and not q['public'] and not q['actual_browser_qualified']
raw=Z.read_bytes();assert R(raw)==q['actual_reference_outer']=={'bytes':a['size_in_bytes'],'sha256':a['digest'][7:]} and a['id']==q['actual_reference_artifact']==17913050635
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and set(z.namelist())=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
 ref=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(ref)==q['actual_reference_audit_sha256'] and R(inner)==q['actual_inner'];r=json.loads(ref);assert r['pack']==q['pack']
with zipfile.ZipFile(io.BytesIO(inner))as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60;fs={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in fs.items()}==r['files']
# Distinct count-site, assets and runtime. Preserve exact untouched original safe transfer.
O.mkdir();site=O/'site-count';site.mkdir();changes={}
for k,v in fs.items():
 assert 'site/'+k in m['files'] and R((T/'site'/k).read_bytes())==m['files']['site/'+k];(site/k).parent.mkdir(parents=True,exist_ok=True);(site/k).write_bytes(v)
 if R(v)!=m['files']['site/'+k]:
  assert k=='index.pck' or k.endswith('.html');changes[k]={'prior':m['files']['site/'+k],'new':R(v)}
assert len(changes)==15 and changes['index.pck']['new']==q['pack']
A=O/'assets-count';shutil.copytree(T/'assets',A)
subprocess.run([sys.executable,str(D/'materialize_riverwood_flags.py'),str(D),str(A),str(F)],check=True)
runt=O/'runtime-count';shutil.copytree(T/'runtime-paid',runt)
rows=J(D/'count-runtime-source-pins.json')
for k,v in rows.items():
 b=(D/k).read_bytes();assert R(b)==v;(runt/k).write_bytes(b)
# Exact actual original reviewed 844 anchors reconstructed solely from immutable earlier original catalog.
cb=CAT.read_bytes();assert H(cb)=='c9a7e7e18105b6a54bcaca7c1a476d8e5caf285624ac2d861fb401451d589571' and hashlib.sha1(b'blob '+str(len(cb)).encode()+b'\0'+cb).hexdigest()=='2c0c083618179873055a5511024e630908a67a7b'
ids=['primary','civic','crossroads','new2','new6','variantTimber2','variantTimber6'];rows=[x for x in json.loads(cb)['anchors']['844x390']if x['id']in ids];assert sorted(x['id']for x in rows)==sorted(ids)
b=(json.dumps({'scope':'actual earlier genuine 844 count labels only, source unchanged and live exact guard required','anchors':rows},sort_keys=True,separators=(',',':'))+'\n').encode();assert H(b)=='d2e86b167beb2f855faa164d9eef459132ac20fa1f3d5423fe5a824c8ed5f940';(runt/'count-anchors-844.json').write_bytes(b)
(runt/'independent-actual-count-official-pin.json').write_bytes((D/'independent-actual-count-official-pin.json').read_bytes());(runt/'actual-count-reference-audit.json').write_bytes(ref)
assert all(R((T/k).read_bytes())==v for k,v in m['files'].items()),'immutable original transfer preserved'
receipt={'schema':'vc-r275-private-count-isolated-transfer/1','actual_original_transfer_exact':True,'actual_count_pck':q['pack'],'actual_count_native_pin_sha256':H((D/'independent-actual-count-official-pin.json').read_bytes()),'actual_candidate_site_changes':changes,'actual_runtime_source_rows':J(D/'count-runtime-source-pins.json'),'actual_count_anchors_sha256':H(b),'actual_flag_family':J(A/'verified-assets.json')['riverwood_actual_flag_factory_sha256'],'public':False}
(O/'actual-count-materialization.json').write_bytes((json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode());print(H((O/'actual-count-materialization.json').read_bytes()))
