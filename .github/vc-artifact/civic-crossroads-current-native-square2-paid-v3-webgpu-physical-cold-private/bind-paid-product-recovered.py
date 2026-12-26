"""Exact private product binding. Requires terminal official artifact and raw audit pins."""
from pathlib import Path
import hashlib, json, re, sys, zipfile, shutil
base,bm,opening,official,proof,out=map(Path,sys.argv[1:])
R=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
pin=lambda b:dict(bytes=len(b),sha256=H(b))
read=lambda p:p.read_bytes()
q=json.loads(read(proof)); assert q['rescue_job_success'] is True and q['source_failed_only_reference_metadata_run']==52014001025
assert pin(read(official))==q['official_recovery_outer']
with zipfile.ZipFile(official) as z:
 assert z.testzip() is None
 def one(name):
  a=[k for k in z.namelist() if k.rsplit('/',1)[-1]==name];assert len(a)==1,name;return z.read(a[0])
 a=one('reference-audit.json'); inner=one('reference.zip'); b=one('actual-compiled-audit.json')
assert pin(a)==q['reference_audit'] and pin(inner)==q['reference_inner'] and pin(b)==q['compiled_audit']
a=json.loads(a);assert a['source_job']['run']==52014001025 and a['source_job']['conclusion']=='failure' and a['actual_recovery_no_new_export'] and a['entry_count']==1761 and a['exact_other_old_entries']==1760 and a['uid_count']==849 and a['all_prior_46_scene_raw_exact'] and a['all_22_notice_bytes_unchanged'] and a['old_uid_exact_unchanged'] and not a['publish']
assert a['runtime_donor_reconstructed_exact'] and a['independent_generated_cache_restoration_verified_by_all_46_raw_scene_bytes']
b=json.loads(b);assert b['actual_compiled_pending'] is False and b['actual_compiled_semantic_exact_excluding_process_instance_ids'] is True and b['actual_source_old4_semantic_exact_excluding_process_instance_ids'] is True
assert b['compiled2']['receipt_sha256']=='ea160e47697fee17e243c3933d45a7b913d3658fa3f5817d9720d9b34d3295a7' and b['compiled4']['receipt_sha256']=='35f243704446a1e7634baff791a8cda169328c600f40063e9f0e4e9167f3acd1'
with zipfile.ZipFile(__import__('io').BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==60
 assert {k:pin(z.read(k)) for k in z.namelist()}==a['files']
 pck=z.read('index.pck'); assert pin(pck)==a['pack']==q['pack']=={'bytes':57959956,'sha256':'8e4b8d03dd0ef19cd64f627ae5e030a191b5b082adbd4bde2a04762dce6bc74e'}
 assert a['ordinary_primary_args']==[]
assert H(read(bm))=='74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873'
m=json.loads(read(bm)); om=opening/'manifest.json'; assert H(read(om))=='2f8a69e8e9fcfcf6cd3b39bae538d3d0d5d4ad19511119e75c32a59c4fd08ae8'
o=json.loads(read(om)); assert o['file_count']==832
files={}
for k,v in o['files'].items():
 p=(opening/'delta'/k) if k in o['changed'] or k in o['added'] else base/k
 assert pin(read(p))==v,k
 files[k]=p
replacements={'index.pck':pck,'vc-launch.js':read(R/'delta/vc-launch.js'),'vc-static-config.js':read(R/'vc-static-config.SOURCE-TEMPLATE.js').replace(b'0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294',q['pack']['sha256'].encode())}
assert replacements['vc-static-config.js']!=read(R/'vc-static-config.SOURCE-TEMPLATE.js')
# Preserve actual noargs product HTML, adjust only exact PCK size.
old=read(files['index.html']);match=re.findall(rb'"index.pck":([0-9]+)',old);assert len(match)==1 and int(match[0])==o['pck']['bytes']
replacements['index.html']=old.replace(b'"index.pck":'+match[0],b'"index.pck":'+str(len(pck)).encode());assert b'"args":[]' in replacements['index.html']
added={f.relative_to(R/'delta').as_posix():f for f in (R/'delta').rglob('*') if f.is_file() and f.name!='vc-launch.js'}
assert len(added)==5 and not set(added)&set(files)
assert not out.exists();out.mkdir(parents=True)
rows={}
for k in sorted(set(files)|set(added)):
 dst=out/'package'/k;dst.parent.mkdir(parents=True,exist_ok=True)
 if k in replacements: dst.write_bytes(replacements[k])
 else:shutil.copyfile(added[k] if k in added else files[k],dst)
 rows[k]=pin(read(dst))
assert len(rows)==837
m={'schema':'vc-832-square2-paid-native-v3-private-overlay/1','file_count':837,'public':False,'publish':False,'base_manifest':pin(read(om)),'official_proof':q,'pck':pin(pck),'changed':{k:{'before':o['files'][k],'after':rows[k]} for k in replacements},'added':{k:rows[k] for k in added},'files':rows,'payload_bytes':sum(v['bytes'] for v in rows.values()),'native_paid_model_qualified':True,'browser_paid_cold_unqualified':True}
(out/'manifest.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n');print('Private product binder exact',H(read(out/'manifest.json')),len(rows))
