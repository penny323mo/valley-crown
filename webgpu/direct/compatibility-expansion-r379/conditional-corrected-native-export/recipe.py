#!/usr/bin/env python3
"""Exact R379 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys,struct
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r164-unified-r163-native-actual'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
S=W/PINDATA.get('source_directory','missing-exact-current-source')
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'b64c56eb07aa27f8b068113af90712da32130f6cccc78e681c20e7e3336bf091',D/'r161-canvas-budget.mjs':'99d2f6d1af1efbf50d8b9b44ef03fbc3064f16e54a4e545aab963c001c3ba454'}
STEM='frontier-r379-native-playable-private'; ENTRY='frontier-four-r379-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
WIRE='vc-r83-four-watchdog-pulse-transition/1'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def sri(p):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(p))).decode()
def get(p):return json.loads(p.read_text())
def write(p,d):
 with p.open('x') as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n')
def scan(p):
 r={}
 for x in sorted(p.rglob('*')):
  need(not x.is_symlink(),'no source symlink')
  if x.is_file():r[x.relative_to(p).as_posix()]=sha(x)
 return r
def sub(r,n):return {k:v for k,v in r.items() if n=='full' or n=='source' and not k.startswith('.godot/') or n=='import' and k.startswith('.godot/imported/')}
FLAGS=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer', '--r263-original-fort-masonry-private','--r272-private-six-balanced-web']
SOURCE_RECIPE=W/'vc-r379-integrated-product-prep/source-receipt.json'
PRIOR_ART_RECIPE=W/'vc-r177-helmet-berry-progressive-source-prep/receipt.json'
PRIOR_SOURCE=W/'vc-r366-integrated-private-source'
PACK_BASE_SOURCE=W/'vc-r366-integrated-private-source'
BASE_SOURCE=PRIOR_SOURCE
SEMANTIC=S
BASE_SEMANTIC=BASE_SOURCE
def uid_rows(data):
 need(len(data)>=4,'actual uid cache framing');n=struct.unpack_from('<I',data)[0];need(1<=n<=20000,'actual bounded UID count')
 at=4;rows={};used=set()
 for _ in range(n):
  need(at+12<=len(data),'actual UID record header');uid,size=struct.unpack_from('<QI',data,at);at+=12
  need(0<size<=8192 and at+size<=len(data),'actual UID record extent');path=data[at:at+size].decode('utf-8','strict');at+=size
  need(path.startswith('res://') and path not in rows and uid not in used,'actual unique UID/path');rows[path]=uid;used.add(uid)
 need(at==len(data),'actual UID trailing bytes');return rows
def both_cap_sources(caps):
 return 'ResourceLoader.load(Source,"PackedScene")' in caps and 'ResourceLoader.load(CapSource,"PackedScene")' in caps and 'R317PackedPins' in caps and '_r317_auth_sources' in caps
def validate_font_payload(data,raw):
 import zstandard
 need(data[:4]==b'RSCC' and len(data)<2*1024**2,'actual packed compressed FontFile resource')
 mode,block,size=struct.unpack_from('<III',data,4);need(mode==2 and block==4096 and 0<size<2*1024**2,'bounded packed Godot Zstd resource')
 n=size//block+1;need(16+n*4<=len(data),'actual packed font block table')
 lengths=struct.unpack_from(f'<{n}I',data,16);at=16+n*4;rows=[]
 for length in lengths:
  need(0<length and at+length<=len(data),'actual packed font compressed block extent')
  rows.append(zstandard.ZstdDecompressor().decompress(data[at:at+length],max_output_size=block));at+=length
 expanded=b''.join(rows);need(len(expanded)==size and data[at:]==b'RSCC' and b'FontFile' in expanded[:256] and expanded.count(raw)==1,'exact original OTF embedded once in packed FontFile')
 return bsha(expanded)
def prior_active_art(p):
 for name,pins in [('R317 cap',PINDATA['r317_packed_pins']),('R316 worker',PINDATA['r316_worker_packed_pins'])]:
  for k,h in pins.items():need(bsha(p.read(k))==h,'exact actual prior '+name+' packed '+k)
def validate_pine(p):
 import zstandard
 src='art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin';binary='art/native-r82-environment/r332-pine-4k-crop-alpha-aware-full-mips.bin';prov='art/native-r82-environment/R332-PINE-ALPHA-MIP-PROVENANCE.json'
 a=p.read(src);z=p.read(binary);j=json.loads(p.read(prov));need(bsha(a)=='2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4' and bsha(z)==PINDATA['new_pine_raw_pins'][binary] and len(z)==1593316 and j['original']['sha256']==bsha(a),'exact original pine and compressed derived source')
 data=zstandard.ZstdDecompressor().decompress(z,max_output_size=7614332);need(len(data)==7614332 and bsha(data)==j['raw_sha256']=='d4391d3378ed304d600cf6827a074e453cf8533e79755606e77c5f9fa80d84d0' and j['lower_mip_count']==10 and j['actual_top_alpha_unchanged'] and j['actual_top_visible_rgba_unchanged'],'exact derivative raw eleven levels and prior alpha proof')
 return {'original_source_sha256':bsha(a),'compressed_sha256':bsha(z),'provenance_sha256':bsha(p.read(prov)),'actual_decompressed_sha256':bsha(data),'actual_decompressed_bytes':len(data),'exact_original_visible_alpha_provenance':True}
def validate_retained_timber_source(source,previous):
 from PIL import Image
 rr=W/'vc-r353-six-original-timber-aux-prep/actual-raw-pair-receipt.json';need(sha(rr)==PINDATA['retained_timber_raw_receipt_sha256'],'exact original CC0 timber source pair receipt')
 rv=get(rr);need(rv['both_original_2048x2048'] and rv['actual_pair_bytes']==3662178 and rv['new_explicit_raw_export_entries']==PINDATA['retained_timber_raw_assets'] and not rv['actual_PCK'] and not rv['actual_runtime'],'exact original timber provenance previously packed')
 for k,h in PINDATA['retained_timber_raw_pins'].items():
  p=S/'project'/k;v=rv['new_explicit_raw_export_entries'][k]
  need(source[k]==previous[k]==h==sha(p)==v['sha256'] and p.stat().st_size==v['bytes'],'exact preserved retained original timber '+k)
  with Image.open(p) as im:need(im.size==(2048,2048) and im.format=='JPEG','exact original timber JPEG dimensions '+k)
 need(len(PINDATA['retained_timber_raw_pins'])==2 and (S/'project/export_presets.cfg').read_text().count('art/native-r80-paid-halls/*.bin')==1,'exact existing raw export filter admits both preserved original timber JPEGs once')
 return rv
def validate_new_slate_source(source,previous):
 from PIL import Image
 rr=W/'vc-r359-keep-original-slate-prep/raw-originals-receipt.json';need(sha(rr)==PINDATA['actual_new_raw_receipt_sha256']=='40fcdd11a2cf65720e906ea453adfe5c97d995b46de8bf0534701a1efa0076bb','exact two existing source original CC0 roof-slate maps acquisition receipt')
 rv=get(rr);need(rv['actual_pair_bytes']==3707273 and rv['no_upscale_or_derivative'] and not rv['actual_import'] and not rv['actual_runtime'] and rv['raw_additions'].keys()==PINDATA['actual_new_raw_assets'].keys(),'exact source-only original slate pair provenance')
 for k,h in PINDATA['actual_new_raw_asset_pins'].items():
  v=rv['raw_additions'][k];p=S/'project'/k;origin=W/v['source'];need(k not in previous and source[k]==h==sha(p)==sha(origin)==v['sha256'] and p.stat().st_size==v['bytes']==PINDATA['actual_new_raw_assets'][k]['bytes'] and v['license']=='CC0 1.0' and v['original_dimensions']==[2048,2048],'exact current source original slate '+k)
  with Image.open(p) as im:need(im.size==(2048,2048) and im.format=='JPEG','exact new original slate JPEG '+k)
 need(len(PINDATA['actual_new_raw_asset_pins'])==2 and (S/'project/export_presets.cfg').read_text().count('art/native-r80-paid-halls/*.bin')==1,'exact existing immutable raw filter admits both official slate original maps')
 return rv

def exact_pack_changes(source):
 prior=BASE_SOURCE/'actual-source-files.json';need(sha(prior)=='fbd5004a8a8a4e822fd45f1f924cc948632a9b72bbda84a575bb1a3a4c29e241','exact actual R366 source ledger')
 prev=get(prior);c=sub(source,'source');rows={k:{'before':prev.get(k),'after':c.get(k)} for k in set(prev)|set(c) if prev.get(k)!=c.get(k)}
 need(rows==PINDATA['pack_delta_against_actual_r366'] and len(rows)==8 and all(k.endswith('.gd') for k in rows) and all(v['before'] and v['after'] for v in rows.values()),'exact eight existing scripts closed delta')
 return rows
def audit_source():
 need(PINFILE.is_file() and PINDATA.get('actual_r379_import_frozen') is True and SRC_SHA and IMPORT_SHA,'HOLD future exact actual R379 import must be frozen')
 for path,h in PINS.items():need(sha(path)==h,'exact tool/source '+str(path))
 from freeze_after_actual_import import inspect_actual
 r,s,i,delta=inspect_actual(S,SRC_SHA,IMPORT_SHA)
 need(sha(SOURCE_RECIPE)==PINDATA['source_overlay_receipt_sha256'] and i['source_files_sha256']==PINDATA['source_files_sha256'] and i['import_files_sha256']==PINDATA['import_files_sha256'] and i['full_files_sha256']==PINDATA['full_files_sha256'] and i['actual_uid_semantic_map_sha256']==PINDATA['actual_uid_semantic_map_sha256'] and delta==PINDATA['pack_delta_against_actual_r366'],'future actual pins match independent inspection')
 exact_pack_changes(r)
 need(len(FLAGS)==16 and FLAGS[-2:]==['--r263-original-fort-masonry-private','--r272-private-six-balanced-web'],'exact unchanged private flags')
 verify_prior_art()
 return r
def fresh(p,cost):
 p=p.absolute();need(not p.exists() and p.parent.is_dir() and p.is_relative_to(W),'fresh isolated scratch only')
 need(shutil.disk_usage(p.parent).free>=cost+128*1024**2,'disk guard')
 p.mkdir();return p
def fixture_names(source):
 return sorted(k for k in source if k.endswith('.gd') and re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.gd$',k,re.I))
def preset(p,source):
 text=p.read_text();need(text.count('include_filter="')==1 and text.count('exclude_filter="')==1,'exact preset anchors')
 # Old inherited r35/r36/r37 SceneTree proofs also explicitly excluded.
 names=fixture_names(source)+[FIX.name];include=[]
 for n in names:include.extend([n,n+'.uid'])
 m=re.search(r'^exclude_filter="([^"]*)"$',text,re.M);need(m,'exact exclusion')
 old=m.group(1).split(',');new=old+[x for x in include if x not in old]
 text=text[:m.start(1)]+','.join(new)+text[m.end(1):]
 im=re.search(r'^include_filter="([^"]*)"$',text,re.M);need(im,'exact raw include anchor')
 names=im.group(1).split(',');n='candidate-layout-balanced-r218.json';need(names.count(n)==1 and n in source,'exact explicit R218 manifest raw already included once')
 return text
def validate_post(project,source):
 r=scan(project);s=sub(r,'source');i=sub(r,'import');old=sub(source,'source');old['export_presets.cfg']=bsha(preset(S/'project/export_presets.cfg',source).encode())
 need(all(s.get(k)==v for k,v in old.items()),'source unexpectedly changed during export')
 need(all(k.endswith('.gd.uid') and k.removesuffix('.uid') in old for k in s.keys()-old.keys()),'unexpected added source')
 need(i==sub(source,'import'),'exact actual R379 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack
 p=Pack(path);prior=Pack(pathlib.Path('/tmp/vc-r366-native-export-artifacts/output/frontier-r366-native-playable-private.pck'))
 receipt=W/'vc-r366-split-native-only-export/export-receipt.json';need(sha(receipt)=='f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2' and sha(prior.path)==get(receipt)['pack_sha256']==PINDATA['prior_pack_sha256'],'exact actual R366 byte comparator')
 old=get(receipt)['audit'];delta=exact_pack_changes(source);expected_gdc={prior.remap(k) for k in delta if k.endswith('.gd')};shader='frontier_r142_six_ground.gdshader';need(len(expected_gdc)==8 and all(k.endswith('.gd') for k in delta),'exact compiled script delta scope; every raw shader retained')
 need(set(p.entries)==set(prior.entries),'exact full runtime resource path set retained')
 changed={k for k in p.entries if bsha(p.read(k))!=bsha(prior.read(k))}
 scene_changes=changed-expected_gdc
 allowed={'.godot/exported/133200997/export-0de862f8063d83513ef3b67f919bf3b5-frontier_r46_parallel_fronts_view.scn':(717,541),'.godot/exported/133200997/export-d1fc1255a90bb8c6da5f646fec466a89-frontier_r62_duel_art_view.scn':(707,531)}
 # Only the two already observed same-length scene serializer entropy fields may change.
 need(expected_gdc<=changed and scene_changes<=set(allowed),'actual exact pack delta, unknown changed paths HOLD')
 scene_detail={}
 for k in sorted(scene_changes):
  a,b=prior.read(k),p.read(k);n,offset=allowed[k];need(len(a)==len(b)==n and a[:offset]==b[:offset] and a[offset+4:]==b[offset+4:] and b.startswith(b'RSRC'),'only exact known scene serializer 4-byte field '+k)
  scene_detail[k]={'bytes':n,'offset':offset,'prior_bytes':a[offset:offset+4].hex(),'current_bytes':b[offset:offset+4].hex(),'actual_source_scene_unchanged':True}
 compiled={k for k in p.entries if k.endswith('.gdc')};shaders={k for k in p.entries if k.endswith('.gdshader')};need(len(compiled)==752 and len(shaders)==45 and changed&compiled==expected_gdc and not changed&shaders,'exact 752 compiled/45 shader closure')
 need(all(p.remap(k)==prior.remap(k) and p.read(p.remap(k)).startswith(b'GDSC') for k in delta if k.endswith('.gd')),'actual eight changed compiled native scripts')
 need(bsha(p.read(shader))==source[shader]==bsha(prior.read(shader)),'actual exact retained ground shader source identity')
 script=(S/'project/frontier_r142_six_materials.gd').read_text();need('const SHADER_SHA="'+source[shader]+'"' in script,'actual source owner exact ground shader digest')
 raw=old['raw_native_hd_sources'];imports=old['packed_imports'];need(len(raw)==151 and sum(k.endswith('.bin') for k in raw)==82 and len(imports)==405 and all(source[k]==v==bsha(p.read(k)) for m in (raw,imports) for k,v in m.items()),'all actual scoped raw and imported asset bytes retained')
 uid=p.read('.godot/uid_cache.bin',1024*1024);need(bsha(uid)==source['.godot/uid_cache.bin']==PINDATA['uid_cache_sha256'] and len(uid_rows(uid))==1201 and uid_rows(uid)==get(S/'actual-uid-path-map-files.json'),'exact unchanged 1201 packed UID identity')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 # Prior audit fields describe inherited immutable exact pack content, only changed compile records and shader facts are overwritten.
 import copy
 out=copy.deepcopy(old);c=out['compiled_resources']
 for k in delta:
  if k.endswith('.gd'):
   v=p.read(p.remap(k));c['compiled_scripts'][k]={'remap':p.remap(k),'bytes':len(v),'sha256':bsha(v)}
 c['actual_r379_changed_prior_compiled_paths']=sorted(expected_gdc);c['actual_r379_retained_compiled_count']=744;c['actual_r379_retained_raw_shader_count']=45;c['actual_r379_changed_shader_paths']=[];c['actual_r379_exact_scene_serializer_metadata_changes']=scene_detail;c['actual_r379_all_other_runtime_entries_byte_identical']=True;c['directory_offset']=p.header['directory_offset'];c['entry_count']=len(p.entries)
 c['actual_retained_six_ground_shader_sha256']=source[shader]
 c['explicit_six_scene_sha256']=bsha(p.read(p.remap('frontier_r46_parallel_fronts_view.tscn')))
 out['actual_semantic_uid_source_receipt_sha256']=IMPORT_SHA;out['actual_R379_native_runtime_proven']=False
 return out
def immutable_art_link(k):
 # Only original art data formats consumed read-only by engine export.
 # Never link project source/config/editor metadata/UID/imported cache.
 return k.startswith('art/') and pathlib.Path(k).suffix.lower() in {'.bin','.jpg','.jpeg','.png','.webp','.glb','.gltf','.bmp','.tga','.exr','.hdr','.dds','.ktx','.ktx2','.ogg','.wav','.mp3','.ttf','.otf'}
SPLIT_SCHEMA='vc-private-native-split-storage/1'
TMP=pathlib.Path('/tmp').resolve()
def _direct_tmp_dir(p):
 p=p.absolute();need(p.parent==TMP and p.name.startswith('vc-r') and p.resolve()==p and not p.is_symlink(),'explicit direct authorized /tmp artifact/stage directory')
 return p
def _storage_record(out):
 f=out/'split-output-location.json';need(f.is_file() and not f.is_symlink(),'actual split output location ledger')
 j=get(f);need(j['schema']==SPLIT_SCHEMA and j['control_root']==str(out.absolute()) and j['source_receipt_sha256']==SRC_SHA and j['import_receipt_sha256']==IMPORT_SHA and j['actual_artifact_root_device']==_direct_tmp_dir(pathlib.Path(j['artifact_root'])).stat().st_dev and j['actual_control_root_device']==out.stat().st_dev,'exact split storage lineage')
 root=_direct_tmp_dir(pathlib.Path(j['artifact_root']));need(root.is_dir() and (root/'output').is_dir() and (root/'output').resolve()==root/'output','actual closed artifact location')
 return root/'output',sha(f),j
def artifact_dir(out):return _storage_record(out)[0]
def fresh_stage(p,copy_bytes):
 p=p.absolute();need(p.parent in (W,TMP) and p.name.startswith('vc-r') and p.resolve()==p and not p.exists(),'fresh explicit workspace or /tmp private stage')
 need(shutil.disk_usage(p.parent).free>=copy_bytes+64*1024**2,'private stage space guard')
 p.mkdir();return p
def disk_plan():
 r=audit_source();base=S/'project';prior=W/'vc-r366-split-native-only-export/export-receipt.json'
 need(sha(prior)=='f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2','exact prior R366 export')
 workspace_need=sum((base/k).stat().st_size for k in r if not immutable_art_link(k))+Z.stat().st_size+128*1024**2
 tmp_need=sum(v['bytes'] for v in get(prior)['files'].values())+sum((base/k).stat().st_size for k in r if k.startswith('art/') and k not in get(BASE_SEMANTIC/'actual-source-files.json'))+sum((base/k).stat().st_size for k in PINDATA['actual_new_imports'])+4*1024**2+128*1024**2
 fw=shutil.disk_usage(W).free;ft=shutil.disk_usage(TMP).free
 return {'workspace_required':workspace_need,'workspace_free':fw,'tmp_required':tmp_need,'tmp_free':ft,'guard_pass':fw>=workspace_need and ft>=tmp_need,'actual_export':False}
def export(out,artifact_root):
 r=audit_source();base=S/'project'
 linked={k:v for k,v in r.items() if immutable_art_link(k)}
 copied_bytes=sum((base/k).stat().st_size for k in r if k not in linked)
 prior_export=W/'vc-r366-split-native-only-export'/'export-receipt.json';need(sha(prior_export)=='f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2','exact prior R366 actual export sizing');prior_output=get(prior_export)['files']
 # Reserve actual prior output size plus full new source raw chainmail size,
 # template, independent mutable/cache source, and headroom. No retries.
 output_reserve=sum(x['bytes'] for x in prior_output.values())+sum((base/k).stat().st_size for k in PINDATA['actual_new_imports'])+4*1024**2
 # Independently reserve each filesystem BEFORE allocating either.
 artifact_root=_direct_tmp_dir(artifact_root)
 need(not artifact_root.exists(),'fresh explicit /tmp artifact destination, no overwrite')
 need(artifact_root.parent.stat().st_dev!=W.stat().st_dev,'distinct output filesystem required')
 # New exact raw paths beyond previous actual pack conservatively included
 # in output reserve; actual export receipt records true byte size only.
 output_reserve+=sum((base/k).stat().st_size for k in r if k.startswith('art/') and k not in get(BASE_SEMANTIC/'actual-source-files.json')) if 'PRIOR_SOURCE' in globals() else 0
 need(shutil.disk_usage(TMP).free>=output_reserve+128*1024**2,'actual /tmp output headroom')
 out=fresh(out,copied_bytes+Z.stat().st_size)
 artifact_root.mkdir();(artifact_root/'output').mkdir()
 write(out/'split-output-location.json',{'schema':SPLIT_SCHEMA,'control_root':str(out),'artifact_root':str(artifact_root),'source_receipt_sha256':SRC_SHA,'import_receipt_sha256':IMPORT_SHA,'actual_control_root_device':out.stat().st_dev,'actual_artifact_root_device':artifact_root.stat().st_dev,'reserved_output_bytes':output_reserve,'actual_public':False})
 p=out/'project';p.mkdir()
 for k,h in r.items():
  src=base/k;dst=p/k;dst.parent.mkdir(parents=True,exist_ok=True)
  if k in linked:
   os.link(src,dst)
   need(src.stat().st_ino==dst.stat().st_ino and src.stat().st_dev==dst.stat().st_dev,'verified original art link '+k)
  else:
   shutil.copy2(src,dst)
   need(src.stat().st_ino!=dst.stat().st_ino or src.stat().st_dev!=dst.stat().st_dev,'independent mutable source/cache '+k)
 need(scan(p)==r,'exact independent mutable/cache copy and immutable original art links')
 write(out/'immutable-art-link-ledger.json',{'schema':'vc-r379-exact-export-immutable-art-link-ledger/1','linked_source_sha256':linked,'actual_link_count':len(linked),'actual_copied_bytes':copied_bytes,'all_imported_cache_files_independent':True,'all_mutable_source_and_config_independent':True})
 (p/'export_presets.cfg').write_text(preset(p/'export_presets.cfg',r))
 for name in ['data','cache','config']:(out/name).mkdir()
 t=out/'data/godot/export_templates/4.6.3.stable';t.mkdir(parents=True);shutil.copy2(Z,t/Z.name);need(sha(t/Z.name)==PINS[Z],'template exact')
 env=dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'))
 log=out/'export.log'
 with log.open('x') as f:run=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--export-release','Web',str(artifact_dir(out)/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240)
 (out/'export.exit').write_text(str(run.returncode)+'\n')
 # Validate every linked origin after actual export even on a failed process.
 need(all(sha(base/k)==h for k,h in linked.items()),'actual frozen linked art origin bytes unchanged after one export')
 need(run.returncode==0 and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()),'actual export clean')
 seal_existing(out)
def seal_existing(out):
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r379-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R379 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',text),'actual clean already executed export process')
 need((artifact_dir(out)/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'exact R379 frozen source including original art and copied imported cache')
 ledger=out/'immutable-art-link-ledger.json'
 if ledger.is_file():
  z=get(ledger);need(z['linked_source_sha256']=={k:v for k,v in r.items() if immutable_art_link(k)} and all(sha(S/'project'/k)==v for k,v in z['linked_source_sha256'].items()) and z['all_imported_cache_files_independent'] and z['all_mutable_source_and_config_independent'],'exact immutable original art link ledger/frozen source')
 pack=artifact_dir(out)/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(artifact_dir(out)/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r379-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'actual_source_materialization_sha256':SRC_SHA,'actual_corrected_source_recipe_sha256':sha(SOURCE_RECIPE),'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in artifact_dir(out).iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'actual_import_receipt_kind':'actual_clean_R379_semantic_import_all_1201_UID_identities_and_order_preserved','exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r127_actual_browser_receipt_sha256':'f410688d4b26a669fb97a7bf77bf25027d5f8556bafde91a689d5bedbffb202b','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False,'actual_r261_compact_runtime_verified':False,'actual_r272_web_raster_fix_verified':False,'actual_native_masonry_scope':verify_masonry(),'prior_R257_model_only_save_sha256':'c625c1c1f404774e77f77a6fc24d1279080a0f8f3948e124118c5749f0efb994'}
 if ledger.is_file():q['immutable_art_link_ledger_sha256']=sha(ledger)
 q['split_output_location_sha256']=_storage_record(out)[1];q['artifact_storage_scope']='actual_tmp_output_workspace_independent_source';write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r379-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'] and q['split_output_location_sha256']==_storage_record(out)[1],'actual clean export process receipt and exact artifact location')
 if 'immutable_art_link_ledger_sha256' in q:need(sha(out/'immutable-art-link-ledger.json')==q['immutable_art_link_ledger_sha256'],'exact immutable original art links receipt')
 need({x.name:row(x) for x in artifact_dir(out).iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=artifact_dir(out)/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
def verify_masonry():
 f=W/'vc-r269-integrated-private-source/actual-native-masonry-receipt.json';need(sha(f)==PINDATA['actual_native_masonry_sha256']=='6b59f1028e4cf487548ed155a0b57d7808a5e4714176ab9b68d4c26772e92295','exact prior R269 actual native masonry receipt')
 j=get(f);a=j['actual'];log=f.parent/'actual-native-masonry.log';ck=f.parent/'actual-native-masonry-check.log'
 need(j['schema']=='vc-r269-actual-native-masonry-material-proof/1' and j['actual_native_exit']==0 and j['actual_source_receipt_sha256']=='88c6399a3b85aeffb3b2cab577f619f5c83cd52971fc1392c4f76025d17e81f3' and j['actual_import_receipt_sha256']=='453cc88b3f6085fe01353dc061d193b75ddd885a4d9d650ee56dfea5054b17ad' and j['actual_complete_source_and_cache_unchanged'] and not j['actual_raster'] and not j['actual_browser'] and not j['actual_phone'] and not j['public'] and sha(log)==j['actual_native_log_sha256'] and sha(ck)==j['actual_native_check_sha256'] and (f.parent/'actual-native-masonry.exit').read_text().strip()=='0' and (f.parent/'actual-native-masonry-check.exit').read_text().strip()=='0','current native proof source exact, no Web/raster/phone')
 marker='R269_NATIVE_MASONRY ';rows=[json.loads(x[len(marker):]) for x in log.read_text().splitlines() if x.startswith(marker)]
 need(len(rows)==1 and rows[0]==a and a['pass'] and not a['failures'] and a['actual_triangles']==9766 and a['actual_model_same'] and not any(a[k] for k in ('actual_fixture_grants','actual_fixture_fog_change','actual_fixture_position_change')),'actual native masonry no fixture change')
 r=a['actual_receipt']['r263_original_fort_masonry'];need(r['actual_current_bound'] and r['actual_existing_diffuse_reused'] and [x['triangles'] for x in r['actual_roles']]==[7232,400,2134] and all(x['same_original_mesh_pose_layers_shadows'] and [x['diffuse_pixels'],x['normal_pixels'],x['arm_pixels']]==[2048,2048,2048] for x in r['actual_roles']),'actual original 2K masonry materials on current native 9766 triangles')
 return {'actual_prior_R269_native_masonry_receipt_sha256':sha(f),'actual_prior_R269_native_masonry_verified':True,'actual_prior_R269_native_masonry_triangles':9766,'actual_prior_R269_native_masonry_map_pixels':2048,'actual_current_native_masonry_verified':False,'actual_current_native_masonry_web_verified':False,'actual_current_native_masonry_raster_verified':False}
def verify_prior_art():
 raw=W/'vc-r160-four-integrated-slate-private-source'/'actual-native-five-role.log';ck=raw.parent/'actual-native-check.log'
 need(sha(raw)=='55e9d7466102b614724019f5ba3a10c0097b53863b0b7e2c0a4167bc71bb66b4' and sha(ck)=='a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da' and (raw.parent/'actual-native-five-role.exit').read_text().strip()=='0' and (raw.parent/'actual-native-check.exit').read_text().strip()=='0','prior actual R160 five-role native proof')
 prefix='R156_NATIVE_CURRENT_FIVE_ROLE_PROOF ';rr=[json.loads(x[len(prefix):]) for x in raw.read_text().splitlines() if x.startswith(prefix)]
 need(len(rr)==1 and rr[0]['pass'] and not rr[0]['failures'] and rr[0]['actual_current_native_surface_counts']==[1474,2384,349,672,454] and rr[0]['actual_same_native_query_and_skin'] and not rr[0]['actual_raster'] and not rr[0]['actual_browser'],'actual prior five bound role sources only')
 old=W/'vc-r150-native-chainmail-ridge-browser-proof'/'receipt.json';j=get(old);a=j['screenshot']
 need(sha(old)=='c49ff6fc66a40c6e773951d065df8a2f16207a294c1aa00041fc522cef0061b3' and j['pass'] and j['actual_visual_capture_pass'] and a['qualified'] and sha(old.parent/a['path'])=='cf2ebc0008437d5b36b52ca5d431b178208f4c118510df31b58fd995192b2bac' and j['opening_capture_pre']['readback']['native']['view']==j['opening_capture_post']['readback']['native']['view'],'exact actual prior R150 matched opening')
 need(j['actual_close_armored_visual_pass'] and j['actual_scout_move_native']['id']==8 and not j.get('actual_ridge_visual_pass',False),'actual prior close-up and scout order; ridge raster HOLD not PASS')
 return {'prior_R160_native_five_role_log_sha256':sha(raw),'prior_R150_actual_opening_receipt_sha256':sha(old),'prior_R150_practical_close_scout_order':True,'prior_R150_ridge_raster_pass':False,'actual_current_r359_web_raster_verified':False,'quality_admitted':False}
def verify_corrected_route(receipt,expected,log,check):
 need(sha(receipt)==expected==PINDATA['actual_native_horse_proof_sha256']=='48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775','exact prior actual R229 native paid horse proof')
 j=get(receipt);need(j['schema']=='vc-r234-actual-native-paid-authored-horse-proof/1' and j['source_receipt_sha256']=='8b9350b06e513c8625b7e4b0c1c20433354fc9335a7c1d54ed1f7ea5891ce9d5' and j['import_receipt_sha256']=='f5b73ac23a28eed047a2d5b5a24826562950397de98718867d21cbdfec1f11cd' and j['actual_native_exit']==0 and not j['actual_raster'] and not j['public'] and sha(log)==j['actual_native_log_sha256'] and sha(check)==j['actual_native_check_sha256'],'actual prior R229 native horse source proof only')
 marker='R234_NATIVE_REAL_PAID_HORSE_ART ';rows=[json.loads(x[len(marker):]) for x in log.read_text().splitlines() if x.startswith(marker)]
 need(len(rows)==1 and rows[0]==j['actual'] and rows[0]['pass'],'actual raw prior R229 horse proof')
 a=rows[0];r=a['actual_bind_readback']['actual_current_rows'];w=a['actual_native_move_clip']['current_rows']
 need(not any(a[k] for k in ('fixture_fog','fixture_grants','fixture_positions','fixture_spawn','actual_browser','actual_raster','phone')) and a['horse_payment']['accepted'] and a['horse_payment']['fee']==[43,12,15] and a['actual_training']['native_new_owned_horse_ids']==[37] and len(r)==len(w)==1 and r[0]['actual_current_imported_horse_bind_count']==56 and r[0]['actual_source_triangles']==10444 and r[0]['actual_coat_maps_pixels']==[2048,2048,2048] and w[0]['actual_source_clip']=='Walk' and w[0]['actual_observed_native_motion'] and a['original_visual_restored'],'actual paid source horse geometry/motion only, no Web/raster claim')
 prior=W/'vc-r204-native-private-web-prep/actual-native-material-readback.json';need(sha(prior)=='22e6cd0c66f829a4d85d96a9706c8ebd9d289162ada38fb48310085cef76692a','prior R204 lower-level source proof')
 leather=W/'vc-r229-integrated-private-source/actual-native-worker-leather-receipt.json';ll=leather.parent/'actual-native-leather.log';lc=leather.parent/'actual-native-leather-check.log';need(sha(leather)==PINDATA['prior_native_worker_leather_proof_sha256']=='e2300b0ff4ba36eb6f29a34ea096dec7ef91abf01a42c87f246e77cb0dc2bd71','exact prior actual worker leather native proof')
 l=get(leather);need(l['schema']=='vc-r224-actual-native-worker-leather-proof/1' and l['actual_native_exit']==0 and l['source_receipt_sha256']==j['source_receipt_sha256'] and l['import_receipt_sha256']==j['import_receipt_sha256'] and sha(ll)==l['actual_native_log_sha256'] and sha(lc)==l['actual_native_check_sha256'] and not l['actual_raster'] and not l['public'],'exact prior source/scope only worker leather')
 marker='R224_ACTUAL_WORKER_LEATHER ';rows=[json.loads(x[len(marker):]) for x in ll.read_text().splitlines() if x.startswith(marker)]
 need(len(rows)==1 and rows[0]==l['actual'] and rows[0]['pass'] and not rows[0]['failures'] and not rows[0]['fixture_actor'],'actual prior current native worker proof')
 detail=rows[0]['actual_current_worker_detail']['r224_actual_current_original_leather'];need(detail['actual_source_triangles']==1128 and detail['actual_original_2k_photo_color_normal_rough']==[2048,2048,2048] and detail['actual_same_native_body_skin_animation_tools'] and detail['actual_source_uv_same'],'actual prior 1128 leather role bound')
 return {'actual_prior_R229_paid_horse_native_proof_sha256':expected,'actual_prior_R229_worker_leather_native_proof_sha256':sha(leather),'actual_R379_current_horse_source_verified':False,'actual_R379_current_worker_leather_verified':False,'prior_R204_native_material_proof_sha256':sha(prior),'actual_current_web_verified':False,'actual_current_raster_verified':False}
def stage(out,ex,exsha,route,route_sha,route_log,route_check):
 q=verify_export(ex,exsha);v=verify_prior_art();v.update(verify_corrected_route(route,route_sha,route_log,route_check));v.update(verify_masonry());psha=route_sha
 # Independent stage-only check of the exact current raw shaders in the
 # already sealed pack. No retroactive export receipt mutation.
 from inspect_spacing_pck import Pack
 packed=Pack(artifact_dir(ex)/(STEM+'.pck'))
 actual_shader_bytes={}
 for n in ['frontier_v14_civic_product_district_ground.gdshader','frontier_v14_civic_product_ground.gdshader','frontier_v19_timber_gate_forecourt_ground.gdshader','frontier_r142_six_ground.gdshader','frontier_r296_six_forecourt.gdshader','frontier_r338_beech_crown.gdshader','frontier_r351_six_keep_iron.gdshader']:
  data=packed.read(n);expected=sha(S/'project'/n)
  need(bsha(data)==expected,'actual current packed coherent ground shader '+n);actual_shader_bytes[n]={'sha256':expected,'bytes':len(data)}
 v['actual_current_ground_shaders_packed']=actual_shader_bytes
 v['actual_current_original_timber_raw_packed']={k:{'bytes':len(packed.read(k)),'sha256':bsha(packed.read(k))} for k in PINDATA['retained_timber_raw_pins']}
 need({k:v0['sha256'] for k,v0 in v['actual_current_original_timber_raw_packed'].items()}==PINDATA['retained_timber_raw_pins'],'actual stage independently verifies both retained original timber raw bytes')
 v['actual_current_original_slate_raw_packed']={k:{'bytes':len(packed.read(k)),'sha256':bsha(packed.read(k))} for k in PINDATA['actual_new_raw_asset_pins']}
 need({k:v0['sha256'] for k,v0 in v['actual_current_original_slate_raw_packed'].items()}==PINDATA['actual_new_raw_asset_pins'],'actual stage independently verifies two retained genuine original slate maps')

 out=out.absolute();source_artifacts=artifact_dir(ex)
 transfer_copy=sum(r['bytes'] for n,r in q['files'].items() if not n.endswith('.html')) if source_artifacts.stat().st_dev!=out.parent.stat().st_dev else 0
 out=fresh_stage(out,transfer_copy+8*1024**2);(out/'runtime').mkdir()
 pack=STEM+'-'+q['pack_sha256']+'.pck'
 for n,r in q['files'].items():
  if n.endswith('.html'):continue
  srcfile=source_artifacts/n;dst=out/(pack if n.endswith('.pck') else n)
  need(row(srcfile)==r and not srcfile.is_symlink(),'actual exact original exported file')
  if srcfile.stat().st_dev==out.stat().st_dev:
   os.link(srcfile,dst);need(os.path.samefile(srcfile,dst),'actual same-filesystem immutable hardlink')
  else:
   shutil.copy2(srcfile,dst);need(not os.path.samefile(srcfile,dst),'actual independently copied cross-filesystem output')
  need(row(dst)==r and row(srcfile)==r,'actual source and stage exact byte identity')
 # Passive packet decoder from exact native host; no Three assets.
 hostsource={'host_template_sha256':sha(HOST),'attest_module_sha256':sha(ATTEST),'boot_template_sha256':sha(BOOT),'scope':'native packet readback only; no render/lease/commands'}
 write(out/'passive-host-source.json',hostsource);hsrc=sha(out/'passive-host-source.json')
 host=HOST.read_text()
 for k,val in [('QUALIFIED_PACK_SHA256',q['pack_sha256']),('QUALIFIED_ROUTE_PROOF_SHA256',psha),('QUALIFIED_RENDER_SOURCE_SHA256',hsrc)]:
  marker=k+"=''";need(host.count(marker)==1,'one host pin');host=host.replace(marker,k+"='"+val+"'")
 (out/'runtime/r83-startup-admission.mjs').write_text(host);shutil.copy2(ATTEST,out/'runtime/r65-frame-attest.mjs');shutil.copy2(AIM,out/'runtime/wait-current-four-native-aim-r90.mjs');shutil.copy2(D/'r161-canvas-budget.mjs',out/'runtime/r161-canvas-budget.mjs')
 manifest={'schema':'vc-r379-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'private_user_args':FLAGS,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_art_proof_scope':'prior_R229_native_paid_horse_and_worker_leather_only_not_R379_and_prior_R204_material_not_current','private_web_admitted':[2,4,6],'default_private_web_admitted':[2,4],'explicit_private_six_web_enabled':True,'private_r278_native_fort_round_shoulders_enabled':False,'private_r286_round_shoulder_coping_enabled':False,'private_r293_woodland_existing_r218_scope':True,'private_r296_masonry_existing_r218_r263_scope':True,'private_r301_native_hud_existing_r218_scope':True,'private_r306_caps_existing_r218_r263_scope':True,'private_r305_construction_context_existing_r218_scope':True,'private_r306_native_title_existing_admission_scope':True,'private_r313_atlas_existing_admission_scope':True,'private_r316_title_original_font_scope':True,'private_r316_worker_existing_r218_scope':True,'private_r332_pine_existing_r218_scope':True,'private_r338_beech_existing_r218_scope':True,'private_r341_house_thatch_existing_r218_quality_scope':True,'private_r341_unit_pursuit_existing_r218_scope':True,'private_r345_paid_barracks_masonry_existing_r218_scope':True,'private_r345_military_formation_existing_r218_scope':True,'private_r345_save_copy_no_new_save_authority':True,'private_r354_dense_beech_existing_scope':True,'private_r354_original_ore_keep_masonry_scope':True,'private_r354_native_stop_assault_existing_authority':True,'private_r358_paid_house_phase_art_existing_authority':True,'private_r359_keep_authored_material_vertex_partition':True,'private_r359_native_batch_training_existing_authority':True,'private_r359_native_ai_maintenance_existing_authority':True,'private_r359_six_authored_spear_existing_scope':True,'private_r359_two_early_groves_existing_scope':True,'actual_r359_keep_original_slate_runtime_verified':False,'actual_r359_keep_partition_runtime_verified':False,'actual_r359_native_ai_runtime_verified':False,'actual_r359_native_batch_training_runtime_verified':False,'actual_r359_six_spear_runtime_verified':False,'actual_r359_two_early_groves_runtime_verified':False,'private_r359_house_roof_eligibility_observer_readonly':True,'private_r359_worker_original_leather_existing_scope':True,'private_r359_progressive_beech_existing_scope':True,'actual_r359_paid_house_phase_raster_verified':False,'actual_r359_house_roof_runtime_bound':False,'actual_r359_worker_leather_runtime_bound':False,'actual_r359_early_beech_raster_verified':False,'actual_r354_original_timber_runtime_verified':False,'actual_r354_native_stop_assault_runtime_verified':False,'actual_r354_dense_grove_runtime_verified':False,'actual_r345_masonry_runtime_verified':False,'actual_r345_formation_runtime_verified':False,'actual_r338_beech_runtime_verified':False,'actual_r341_house_roof_runtime_verified':False,'actual_r341_pursuit_runtime_verified':False,'private_r316_placement_existing_r291_scope':True,'private_r317_cap_existing_r218_r263_scope':True,'private_r312_paid_dispatch_existing_r291_scope':True,'private_r366_paid_barracks_slate_wood_existing_authority':True,'private_r366_six_horse_original_coat_existing_authority':True,'private_r366_original_ground_relief_existing_authority':True,'private_r366_native_ai_paid_wood_exchange_existing_authority':True,'private_r379_native_house_roof_completion_existing_authority':True,'private_r379_native_six_archer_original_wool_existing_authority':True,'private_r379_native_woodland_directional_shadow_existing_authority':True,'private_r379_native_daylight_and_shadow_same_light_authority':True,'private_r379_native_six_daylight_existing_authority':True,'private_r379_native_stable_original_timber_existing_authority':True,'private_r379_native_human_exhausted_wood_iron_handoff_existing_authority':True,'actual_r379_native_runtime_verified':False,'actual_r379_native_raster_verified':False,'actual_R379_source_receipt_sha256':SRC_SHA,'actual_R379_semantic_import_receipt_sha256':IMPORT_SHA,'actual_R379_semantic_uid_map_sha256':PINDATA['actual_uid_semantic_map_sha256'],'actual_R379_source_overlay_receipt_sha256':sha(SOURCE_RECIPE),'retained_prior_R366_pack_sha256':PINDATA['prior_pack_sha256'],'private_r267_experimental_horse_tack_enabled':False,'private_default_four':True,'optional_r210_msaa_default_off':True,'optional_r220_ibl_default_off':True,'private_r220_ibl_enabled':False,'private_r252_sky_loading_enabled':False,'private_r255_extended_sky_loading_enabled':False,'private_r261_native_compact_ibl_pulse_enabled':False,'private_r263_original_fort_masonry_enabled':True,'private_r272_web_safe_understory_default':True,'private_r272_native_proof_flag_enabled':False,'actual_r272_web_raster_fix_verified':False,'private_r249_battle_cues_enabled':False,'private_native_direct_six_default_off':True,'private_r219_horse_pilot_enabled':True,'private_r235_paid_horse_readonly_observer_enabled':True,'private_r224_worker_leather_pilot_enabled':True,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs','r161-canvas-budget.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(artifact_dir(ex)/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r379-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r379-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_split_output_location_sha256':_storage_record(ex)[1],'actual_artifact_transfer_mode':'verified_copy' if transfer_copy else 'same_filesystem_hardlink','actual_native_art_proof_sha256':psha,'actual_native_art_proof_kind':'prior actual R229 native paid horse and worker leather source proof only; prior R204 material lineage; no current R379 native/Web/raster proof','native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
 print(sha(out/'stage-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sp=a.add_subparsers(dest='action',required=True)
 e=sp.add_parser('audit');sp.add_parser('disk-plan')
 e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path);e.add_argument('--artifact-root',type=pathlib.Path,required=True)
 e=sp.add_parser('seal-existing');e.add_argument('out',type=pathlib.Path)
 for cmd in ['stage']:
  e=sp.add_parser(cmd);e.add_argument('out',type=pathlib.Path);e.add_argument('export',type=pathlib.Path);e.add_argument('--export-sha',required=True);e.add_argument('--route-receipt',type=pathlib.Path,required=True);e.add_argument('--route-sha',required=True);e.add_argument('--route-log',type=pathlib.Path,required=True);e.add_argument('--route-check-log',type=pathlib.Path,required=True)

 a=a.parse_args()
 try:
  if a.action=='audit':print('source exact',len(audit_source()))
  elif a.action=='disk-plan':print(json.dumps(disk_plan(),sort_keys=True))
  elif a.action=='export':export(a.out,a.artifact_root)
  elif a.action=='seal-existing':seal_existing(a.out)
  else:stage(a.out,a.export,a.export_sha,a.route_receipt,a.route_sha,a.route_log,a.route_check_log)
 except Exception as exc:sys.exit('HOLD: '+str(exc))
