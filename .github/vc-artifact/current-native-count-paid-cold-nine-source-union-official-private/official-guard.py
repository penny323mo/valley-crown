#!/usr/bin/env python3
"""Private official one-GDC source transport; no PCK binary rewriting."""
import sys,hashlib,json,io,zipfile,inspect,copy,stat,re
from pathlib import Path
D=Path(__file__).resolve().parent;P0=D.parent/'civic-crossroads-current-native-v281-ridge-classifier-private-official'
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
B='frontier_v21_crossroads_webgpu_bridge.gd';M='frontier_v15_civic_crossroads_product_landscape_view.gd';CHANGED=sorted([B+'c',M+'c'])
P7=D.parent/'current-native-five-cpu-cold-armour-mounted-union-official-private'
assert H((P7/'official-guard.py').read_bytes())=='6991e6b55f185fdba68d225d6a52930a41586ec0ed9f65f85929193a7c9143ac'
import importlib.util
spec=importlib.util.spec_from_file_location('actual_prior_seven_guard',P7/'official-guard.py');seven=importlib.util.module_from_spec(spec);spec.loader.exec_module(seven)
old=seven.old;prior_source=copy.deepcopy(seven.source);prior_pins=copy.deepcopy(seven.prior_pins);prior_contract=copy.deepcopy(seven.prior_contract)
SOURCES={B:('6f3777140a20dd588e8e14c9400ef3424f37809005a701e45744d8e2009e8f15','033b2e306319319b0984d10164a13c7ae5d155cc73a2d828d2eb34241decc912'),M:('84bd00035b80e38339ef92d0e1e86469082274bb2ff819f9456c5803da125f09','0841158f7d6164da838d5a509ccaa818a274fde793adbe65a1b5a17c8c384987')}
candidates={n:(D/n).read_bytes() for n in SOURCES}
assert len(prior_source)==1768 and all(H(candidates[n])==p[1] and prior_source[n]['sha256']==p[0] for n,p in SOURCES.items())
source=prior_source|{n:R(v) for n,v in candidates.items()}
assert {k for k in source if source[k]!=prior_source[k]}==set(SOURCES)
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
source_sha=H(canon(source));assert source_sha=='2ef4e5a0ec97c5e1bc5930ce63edcdc27c0c1bec4e0fa55f7cf6269beebb5260'
def current_donor(path):
 outer=path.read_bytes();assert R(outer)=={'bytes':67497681,'sha256':'7627084e45c3d061b6596558c2853cdbe268e3e6a2f0a489caf98a099c15eb2f'}
 with zipfile.ZipFile(io.BytesIO(outer)) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
  ab=z.read('reference/reference-audit.json');pb=z.read('pack-audit.json');cb=z.read('cache-application.json');inner=z.read('reference/reference.zip')
 assert H(ab)=='84a3db86118a245d99597cdfd14688a8f453d0c27e0c9620e9e624ed93f70c67' and H(cb)=='852fe5e26faa19e7bade5dc0e9e7f7f7890e8adecea44fbe9c3d6bd094c97598' and H(pb)=='9496eec77147b5d9df7b8998ea84213e2ead277d4e353a3fe161c7f1629dee07' and R(inner)=={'bytes':66762077,'sha256':'aff8292e70aeaf9e29ad96921bc5067e927721d9b02ebfb3ee92fdd91a7354c7'}
 prior=json.loads(ab);pa=json.loads(pb);ca=json.loads(cb)
 assert all(prior[k]==v for k,v in pa.items()) and prior['source_manifest_sha256']=='44d6702fbf8832280a39215c425f16c1e939dfc42448df07091f46282cba36f9'
 assert prior['entry_count']==1761 and prior['uid_count']==849 and prior['scene_count']==46 and prior['source_count']==1768 and not prior['publish'] and not prior['release_ready']
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==60==len(set(z.namelist()))
  files={k:z.read(k) for k in z.namelist()}
 assert {k:R(v) for k,v in files.items()}==prior['files']
 pack=files['index.pck'];assert R(pack)==prior['pack']=={'bytes':57977876,'sha256':'910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8'}
 base,index,t,e=old.parse(pack);assert len(e)==1761 and {k:R(v) for k,v in e.items()}==prior['entries'] and len(old.uid_map(e[old.UID]))==849 and sum(k.endswith('.scn') for k in e)==46
 assert H(e[B+'c'])=='33a2a8793bcb74719bd2a45b843b59f2f296ba3f968c70bc9fb7f8b996adfc0a' and H(e[M+'c'])=='80d72356966a99d6b9c2161f8197fff186778379839a4bae34ed67d27d1b4090'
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
 old.C['notice_donor_actual_exact']={'exact_order':p['notice_order'],'actual_donor_audit_sha256':'84a3db86118a245d99597cdfd14688a8f453d0c27e0c9620e9e624ed93f70c67'}
 old.ADDS=set();old.CHANGED=set(CHANGED);old.GDCS=set();old.load_donor=current_donor
 def exact_patch(f,changes):
  s=inspect.getsource(f)
  for a,b in changes:
   assert s.count(a)==1,(f.__name__,a);s=s.replace(a,b,1)
  exec(compile(s,'<exact-ridge-guard-one-gdc>', 'exec'),old.__dict__)
 exact_patch(old.final_audit,[("exact bridge+existing helper GDC only, 849 prior UID records and46 scenes/22 notices exact,1759 other old entries exact","exact square2 and axial6 paid + restore publication on actual seven-source native donor, 849 prior UID records and46 scenes/22 notices exact,1759 other old entries exact")])
def stage(repo,project):
 seven.stage(repo,project)
 for n,p in SOURCES.items():
  assert H((project/n).read_bytes())==p[0]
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
 for n,b in candidates.items():
  r=inherited['overlay_rows'][n];assert r['new_sha256']==SOURCES[n][0]
  r['new_sha256']=SOURCES[n][1];r['new_git_blob']=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 inherited['candidate_source_manifest_sha256']=source_sha;inherited['actual_live_native_donor_polearm_source_identity']=True;inherited['actual_current_native_mounted_visual_pose_event_source_identity']=True;inherited['actual_count_paid_cold_publication_source_identity']=True
 result=p|a|{'source_manifest_sha256':source_sha,'source_overlay_binding':inherited,'source_overlay_binding_sha256':H(canon(inherited)),'actual_live_native_donor_polearm_scope':True,'actual_current_native_mounted_visual_pose_event_scope':True,'actual_current_native_mounted_visual_pose_event_source_receipt_sha256':'a3148c2313d709c28d4a473f5ec8f16bdd235ccebea58941c5502343b35007aa','actual_prior_seven_source_pck_sha256':'910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8','actual_prior_seven_source_1759_other_pack_rows_exact':True,'actual_count2_6_paid_cold_publication_source_identity':True,'actual_live_browser_pending':True,'files':{k:R(v) for k,v in all_files.items()},'archive':R(z.read_bytes()),'shells':shellcfg,'old_shell_configs_preserved':True,'release_ready':False,'publish':False}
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
