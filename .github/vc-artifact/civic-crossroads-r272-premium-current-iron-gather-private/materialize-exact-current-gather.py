"""Private actual PCK + exact latest current static materialization; no model/engine execution."""
from pathlib import Path
import sys,json,hashlib,zipfile,io,shutil
D=Path(__file__).resolve().parent; B,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda f:json.loads(f.read_bytes())
assert not O.exists()
old=J(D/'prior-base-manifest.json');new=J(D/'prospective-package-manifest.json');d=J(D/'exact-overlay-delta.json');a=J(D/'actual-price-logistics-official-pin.json')
assert H((D/'prior-base-manifest.json').read_bytes())==d['prior_manifest_sha256']=='cfd8bf5d442246a7dcb4247cb4d83c6549253a264ebdd2e7d1ff63cfcf46346d' and H((D/'prospective-package-manifest.json').read_bytes())==d['candidate_manifest_sha256']=='6c98311df70cae8c6713baf716edf822deb8b81c2ec46c1cb3a000ac421c2a39'
assert H((D/'actual-price-logistics-official-pin.json').read_bytes())==d['actual_telemetry_official_pin_sha256']=='ae36bfc784873536e35e2929a8177e3bd00e6c5880b9af16dcc6d81b5cad96e0' and a['actual_independent_artifact_pass'] and a['actual_uid_count']==847 and a['actual_other_raw_entries_exact']==1756 and a['actual_only_changed_gdc']=='frontier_v21_crossroads_webgpu_bridge.gdc' and a['actual_283_exits_zero'] and not a['actual_browser_qualified'] and not a['public']
assert a['pack']['sha256']==new['actual_native_telemetry_pck_sha256']==d['actual_telemetry_pck_sha256']=='b902f84a94ca1f6993ca6db53955fad9351784a388a986720e670b9948661286' and old['file_count']==683 and new['file_count']==684 and not old['public'] and not new['public']
assert set(x.relative_to(B).as_posix()for x in B.rglob('*')if x.is_file())==set(old['files'])
files={k:(B/k).read_bytes()for k in old['files']};assert {k:R(v)for k,v in files.items()}==old['files']
raw=Z.read_bytes();assert R(raw)=={k:a['actual_reference_outer'][k]for k in ('bytes','sha256')}
with zipfile.ZipFile(io.BytesIO(raw))as z:
 assert z.testzip()is None and set(z.namelist())=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
 ref=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(ref)==a['actual_reference_audit_sha256'] and R(inner)==a['actual_inner'];r=json.loads(ref);assert r['pack']==a['pack'] and not r['publish'] and not r['release_ready']
with zipfile.ZipFile(io.BytesIO(inner))as z:
 assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))==60;site={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in site.items()}==r['files'] and R(site['index.pck'])==a['pack']
for k,v in files.items():
 if k in site and k not in {'index.pck','index.html'}:assert v==site[k],k
html=files['index.html'].decode();i=html.index('\n<link rel="stylesheet" href="runtime/battle-console.css">');j=html.index('</head>',i);head=html[i:j];body='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>\n'
assert html.count(head)==html.count(body)==1
old_shell=html.replace(head,'',1).replace(body,'',1);new_shell=site['index-regional-royal.html'].decode()
assert old_shell.count(str(len(files['index.pck'])))==1 and old_shell.replace(str(len(files['index.pck'])),str(a['pack']['bytes']))==new_shell and '"args":[]' in new_shell and '"persistentPaths":[]'in new_shell
derived=new_shell.replace('</head>',head+'</head>').replace('<script src="index.js"></script>',body+'<script src="index.js"></script>').encode()
assert derived==(D/'overlay/index.html').read_bytes()
assert len(d['rows'])==14
for k,q in d['rows'].items():
 assert q['old']==old['files'].get(k) and q['new']==new['files'][k] and q['old']!=q['new']
 v=site['index.pck'] if k=='index.pck' else (D/'overlay'/k).read_bytes();assert R(v)==q['new'];files[k]=v
assert {k:R(v)for k,v in files.items()}==new['files'] and len(files)==684
assert b'premiumCurrent:true' in files['vc-launch.js'] and b'logisticsProbe:cfg.logisticsProbe===true' in files['vc-launch.js'] and b'"logisticsProbe":true' in files['vc-static-config.js'] and b'display_cost' in files['runtime/verified-command-portraits.mjs']
O.mkdir(parents=True)
for k,v in files.items():p=O/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
# Exact immutable local prospective manifest is now verified against actual
# transferred runtime and actual telemetry pack. Keep browser status pending.
shutil.copyfile(D/'prospective-package-manifest.json',O.parent/'actual-gather-static-manifest.json')
receipt={'schema':'vc-r272-gather-hosted-exact-static-materialization/1','all_exact_source_bytes':True,'actual_telemetry_official_pck':a['pack'],'actual_actual_telemetry_official_pin_sha256':H((D/'actual-price-logistics-official-pin.json').read_bytes()),'actual_manifest_sha256':d['candidate_manifest_sha256'],'prior_base_manifest_sha256':d['prior_manifest_sha256'],'changed_rows':len(d['rows']),'file_count':len(files),'public':False,'browser_pending':True}
(O.parent/'actual-gather-static-build-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(receipt)
