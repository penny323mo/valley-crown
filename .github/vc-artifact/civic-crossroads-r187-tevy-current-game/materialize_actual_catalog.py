"""Fail-closed exact actual private asset input binder. No guessed manifest.
Called only after independently reviewed successful actual role+static exports.
All external artifact fetches read-only, official ephemeral runner."""
from pathlib import Path
import hashlib,json,zipfile,sys
D=Path(__file__).resolve().parent
assert len(sys.argv)==3
root,out=map(Path,sys.argv[1:])
J=lambda p:json.loads(p.read_bytes()); H=lambda b:hashlib.sha256(b).hexdigest()
def exact(b,p): return len(b)==p['bytes'] and H(b)==p['sha256']
p=J(D/'actual-catalog-admission.json')
assert p['schema']=='vc-r185-actual-r181-catalog-input-v1' and p['private'] and not p['public_admission'] and p['actual_role_and_static_exports_independently_reviewed']
role=J(D/'actual-role-input-STATIC-HOLD.json');assert H((D/'actual-role-input-STATIC-HOLD.json').read_bytes())==p['actual_role_partial_source_sha256']
assert H((D/'actual-role-catalog-part.json').read_bytes())==role['actual_role_part_sha256'] and H((D/'independent-role-skin-motion-audit.json').read_bytes())==role['independent_motion_audit_sha256']
cat=J(D/'assembled-catalog.json')
assert H((D/'assembled-catalog.json').read_bytes())==p['assembled_catalog_sha256']
assert cat['schema']=='vc-r181-live-assembled-catalog-v1' and cat['actual_role_export_audited'] and cat['no_world_geometry'] and not cat['public_admission']
assert len(cat['roles'])>=6 and len(cat['statics'])>=1
rows=[*cat['roles'],*cat['statics'],*cat['textures'].values()];notices=p['notices']
assert len({r['file'] for r in rows})==len(rows)
assert {r['file'] for r in rows}==set(p['assets'])
for r in cat['roles']+cat['statics']:
 assert r['actual_reusable_audit'] and not r['world_geometry'] and r['source_license_pins']
 assert r['file'].endswith('.glb');assert all(n['file'] in notices and notices[n['file']]['sha256']==n['sha256'] and notices[n['file']]['bytes']==n['bytes'] for n in r['source_license_pins'])
out.mkdir()
zips={}
for a in p['artifacts']:
 k=str(a['id']);meta=J(root/(k+'-meta.json'));run=J(root/(k+'-run.json'));job=J(root/(k+'-job.json'))
 assert meta['id']==a['id'] and meta['name']==a['name'] and meta['digest']=='sha256:'+a['sha256'] and meta['size_in_bytes']==a['bytes'] and not meta['expired']
 assert meta['workflow_run']['id']==run['id']==job['run_id']==a['run'] and job['id']==a['job'] and run['conclusion']==job['conclusion']==a.get('terminal_conclusion','success') and run['status']==job['status']=='completed'
 assert run['head_sha']==meta['workflow_run']['head_sha']==a['activation']
 if a.get('terminal_conclusion','success')!='success':
  assert a['terminal_conclusion']=='failure' and a['partial_individual_assets_only'] and not a['overall_export_pass']
  proof=D/a['independent_partial_admission_file'];assert H(proof.read_bytes())==a['independent_partial_admission_sha256']
  reviewed=J(proof);assert reviewed['schema']=='vc-r184-independent-partial-static-audit/1' and reviewed['overall_job_failed'] and reviewed['archive_crc_pass'] and reviewed['artifact_id']==a['id'] and reviewed['actual_assertion_failures']==[] and not reviewed['full_static_game_admission']
  for f,v in p['assets'].items():
   if v.get('artifact_id')==a['id']:assert any(q['archive_member']==v['member'] and q['sha256']==v['sha256'] and q['bytes']==v['bytes'] and q['actual_reusable_audit'] and not q['requires_material_port'] for q in reviewed['rows']),f
 if 'independent_static_admission_file' in a:
  proof=D/a['independent_static_admission_file'];assert H(proof.read_bytes())==a['independent_static_admission_sha256']
  reviewed=J(proof);assert reviewed['schema']=='vc-r184b-independent-reusable-static-geometry-audit/1' and reviewed['overall_job_success'] and reviewed['archive_crc_pass'] and reviewed['artifact_id']==a['id'] and reviewed['actual_assertion_failures']==[] and not reviewed['full_static_game_admission']
  for f,v in p['assets'].items():
   if v.get('artifact_id')==a['id']:assert any(q['archive_member']==v['member'] and q['sha256']==v['sha256'] and q['bytes']==v['bytes'] and q['actual_reusable_audit'] and not q['requires_material_port'] for q in reviewed['rows']),f
 raw=(root/(k+'.zip')).read_bytes();assert exact(raw,a)
 import io
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for f,r in a['actual_receipt_members'].items():assert exact(z.read(f),r),f
 zips[k]=z
for r in rows:
 f=r['file'];q=Path(f);assert not q.is_absolute() and '..' not in q.parts
 a=p['assets'][f];assert a['sha256']==r['sha256'] and a['bytes']==r['bytes']
 if 'artifact_id' in a:b=zips[str(a['artifact_id'])].read(a['member'])
 else:
  assert a['source_blob'];b=(root/(a['source_blob']+'.blob')).read_bytes();assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==a['source_blob']
 assert exact(b,r),f
 dst=out/q;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
for f,a in notices.items():
 q=Path(f);assert not q.is_absolute() and '..' not in q.parts and f.startswith('licenses/')
 if 'artifact_id' in a:b=zips[str(a['artifact_id'])].read(a['member'])
 else:
  b=(root/(a['source_blob']+'.blob')).read_bytes();assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==a['source_blob']
 assert exact(b,a),f
 dst=out/q;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
(out/'assembled-catalog.json').write_bytes((D/'assembled-catalog.json').read_bytes())
(out/'verified-assets.json').write_text(json.dumps({'schema':'vc-r185-actual-assets-materialized-v1','catalog_sha256':p['assembled_catalog_sha256'],'files':{r['file']:{'sha256':r['sha256'],'bytes':r['bytes']} for r in rows},'notices':{f:{'sha256':a['sha256'],'bytes':a['bytes']} for f,a in notices.items()},'public':False},sort_keys=True,indent=2)+'\n')
