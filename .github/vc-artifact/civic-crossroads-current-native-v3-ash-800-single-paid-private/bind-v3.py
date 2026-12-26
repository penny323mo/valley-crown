from pathlib import Path
import json,sys,hashlib,zipfile,io,shutil
P,M,Native,Proof,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes());dump=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
old=J(M);assert H(M.read_bytes())=='4ed968dc40cc015e146c7192f249884b539c507e6f226bf40c13d2e57355c1db' and old['file_count']==800 and not old['public'] and not old['publish'] and not old['actual_native_construction_progress_art_opt_in']
pin=J(Native/'independent-pin.json');assert H((Native/'independent-pin.json').read_bytes())=='2adcc2769f7b10417178854c68dd2f93881ef2ecfe4254c25dfdad2aa4f17718' and pin['schema']=='vc-current-actual-merged-count-stage-v3-ash-independent-official-export/1' and pin['actual_independent_artifact_pass'] and pin['actual_v3_work_milestones'] and pin['actual_ash_current_scope'] and pin['actual_other_raw_entries_exact']==1758 and pin['actual_uid_count']==848 and pin['actual_prior_uid_raw_records_exact']==848 and pin['actual_raw_scenes_exact']==46 and pin['actual_notice_bytes_exact']==22 and pin['actual_285_exits_zero'] and not pin['public'] and not pin['actual_browser_qualified'] and pin['actual_changed_old']==['frontier_v21_crossroads_webgpu_bridge.gdc'] and not pin['actual_added_raw']
assert pin['prior_pack']==old['files']['index.pck']=={'bytes':57953416,'sha256':'57c18ac7a89fdcc224d2fdd560c1cce9cab49d3311ebd4b977de49adf65984a7'} and pin['pack']=={'bytes':57954456,'sha256':'0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'}
meta=J(Native/'meta.json');job=J(Native/'job.json');ob=(Native/'outer.zip').read_bytes();assert R(ob)==pin['actual_reference_outer'] and 'sha256:'+H(ob)==meta['digest'] and len(ob)==meta['size_in_bytes'] and meta['id']==pin['actual_reference_artifact']==17929090350 and meta['workflow_run']['id']==job['run_id']==pin['actual_reference_run_id'] and job['id']==pin['actual_reference_job_id'] and job['status']=='completed' and job['conclusion']=='success' and not meta['expired']
def zp(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
with zp(ob) as z:
 assert set(z.namelist())=={'pack-audit.json','cache-application.json','reference/reference.zip','reference/reference-audit.json'}
 a=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(a)==pin['actual_pack_audit_sha256'] and H(ra)==pin['actual_reference_audit_sha256'] and R(inner)==pin['actual_inner']
r=json.loads(ra);q=json.loads(a)
assert q['pack']==r['pack']==pin['pack'] and q['entry_count']==1759 and q['uid_count']==848 and q['scene_count']==46 and q['exact_other_old_entries']==1758 and q['changed_old_non_scene']==pin['actual_changed_old'] and not q['added_entries'] and not q['publish'] and not r['release_ready']
with zp(inner) as z: site={k:z.read(k) for k in z.namelist()}
assert len(site)==60 and {k:R(v)for k,v in site.items()}==r['files'] and R(site['index.pck'])==pin['pack']
# Actual detached V3 progression evidence; no live claim. Both original terminal frozen archives exact.
artifactpins={'four':('76e00a5c49e741c30723d607425c829ced0a477a8cbcb66e029979bb8fa5e286','d15c7f894cfaba70072d66219374dbb1df747064441034f4f35b35b80c2e7a18'),'warehouse':('fa9c584e0ab6dfe5ced5096783f3012abd2e9abf1c7f53bdc505a22a335ca335','431c7a24aa7912e4a00142e2f7e094ffedadebb2ceb423300a04fb3e35df0e50')}
proof={}
for scope,(outer_sha,receipt_sha) in artifactpins.items():
 b=(Proof/(scope+'.zip')).read_bytes();assert H(b)==outer_sha
 with zp(b) as z:
  hits=[k for k in z.namelist() if k.endswith('/final-receipt.json') or k=='final-receipt.json' or k.endswith('/receipt.json') or k=='receipt.json'];hits=[k for k in hits if H(z.read(k))==receipt_sha];assert len(hits)==1
  proof[scope]={'artifact_sha256':outer_sha,'receipt_sha256':receipt_sha}
paths=lambda d:{x.relative_to(d).as_posix()for x in d.rglob('*')if x.is_file()}
assert paths(P)==set(old['files'])
for k,v in old['files'].items():assert R((P/k).read_bytes())==v,k
for k in set(old['files'])&set(site)-{'index.pck','index.html'}:assert R(site[k])==old['files'][k],k
delta={'index.pck':site['index.pck']}
def once(s,x,y):assert s.count(x)==1,x;return s.replace(x,y,1)
html=(P/'index.html').read_text();i=html.index('\n<link rel="stylesheet" href="runtime/battle-console.css">');j=html.index('</head>',i);head=html[i:j];body='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>\n'
shell=once(once(html,head,''),body,'');final=site['index-regional-royal.html'].decode('utf-8')
assert once(shell,str(pin['prior_pack']['bytes']),str(pin['pack']['bytes']))==final
delta['index.html']=once(once(final,'</head>',head+'</head>'),'<script src="index.js"></script>',body+'<script src="index.js"></script>').encode()
v=J(P/'assets/verified-assets.json');assert not v['public']
v.update(actual_native_construction_progress_v3_frozen_gpu_qualified=True,actual_native_construction_progress_v3_native_qualified=True,actual_native_construction_progress_v3_integrated_browser_pending=True,actual_native_construction_progress_v3_frozen_receipts=proof,actual_complete_storehouse_gpu_qualified=False)
delta['assets/verified-assets.json']=dump(v)
s=(P/'vc-static-config.js').read_text();lead='(()=>{const q=';end=s.index(';for(const p of Object.values(q.assets))');c=json.loads(s[len(lead):end]);assert c['namespace']=='vc-three-v1' and c['backend']=='webgpu' and not c['public'] and c['private_actual_ash_live_opt_in'] and c['private_actual_native_construction_source_art_opt_in'] and not c['private_actual_native_construction_progress_art_opt_in'] and c['pck_sha256']==pin['prior_pack']['sha256']
c.update(pck_sha256=pin['pack']['sha256'],private_actual_native_construction_progress_art_opt_in=True);c['assets']['verified-assets.json']=R(delta['assets/verified-assets.json']);delta['vc-static-config.js']=(lead+json.dumps(c,separators=(',',':'),ensure_ascii=False)+s[end:]).encode()
assert len(delta)==4 and set(delta)<=set(old['files'])
files=dict(old['files']);files.update({k:R(b)for k,b in delta.items()})
m=dict(old);m.update(schema='vc-private-actual-native-v3-ash-800-static/1',file_count=800,payload_bytes=sum(x['bytes']for x in files.values()),files=files,actual_prior_v25_800_manifest_sha256=H(M.read_bytes()),actual_v3_native_official_pack=pin['pack'],actual_v3_native_independent_pin_sha256=H((Native/'independent-pin.json').read_bytes()),actual_native_construction_progress_art_opt_in=True,actual_v3_merged_integrated_browser_pending=True,actual_complete_storehouse_gpu_qualified=False,actual_native_v3_frozen_gpu_receipts=proof,public=False,publish=False)
Out.mkdir();(Out/'package').mkdir()
for k,v in files.items():
 f=Out/'package'/k;f.parent.mkdir(parents=True,exist_ok=True)
 if k in delta:f.write_bytes(delta[k])
 else:shutil.copyfile(P/k,f)
 assert R(f.read_bytes())==v,k
assert paths(Out/'package')==set(files);raw=dump(m);(Out/'actual-v3-ash-800-candidate-manifest.json').write_bytes(raw);print(H(raw),len(files),'private; actual integrated V3 browser pending')
