#!/usr/bin/env python3
"""Exact native-only stance union guard on actual nine-source 0616. No binary rewriting."""
import sys,hashlib,json,io,zipfile,inspect,copy,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
P9=D.parent/'current-native-count-paid-cold-nine-source-union-official-private'
H=lambda b:hashlib.sha256(b).hexdigest()
R=lambda b:{'bytes':len(b),'sha256':H(b)}
C=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
gitblob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert H((P9/'official-guard.py').read_bytes())=='4ca238ff309f1747fd0a0b2331f62e59ce1d8ebfee0a7112d3b2fbd304b4fbdd'
spec=importlib.util.spec_from_file_location('actual_prior_nine_guard',P9/'official-guard.py')
nine=importlib.util.module_from_spec(spec);spec.loader.exec_module(nine)
old=nine.old;prior_source=copy.deepcopy(nine.source);prior_pins=copy.deepcopy(nine.prior_pins);prior_contract=copy.deepcopy(nine.prior_contract)
delta=json.loads((D/'source-delta.json').read_bytes())
source=json.loads((D/'candidate-source-manifest.json').read_bytes());source_sha=H(C(source))
assert len(prior_source)==1768 and H(C(prior_source))=='2ef4e5a0ec97c5e1bc5930ce63edcdc27c0c1bec4e0fa55f7cf6269beebb5260'
assert len(source)==1784 and source_sha==delta['source_manifest_sha256']=='7e657fa39db24d707cdda2544da4337b1f4db0e9d7cd13fbc554fb098fd36614'
REPLACE=delta['replaced_sources'];ADD=delta['added_sources'];UIDS=delta['new_uid_source']
assert len(REPLACE)==10 and len(ADD)==16 and len(UIDS)==8 and delta['source_only'] and not delta['actual_compiled'] and not delta['public']
assert REPLACE=={k:{'prior':prior_source[k],'candidate':source[k]} for k in prior_source if prior_source[k]!=source[k]}
assert ADD=={k:source[k] for k in source if k not in prior_source}
assert all(R((D/k).read_bytes())==source[k] for k in set(REPLACE)|set(ADD))
assert source['frontier_v21_crossroads_webgpu_bridge.gd']==prior_source['frontier_v21_crossroads_webgpu_bridge.gd']
CHANGED=sorted([k+'c' for k in REPLACE]+[old.UID]);ADDS=sorted([v['source']+s for v in UIDS.values() for s in ['c','.remap']]);assert len(CHANGED)==11 and len(ADDS)==16
assert CHANGED==delta['expected_changed_old_pack_rows'] and ADDS==delta['expected_new_pack_rows']
def current_donor(path):
 outer=path.read_bytes();assert R(outer)=={'bytes':67500797,'sha256':'7133b161b6076cd256c2812a2ada7af489e47ac1fe762720d8d69e376a79c6c3'}
 with zipfile.ZipFile(io.BytesIO(outer)) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
  ab=z.read('reference/reference-audit.json');pb=z.read('pack-audit.json');cb=z.read('cache-application.json');inner=z.read('reference/reference.zip')
 assert H(ab)=='d24bd2477aff4bff524bef8b4f01fa1f1389a09b3bf40fef8bd0827f156e2926' and H(cb)=='21d5cb7e3fe9748c6b4d7046de75eef0813d78a294b584260e63f59d0c1b56e1' and H(pb)=='43fc6748a273abe5ac65b3bc83906efa6f15c8ddf5c3eef0c219fcb39ffc6803' and R(inner)=={'bytes':66764819,'sha256':'0856f9166f70704c6b8746635530405d34653863c7a7b3fe92782fbb743a94c3'}
 p=json.loads(ab);pa=json.loads(pb);ca=json.loads(cb)
 assert all(p[k]==v for k,v in pa.items()) and p['source_manifest_sha256']=='2ef4e5a0ec97c5e1bc5930ce63edcdc27c0c1bec4e0fa55f7cf6269beebb5260'
 assert p['entry_count']==1761 and p['uid_count']==849 and p['scene_count']==46 and p['source_count']==1768 and not p['publish'] and not p['release_ready']
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==60==len(set(z.namelist()));files={k:z.read(k) for k in z.namelist()}
 assert {k:R(v) for k,v in files.items()}==p['files'];pack=files['index.pck']
 assert R(pack)==p['pack']=={'bytes':57980276,'sha256':'0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344'}
 base,index,t,e=old.parse(pack);assert len(e)==1761 and {k:R(v) for k,v in e.items()}==p['entries'] and len(old.uid_map(e[old.UID]))==849 and sum(k.endswith('.scn') for k in e)==46
 assert H(e['frontier_v21_crossroads_webgpu_bridge.gdc'])=='a9f191b168d808094c05caf61a10d162b3a3db92753fb52d3ab9c6fc274e6ad7' and H(e['frontier_v15_civic_crossroads_product_landscape_view.gdc'])=='edeedd4c313a905e193231c32a3956db9ce01fe09e4a04253ea4e0e33d85da59'
 scene=p['scene_proof'];assert len(scene)==44 and ca['generated_rows']=={k:p['entries'][k] for k in scene}
 for k,v in scene.items():
  assert R(e[k])==v['raw'];can,f=old.canonical(old.expand(e[k])[0]);assert R(can)==v['canonical'] and f==v['field']
 return p,files,pack,base,t,e,scene
def exact_patch(f,changes,ns):
 s=inspect.getsource(f)
 for a,b in changes:
  assert s.count(a)==1,(f.__name__,a);s=s.replace(a,b,1)
 exec(compile(s,'<exact-stance-nine-guard>', 'exec'),ns)
def configure(donor):
 p,files,pack,base,t,e,scene=donor
 old.S=source;old.P=prior_pins|{'source_manifest_sha256':source_sha}
 old.C=copy.deepcopy(prior_contract);old.C.update(expected_changed_old=CHANGED,expected_additions=ADDS,exact_other_old_entries_expected=1750,expected_pck_count=1777,expected_uid_count=857,new_uid_source=UIDS,source_count=1784)
 old.C['notice_order_exact']=p['notice_order'];rows=old.notice_semantic_rows(t,e,set(p['notice_order']));digest=H(C(rows));assert digest==p['notice_semantic_sha256']
 old.C['notice_semantic_order_independent']={'donor_rows':rows,'candidate_rows':rows,'donor_semantic_sha256':digest,'candidate_semantic_sha256':digest}
 old.C['notice_donor_actual_exact']={'exact_order':p['notice_order'],'actual_donor_audit_sha256':'d24bd2477aff4bff524bef8b4f01fa1f1389a09b3bf40fef8bd0827f156e2926'}
 old.ADDS=set(ADDS);old.CHANGED=set(CHANGED);old.GDCS={k for k in ADDS if k.endswith('.gdc')};assert len(old.GDCS)==8;old.load_donor=current_donor
 exact_patch(old.layout,[('len(table)==1761','len(table)==1777'),('len(prior[\'scene_proof\'])==46','len(prior[\'scene_proof\'])==55')],old.__dict__)
 exact_patch(old.inspect,[
 ('len(e)==1761','len(e)==1777'),
 ('len(delta)==0','len(delta)==8'),
 ('new_uid==old_uid and e[UID]==e0[UID] and len(new_uid)==849','new_uid==old_uid|delta and e[UID]!=e0[UID] and len(new_uid)==857'),
 ('len(oldg)==2 and CHANGED==oldg','len(oldg)==10 and CHANGED==oldg|{UID}')],old.__dict__)
 exact_patch(old.final_audit,[
 ('exact bridge+existing helper GDC only, 849 prior UID records and46 scenes/22 notices exact,1759 other old entries exact','native-only typed stance: ten replaced GDC and eight additive compiled scripts, 849 old UID records exact plus eight, 46 scenes/22 notices exact,1750 other old entries exact'),
 ("'exact_other_old_entries':1759","'exact_other_old_entries':1750"),
 ("'uid_count':849","'uid_count':857"),
 ("'old_uid_exact_unchanged':True","'old_uid_exact_unchanged':False,'old_uid_exact_plus8':True")],old.__dict__)
def stage(repo,project,donorpath):
 p,*_=current_donor(donorpath);nine.stage(repo,project)
 inherited=copy.deepcopy(p['source_overlay_binding']);overlay=inherited['overlay_rows']
 for k in sorted(set(REPLACE)|set(ADD)):
  b=(D/k).read_bytes();x=project/k
  if k in REPLACE:
   a=x.read_bytes();assert R(a)==REPLACE[k]['prior']
   if k in overlay:
    row=overlay[k];assert row['new_sha256']==H(a) and row['new_git_blob']==gitblob(a)
   else:
    assert old.git(repo,'cat-file','blob',old.git(repo,'rev-parse','HEAD:rebuild/'+k).decode().strip())==a
    row={'kind':'replace','old_sha256':H(a),'old_git_blob':gitblob(a)}
  else:
   assert not x.exists() and k not in overlay;row={'kind':'add'}
  row['new_sha256']=H(b);row['new_git_blob']=gitblob(b);overlay[k]=row;x.write_bytes(b)
 inherited['candidate_source_manifest_sha256']=source_sha;inherited['actual_native_typed_stance_source_overlay_pending']=True
 inherited['actual_prior_nine_source_overlay_sha256']=p['source_overlay_binding_sha256']
 inherited['actual_native_typed_stance_source_delta_sha256']=H((D/'source-delta.json').read_bytes())
 (project.parent/'stance-source-overlay-binding.json').write_bytes(C(inherited))
 old.S=source;old.source_proof(project)
def final_site(official,donor_path,pack_audit,out):
 # Preserve original nine shell/runtime logic, extending only explicit source binding and pack cardinality.
 ns=dict(nine.__dict__);ns.update(current_donor=current_donor,source_sha=source_sha,CHANGED=CHANGED,D=D)
 exact_patch(nine.final_site,[
 ('a[\'entry_count\']==1761 and a[\'uid_count\']==849','a[\'entry_count\']==1777 and a[\'uid_count\']==857'),
 ("a['exact_other_old_entries']==1759","a['exact_other_old_entries']==1750"),
 ("""inherited=copy.deepcopy(p['source_overlay_binding'])
 for n,b in candidates.items():
  r=inherited['overlay_rows'][n];assert r['new_sha256']==SOURCES[n][0]
  r['new_sha256']=SOURCES[n][1];r['new_git_blob']=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest()
 inherited['candidate_source_manifest_sha256']=source_sha;inherited['actual_live_native_donor_polearm_source_identity']=True;inherited['actual_current_native_mounted_visual_pose_event_source_identity']=True;inherited['actual_count_paid_cold_publication_source_identity']=True""",
 """inherited=json.loads((official.parent/'stance-source-overlay-binding.json').read_bytes())
 assert inherited['actual_prior_nine_source_overlay_sha256']==p['source_overlay_binding_sha256'] and inherited['candidate_source_manifest_sha256']==source_sha"""),
 ("'source_manifest_sha256':source_sha,'source_overlay_binding'","'source_count':1784,'source_manifest_sha256':source_sha,'actual_prior_nine_source_pck_sha256':'0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344','actual_native_typed_stance_compiled_pending_browser':True,'source_overlay_binding'")],ns)
 ns['final_site'](official,donor_path,pack_audit,out)
if __name__=='__main__':
 cmd=sys.argv[1];arg=list(map(Path,sys.argv[2:]))
 if cmd=='stage':stage(*arg)
 elif cmd=='source-proof':old.S=source;old.source_proof(arg[0])
 elif cmd=='donor-proof':current_donor(arg[0])
 elif cmd=='cache':configure(current_donor(arg[2]));old.apply_old_cache(*arg)
 elif cmd=='audit':configure(current_donor(arg[3]));old.final_audit(*arg)
 elif cmd=='site':final_site(*arg)
 else:raise SystemExit(2)
