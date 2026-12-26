from pathlib import Path
import json,hashlib,subprocess,zipfile,io,sys
D=Path(__file__).resolve().parent;O=Path(sys.argv[1]);O.mkdir(exist_ok=True);H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes());gh=lambda path:subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path])
selected=['frontier_v24_external_battle_draw_budget.gdc','frontier_team_view.gdc','frontier_v15_civic_crossroads_product_landscape_view.gdc','frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v23_crossroads_entry_title_bridge.gdc','frontier_v23_crossroads_title_bridge.gdc','frontier_realm_save_slot.gdc','frontier_team_match.gdc','frontier_compact_satellite_match.gdc','frontier_compact_satellite_match.gd.remap','frontier_v21_crossroads_webgpu_bridge.gd.remap','.godot/uid_cache.bin']
rows={}
for arm in ('new',):
 p=J(D/(arm+'-actual-pin.json'));assert p['actualPrivateOfficialReferenceOnly'] and not p['publish'] and not p['releaseReady'] and p['entryCount']==1757 and p['uidCount']==847
 a=json.loads(gh(f"actions/artifacts/{p['artifactId']}"));r=json.loads(gh(f"actions/runs/{p['runId']}"));j=json.loads(gh(f"actions/jobs/{p['jobId']}"));assert a['name']==p['artifactName']and a['workflow_run']['id']==r['id']==j['run_id']==p['runId']and a['workflow_run']['head_sha']==r['head_sha']==p['activation']and j['id']==p['jobId']and j['status']=='completed'and j['conclusion']=='success'and not a['expired']
 b=gh(f"actions/artifacts/{p['artifactId']}/zip");assert R(b)=={'bytes':p['outerBytes'],'sha256':p['outerSha256']}and a['digest']=='sha256:'+H(b)
 with zipfile.ZipFile(io.BytesIO(b))as z:
  assert z.testzip()is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'];pa=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');ca=z.read('cache-application.json');inner=z.read('reference/reference.zip')
 assert H(pa)==p['packAuditSha256']and H(ra)==p['referenceAuditSha256']and H(ca)==p['cacheAuditSha256']and R(inner)=={'bytes':p['innerBytes'],'sha256':p['innerSha256']}
 q=json.loads(pa);ref=json.loads(ra);assert q['entry_count']==1757 and q['uid_count']==847 and q['pack']==ref['pack']=={'bytes':p['pckBytes'],'sha256':p['pckSha256']}and not ref['publish'];rows[arm+'_packed']={k:q['entries'][k]for k in selected}
 with zipfile.ZipFile(io.BytesIO(inner))as z:
  assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))==60 and set(z.namelist())==set(ref['files'])
  for k in z.namelist():v=z.read(k);assert R(v)==ref['files'][k]
  (O/(arm+'.pck')).write_bytes(z.read('index.pck'))
 (O/(arm+'-artifact-meta.json')).write_text(json.dumps(a,sort_keys=True)+'\n');(O/(arm+'-job-meta.json')).write_text(json.dumps(j,sort_keys=True)+'\n')
(O/'actual-packed-input-pins.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
