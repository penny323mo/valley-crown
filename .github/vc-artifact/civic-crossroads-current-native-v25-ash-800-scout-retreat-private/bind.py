# Exact private v25 + current Ash renderer binder. Does not run or publish.
from pathlib import Path
import json,sys,hashlib,zipfile,io,shutil
P,Old,V3,New,Detached,Ash,Proof,Outer,Meta,Job,Pin,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes());dump=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
paths=lambda d:{x.relative_to(d).as_posix()for x in d.rglob('*')if x.is_file()}
def exact(p,h):
 b=p.read_bytes();assert H(b)==h,(p,H(b),h);return b
prior=json.loads(exact(Old,'aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796'));assert prior['file_count']==727 and not prior['public'] and not prior['publish']
oldpack={'bytes':57950076,'sha256':'0c770e83a76771b2a86d6c932cc982b9468904ccf11fc5eb14a6bad5f056b910'}
assert prior['files']['index.pck']==oldpack and paths(P)==set(prior['files'])
for k,v in prior['files'].items():assert R((P/k).read_bytes())==v,k
pin=json.loads(exact(Pin,'0443c15b791b2c720d159e843fb655d721aa80fe9e291e6970e3547083dd5bf3'))
meta=J(Meta);job=J(Job);b=Outer.read_bytes()
assert pin['actual_independent_artifact_pass'] and pin['actual_ash_current_scope'] and pin['actual_merged_native_count_stage_ash_scope'] and pin['actual_285_exits_zero'] and pin['actual_strict_no_script_errors'] and not pin['public'] and not pin['actual_browser_qualified']
assert pin['prior_pack']==oldpack and R(b)==pin['actual_reference_outer'] and meta['size_in_bytes']==len(b) and meta['digest']=='sha256:'+H(b) and not meta['expired'] and meta['id']==pin['actual_reference_artifact'] and meta['workflow_run']['id']==job['run_id']==pin['actual_reference_run_id'] and job['id']==pin['actual_reference_job_id'] and job['conclusion']=='success' and job['status']=='completed' and meta['workflow_run']['head_sha']==pin['actual_reference_source_commit']
def zp(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
with zp(b)as z:
 assert set(z.namelist())=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
 a=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(a)==pin['actual_pack_audit_sha256'] and H(ra)==pin['actual_reference_audit_sha256'] and R(inner)==pin['actual_inner']
pa=json.loads(a);r=json.loads(ra)
assert pa['entry_count']==1759 and pa['uid_count']==848 and pa['scene_count']==46 and pa['exact_other_old_entries']==1755 and pa['old_uid_exact_plus1'] and pa['old_uid_raw_records_exact'] and pa['all_prior_46_scene_raw_exact'] and pa['all_22_notice_bytes_unchanged'] and not pa['publish'] and not r['publish'] and not r['release_ready'] and r['actual_ash_current_scope']
assert set(pa['added_entries'])==set(pin['actual_added_raw']) and set(pa['changed_old_non_scene'])==set(pin['actual_changed_old']) and pa['pack']==r['pack']==pin['pack'] and pa['prior_pack']==oldpack
with zp(inner)as z:
 assert len(z.namelist())==60 and set(z.namelist())==set(r['files']);site={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in site.items()}==r['files'] and R(site['index.pck'])==pin['pack']
for k in (set(prior['files'])&set(site))-{'index.pck','index.html'}:assert R(site[k])==prior['files'][k],k
v3={'runtime/current-construction-progress-geometry.mjs':'538ec5fcda4432cada9ddef818d8f3cff20c7eb36f1673017df61a63e7e05e14','runtime/current-native-construction-source-art.mjs':'0d2b789db61d4496879ac7ea31cb5a9ff381baa559dee2eba936f8e544cb3d38'}
base={'runtime/dynamic-battle-scene.mjs':'ce34136af0dc6b58abfefc3c8d81df4e01e9b425c103650a5fd5c590cb6a0ac5','runtime/hosted-integrate.mjs':'b966028eeaa8265ca2db29f8a6666dd4d48dc9e98daf1f7c93ca9ff300e1ea13','vc-launch.js':'482b80b4c4c2e7905fc0ea7608a4c9d624a183be2b466084cc99c10817e36a45'}
for k,h in base.items():exact(V3/k,h)
new={'runtime/actual-live-ash-pilot.mjs':'eb66c821a68df2b0d685f5502af3ef626b4f5a3136f3fb0cab703e007b6bc13f','runtime/dynamic-battle-scene.mjs':'4137170da84903584a6e3c7c0fc389f881f86488e98a210071af39fb22c0327b','runtime/hosted-integrate.mjs':'62aff6176f5fb6b9b4a82279fb1337607aa1fbb8d5ddd97d0248eee81206edbc','vc-launch.js':'e1ce9469b0f9606c8c9703a90e859295d005a73a180f49e022d7ba19cbc26ee0'}
assert paths(New)==set(new)
delta={k:exact(V3/k,h)for k,h in v3.items()};delta.update({k:exact(New/k,h)for k,h in new.items()})
dets={'actual-ash-completed-loader.mjs':'36a289699ad5e94f3521696c0110362a9af1f3b26081d9a47d54d7197a6ca2c8','ash-current-settlement-authority.mjs':'2aebfbb5825ebcc7eb42c19f85a4bff3602deedf7fa43451cd8c1c03c97b7403','ash-native-standard-port.mjs':'6ad36b998668956ef541215808b283cef7d8bb527c3c7545885b30134c764d25','ash-native-known-shader-port.mjs':'5891eca0f497ebffdf0ad12c4b176fb4aad2e6631318f1eaf2f0f5a5ca6485c3','ash-native-additional-port.mjs':'d68709ce5017c97b827feef68038564663a26d563b65cce2773e9a032a16eae6'}
delta.update({'runtime/'+k:exact(Detached/k,h)for k,h in dets.items()})
catalog='actual-ash-source-catalog.json';cbytes=exact(Ash/catalog,'4e2e917dc4a26ea3270daa358e2e9e7488884922c49795c21eef8cc94ec00faa');cat=json.loads(cbytes)
assert len(cat['files'])==42 and len(cat['notices'])==22 and not cat['public'] and not cat['playable'] and cat['actual_native_source_qualified'] and not cat['actual_webgpu_material_qualified']
assert paths(Ash/'assets')==set(cat['files']) and paths(Ash/'notices')==set(cat['notices'])
asset={}
for k,v in cat['files'].items():
 assert Path(k).name==k and v['file']==k
 q=(Ash/'assets'/k).read_bytes();assert R(q)=={x:v[x]for x in ('bytes','sha256')};asset['ash/'+k]=q
for k,v in cat['notices'].items():
 assert Path(k).name==k and v['file']==k
 q=(Ash/'notices'/k).read_bytes();assert R(q)=={x:v[x]for x in ('bytes','sha256')}
 assert any(q==u for n,u in site.items() if r['files'][n]==R(q)),k
 asset['ash/notices/'+k]=q
asset['ash/'+catalog]=cbytes
proof=exact(Proof,'de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89');dp=json.loads(proof)
assert dp['actual_same_source_webgpu_baseline_and_daylight'] and dp['private'] and not dp['public'] and not dp['playable']
asset['ash/ACTUAL-DETACHED-DAYLIGHT-PROOF.json']=proof
assert len(asset)==66
delta.update({'assets/'+k:v for k,v in asset.items()})
delta['index.pck']=site['index.pck']
html=(P/'index.html').read_bytes().decode('utf-8');i=html.index('\n<link rel="stylesheet" href="runtime/battle-console.css">');j=html.index('</head>',i);head=html[i:j];body='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>\n'
def one(s,x,y):assert s.count(x)==1,x;return s.replace(x,y,1)
shell=one(one(html,head,''),body,'');final=site['index-regional-royal.html'].decode('utf-8')
assert one(shell,str(oldpack['bytes']),str(pin['pack']['bytes']))==final
delta['index.html']=one(one(final,'</head>',head+'</head>'),'<script src="index.js"></script>',body+'<script src="index.js"></script>').encode()
v=J(P/'assets/verified-assets.json');assert not v['public'] and not(set(asset)&set(v['files']))
v['files'].update({k:R(x)for k,x in asset.items()});v.update(actual_ash_native_current_authority_qualified=True,actual_ash_detached_webgpu_daylight_qualified=True,actual_ash_live_browser_pending=True,actual_ash_source_catalog_sha256=H(cbytes),actual_ash_detached_daylight_proof_sha256=H(proof))
delta['assets/verified-assets.json']=dump(v)
s=exact(P/'vc-static-config.js','f32d78beccc46dc5fce3b6138d0e2a989faafc5f3fa9aae2395b8f73319a3ccd').decode('utf-8');lead='(()=>{const q=';end=s.index(';for(const p of Object.values(q.assets))');c=json.loads(s[len(lead):end])
assert c['namespace']=='vc-three-v1' and c['backend']=='webgpu' and not c['public'] and c['pck_sha256']==oldpack['sha256'] and c['private_actual_native_construction_source_art_opt_in'] and not c['private_actual_native_construction_stage_opt_in']
assert not(set(asset)&set(c['assets']))
c.update(pck_sha256=pin['pack']['sha256'],private_actual_ash_live_opt_in=True,private_actual_native_construction_progress_art_opt_in=False)
c['assets'].update({k:R(v)for k,v in asset.items()});c['assets']['verified-assets.json']=R(delta['assets/verified-assets.json'])
delta['vc-static-config.js']=(lead+json.dumps(c,separators=(',',':'),ensure_ascii=False)+s[end:]).encode()
files=dict(prior['files']);files.update({k:R(v)for k,v in delta.items()})
assert len(files)==800 and len(set(files)-set(prior['files']))==73 and len(set(prior['files'])&set(delta))==8
m=dict(prior);m.update(schema='vc-private-v25-four-role-ash-live-800-static/1',file_count=800,payload_bytes=sum(x['bytes']for x in files.values()),files=files,actual_current_live_native_pck_sha256=pin['pack']['sha256'],actual_current_live_native_official_pack=pin['pack'],actual_current_live_native_independent_pin_sha256=H(Pin.read_bytes()),actual_ash_current_scope=True,actual_ash_detached_daylight_proof_sha256=H(proof),actual_ash_source_catalog_sha256=H(cbytes),actual_ash_live_browser_pending=True,actual_native_construction_progress_art_opt_in=False,actual_current_live_scope='4P private source candidate only',actual_merged_integrated_browser_pending=True,public=False,publish=False)
Out.mkdir();(Out/'package').mkdir()
for k,v in files.items():
 x=Out/'package'/k;x.parent.mkdir(parents=True,exist_ok=True)
 if k in delta:x.write_bytes(delta[k])
 else:shutil.copyfile(P/k,x)
 assert R(x.read_bytes())==v,k
assert paths(Out/'package')==set(files)
raw=dump(m);(Out/'actual-v25-ash-800-candidate-manifest.json').write_bytes(raw);print(H(raw),len(files),'private; actual live browser pending')
