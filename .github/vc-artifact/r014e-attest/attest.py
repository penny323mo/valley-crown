#!/usr/bin/env python3
"""One-time actual failed-run PCK attestation, not a fresh export or deployment."""
import hashlib,importlib.util,json,struct,sys,zipfile,stat,re,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
BASE,ARTS,PROJECT,TEMPLATE,OUT=map(Path,sys.argv[1:])
assert not OUT.exists()
H=lambda b:hashlib.sha256(b).hexdigest()
def row(b):return {'bytes':len(b),'sha256':H(b)}
for k,h in {'verify-build.py':'a35ed8f5635f3ce18fa974452fa3f45dbcb41541d2b6d9796442e17dd75ed0c6','scene_fields.py':'52e91c24e023505d8951d4e513706283029edd76e394f35a048aab1df63b75ab','first_profile.py':'8f04b302bf8812b44eb1e338c98212319d27df0d4d122c28615e50676758ff45','verify-ancestor.py':'8c12c1306073026384d69aea25024da1b159c4a30f6a695f2908b4da281011e8'}.items():assert H((BASE/k).read_bytes())==h
sys.path.insert(0,str(BASE.resolve()))
s=importlib.util.spec_from_file_location('v',BASE/'verify-build.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
from first_profile import classify_exact_profile
P=v.P;v.verify_source(PROJECT)
def unpack(id,digest,expected):
 f=ARTS/(str(id)+'.zip');assert H(f.read_bytes())==digest
 with zipfile.ZipFile(f) as z:
  assert len(z.infolist())==len(expected) and set(z.namelist())==set(expected) and z.testzip() is None
  return {k:z.read(k) for k in expected}
final=unpack(17807830252,'7a9883c4fb2d5109cfb54614c21814d477664b9cc2f84f4b3534453b1264d33e',['index.pck'])['index.pck']
first=unpack(17805854398,'69a561f3d5f20179a21b0dbd6f9687dd408fbba48b3e9698bdc16354e0fb1fea',['fresh-official/index.pck','cache-application.json'])
lognames=['cache-application.log','check-flag.exit','check-flag.log','check-only.exit','check-only.log','check-roster.exit','check-roster.log','export.exit','export.log','fresh-export.exit','fresh-export.log','import.exit','import.log','main-ancestry-final.json','main-ancestry-initial.json','main-compare-final.json','main-compare-initial.json','strict-audit.exit','strict-audit.log']
logs=unpack(17806867240,'8ee4a076269061d6546065409cbb120e8ca992b401ddc40d0d300c1b7c0290e6',lognames)
assert all(logs[k].strip()==b'0' for k in lognames if k.endswith('.exit') and k!='strict-audit.exit')
assert logs['strict-audit.exit'].strip()==b'1' and H(logs['strict-audit.log'])=='fed945486e18ebcb7ac848d699f8402085be2f34ef10cff9b3a84e47155f5ebe'
assert b'ACTUAL_PACK_DELTAS []' in logs['strict-audit.log'] and b'AssertionError: deterministic second official export did not reproduce exact prior pack' in logs['strict-audit.log']
# Actual prior CI compared approved immutable source as ancestor of actual
# activation. Re-validate both exact raw comparison responses.
s=importlib.util.spec_from_file_location('ancestor',BASE/'verify-ancestor.py');anc=importlib.util.module_from_spec(s);s.loader.exec_module(anc)
ancestry={}
for phase in ('initial','final'):
 r=json.loads(logs['main-ancestry-'+phase+'.json']);assert r['observed_main_tip']=='e5ff0546326f77f6af71e20c048fbff20f252897' and r==anc.verify(r['observed_main_tip'],logs['main-compare-'+phase+'.json'])
 ancestry[phase]=r
assert H(first['fresh-official/index.pck'])=='ab65f3f457d831932d1ec13ba6361dbf584a546f41e28414cb3763ba3e4544d3'
assert H(first['cache-application.json'])=='2ddc5b9ae835f9b5cf4fe397d998f13163409fce40d514c55b45d25b2035ae77'
cache=json.loads(first['cache-application.json'])
assert cache['source_1030_exact'] and not cache['publication'] and cache['first_profile']=='exact_observed_ci_five_angle_words'
assert cache['first_pack']==row(first['fresh-official/index.pck']) and cache['applied_generated_rows']=={k:P['entries'][k] for k in P['canonical_scenes']}
assert cache['exact_cache_archive']['sha256']=='30b0e2d75838021112e7218a968a0188c5796873f139fff42e25f3cd675b1d0a'
assert row(final)=={'bytes':51418288,'sha256':'c676bbe00fff1593379dca86585d4fdb2fa475932f2748c5f649f2ef734e2b05'}
OUT.mkdir();site=OUT/'site';site.mkdir()
# Save exactly the actual downloaded raw PCK; never a byte-mutated
# or re-encoded pack. Verify old strict paths/MD5/indices with old parser.
(site/'index.pck').write_bytes(final);b,entries=v.read(site/'index.pck');actual={k:row(data) for k,data in entries.items()}
assert actual==P['entries'] and len(entries)==1021
# Independently reparse 30 prior + new scene, strict original global
# external reference test unchanged; all actual scene bytes exact.
ids=[];scenes={};hits=[]
for k,data in entries.items():
 if not k.endswith('.scn'):continue
 x,_=v.expand(data)
 if k not in P['canonical_scenes']:scenes[k]=x;continue
 c,f=v.canonical(x);p=P['canonical_scenes'][k]
 assert row(c)==p['canonical'] and row(x)==p['previous_expanded'] and f==p['previous_field']
 scenes[k]=c;ids.extend(f['node_ids'])
assert len(scenes)==33 and len(ids)==len(set(ids))==81
for i in ids:
 needle=struct.pack('<I',i)
 for k,c in scenes.items():assert needle not in c,(k,i)
 for k,data in entries.items():
  if k.endswith('.scn'):continue
  pos=data.find(needle)
  if pos>=0:
   assert k.endswith('.ctex') and actual[k]==P['entries'][k],(k,i)
   hits.append({'id':i,'path':k,'offset':pos})
pattern=re.compile(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b')
for k in P['source']:
 if k.endswith(('.gd','.tscn','.tres')):assert not pattern.search((PROJECT/k).read_bytes())
assert actual['.godot/uid_cache.bin']==P['entries']['.godot/uid_cache.bin'] and struct.unpack_from('<I',entries['.godot/uid_cache.bin'])[0]==488
# Pinned actual structural container proof: only exact observed 20
# notice ordering, exact offset words. Restore canonical comparison in
# memory only and require original full prior SHA; never deliver it.
CP=(D/'container-proof.json').read_bytes();assert H(CP)=='f6379b281491c7b3f966445a0d0ab6258181a702dae1751eb5ab6cd414e6d125';proof=json.loads(CP)
assert proof['prior_pack']==P['prior_pack'] and proof['actual_second_pack']==row(b)
base,index=struct.unpack_from('<QQ',b,24);assert base==112 and index==proof['index_directory_offset']
left,right=proof['physical_notice_block'];assert [left,right]==[51130096,51284656]
n,=struct.unpack_from('<I',b,index);o=index+4;table={}
for _ in range(n):
 k,=struct.unpack_from('<I',b,o);o+=4;name=b[o:o+k].rstrip(b'\0').decode();o+=k
 offset,size=struct.unpack_from('<QQ',b,o);table[name]=(offset,size,o);o+=36
assert o==len(b) and len(table)==1021
rows=proof['rows'];assert len(rows)==20
cursor=left;restored=bytearray(b);restored[left:right]=bytes(right-left)
for k in proof['actual_order']:
 p=rows[k];offset,size,pos=table[k];assert (offset,size,pos)==(p['actual_payload_offset'],p['size'],p['index_offset_word_position'])
 assert k in P['source'] and P['source'][k]==actual[k] and H(entries[k])==p['sha256']
 start=base+offset;end=start+size;assert start==cursor
 cursor=(end+15)//16*16;assert b[end:cursor]==bytes(cursor-end)
 prior=base+p['prior_payload_offset'];restored[prior:prior+size]=entries[k];struct.pack_into('<Q',restored,pos,p['prior_payload_offset'])
assert cursor==right and H(restored)==P['prior_pack']['sha256'] and len(restored)==P['prior_pack']['bytes']
# Official exact Web template and prior actual small runtime files,
# already verified in previous actual CI before raw hash HOLD.
assert H(TEMPLATE.read_bytes())==P['web_release_template_sha256']
with zipfile.ZipFile(TEMPLATE) as z:
 for k,p in P['official_runtime'].items():
  if k in ('index.html','index.pck'):continue
  data=z.read(k.replace('index','godot',1)) if k.endswith(('.js','.wasm')) else (D/'official-runtime-small'/k).read_bytes()
  assert row(data)==p,k;(site/k).write_bytes(data)
text=(D/'official-runtime-small/index.html').read_text();assert row(text.encode())==P['official_runtime']['index.html']
conf,norm,pat=v.shell(text);assert conf==P['official_shell_config'] and H(norm.encode())==P['official_shell_normalized_sha256'] and conf['fileSizes']['index.pck']==len(b)
shells={}
for k,r in P['prior_shells'].items():
 config=conf|{'args':r['args'],'persistentPaths':[]}
 final_html=pat.sub('const GODOT_CONFIG = '+json.dumps(config,separators=(',',':'))+';',text)
 assert H(final_html.encode())==r['sha256'] and v.shell(final_html)[0]==config
 (site/k).write_text(final_html);shells[k]={'args':r['args'],'persistentPaths':[],'sha256':H(final_html.encode()),'sameActualPckSha256':H(b)}
assert len(shells)==8
for name,p in P['licenses'].items():
 data=(PROJECT/name.removeprefix('licenses/')).read_bytes();assert row(data)==p
 f=site/v.safe(name);f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
files={p.relative_to(site).as_posix():row(p.read_bytes()) for p in sorted(site.rglob('*')) if p.is_file()};assert len(files)==52
archive=OUT/'release.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for k in files:
  zi=zipfile.ZipInfo(k,date_time=(2026,12,24,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,(site/k).read_bytes(),compresslevel=6)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None and {k:row(z.read(k)) for k in z.namelist()}==files
receipt={'schema':'vc-r014e-exact-observed-ci-artifact-attestation-v1','scope':'exact actual failed-run official second PCK separately attested from actual retained artifact; original failure preserved, not new export, no public deployment or current pack browser claim','publication':False,'original_failed_run':51681968615,'original_failed_job':159759346093,'original_activation':'e5ff0546326f77f6af71e20c048fbff20f252897','original_failed_artifact_id':17807830252,'original_failed_artifact_sha256':'7a9883c4fb2d5109cfb54614c21814d477664b9cc2f84f4b3534453b1264d33e','source_commit':P['source_commit'],'source_tree':P['source_tree'],'source_count':1030,'actual_pack':row(b),'prior_exact_pack':P['prior_pack'],'all_1021_entry_payloads_exact':True,'all_81_ids_strict_reference_gate':True,'incidental_unchanged_texture_hits':hits,'uid_488_exact':True,'container_proof_sha256':H(CP),'same_prior_canonical_proof_sha256':H(restored),'actual_prior_ci_cache_application_sha256':H(first['cache-application.json']),'original_strict_gate_failure_log_sha256':H(logs['strict-audit.log']),'actual_prior_ci_ancestry':ancestry,'actual_prior_native_checks':1068,'actual_prior_saved_web_receipt_sha256':P['prior_actual_browser_receipt_sha256'],'current_pck_browser_not_yet_tested':True,'official_template_sha256':P['web_release_template_sha256'],'shells':shells,'files':files,'archive':row(archive.read_bytes())}
(OUT/'candidate-audit.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('EXACT_OBSERVED_CI_ARTIFACT_ATTESTATION_ONLY',receipt['actual_pack'],receipt['archive'])
