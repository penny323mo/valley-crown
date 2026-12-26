"""Private browser-only retry: bind exact actual already-audited R166d native+PBR, no engine rerun."""
from pathlib import Path
import hashlib,json,io,sys,zipfile,struct
D=Path(__file__).resolve().parent
root,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
p=J(D/'exact-prior-input-pins.json');meta=J(root/'artifact-meta.json');run=J(root/'run-meta.json');job=J(root/'job-meta.json')
assert meta['id']==p['artifact_id'] and meta['name']==p['artifact_name'] and not meta['expired']
assert meta['workflow_run']['id']==run['id']==job['run_id']==p['run_id'] and job['id']==p['job_id']
assert meta['workflow_run']['head_sha']==run['head_sha']==p['head_sha'] and run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='failure'
assert any(x['number']==4 and x['conclusion']=='failure' for x in job['steps']) and any(x['number']==5 and x['conclusion']=='success' for x in job['steps'])
raw=(root/'prior.zip').read_bytes();assert len(raw)==meta['size_in_bytes']==p['artifact_bytes'] and H(raw)==p['artifact_sha256']==meta['digest'][7:]
out.mkdir(exist_ok=False)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for n,row in p['selected_members'].items():
  b=z.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256']
  f=out/Path(n).relative_to('actual');f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 old=json.loads(z.read('actual/browser/matrix.json'))
 assert len(old['results'])==3 and all(x['status']=='HOLD' and x['error']==p['prior_native_pass_browser_hold'] for x in old['results'])
assert (out/'actual.exit').read_text().strip()=='0'
r=J(out/'receipt.json');s=J(out/'scene.json');a=J(out/'actual-world-audit.json');t=J(out/'terrain/terrain-pbr.json')
assert not r['failures'] and r['captures'][1]['label']=='world' and r['captures'][1]['sha256']==H((out/'world.png').read_bytes())
assert s['scene_sha256']==a['actual_glb_sha256']==p['native_glb_sha']==H((out/'scene.glb').read_bytes())
assert H((out/'scene.json').read_bytes())==a['source_manifest_sha256']==p['native_scene_manifest_sha']
assert H((out/'terrain/terrain-pbr.json').read_bytes())==p['terrain_pbr_sha']
assert s['actual_model_sha']==p['actual_model_sha'] and s['tick']==10 and s['camera']['size']==29 and s['viewport']==[844,390] and a['source_triangles_exact']==p['actual_source_triangles']==99265
assert a['actual_current_woodland_stock_ids']==[1,4,6,7,8] and t['exact_source_current_authority_sha256']==s['current_sight_sha'] and t['exact_no_road_exterior'] and t['exact_unknown_neutral']
assert (t['current_pixels'],t['noncurrent_pixels'])==(385152,663424)
(root/'prior.zip').unlink() # only ephemeral CI scratch of exact prior artifact; authentic hosted remains unchanged
print(json.dumps({'scope':'actual immutable prior native+terrain PASS; browser-only retry after previous launch API failure','source_artifact_id':p['artifact_id'],'source_artifact_sha':p['artifact_sha256'],'source_run_id':p['run_id'],'source_job_id':p['job_id'],'source_head':p['head_sha'],'source_glb_sha':p['native_glb_sha'],'source_manifest_sha':p['native_scene_manifest_sha'],'terrain_pbr_sha':p['terrain_pbr_sha'],'source_actual_model_sha':p['actual_model_sha'],'source_actual_triangles':p['actual_source_triangles'],'actual_native_png_sha':r['captures'][1]['sha256'],'prior_browser_hold':p['prior_native_pass_browser_hold'],'no_native_rerun':True,'publish':False,'selected_member_hashes':p['selected_members']},indent=2))
