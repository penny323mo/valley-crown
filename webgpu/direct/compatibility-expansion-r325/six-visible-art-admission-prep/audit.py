from pathlib import Path
import json,hashlib,re,sys,difflib,subprocess,tempfile,shutil
B=Path('vc-r321-integrated-private-source');P=B/'project';O=Path('vc-r325-six-visible-art-admission-prep');C=O/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda p,x:p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
S=json.loads((B/'actual-source-files.json').read_text());F=json.loads((B/'actual-full-files.json').read_text());I=json.loads((B/'actual-import-files.json').read_text())
assert sha(B/'actual-import-receipt.json')=='9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20'
# Real recent evidence, not inferred failures: authentic binding succeeded
# AFTER the observed opening raster, at the input witness, and not prior.
rpath=Path('vc-r322-six-local-build-font-worker-browser-proof/receipt.json');r=json.loads(rpath.read_text())
def observation(k):
 n=(r['last_observation'] if k=='last_observation' else r['receipts'][k])['n']
 a=n['r316_native_worker_wool'];keep=n['r142_native_keep'];cap=keep['r306_six_authentic_coping_gate'];court=keep['r296_native_six_masonry_forecourt']
 return {'tick':n['tick'],'native_ms':n['native_observed_ms'],'auth_count':a['actual_web_packed_files_verified'],'worker_ready':a['ready'],'worker_rows':a['actual_current_rows'],'worker_error':a['error'],'cap_ready':cap['actual_current_safe'],'cap_auth':cap['actual_exact_source_authenticated'],'court_ready':court['actual_existing_court_bound'],'dressed_2k':court['actual_dressed_original_2k_diffuse_normal_arm']}
observed={k:observation(k) for k in ['actual_six_native_active','last_observation','actual_current_six_base_after_terrain_hold','actual_six_opening_raster_bracket','stable_worker_select_events','stable_worker_select_actual_native_dispatch_pair']}
assert observed['actual_current_six_base_after_terrain_hold']['tick']==54 and observed['actual_current_six_base_after_terrain_hold']['auth_count']==22 and not observed['actual_current_six_base_after_terrain_hold']['worker_rows']
assert observed['actual_current_six_base_after_terrain_hold']['dressed_2k']==[2048]*3 and not observed['actual_current_six_base_after_terrain_hold']['cap_ready'] and not observed['actual_current_six_base_after_terrain_hold']['court_ready']
assert observed['actual_six_opening_raster_bracket']['tick']==64 and observed['actual_six_opening_raster_bracket']['auth_count']==25 and not observed['actual_six_opening_raster_bracket']['worker_rows'] and observed['actual_six_opening_raster_bracket']['cap_ready']
for k,tick in [('stable_worker_select_events',74),('stable_worker_select_actual_native_dispatch_pair',79)]:
 d=observed[k];assert d['tick']==tick and d['worker_ready'] and [x['id'] for x in d['worker_rows']]==[1,2,4] and d['worker_error']==''
 for x in d['worker_rows']:
  assert x['actual_original_body_triangles']==16816 and x['native_tool_triangles']==264 and x['actual_same_skin_and_animation_object'] and len(x['roles'])==2 and all(y['actual_original_2k_color_normal_rough']==[2048]*3 for y in x['roles'])
# Exact previously packed files; no new import/runtime.
sys.path.insert(0,'vc-r114-main-source-repo/webgpu/direct/compatibility-expansion-r55/native-four-integration')
from inspect_spacing_pck import Pack
pack=Pack(next(Path('/tmp/vc-r321-native-export-artifacts/output').glob('*.pck')))
assert sha(pack.path)==r['pack_sha256']
name='frontier_r316_six_worker_wool.gd';old=(P/name).read_text();new=(C/name).read_text()
oldpins=re.findall(r'"path":"res://([^"]+)","sha":"([0-9a-f]{64})"',old)
pins=re.findall(r'"path":"res://([^"]+)","sha":"([0-9a-f]{64})","bytes":([0-9]+)',new)
assert len(oldpins)==len(pins)==25 and oldpins==[(p,s) for p,s,_ in pins]
batches=[];job=[];total=0
for path,pin,size in pins:
 s=int(size);b=pack.read(path);assert len(b)==s and digest(b)==pin
 if job and (len(job)==12 or total+s>256*1024):
  batches.append({'files':job,'bytes':total});job=[];total=0
 job.append(path);total+=s
 if total>=256*1024 or len(job)==12:
  batches.append({'files':job,'bytes':total});job=[];total=0
if job:batches.append({'files':job,'bytes':total})
assert all(len(j['files'])<=12 and (j['bytes']<=256*1024 or len(j['files'])==1) for j in batches)
assert sum(j['bytes'] for j in batches)==2897001 and sum(len(j['files']) for j in batches)==25
# Exact scope, visibility, model, binding and fallback code are unchanged.
for start,end in [('func _r316_scope','func reset'),('func _r316_authenticated','func tick')]:
 assert old.split(start,1)[1].split(end,1)[0]==new.split(start,1)[1].split(end,1)[0]
assert 'if v.sim.ticks<3 or v.sim.ticks<r316_next_tick:return' in new
assert 'not v.touch.positions.is_empty() or not v.pending.is_empty()' in new
capname='frontier_r142_six_detailed_keep.gd';oldcap=(P/capname).read_text();newcap=(C/capname).read_text()
oldtail='\tif _r296_dressed_tick(v,frame):return true\n\tif _r296_court_tick(v,frame):return true\n\treturn r306_caps.tick(v,self)'
newtail=newcap.split('\tif _r296_dressed_tick(v,frame):return true',1)[1].split('\n\n# The inherited',1)[0]
assert oldcap.replace(oldtail,'\tif _r296_dressed_tick(v,frame):return true'+newtail)==newcap
patch='';changes={}
for name in sorted([x.name for x in C.iterdir()]):
 src=P/name;dst=C/name;before=sha(src);after=sha(dst);assert before==S[name]==F[name]
 patch+=''.join(difflib.unified_diff(src.read_text().splitlines(keepends=True),dst.read_text().splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
 changes[name]={'base_sha256':before,'candidate_sha256':after};S[name]=F[name]=after
(O/'r325.patch').write_text(patch);dump(O/'manifest.json',changes);dump(O/'candidate-source-files.json',S);dump(O/'candidate-full-files.json',F)
with tempfile.TemporaryDirectory(prefix='r325-forward-inverse-') as t:
 t=Path(t)
 for name in changes:shutil.copyfile(P/name,t/name)
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  a=subprocess.run(['patch','--batch','-p1',*flags],cwd=t,input=(O/'r325.patch').read_bytes(),capture_output=True);assert a.returncode==0,a.stdout
  assert all(sha(t/name)==pin[key] for name,pin in changes.items())
assert all(F[k]==v for k,v in I.items())
receipt={'schema':'vc-r325-six-visible-art-admission-source-only/1','status':'source_only_no_runtime','actual_base_import_sha256':sha(B/'actual-import-receipt.json'),'actual_r322_receipt_sha256':sha(rpath),'actual_r322_pack_sha256':r['pack_sha256'],'actual_R322_native_observations':observed,'actual_R322_opening_raster_worker_bracket':r['actual_worker_2k_bracket_qualified'],'actual_R322_opening_raster_cap_bracket':r['actual_cap_bracket_qualified'],'actual_R322_selection_failure_separate':r['failure'],'candidate_exact_prior_packed_source_jobs_old':25,'candidate_offline_auth_process_jobs_bounded':len(batches),'candidate_exact_packed_source_byte_total':2897001,'candidate_auth_job_plan':batches,'candidate_earliest_actual_scoped_visible_worker_tick':[26,3],'candidate_expensive_jobs_still_one_per_worker_lane_frame':True,'candidate_no_expensive_worker_job_during_active_touch_pending_command_pause_or_modal':True,'candidate_old_fallback_and_all_scope_binding_checks_unchanged':True,'candidate_caps_before_unrelated_paving_jobs_after_dressed_auth':True,'candidate_no_cap_or_worker_geometry_change':True,'candidate_no_native_selection_query_economy_change':True,'source_delta':changes,'patch_sha256':sha(O/'r325.patch'),'source_ledger_sha256':sha(O/'candidate-source-files.json'),'full_ledger_sha256':sha(O/'candidate-full-files.json'),'source_count':len(S),'total_count':len(F),'imports_unchanged':len(I),'forward_inverse_exact':True,'runtime_or_actual_new_raster_verified':False}
dump(O/'receipt.json',receipt);print(json.dumps({k:receipt[k] for k in ['source_delta','patch_sha256','source_ledger_sha256','full_ledger_sha256','source_count','total_count','imports_unchanged','candidate_exact_prior_packed_source_jobs_old','candidate_offline_auth_process_jobs_bounded']},indent=2))
