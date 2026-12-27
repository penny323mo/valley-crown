#!/usr/bin/env python3
"""Private official observational readback four-GDC transport; no PCK binary rewriting."""
import sys,hashlib,json,io,zipfile,inspect,copy,stat,re
from pathlib import Path
D=Path(__file__).resolve().parent;P0=D.parent/'civic-crossroads-current-native-v281-ridge-classifier-private-official'
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
SOURCES={'frontier_v15_civic_crossroads_product_district_contact.gd': ('d06fd08b61b2914b9808b223186a8568daa4a7389d6ec9e449240df1ae027850', '2e244d5ee2bdbe048ab80f092050bbd6478b48bcec1cefa9bdf86600d035cb72'), 'frontier_v21_crossroads_webgpu_bridge.gd': ('43dd36587685885ac3b25860c5e6f01bc5f94851a4778ef386b2ad4b4322ceea', '2b7cf4375d78813b24248c0859e4afef3f80c13a5747e610616b686708e6f029'), 'frontier_v22_current_terrain_authority.gd': ('c887a47df85cfb65a4e6b96726e4c2a661682e67df18020c84198e9ceae7b601', '8666a4d0eba3da85775488097ba838c7ca1165bf5ff5bd2f65cbcc6e8f56b532'), 'frontier_v26_current_outpost_stock_presentation.gd': ('f9adfc3d87164d64fb3fd056ec6644f360a5a33867633fd2ffe9275746d0d34d', '7e048f3090df6c96c621bb04b6877df345da38565bbf4654ee7c2b11fa30c945')}
CHANGED=sorted(n+"c" for n in SOURCES)
assert H((P0/'strict_crossroads_pack.py').read_bytes())=='c884cb2c7e03b7fb98fcc3e9c825326484d6eeb5698027d02d2c1ff2fc110afa'
sys.path.insert(0,str(P0));import strict_crossroads_pack as old
old.load_config()
prior_source=copy.deepcopy(old.S); prior_pins=copy.deepcopy(old.P);prior_contract=copy.deepcopy(old.C)
candidates={n:(D/n).read_bytes() for n in SOURCES}
assert len(prior_source)==1768 and all(H(candidates[n])==p[1] and prior_source[n]['sha256']==p[0] for n,p in SOURCES.items())
source=prior_source|{n:R(b) for n,b in candidates.items()}
assert {k for k in source if source[k]!=prior_source[k]}==set(SOURCES)
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
source_sha=H(canon(source))
profile=(D/'actual-prior-stage-profile-independent.json').read_bytes()
assert H(profile)=='88f23f06a427c542f69468683bdf6b360832f17e2f9c7d4e47ae38bd620ede38'
profile_pin=json.loads(profile);assert profile_pin['actual']['artifact']==17943918877 and profile_pin['actual']['native_pck_sha256']=='391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0' and profile_pin['scope']['exact_callsite_attribution_per_gdscript_getter_pending']
def current_donor(path):
 outer=path.read_bytes();assert R(outer)=={'bytes':67483077,'sha256':'9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397'}
 with zipfile.ZipFile(io.BytesIO(outer)) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
  ab=z.read('reference/reference-audit.json');pb=z.read('pack-audit.json');cb=z.read('cache-application.json');inner=z.read('reference/reference.zip')
 assert H(ab)=='fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8' and H(pb)=='181ca45841403c471fcd4ba49b7a1ef6493e9106c482dd1cfb0ca2e2ca521240' and R(inner)=={'bytes':66750477,'sha256':'bc62ab7ed17add32b82a925c86f59368f5df9bf50d04f2e1a200a9bcc36f9146'}
 prior=json.loads(ab);pa=json.loads(pb);ca=json.loads(cb)
 assert all(prior[k]==v for k,v in pa.items()) and prior['source_manifest_sha256']==prior_pins['source_manifest_sha256']=='2ba573cb0000c82e26172d32925345020d429489c9f41107d70082f356696944'
 assert prior['entry_count']==1761 and prior['uid_count']==849 and prior['scene_count']==46 and prior['source_count']==1768 and not prior['publish'] and not prior['release_ready']
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==60==len(set(z.namelist()))
  files={k:z.read(k) for k in z.namelist()}
 assert {k:R(v) for k,v in files.items()}==prior['files']
 pack=files['index.pck'];assert R(pack)==prior['pack']=={'bytes':57964884,'sha256':'391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0'}
 base,index,t,e=old.parse(pack);assert len(e)==1761 and {k:R(v) for k,v in e.items()}==prior['entries'] and len(old.uid_map(e[old.UID]))==849 and sum(k.endswith('.scn') for k in e)==46
 assert H(e['frontier_v21_crossroads_webgpu_bridge.gdc'])=='e3638e14f8797005a00cecd8d1d3680f01ff97975a45b260b9848a751a8ba887' and all(n in e for n in CHANGED)
 scene=prior['scene_proof'];assert len(scene)==44 and ca['generated_rows']=={k:prior['entries'][k] for k in scene}
 for k,v in scene.items():
  assert R(e[k])==v['raw'];can,f=old.canonical(old.expand(e[k])[0]);assert R(can)==v['canonical'] and f==v['field']
 return prior,files,pack,base,t,e,scene
def configure(donor):
 p,files,pack,base,t,e,scene=donor
 old.S=source;old.P=prior_pins|{'source_manifest_sha256':source_sha}
 old.C=copy.deepcopy(prior_contract);old.C['expected_changed_old']=CHANGED;old.C['expected_additions']=[];old.C['exact_other_old_entries_expected']=1757
 old.C['notice_order_exact']=p['notice_order'];rows=old.notice_semantic_rows(t,e,set(p['notice_order']));digest=H(canon(rows));assert digest==p['notice_semantic_sha256']
 old.C['notice_semantic_order_independent']={'donor_rows':rows,'candidate_rows':rows,'donor_semantic_sha256':digest,'candidate_semantic_sha256':digest}
 old.C['notice_donor_actual_exact']={'exact_order':p['notice_order'],'actual_donor_audit_sha256':'fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8'}
 old.ADDS=set();old.CHANGED=set(CHANGED);old.GDCS=set();old.load_donor=current_donor
 def exact_patch(f,changes):
  s=inspect.getsource(f)
  for a,b in changes:
   assert s.count(a)==1,(f.__name__,a);s=s.replace(a,b,1)
  exec(compile(s,'<exact-ridge-guard-one-gdc>', 'exec'),old.__dict__)
 exact_patch(old.layout,[('len(CHANGED)+len(prior[\'scene_proof\'])==46','len(CHANGED)+len(prior[\'scene_proof\'])==48')])
 exact_patch(old.inspect,[('len(oldg)==2','len(oldg)==4')])
 exact_patch(old.final_audit,[("exact bridge+existing helper GDC only, 849 prior UID records and46 scenes/22 notices exact,1759 other old entries exact","exact private native readback four diagnostic GDC only, 849 prior UID records and46 scenes/22 notices exact,1757 other old entries exact"),("'exact_other_old_entries':1759","'exact_other_old_entries':1757")])
def stage(repo,project):
 # Actual exact prior source closed from the same official donor, then
 # apply only the four explicit observational raw source deltas.
 old.stage(repo,project)
 for n,p in SOURCES.items():
  src=(project/n).read_bytes();assert H(src)==p[0]
  (project/n).write_bytes(candidates[n])
 old.S=source;old.source_proof(project)
def final_site(official,donor_path,pack_audit,out):
 p,files,pack,base,t,e,scene=current_donor(donor_path)
 a=json.loads(pack_audit.read_bytes());raw=(official/'index.pck').read_bytes()
 assert R(raw)==a['pack'] and a['entry_count']==1761 and a['uid_count']==849 and a['scene_count']==46 and a['exact_other_old_entries']==1757 and a['changed_old_non_scene']==CHANGED and a['old_uid_raw_records_exact'] and a['all_prior_46_scene_raw_exact'] and a['all_22_notice_bytes_unchanged'] and not a['publish']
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
   # Exact original unmodified checkout raw source blob verified separately
   # by the inherited stage source closure, not guessed from packed bytes.
   row|={'old_sha256':SOURCES[n][0],'old_git_blob':{'frontier_v15_civic_crossroads_product_district_contact.gd':'713747159cd6ff6869866478838e4b403e12967f','frontier_v22_current_terrain_authority.gd':'ee848280e2a472151d23a6847c479210bade41c7'}[n]}
  inherited['overlay_rows'][n]=row
 inherited['candidate_source_manifest_sha256']=source_sha;inherited['actual_native_readback_observational_source_identity']=True
 result=p|a|{'source_manifest_sha256':source_sha,'source_overlay_binding':inherited,'source_overlay_binding_sha256':H(canon(inherited)),'actual_native_readback_observer_diagnostic_only':True,'actual_native_readback_observer_prior_profile_sha256':H(profile),'actual_live_browser_pending':True,'files':{k:R(v) for k,v in all_files.items()},'archive':R(z.read_bytes()),'shells':shellcfg,'old_shell_configs_preserved':True,'release_ready':False,'publish':False}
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
