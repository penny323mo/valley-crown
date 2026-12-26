# Actual two-source private package binder. Requires real official candidate evidence.
from pathlib import Path
import json,sys,hashlib,zipfile,io,shutil
P,Old,Overlay,Outer,Meta,Job,Pin,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes());dump=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
prior=J(Old);assert H(Old.read_bytes())=='fecde45e468e47bc70bb48952c7fa2a0bc06bd7584fdfc229867809545d4e32a' and prior['file_count']==724 and not prior['public'] and not prior['publish']
oldpack={'bytes':57945516,'sha256':'8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d'};assert prior['files']['index.pck']==oldpack
# Independent admission must bind exact terminal job+artifact and new compiled reference. No fabricated or source-only pin.
pin=J(Pin);meta=J(Meta);job=J(Job);b=Outer.read_bytes()
assert pin['schema']=='vc-current-actual-two-source-independent-official-export/1' and pin['actual_independent_artifact_pass'] and not pin['public'] and not pin['actual_browser_qualified']
assert pin['actual_merged_native_count_stage_only'] and pin['actual_ash_current_scope'] is False and pin['actual_other_raw_entries_exact']==1755 and pin['actual_uid_count']==847 and pin['actual_raw_scenes_exact']==46 and pin['actual_notice_bytes_exact']==22 and pin['actual_strict_no_script_errors']
assert set(pin['actual_changed_gdc'])=={'frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v15_civic_crossroads_product_landscape_view.gdc'} and pin['prior_pack']==oldpack
assert not meta['expired'] and meta['name']=='civic-crossroads-current-native-count-five-stage-private-official-exact-reference-NOT-PUBLIC' and meta['size_in_bytes']==len(b) and meta['digest']=='sha256:'+H(b) and meta['id']==pin['actual_reference_artifact'] and meta['workflow_run']['id']==job['run_id']==pin['actual_reference_run_id'] and job['id']==pin['actual_reference_job_id'] and job['conclusion']=='success' and job['status']=='completed'
assert pin['actual_reference_outer']==R(b) and meta['workflow_run']['head_sha']==pin['actual_reference_source_commit']
def zp(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
with zp(b)as z:
 assert {'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}==set(z.namelist())
 a=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(a)==pin['actual_pack_audit_sha256'] and H(ra)==pin['actual_reference_audit_sha256'] and R(inner)==pin['actual_inner']
pa=json.loads(a);r=json.loads(ra);assert pa['entry_count']==1757 and pa['uid_count']==847 and pa['scene_count']==46 and pa['exact_other_old_entries']==1755 and pa['old_uid_exact_unchanged'] and pa['old_uid_raw_records_exact'] and pa['all_prior_46_scene_raw_exact'] and pa['all_22_notice_bytes_unchanged'] and not pa['added_entries'] and not pa['publish'] and not r['publish'] and not r['release_ready']
assert set(pa['changed_old_non_scene'])==set(pin['actual_changed_gdc']) and pa['pack']==r['pack']==pin['pack'] and pa['prior_pack']==oldpack
with zp(inner)as z:
 assert len(z.namelist())==60 and set(z.namelist())==set(r['files']);site={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in site.items()}==r['files'] and R(site['index.pck'])==pin['pack']
paths=lambda d:{x.relative_to(d).as_posix()for x in d.rglob('*')if x.is_file()}
assert paths(P)==set(prior['files'])
for k,v in prior['files'].items():assert R((P/k).read_bytes())==v
for k in set(prior['files'])&set(site)-{'index.pck','index.html'}:assert R(site[k])==prior['files'][k],k
expected={'runtime/dynamic-battle-scene.mjs':'e886f489886f8c06499d3bad5846d65aed8f77b98d0576a69c7054f0892ebd45','runtime/hosted-integrate.mjs':'2cea2eb7bd6ea865654199eb29d6ae35f1a7ca61d9285bc68a090093c63b7122','runtime/current-native-construction-source-art.mjs':'17e4759361266a5f190e2f5fe2913bdd167de2c69a4b9c9a410c57562701f422','runtime/native-construction-source-art-contract.mjs':'59b95d0293ea729baef87bd08e23f4f674a5f9fdb67cfd592e0eee7378e1975a','runtime/current-terrain-pbr-r193.mjs':'477069791c0490ce49197bffac811c4d09d750e8a9fc0e09e31ee5ee20c7d588','assets/construction-stage/actual-stage-prototypes-v2.json':'2753c2cc050604490c541916c08ea2d233190e072a63e7f7771bbe4c45417c80','vc-launch.js':'8351b00b4159b040879d46e72f4f2ed26f8aff32bfe3a79074c25dbd53c1b7db'}
assert paths(Overlay)==set(expected);delta={k:(Overlay/k).read_bytes()for k in expected}
assert all(H(delta[k])==v for k,v in expected.items())
delta['index.pck']=site['index.pck']
html=(P/'index.html').read_bytes().decode('utf-8');i=html.index('\n<link rel="stylesheet" href="runtime/battle-console.css">');j=html.index('</head>',i);head=html[i:j];body='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>\n'
def one(s,x,y):assert s.count(x)==1,x;return s.replace(x,y,1)
shell=one(one(html,head,''),body,'');final=site['index-regional-royal.html'].decode('utf-8')
assert one(shell,str(oldpack['bytes']),str(pin['pack']['bytes']))==final
delta['index.html']=one(one(final,'</head>',head+'</head>'),'<script src="index.js"></script>',body+'<script src="index.js"></script>').encode()
asset='construction-stage/actual-stage-prototypes-v2.json';v=J(P/'assets/verified-assets.json');assert asset not in v['files'] and not v['public'];v['files'][asset]=R(delta['assets/'+asset]);v.update(actual_native_construction_source_art_v2_native_qualified=True,actual_native_construction_source_art_v2_frozen_webgpu_qualified=True,actual_native_construction_source_art_v2_integrated_browser_pending=True,actual_native_construction_source_art_v2_prototype_sha256=expected['assets/'+asset]);delta['assets/verified-assets.json']=dump(v)
s=(P/'vc-static-config.js').read_bytes().decode('utf-8');lead='(()=>{const q=';end=s.index(';for(const p of Object.values(q.assets))');c=json.loads(s[len(lead):end]);assert c['namespace']=='vc-three-v1' and c['backend']=='webgpu' and c['public'] is False and c['pck_sha256']==oldpack['sha256'] and c['private_actual_native_construction_stage_opt_in'] is True
c.update(pck_sha256=pin['pack']['sha256'],private_actual_native_construction_stage_opt_in=False,private_actual_native_construction_source_art_opt_in=True)
assert asset not in c['assets'];c['assets'][asset]=v['files'][asset];c['assets']['verified-assets.json']=R(delta['assets/verified-assets.json']);delta['vc-static-config.js']=(lead+json.dumps(c,separators=(',',':'),ensure_ascii=False)+s[end:]).encode()
files=dict(prior['files']);files.update({k:R(v)for k,v in delta.items()});new=set(files)-set(prior['files']);changed=set(prior['files'])&set(delta)
assert new=={'runtime/current-native-construction-source-art.mjs','runtime/native-construction-source-art-contract.mjs','assets/construction-stage/actual-stage-prototypes-v2.json'} and len(files)==727 and len(changed)==8
m=dict(prior);m.update(schema='vc-private-actual-two-source-five-stage-road-flag-727-static/1',file_count=727,payload_bytes=sum(x['bytes']for x in files.values()),files=files,actual_two_source_official_reference_pack=pin['pack'],actual_two_source_native_pck_sha256=pin['pack']['sha256'],actual_two_source_native_close_independent_pin_sha256=H(Pin.read_bytes()),actual_5_role_source_art_v2_native_and_frozen_gpu_qualified=True,actual_merged_integrated_browser_pending=True,actual_ash_current_scope=False,actual_current_2_6_three_browser_pending=True,public=False,publish=False)
Out.mkdir();(Out/'package').mkdir()
for k,v in files.items():
 x=Out/'package'/k;x.parent.mkdir(parents=True,exist_ok=True)
 if k in delta:x.write_bytes(delta[k])
 else:shutil.copyfile(P/k,x)
 assert R(x.read_bytes())==v,k
assert paths(Out/'package')==set(files)
raw=dump(m);(Out/'actual-727-integrated-candidate-manifest.json').write_bytes(raw);print(H(raw),len(files),'private; actual merged browser pending')
