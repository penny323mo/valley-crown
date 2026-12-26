"""Actual hosted source-only transfer after independent final native subtype donor admission.
No browser, native model invocation, storage injection, or prior game packet copying."""
from pathlib import Path
import hashlib,json,zipfile,sys,io,shutil
D=Path(__file__).resolve().parent
Repo,Base,A,Roles,Native,Pin,NativeAudit,Admit,Out=map(Path,sys.argv[1:])
assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
R=lambda b:{'bytes':len(b),'sha256':H(b)}
J=lambda p:json.loads(p.read_bytes())
old=J(D/'prior-684-manifest.json');guard=J(D/'guarded-706-manifest.json');origins=J(D/'source-origin-pins.json')
assert H((D/'prior-684-manifest.json').read_bytes())==origins['prior_684_manifest_sha256']=='6c98311df70cae8c6713baf716edf822deb8b81c2ec46c1cb3a000ac421c2a39'
assert H((D/'guarded-706-manifest.json').read_bytes())==origins['guarded_706_manifest_sha256']=='500038274dcd9fdaebf69c870227cbaf7bd4961954f71571e453c8b2412f1267'
assert old['file_count']==684 and guard['file_count']==706 and len(origins['actual_sources'])==33 and guard['actual_route_subtype_donor_pending'] and not guard['public']
assert H((D/'actual-garrison-terrain-source-admission.json').read_bytes())=='fd7a3768e864c522997dc209508bb2ecfd31e14fa8137170c33dc0a56e84594e' and J(D/'actual-garrison-terrain-source-admission.json')['actual_root_visual_admission']
assert H((D/'actual-touch-v3-isolated-scope-proof.json').read_bytes())=='87a12b39456af16a8c262591d2a91a08b66275c521839e9455904e0bce151c22' and J(D/'actual-touch-v3-isolated-scope-proof.json')['actual_lifecycle_complete']
a=J(Pin);ad=J(Admit)
assert ad['schema']=='vc-actual-current-narrow-native-route-donor-admitted/1' and ad['private'] and not ad['public'] and ad['actual_native_paid_route_subtype_admitted']
assert ad['independent_official_pin_sha256']==H(Pin.read_bytes()) and ad['actual_native_paid_audit_sha256']==H(NativeAudit.read_bytes())
scope=J(NativeAudit);assert H(NativeAudit.read_bytes())=='4f4b7ba2a091dd03c5861c3e2d8198ddca4c8d46fc0b359b628a9d098156317b' and scope['actual_gameplay_scope_complete'] and scope['actual_gameplay_completion_tick']==265 and scope['actual_paid_site']['fee']==[0,70,0] and scope['actual_native_exit']==1 and scope['actual_full_aggregate_hold_preserved'] and not scope['actual_complete'] and not scope['actual_full_completed_cpu_scene_pass'] and scope['actual_checks']==1140 and scope['actual_passed']==1139 and scope['actual_paid_ticks_exact']==209 and not scope['public']
assert a['actual_independent_artifact_pass'] and a['actual_only_changed_gdc']=='frontier_compact_satellite_match.gdc' and a['actual_other_raw_entries_exact']==1756 and a['actual_uid_count']==847 and a['actual_raw_scenes_exact']==46 and a['actual_notice_bytes_exact']==22 and a['actual_strict_no_script_errors'] and not a['public']
assert a['prior_pack']==guard['files']['index.pck']=={'bytes':57943244,'sha256':'ffc4b73191bd1a17f3cdf82a21dc7ab96c7a996538aee80e675e43cc14e286f3'} and a['pack']['sha256']==ad['actual_final_pck_sha256'] and a['pack']!=a['prior_pack']
assert set(x.relative_to(Base).as_posix()for x in Base.rglob('*')if x.is_file())==set(old['files'])
files={k:(Base/k).read_bytes()for k in old['files']};assert {k:R(v)for k,v in files.items()}==old['files']
raw=Native.read_bytes();assert R(raw)=={k:a['actual_reference_outer'][k]for k in ('bytes','sha256')}
with zipfile.ZipFile(io.BytesIO(raw))as z:
 assert z.testzip()is None and len(z.namelist())==len(set(z.namelist())) and set(z.namelist())=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
 ref=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip');packaudit=z.read('pack-audit.json')
assert H(ref)==a['actual_reference_audit_sha256'] and R(inner)==a['actual_inner'] and H(packaudit)==a['actual_pack_audit_sha256']
r=json.loads(ref);assert r['pack']==a['pack'] and not r['publish'] and not r['release_ready']
with zipfile.ZipFile(io.BytesIO(inner))as z:
 assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))==60;site={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in site.items()}==r['files'] and R(site['index.pck'])==a['pack']
for k,v in files.items():
 if k in site and k not in {'index.pck','index.html'}:assert v==site[k],k
# Three actual public-safe source art archives only. No game packet members copied.
archives={}
for label,ar in origins['artifact_sources'].items():
 data=(A/(label+'.zip')).read_bytes();assert R(data)=={k:ar[k]for k in ('bytes','sha256')};z=zipfile.ZipFile(io.BytesIO(data));assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()));archives[label]=z
for k,q in origins['actual_sources'].items():
 assert old['files'].get(k)==q['old'] and guard['files'][k]==q['row']
 kind=q['kind']
 if kind=='pending-final-official-pck':
  files[k]=site['index.pck'];continue
 if kind=='repository-blob':
  b=(Repo/q['path']).read_bytes();assert G(b)==q['git_blob']
 elif kind=='overlay':b=(D/q['path']).read_bytes()
 elif kind=='generated-role':b=(Roles/q['member']).read_bytes()
 elif kind in ('artifact-member','artifact-member-by-basename'):
  z=archives[q['artifact']];n=[x for x in z.namelist() if x==q['member'] or kind=='artifact-member-by-basename' and Path(x).name==q['member']];assert len(n)==1,(k,n);b=z.read(n[0])
 else:raise AssertionError(kind)
 assert R(b)==q['row'],k
 files[k]=b
assert {k:R(v)for k,v in files.items() if k!='index.pck'}=={k:v for k,v in guard['files'].items()if k!='index.pck'}
# Final current official shell must differ solely by exact new PCK byte count;
# preserve original import map/UI/launcher and all relative noargs engine paths.
html=files['index.html'].decode();i=html.index('\n<link rel="stylesheet" href="runtime/battle-console.css">');j=html.index('</head>',i);head=html[i:j];body='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>\n'
assert html.count(head)==html.count(body)==1
shell=html.replace(head,'',1).replace(body,'',1);finalshell=site['index-regional-royal.html'].decode();assert shell.count(str(a['prior_pack']['bytes']))==1 and shell.replace(str(a['prior_pack']['bytes']),str(a['pack']['bytes']))==finalshell and '"args":[]' in finalshell and '"persistentPaths":[]'in finalshell
files['index.html']=finalshell.replace('</head>',head+'</head>').replace('<script src="index.js"></script>',body+'<script src="index.js"></script>').encode()
cfg=files['vc-static-config.js'];assert cfg.count(a['prior_pack']['sha256'].encode())==1;files['vc-static-config.js']=cfg.replace(a['prior_pack']['sha256'].encode(),a['pack']['sha256'].encode())
final=dict(guard);final['files']={k:R(v)for k,v in files.items()};final['payload_bytes']=sum(r['bytes']for r in final['files'].values());final.update(schema='vc-final-private-actual-narrow-subtype-integrated-706-static/1',actual_route_subtype_donor_pending=False,actual_native_subtype_pck_sha256=a['pack']['sha256'],actual_narrow_native_independent_pin_sha256=H(Pin.read_bytes()),actual_native_paid_route_audit_sha256=H(NativeAudit.read_bytes()),actual_integrated_browser_pending=True)
assert len(final['files'])==706 and {k for k in guard['files']if guard['files'][k]!=final['files'][k]}=={'index.pck','index.html','vc-static-config.js'}
final_bytes=(json.dumps(final,sort_keys=True,indent=2)+'\n').encode();assert H(final_bytes)==ad['actual_expected_final_manifest_sha256']
Out.mkdir(parents=True)
for k,b in files.items():p=Out/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
assert {p.relative_to(Out).as_posix():R(p.read_bytes())for p in Out.rglob('*')if p.is_file()}==final['files']
(Out.parent/'actual-integrated-706-final-manifest.json').write_bytes(final_bytes)
receipt={'schema':'vc-actual-hosted-integrated-706-final-native-static-materialization/1','actual_all_706_exact':True,'actual_final_pck':a['pack'],'actual_prior_guarded_manifest_sha256':origins['guarded_706_manifest_sha256'],'actual_final_manifest_sha256':H(final_bytes),'actual_only_native_and_shell_changes':['index.pck','index.html','vc-static-config.js'],'actual_prior_703_other_files_exact':True,'actual_native_route_scope_audit_sha256':H(NativeAudit.read_bytes()),'actual_browser_pending':True,'public':False}
(Out.parent/'actual-integrated-706-materialization-receipt.json').write_bytes((json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode());print(receipt)
