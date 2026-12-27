#!/usr/bin/env python3
"""Private official three-GDC actual producer CPU backing; no PCK binary rewriting."""
import sys,hashlib,json,io,zipfile,inspect,copy,stat,re
from pathlib import Path
D=Path(__file__).resolve().parent;P0=D.parent/'civic-crossroads-current-native-v281-ridge-classifier-private-official'
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
SOURCES={'frontier_spacious_civic_atlas.gd': ('e2e9a10b9d96e34e3aa3d133fe968a573fd205ee09c45a8b08ca5013e88be13f', '3d5a06a72606c8ec20cc45575dee7181c2c0411ba1efda5da4e0a2e90aa07033'), 'frontier_v22_current_terrain_authority.gd': ('c887a47df85cfb65a4e6b96726e4c2a661682e67df18020c84198e9ceae7b601', 'fef61365bb50fe1948a26be03ebc90f1a0c10611e23a104e5eca4e287ba25c29'), 'frontier_v21_crossroads_webgpu_bridge.gd': ('43dd36587685885ac3b25860c5e6f01bc5f94851a4778ef386b2ad4b4322ceea', 'a33f6e424d45b817ebb81af1db5ef9dc1a96fb394a18f392b7ac6f08c2c3134f'), 'frontier_v26_current_outpost_stock_presentation.gd':('f9adfc3d87164d64fb3fd056ec6644f360a5a33867633fd2ffe9275746d0d34d','18f7bac9376c141ca5c7ab5ead470aa7ef9553ef7ab372ff173f8ceb7bc75518'), 'frontier_v15_civic_crossroads_product_landscape_view.gd':('adbed294e78e6dc6e03bb688add930e99dc81fe6f73da5021a9182002da56c75','84bd00035b80e38339ef92d0e1e86469082274bb2ff819f9456c5803da125f09')}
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
source_sha=H(canon(source));assert source_sha=="cbc55d7a1cf023432bc121b120aef5cfb7bbebbc592729a8b3946cbd3c63c64b"
paid=(D/'actual-native-paid-cpu-scoped-independent.json').read_bytes()
scout=(D/'actual-native-scout-apron-independent.json').read_bytes()
assert H(paid)=='8bd6d4c623210caa8c8bfd71d8428f8b717f77a1b38745f2a025388fe74da591' and H(scout)=='1880df0cb08f34cf7b19cce7aadf84409327dd24245bc66bb08751d6ccdb86aa'
p0=json.loads(paid);p1=json.loads(scout)
assert p0['actual_artifact']==17944294002 and p0['actual_scoped_all_24_full_source_arrays_equal'] and p0['actual_scoped_all_three_native_current_crop_packets_equal'] and p0['actual_raw_paid'] and p0['actual_native_completed_tick']==200 and p0['actual_failures']==['actual apron revision changed at one measured current crop']
assert p1['actual_artifact']==17945038733 and p1['actual_complete'] and p1['actual_16_array_and_two_crop_exact'] and p1['actual_revealed_revision']==2 and p1['actual_new_current_gate_cell']==[-1,-70] and not p1['actual_paid']
cache_proof=(D/'independent-actual-native-gl-outpost-cache-parity.json').read_bytes()
assert H(cache_proof)=='b873c500b5e4eb0b2eafdf260c522b787273e40215da816340267fee7c019c06'
cp=json.loads(cache_proof)
assert cp['actual_artifact']==17946884326 and cp['actual_checks']==134 and not cp['actual_failures'] and cp['actual_all_twelve_current_packet_cache_off_on_repeat_independent_exact'] and cp['actual_full_normalized_native_bridge_cache_off_on_repeat_exact'] and cp['actual_stock43_hidden_then_visible_support_cell_scope'] and cp['actual_local_clone_adversarial']['valid'] and cp['actual_capture_cache_final_reset']['hits']==91 and cp['actual_capture_cache_final_reset']['misses']==5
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
 old.C=copy.deepcopy(prior_contract);old.C['expected_changed_old']=CHANGED;old.C['expected_additions']=[];old.C['exact_other_old_entries_expected']=1756
 old.C['notice_order_exact']=p['notice_order'];rows=old.notice_semantic_rows(t,e,set(p['notice_order']));digest=H(canon(rows));assert digest==p['notice_semantic_sha256']
 old.C['notice_semantic_order_independent']={'donor_rows':rows,'candidate_rows':rows,'donor_semantic_sha256':digest,'candidate_semantic_sha256':digest}
 old.C['notice_donor_actual_exact']={'exact_order':p['notice_order'],'actual_donor_audit_sha256':'fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8'}
 old.ADDS=set();old.CHANGED=set(CHANGED);old.GDCS=set();old.load_donor=current_donor
 def exact_patch(f,changes):
  s=inspect.getsource(f)
  for a,b in changes:
   assert s.count(a)==1,(f.__name__,a);s=s.replace(a,b,1)
  exec(compile(s,'<exact-ridge-guard-one-gdc>', 'exec'),old.__dict__)
 exact_patch(old.layout,[('len(CHANGED)+len(prior[\'scene_proof\'])==46','len(CHANGED)+len(prior[\'scene_proof\'])==49')])
 exact_patch(old.inspect,[('len(oldg)==2','len(oldg)==5')])
 exact_patch(old.final_audit,[("exact bridge+existing helper GDC only, 849 prior UID records and46 scenes/22 notices exact,1759 other old entries exact","exact private native CPU backing, outpost array cache and cold gate five GDC only, 849 prior UID records and46 scenes/22 notices exact,1756 other old entries exact"),("'exact_other_old_entries':1759","'exact_other_old_entries':1756")])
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
 assert R(raw)==a['pack'] and a['entry_count']==1761 and a['uid_count']==849 and a['scene_count']==46 and a['exact_other_old_entries']==1756 and a['changed_old_non_scene']==CHANGED and a['old_uid_raw_records_exact'] and a['all_prior_46_scene_raw_exact'] and a['all_22_notice_bytes_unchanged'] and not a['publish']
 cpu_raw=(donor_path.parent/'actual-cpu-prior-reference.json').read_bytes()
 assert H(cpu_raw)=='b5770bdb86bf538bd6e25ce3d8294d0173ff8180ce1f503c80fb2753d773f92d'
 cpu=json.loads(cpu_raw)
 assert cpu['pack']=={'bytes':57966916,'sha256':'0227d2ced4f2ab70d8b9a8f3d9a4f37d37372efeda0ccf6796fd0f0e6bad9583'} and len(cpu['entries'])==len(a['entries'])==1761 and set(cpu['entries'])==set(a['entries'])
 assert {k for k in a['entries'] if a['entries'][k]!=cpu['entries'][k]}=={'frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v26_current_outpost_stock_presentation.gdc','frontier_v15_civic_crossroads_product_landscape_view.gdc'}
 cold_raw=(donor_path.parent/'actual-cold-prior-reference.json').read_bytes()
 assert H(cold_raw)=='c7996019f1f13745abd631bbe578387c833a40958fa38231bd41bb0741182ebb'
 cold=json.loads(cold_raw)
 assert cold['pack']=={'bytes':57966004,'sha256':'b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0'} and len(cold['entries'])==len(a['entries'])==1761 and set(cold['entries'])==set(a['entries'])
 assert {k for k in a['entries'] if a['entries'][k]!=cold['entries'][k]}=={'frontier_spacious_civic_atlas.gdc','frontier_v22_current_terrain_authority.gdc','frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v26_current_outpost_stock_presentation.gdc'}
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
   row|={'old_sha256':SOURCES[n][0],'old_git_blob':{'frontier_spacious_civic_atlas.gd':'8f20cf6e59d34e26f58ea2e2aff8c3dda7823eb2','frontier_v22_current_terrain_authority.gd':'ee848280e2a472151d23a6847c479210bade41c7'}[n]}
  inherited['overlay_rows'][n]=row
 inherited['candidate_source_manifest_sha256']=source_sha;inherited['actual_4p_native_direct_cpu_backing_source_identity']=True
 result=p|a|{'source_manifest_sha256':source_sha,'source_overlay_binding':inherited,'source_overlay_binding_sha256':H(canon(inherited)),'actual_native_direct_cpu_backing_4p_scope_qualified':True,'actual_native_direct_cpu_paid_scope_sha256':H(paid),'actual_native_direct_cpu_apron_scope_sha256':H(scout),'actual_native_direct_cpu_backing_default_optout_unchanged':True,'actual_outpost_native_local_array_cache_scope_qualified':True,'actual_outpost_native_array_cache_independent_scope_sha256':H(cache_proof),'actual_outpost_native_cache_default_off':True,'actual_prior_cpu_backing_pck_sha256':cpu['pack']['sha256'],'actual_prior_cpu_backing_1758_other_rows_exact':True,'actual_prior_cold_gate_1757_other_rows_exact':True,'actual_prior_cold_gate_pck_sha256':cold['pack']['sha256'],'actual_prior_cold_gate_reference_sha256':H(cold_raw),'actual_cold_gate_prior_signed_browser_receipt_sha256':'9307b506ab574ecfb702f56072703b460b9d06a7b2b45d377bf2b60165361612','actual_cpu_backing_prior_signed_browser_pair_receipt_sha256':'dc8d05c801499b013810e707a6e7aa21aca8740fa35aa6f63a82529b484179f2','actual_cold_gate_compiled_new_seeded_replay':True,'actual_prior_cpu_backing_reference_sha256':H(cpu_raw),'actual_live_browser_pending':True,'files':{k:R(v) for k,v in all_files.items()},'archive':R(z.read_bytes()),'shells':shellcfg,'old_shell_configs_preserved':True,'release_ready':False,'publish':False}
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
