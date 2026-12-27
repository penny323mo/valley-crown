from pathlib import Path
import subprocess,zipfile,io,json,hashlib,sys
P=Path(sys.argv[1]);O=Path(sys.argv[2]);expected=sys.argv[3];H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
raw=P.read_bytes();assert H(raw)==expected
p=json.loads(raw);assert p['schema']=='vc-private-current-native-cpu-outpost-cache-cold-union-official-actual/1' and p['actual_native_compiled'] and not p['actual_browser'] and not p['public']
assert set(p['actual_expected_changed_gdc'])=={'frontier_spacious_civic_atlas.gdc','frontier_v22_current_terrain_authority.gdc','frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v26_current_outpost_stock_presentation.gdc','frontier_v15_civic_crossroads_product_landscape_view.gdc'}
def gh(path):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path])
a=json.loads(gh(f"actions/artifacts/{p['actual_artifact']}"));j=json.loads(gh(f"actions/jobs/{p['actual_job']}"));r=json.loads(gh(f"actions/runs/{p['actual_run']}"))
assert a['id']==p['actual_artifact'] and not a['expired'] and a['workflow_run']['id']==p['actual_run'] and a['workflow_run']['head_sha']==p['actual_commit'] and r['head_sha']==p['actual_commit'] and r['conclusion']=='success' and j['run_id']==p['actual_run'] and j['conclusion']=='success'
b=gh(f"actions/artifacts/{p['actual_artifact']}/zip");assert row(b)==p['outer'] and a['digest']=='sha256:'+H(b)
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 ca=z.read('cache-application.json');pa=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert row(ca)==p['cache_application'] and row(pa)==p['pack_audit'] and row(ra)==p['reference_audit'] and row(inner)==p['inner']
ref=json.loads(ra);audit=json.loads(pa)
assert all(ref[k]==v for k,v in audit.items()) and ref['entry_count']==1761 and ref['uid_count']==849 and ref['scene_count']==46 and ref['all_prior_46_scene_raw_exact'] and ref['all_22_notice_bytes_unchanged'] and ref['exact_other_old_entries']==1756 and set(ref['changed_old_non_scene'])==set(p['actual_expected_changed_gdc']) and ref['actual_native_direct_cpu_backing_4p_scope_qualified'] and ref['actual_native_direct_cpu_paid_scope_sha256']=='8bd6d4c623210caa8c8bfd71d8428f8b717f77a1b38745f2a025388fe74da591' and ref['actual_native_direct_cpu_apron_scope_sha256']=='1880df0cb08f34cf7b19cce7aadf84409327dd24245bc66bb08751d6ccdb86aa' and ref['source_manifest_sha256']=='cbc55d7a1cf023432bc121b120aef5cfb7bbebbc592729a8b3946cbd3c63c64b' and ref['actual_outpost_native_local_array_cache_scope_qualified'] and ref['actual_outpost_native_array_cache_independent_scope_sha256']=='b873c500b5e4eb0b2eafdf260c522b787273e40215da816340267fee7c019c06' and ref['actual_prior_cold_gate_1757_other_rows_exact'] and ref['actual_prior_cpu_backing_1758_other_rows_exact'] and ref['actual_cold_gate_compiled_new_seeded_replay'] and not ref['publish'] and not ref['release_ready']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60 and set(z.namelist())==set(ref['files'])
 for n in z.namelist():assert row(z.read(n))==ref['files'][n],n
 pck=z.read('index.pck');assert row(pck)==p['pack']==ref['pack']
O.mkdir(parents=True,exist_ok=False)
(O/'index.pck').write_bytes(pck);(O/'reference-audit.json').write_bytes(ra);(O/'actual-official-independent-pin.json').write_bytes(raw)
for n,v in [('artifact-meta.json',a),('job-meta.json',j),('run-meta.json',r)]:(O/n).write_bytes((json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
print("EXACT ACTUAL PRIVATE NATIVE PRODUCER CPU BACKING PACK",p['pack'])
