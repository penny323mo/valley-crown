"""Private distinct 6P visual/paid candidate; exact actual official pack, no release."""
from pathlib import Path
import hashlib,json,re,sys,zipfile,io,shutil
base,bm,official,logs,out=map(Path,sys.argv[1:]);D=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda b:dict(bytes=len(b),sha256=H(b));r=lambda p:p.read_bytes()
proof=r(D/'independent-official-proof.json');assert H(proof)=='e59854fda3eace74ae93b91e78ffe25df475f2281dce7299759cff1d85fba233';q=json.loads(proof);assert q['actual_terminal_success'] and q['actual_nine_native_replays_verified'] and q['actual_old_other_1760_entries_exact'] and q['actual_old_849_uid_bytes_exact'] and q['actual_46_scene_bytes_exact'] and q['actual_22_notice_bytes_exact'] and not q['actual_public'] and q['actual_browser_paid_pending']
assert pin(r(official))==q['actual_reference_outer'] and pin(r(logs))==q['actual_logs_outer']
with zipfile.ZipFile(official) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'];inner=z.read('reference/reference.zip');a=z.read('reference/reference-audit.json');b=z.read('pack-audit.json');c=z.read('cache-application.json')
assert pin(inner)==q['actual_reference_inner'] and H(a)==q['actual_reference_audit_sha256'] and H(b)==q['actual_pack_audit_sha256'] and H(c)==q['actual_cache_receipt_sha256']
a=json.loads(a);assert all(a[k]==v for k,v in json.loads(b).items()) and a['entry_count']==1761 and a['exact_other_old_entries']==1760 and a['uid_count']==849 and a['all_prior_46_scene_raw_exact'] and a['all_22_notice_bytes_unchanged'] and a['old_uid_exact_unchanged'] and a['ordinary_primary_args']==[] and not a['publish'] and not a['release_ready']
with zipfile.ZipFile(logs) as z:
 assert z.testzip() is None
 b=z.read('paid-native-replay/actual-compiled-audit.json');assert H(b)==q['actual_compiled_replay_sha256']
 b=json.loads(b);assert not b['actual_compiled_pending'] and b['actual_compiled_semantic_exact_excluding_process_instance_ids'] and b['actual_source_2_4_semantic_exact_excluding_process_instance_ids'] and b['actual_source_6_geometry_arrays_exact']
 for count,sha in [(2,'ea160e47697fee17e243c3933d45a7b913d3658fa3f5817d9720d9b34d3295a7'),(4,'35f243704446a1e7634baff791a8cda169328c600f40063e9f0e4e9167f3acd1'),(6,'64748a2e10aaac7d7527a7da9697789f2eca9ea379b163c0fd90b7bfe2eedf22')]:
  assert b[f'compiled{count}']['receipt_sha256']==sha
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==60 and {k:pin(z.read(k)) for k in z.namelist()}==a['files'];pck=z.read('index.pck')
assert pin(pck)==q['actual_pck']==a['pack']=={'bytes':57960340,'sha256':'35b171843fdbb5cf117702e9bc93ffd74fe3f53349ed105594b0391ed646a422'}
assert H(r(bm))=='0675ac3cb499e92ad87f81cd8070da0cf5f3055beb4881eb33e37f7b9ef5e3f8';m=json.loads(r(bm));assert m['file_count']==837 and not m['publish']
files={k:base/k for k in m['files']};assert {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}==set(files)
for k,p in files.items():assert pin(r(p))==m['files'][k],k
repl={'index.pck':pck,'vc-launch.js':r(D/'delta/vc-launch.js'),'vc-static-config.js':r(D/'delta/vc-static-config.js')}
old=r(files['index.html']);match=re.findall(rb'"index.pck":([0-9]+)',old);assert len(match)==1 and int(match[0])==m['pck']['bytes']==57959956;repl['index.html']=old.replace(b'"index.pck":'+match[0],b'"index.pck":'+str(len(pck)).encode());assert b'"args":[]' in repl['index.html']
added={p.relative_to(D/'delta').as_posix():p for p in (D/'delta').rglob('*') if p.is_file() and p.name not in ['vc-launch.js','vc-static-config.js']};assert len(added)==6 and not set(added)&set(files)
assert not out.exists();out.mkdir(parents=True);rows={}
for k in sorted(set(files)|set(added)):
 p=out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True)
 if k in repl:p.write_bytes(repl[k])
 else:shutil.copyfile(added[k] if k in added else files[k],p)
 rows[k]=pin(r(p))
assert len(rows)==843
a={'schema':'vc-current-hex6-paid-v3-private-product-source/1','private':True,'public':False,'publish':False,'base_manifest':pin(r(bm)),'native_official_proof':q,'file_count':len(rows),'pck':pin(pck),'actual_hex6_browser_paid_cold_pending':True,'actual_square2_paid_cold_not_requalified':True,'actual_no_warden838_merge':True,'changed':{k:{'before':m['files'][k],'after':rows[k]} for k in repl},'added':{k:rows[k] for k in added},'files':rows,'payload_bytes':sum(x['bytes'] for x in rows.values())}
(out/'manifest.json').write_bytes((json.dumps(a,sort_keys=True,indent=2)+'\n').encode());print('actual exact hex6 candidate source',H(r(out/'manifest.json')),len(rows))
