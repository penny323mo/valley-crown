#!/usr/bin/env python3
"""R166 exact frozen source-only private export overlay, never modifies originals.
Run inspect to create an offline recipe. Verify candidate real pack only after
parent's future one export. No tool runtime/export/deployment here.
"""
import sys, pathlib, re, json, hashlib, collections
ROOT=pathlib.Path('/workspace/scratch/539b1a9434de')
SOURCE=ROOT/'vc-r164-unified-r163-native-actual'
EX=ROOT/'vc-r166-native-only-export'
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
PCK=EX/'output/frontier-r166-native-playable-private.pck'
OMIT={
'art/native-r95-lead/cologne-lead-photo-diff-2048.png.bin':(4574003,'76381656476ede2a9b31e58c8c260871e8e8ca9eb776176788c78d1715d5193d'),
'art/native-r95-lead/tevy-castle-lead-lod0-arm-256.png.bin':(54495,'d091f953bd05d916fe52d19b6c50d52e2f85f67faba69afe8e5383140c02ed85'),
'art/native-r95-lead/tevy-castle-lead-lod0-diff-256.png.bin':(14153,'bda7221655e3165a74bbb2c55b6a571cdb8627e6f5090be4aacff680b878e584'),
'art/native-r95-lead/tevy-castle-lead-lod0-normal-256.png.bin':(42203,'caf7fb55f9716b2ac3d1653f20336bffd7fbc89f3e35fe14f0d0749ed0c1684f'),
'art/native-r82-environment/grass_path_2_nor_gl_derived_1k.png.bin':(1996574,'a1225243fbb67d244bf36ab8493c7a961dfbe9f7461f5c3bdd8abf0685d86b12'),
'art/native-r82-environment/leafy_grass_nor_gl_derived_1k.png.bin':(2628644,'c8591f9b01112d33c9227d62ec2a9d0cfccdb08bc7e24c204031d9456c14e957'),
'art/native-r96-forest/pine-leaf-rgba8-full-mips.bin':(5592404,'83857c42ea45b05839905c33272305342774ec4d03dd86fbb96f764eaf580f04')}
BASE_PACK_SHA='f9da155ef6ac80c46b41beab88481f232efe87650a678b470e57647741146121'
SOURCE_SHA='0bcfb030a8818e59682b6e85a6809533f20834f78a48de3f943ea0c29677ebe0'
IMPORT_SHA='324eb90365614678b4177a807deefca0df411d12d81c5a9ce07fc711275ae59b'
SOURCE_MANIFEST_SHA='33820ee682cfad6490d1df374b9a76ff36487d100cebbb6313da7613e7a5163f'
BASE_EX_PRESET_SHA='3f6a3a4b13f190da46cc06c2529afcfbd1fd91ba52c1dbbdd9bfd19010fff4e2'
def need(x,m):
 if not x:raise ValueError(m)
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_manifest():
 need(sha(SOURCE/'materialization.json')==SOURCE_SHA and sha(SOURCE/'actual-import-receipt.json')==IMPORT_SHA,'frozen source/import')
 m=SOURCE/'actual-source-files.json';need(sha(m)==SOURCE_MANIFEST_SHA,'frozen manifest')
 return json.loads(m.read_text())
def filter_private_preset(text,manifest):
 """Invoke ONLY after R166 original recipe's fixture exclusions."""
 need(sha_bytes(text.encode())==BASE_EX_PRESET_SHA,'R166 exact final private preset only; re-audit for newer source')
 for field in ['include_filter','exclude_filter']:need(text.count(field+'="')==1,'unique filters')
 m=re.search(r'^include_filter="([^"]*)"$',text,re.M)
 tokens=m[1].split(',');retain=[]
 for t in tokens:
  if t in {k.rsplit('/',1)[0]+'/*.bin' for k in OMIT}:
   folder=t.rsplit('/',1)[0]+'/'
   retain.extend(k for k in sorted(manifest) if k.startswith(folder) and '/' not in k[len(folder):] and k.endswith('.bin') and k not in OMIT)
  else:retain.append(t)
 text=text[:m.start(1)]+','.join(retain)+text[m.end(1):]
 m=re.search(r'^exclude_filter="([^"]*)"$',text,re.M)
 need(not any(k in m[1].split(',') for k in OMIT),'prior exclusion absent')
 return text[:m.end(1)]+','+','.join(sorted(OMIT))+text[m.end(1):]
def filter_runtime_raw(raw):
 need(len([k for k in raw if k.endswith('.bin')])==66 and all(raw[k]==v[1] for k,v in OMIT.items()),'exact old raw closure')
 return {k:v for k,v in raw.items() if k not in OMIT}
def baseline():
 need(sha(PCK)==BASE_PACK_SHA,'exact actual old pack')
 return Pack(PCK)
def inspect(out):
 m=read_manifest();p=baseline();q=SOURCE/'project'
 need(len(m)==2538,'known source size')
 need(all(sha(q/k)==v for k,v in m.items()),'exact current source bytes')
 # Audit all runtime scripts/scenes/resources/shaders, including all historical
 # packed source; not just current opening or 4P. Raw metadata/license paths stay.
 code_ext={'.gd','.tscn','.tres','.gdshader','.gdshaderinc','.glsl','.cfg','.godot','.gltf'}
 rows={};hits={k:[] for k in OMIT};direct=[]
 for k,h in m.items():
  if pathlib.PurePosixPath(k).suffix not in code_ext or k=='export_presets.cfg':continue
  t=(q/k).read_bytes();rows[k]=h
  for line_no,line in enumerate(t.decode('utf-8',errors='replace').splitlines(),1):
   for n in OMIT:
    name=n.split('/')[-1];stem=name.removesuffix('.bin')
    if stem in line:hits[n].append([k,line_no,line.strip()])
   if re.search(r'FileAccess\.|DirAccess\.|ResourceLoader\.list_directory|ProjectSettings\.load_resource_pack',line):
    direct.append([k,line_no,line.strip()])
 need(not any(hits.values()),'candidate runtime source name appears')
 for k,(n,h) in OMIT.items():
  need(m[k]==h and p.entries[k]['bytes']==n and sha_bytes(p.read(k))==h,'exact archived raw '+k)
 need(all(not k.endswith('.bin') or k in p.entries for k in OMIT),'all candidates actually old pack')
 # Runtime dynamic folder audit: remaining bounded tables, no pattern-selected
 # archive path. Freeze all code above; no inference from file-name absence alone.
 reviewed={}
 for k in ('frontier_r82_native_environment.gd','frontier_r142_six_materials.gd','frontier_r67_duel_product_materials.gd','frontier_r93_pine_photo_detail.gd','frontier_r95_native_lead_roof.gd','frontier_r82_native_architecture.gd','frontier_r121_native_match_router.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_four_manual_slot.gd'):
  reviewed[k]=m[k]
 text=(EX/'project/export_presets.cfg').read_text()
 new=filter_private_preset(text,m)
 (out/'export_presets.private-archive-filter.cfg').write_text(new)
 groups=collections.Counter()
 for k,r in p.entries.items():groups[pathlib.PurePosixPath(k).suffix]+=r['bytes']
 dup=collections.defaultdict(list)
 for k,r in p.entries.items():dup[(r['bytes'],r['md5'])].append(k)
 duplicate_rows=[]
 for (n,md),names in dup.items():
  if len(names)>1:
   hh=set(sha_bytes(p.read(k)) for k in names)
   need(len(hh)==1,'duplicate indexed payload differs')
   duplicate_rows.append({'paths':names,'bytes_each':n,'same_sha256':next(iter(hh)),'potential_bytes':n*(len(names)-1)})
 # exact baseline payloads and paths for future post-export check, including
 # every UID, compiled script, original source map, imported scene and notice.
 retained={k:{'bytes':r['bytes'],'sha256':sha_bytes(p.read(k))} for k,r in p.entries.items() if k not in OMIT}
 (out/'baseline-retained-pack-entry-bytes.json').write_text(json.dumps(retained,sort_keys=True,indent=2)+'\n')
 report={'schema':'vc-r172-private-export-archive-only-plan/1','source_sha256':SOURCE_SHA,'import_sha256':IMPORT_SHA,'source_manifest_sha256':SOURCE_MANIFEST_SHA,'prior_pack_sha256':BASE_PACK_SHA,'prior_pack_bytes':p.size,'prior_pack_entries':len(p.entries),'actual_entry_bytes_by_suffix':dict(groups),'actual_pack_padding_directory_overhead_bytes':p.size-sum(groups.values()),'archive_only_omit':{k:{'bytes':v[0],'sha256':v[1]} for k,v in OMIT.items()},'potential_removed_payload_bytes':sum(v[0] for v in OMIT.values()),'current_raw_bin_count_expected':59,'packed_entry_count_expected':len(p.entries)-len(OMIT),'expected_archive_filter_preset_sha256':sha_bytes(new.encode()),'all_runtime_source_rows_audited':len(rows),'all_runtime_source_sha256':rows,'candidate_name_matches_in_runtime_source':hits,'bounded_dynamic_path_owner_sha256':reviewed,'raw_file_and_directory_api_callsites':direct,'actual_identical_payload_groups':duplicate_rows,'potential_duplicate_payload_bytes_not_removed':sum(r['potential_bytes'] for r in duplicate_rows),'actual_gzip_level1_offline_bytes':238249179,'actual_gzip_level1_savings_bytes':7694249,'gzip_live_serving_unmeasured':True,'all_original_source_paths_retained':True,'all_runtime_resource_remaps_and_imports_retained':True,'actual_new_export':False,'public':False}
 (out/'source-receipt.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
def audit_delta(candidate,retained_manifest):
 p=Pack(candidate);rows=json.loads(retained_manifest.read_text())
 need(set(p.entries)==set(rows),'only exact seven archives may disappear; unexpected entry set delta')
 for k,r in rows.items():
  need(p.entries[k]['bytes']==r['bytes'] and sha_bytes(p.read(k))==r['sha256'],'retained actual pack payload changed '+k)
 need(not set(OMIT)&set(p.entries),'archive actual absent')
 return {'actual_candidate_pack_sha256':sha(candidate),'actual_candidate_pack_bytes':p.size,'actual_entries':len(p.entries),'actual_exact_retained_entry_bytes':True,'actual_removed_entries':sorted(OMIT),'actual_pack_savings_bytes':245943428-p.size,'public':False,'browser':False}
if __name__=='__main__':
 if sys.argv[1]=='inspect':inspect(pathlib.Path(__file__).resolve().parent)
 elif sys.argv[1]=='verify':print(json.dumps(audit_delta(pathlib.Path(sys.argv[2]),pathlib.Path(__file__).resolve().parent/'baseline-retained-pack-entry-bytes.json'),indent=2))
 else:raise ValueError('inspect or verify only')
