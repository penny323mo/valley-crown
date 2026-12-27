#!/usr/bin/env python3
"""Private official one-landscape-GDC restored ridge publication gate; no PCK binary rewriting."""
import sys,hashlib,json,io,zipfile,inspect,copy,stat,re
from pathlib import Path
D=Path(__file__).resolve().parent;P0=D.parent/'civic-crossroads-current-native-recovered-square2-hex6-paid-v3-private-official'
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
SOURCES={'frontier_v15_civic_crossroads_product_landscape_view.gd': ('adbed294e78e6dc6e03bb688add930e99dc81fe6f73da5021a9182002da56c75','788503b795ed0327a94d143efe357706f0b76fddd9c5f1deb83f64e41f64f56c'),'frontier_v21_crossroads_webgpu_bridge.gd':('66d928354089653f8cb447ab68781afb5ec4a62c261af0fc359f4ddb43bb770d','71d2ba508b4e15856336d9f06477728bd9874274172823b4264c48624bed51b3')}
CHANGED=sorted(n+"c" for n in SOURCES)
assert H((P0/'strict_crossroads_pack.py').read_bytes())=='4534d554a5917fb822e7d8c5bb5d7b1f8024e535dd75b463af579e6a3a3a8043'
sys.path.insert(0,str(P0));import strict_crossroads_pack as old
old.load_config()
prior_source=copy.deepcopy(old.S); prior_pins=copy.deepcopy(old.P);prior_contract=copy.deepcopy(old.C)
candidates={n:(D/n).read_bytes() for n in SOURCES}
assert len(prior_source)==1768 and all(H(candidates[n])==p[1] and prior_source[n]['sha256']==p[0] for n,p in SOURCES.items())
source=prior_source|{n:R(b) for n,b in candidates.items()}
assert {k for k in source if source[k]!=prior_source[k]}==set(SOURCES)
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
source_sha=H(canon(source))
ad=(D/'actual-local-admission.json').read_bytes();proof=json.loads(ad)
assert H(ad)==json.loads((D/'approved.json').read_bytes())['actual_local_admission_sha256'] and proof['actual_web_browser_repair_pending'] and not proof['public'] and source_sha==proof['source_manifest_sha256']=='ace39b5e5cced8acfa8607060796d2066af3e77d3afbf4b425554759540cc2fc'
def current_donor(path):
 outer=path.read_bytes();assert R(outer)=={'bytes':67477276,'sha256':'f8035c151a65fa8c02c28221d10aad159f23f1850dd0de505798a90015e893b2'}
 with zipfile.ZipFile(io.BytesIO(outer)) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
  ab=z.read('reference/reference-audit.json');pb=z.read('pack-audit.json');cb=z.read('cache-application.json');inner=z.read('reference/reference.zip')
 assert H(ab)=='e17a1332b4befaa6a1eb80a1ce018bff00662048b461fe27e10a9e991738f1c3' and H(pb)=='cacc755b63aba15fd658ec4b4c4b70e7661674e3a5407270474f53d3e5955e17' and R(inner)=={'bytes':66744961,'sha256':'5f3a059fb8ffac1f675abc1de9de18f47244acaf90e7b6aab46d737e1bea1f14'}
 prior=json.loads(ab);pa=json.loads(pb);ca=json.loads(cb)
 assert all(prior[k]==v for k,v in pa.items()) and prior['source_manifest_sha256']==prior_pins['source_manifest_sha256']=='450cb8ebeab8741a13d87f3dc43ab1778545c9cc80cbcb028182b58b8b46f4af'
 assert prior['entry_count']==1761 and prior['uid_count']==849 and prior['scene_count']==46 and prior['source_count']==1768 and not prior['publish'] and not prior['release_ready']
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==60==len(set(z.namelist()))
  files={k:z.read(k) for k in z.namelist()}
 assert {k:R(v) for k,v in files.items()}==prior['files']
 pack=files['index.pck'];assert R(pack)==prior['pack']=={'bytes':57960340,'sha256':'35b171843fdbb5cf117702e9bc93ffd74fe3f53349ed105594b0391ed646a422'}
 base,index,t,e=old.parse(pack);assert len(e)==1761 and {k:R(v) for k,v in e.items()}==prior['entries'] and len(old.uid_map(e[old.UID]))==849 and sum(k.endswith('.scn') for k in e)==46
 assert H(e['frontier_v21_crossroads_webgpu_bridge.gdc'])=='20215ed26a8726c7d39e2d454aea217a10a8a2dff241ff814b9c71895994f6a4' and H(e['frontier_v15_civic_crossroads_product_landscape_view.gdc'])=='43a82eba3721394454b1b7c5d2a8c41425e46b2fd45cf7234f1777fccc017198' and all(n in e for n in CHANGED)
 scene=prior['scene_proof'];assert len(scene)==44 and ca['generated_rows']=={k:prior['entries'][k] for k in scene}
 for k,v in scene.items():
  assert R(e[k])==v['raw'];can,f=old.canonical(old.expand(e[k])[0]);assert R(can)==v['canonical'] and f==v['field']
 return prior,files,pack,base,t,e,scene
def configure(donor):
 p,files,pack,base,t,e,scene=donor
 old.S=source;old.P=prior_pins|{'source_manifest_sha256':source_sha}
 old.C=copy.deepcopy(prior_contract);old.C['expected_changed_old']=CHANGED;old.C['expected_additions']=[];old.C['exact_other_old_entries_expected']=1759
 old.C['notice_order_exact']=p['notice_order'];rows=old.notice_semantic_rows(t,e,set(p['notice_order']));digest=H(canon(rows));assert digest==p['notice_semantic_sha256']
 old.C['notice_semantic_order_independent']={'donor_rows':rows,'candidate_rows':rows,'donor_semantic_sha256':digest,'candidate_semantic_sha256':digest}
 old.C['notice_donor_actual_exact']={'exact_order':p['notice_order'],'actual_donor_audit_sha256':'e17a1332b4befaa6a1eb80a1ce018bff00662048b461fe27e10a9e991738f1c3'}
 old.ADDS=set();old.CHANGED=set(CHANGED);old.GDCS=set();old.load_donor=current_donor
 def exact_patch(f,changes):
  s=inspect.getsource(f)
  for a,b in changes:
   assert s.count(a)==1,(f.__name__,a);s=s.replace(a,b,1)
  exec(compile(s,'<exact-ridge-guard-one-gdc>', 'exec'),old.__dict__)
 exact_patch(old.layout,[("len(CHANGED)+len(prior['scene_proof'])==45","len(CHANGED)+len(prior['scene_proof'])==46")])
 exact_patch(old.inspect,[('len(oldg)==1','len(oldg)==2')])
 exact_patch(old.final_audit,[("actual recovered square2 source plus private true hex6 own barracks V3; one exact bridge GDC only, 849 prior UID records and46 scenes/22 notices exact,1760 other old entries exact","actual count2/6 cold restore gate two exact GDCs only,849 UID and46 scenes/22 notices exact,1759 other old entries exact"),("'exact_other_old_entries':1760","'exact_other_old_entries':1759")])

def stage(repo,project):
 # Actual exact prior source closed from the same official donor, then
 # apply only the three explicit native producer backing source deltas.
 old.stage(repo,project)
 for n,p in SOURCES.items():
  src=(project/n).read_bytes();assert H(src)==p[0]
  (project/n).write_bytes(candidates[n])
 old.S=source;old.source_proof(project)
def final_site(official,donor_path,pack_audit,out):
 p,files,pack,base,t,e,scene=current_donor(donor_path)
 a=json.loads(pack_audit.read_bytes());raw=(official/'index.pck').read_bytes()
 assert R(raw)==a['pack'] and a['entry_count']==1761 and a['uid_count']==849 and a['scene_count']==46 and a['exact_other_old_entries']==1759 and a['changed_old_non_scene']==CHANGED and a['old_uid_raw_records_exact'] and a['all_prior_46_scene_raw_exact'] and a['all_22_notice_bytes_unchanged'] and not a['publish']
 runtime=json.loads((P0/'runtime-pins.json').read_bytes());pat=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
 def cfg(b):
  txt=b.decode();m=pat.findall(txt);assert len(m)==1;return txt,json.loads(m[0])
 names={x.name for x in official.iterdir() if x.is_file()};assert names==set(runtime['official_runtime_names'])
 for k in names-{'index.html','index.pck'}:assert (official/k).read_bytes()==files[k],k
 txt,conf=cfg((official/'index.html').read_bytes());assert H(pat.sub('const GODOT_CONFIG = CONFIG;',txt).encode())==runtime['official_shell_normalized_sha256']
 size={'index.pck':len(raw),'index.wasm':len(files['index.wasm'])};assert conf==runtime['official_shell_config']|{'fileSizes':size}
 shells={};shellcfg={}
 for k in p['shells']:
  txt,oc=cfg(files[k]);assert oc['persistentPaths']==[] and oc['args']==p['shells'][k]['args'];nc=oc|{'fileSizes':size};res=pat.sub('const GODOT_CONFIG = '+json.dumps(nc,separators=(',',':'))+';',txt);assert cfg(res.encode())[1]==nc and pat.sub('const GODOT_CONFIG = '+json.dumps(oc,separators=(',',':'))+';',res)==txt
  shells[k]=res.encode();shellcfg[k]={'args':oc['args'],'persistentPaths':[],'fileSizes':size,'same_pck_sha256':H(raw),'sha256':H(shells[k])}
 assert len(shells)==14 and shells['index-v5.html']==shells['index-regional-product.html']==shells['index-regional-royal.html'] and shellcfg['index-v5.html']['args']==[]
 all_files=files|shells|{'index.pck':raw};assert len(all_files)==60
 assert all(R(b)==p['files'][k] for k,b in all_files.items() if k!='index.pck' and k not in shells)
 out.mkdir();site=out/'site';site.mkdir()
 for k,b in all_files.items():
  dest=site/k;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(all_files):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;zz.writestr(zi,all_files[k],compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert zz.testzip() is None and {k:R(zz.read(k)) for k in zz.namelist()}=={k:R(v) for k,v in all_files.items()}
 inherited=copy.deepcopy(p['source_overlay_binding'])
 prior_overlay=copy.deepcopy(inherited['overlay_rows'])
 for n,b in candidates.items():
  row={'kind':'replace','new_sha256':H(b),'new_git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
  if n in prior_overlay:
   inherited_row=prior_overlay[n]
   assert inherited_row['new_sha256']==SOURCES[n][0]
   if inherited_row['kind']=='add':
    # Original base never had this source. Keep historical add semantics;
    # the current source is a new version of the already audited addition.
    assert set(inherited_row)=={'kind','new_git_blob','new_sha256'}
    row['kind']='add'
   else:
    assert inherited_row['kind']=='replace' and set(inherited_row)=={'kind','old_git_blob','old_sha256','new_git_blob','new_sha256'}
    row|={'old_git_blob':inherited_row['old_git_blob'],'old_sha256':inherited_row['old_sha256']}
  else:
   raise AssertionError('Expected exact prior source overlay row')
   # Exact original unmodified checkout raw source blob verified separately
   # by the inherited stage source closure, not guessed from packed bytes.
   row|={'old_sha256':SOURCES[n][0],'old_git_blob':{'frontier_spacious_civic_atlas.gd':'8f20cf6e59d34e26f58ea2e2aff8c3dda7823eb2','frontier_v22_current_terrain_authority.gd':'ee848280e2a472151d23a6847c479210bade41c7'}[n]}
  inherited['overlay_rows'][n]=row
 inherited['candidate_source_manifest_sha256']=source_sha;inherited['actual_private_count2_6_native_cold_publication_source_identity']=True
 result=p|a|{'source_manifest_sha256':source_sha,'source_overlay_binding':inherited,'source_overlay_binding_sha256':H(canon(inherited)),'actual_native_count2_6_cold_gate_local_source_qualified':True,'actual_native_cold_gate_local_admission_sha256':H(ad),'actual_native_count_cold_compiled_replay_pending_browser':True,'actual_native_default_optout_unchanged':True,'actual_live_browser_pending':True,'files':{k:R(v) for k,v in all_files.items()},'archive':R(z.read_bytes()),'shells':shellcfg,'old_shell_configs_preserved':True,'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 cmd=sys.argv[1];arg=list(map(Path,sys.argv[2:]))
 if cmd=='stage':stage(*arg)
 elif cmd=='source-proof':old.S=source;old.source_proof(arg[0])
 elif cmd=='donor-proof':current_donor(arg[0])
 elif cmd=='cache':configure(current_donor(arg[2]));old.apply_old_cache(*arg)
 elif cmd=='audit':configure(current_donor(arg[3]));old.final_audit(*arg)
 elif cmd=='site':final_site(*arg)
 else:raise SystemExit(2)
