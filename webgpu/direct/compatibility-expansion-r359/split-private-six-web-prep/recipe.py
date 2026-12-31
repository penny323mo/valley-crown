#!/usr/bin/env python3
"""Exact R359 private native-only export -> independent native proof -> byte-bound stage.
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
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'59a0759ce4708cf5d06ca9a262cda7fa11f11bd23fce9d31a0c3a2f04e3de3ff',D/'r161-canvas-budget.mjs':'99d2f6d1af1efbf50d8b9b44ef03fbc3064f16e54a4e545aab963c001c3ba454'}
STEM='frontier-r359-native-playable-private'; ENTRY='frontier-four-r359-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
SOURCE_RECIPE=W/'vc-r359-integrated-product-prep/source-receipt.json'
PRIOR_ART_RECIPE=W/'vc-r177-helmet-berry-progressive-source-prep/receipt.json'
PRIOR_SOURCE=W/'vc-r358-integrated-private-source'
PACK_BASE_SOURCE=W/'vc-r354-integrated-private-source'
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
 # Deliberately compare against last ACTUAL PCK R354, not unexported R358.
 a=PACK_BASE_SOURCE/'actual-source-files.json';need(sha(a)=='d2091137bcfe21ff37359072f88f846ba445e6164e454cb24bda41fcf7e157f7','exact R354 packed ancestry source ledger')
 prev=get(a);c=sub(source,'source');keys={k for k in set(prev)|set(c) if prev.get(k)!=c.get(k)}
 rows={k:{'before':prev.get(k),'after':c.get(k)} for k in keys}
 need(rows==PINDATA['pack_delta_against_actual_r354'] and len(keys)==11 and sum(k.endswith('.gd') for k in keys)==9 and all(rows[k]['before'] is not None for k in keys if k.endswith('.gd')),'exact cumulative two-overlay delta: nine existing scripts, two new raw slate maps, no intermediate R358 export')
 return rows

def audit_source():
 need(PINFILE.is_file() and PINDATA.get('actual_r359_import_frozen') is True and SRC_SHA and IMPORT_SHA,'HOLD: future actual R359 import must be frozen explicitly before audit/export')
 for path,h in PINS.items():need(sha(path)==h,'exact tool/source '+str(path))
 # Exact final imported current source supplied as frozen parent receipt, not
 # inferred from older proofs or source-only overlay. All source/import/UID
 # bytes independently checked before the one official export.
 source_path=S/PINDATA['source_receipt_name']
 need(sha(source_path)==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA and sha(SOURCE_RECIPE)==PINDATA['source_overlay_receipt_sha256']=='03e85d2b978819e50d6ea46e7d5c69b798c57c6cd2e12d6428107de428495d3d','exact composed R359 source/materialization/import')
 r=scan(S/'project');a=get(source_path);imp=get(S/'actual-import-receipt.json')
 need(a['schema']==PINDATA['source_schema'] and imp['schema']==PINDATA['import_schema'] and not a['public'] and not imp['public'] and imp['source_receipt_sha256']==SRC_SHA and imp['candidate_overlay_receipt_sha256']==sha(SOURCE_RECIPE) and a['candidate_overlay_receipt_sha256']==sha(SOURCE_RECIPE) and imp['shared_mutable_inode_count']==0 and imp['source_count']==2667 and imp['full_count']==3569 and imp['import_count']==810 and not imp['changed_imports'],'exact private current composed source')
 for n in ['source','import','full']:
  f=SEMANTIC/f'actual-{n}-files.json';need(sha(f)==PINDATA[n+'_files_sha256']==imp[n+'_files_sha256'] and get(f)==sub(r,n),'exact frozen current imported '+n)
 pre=get(S/'pre-import-source-files.json');old=sub(r,'source');extra={k:v for k,v in old.items() if k not in pre}
 need(sha(S/'pre-import-source-files.json')==get(SOURCE_RECIPE)['expected_source_files_sha256'] and pre==get(SOURCE_RECIPE.parent/'expected-source-files.json'),'exact composed preimport source')
 need(extra==PINDATA['new_source_sidecar_pins']==imp['new_source_sidecars'] and set(extra)==set(get(SOURCE_RECIPE)['new_source_sidecars']) and old==pre|extra and sub(r,'import')==get(SOURCE_RECIPE.parent/'expected-import-files.json'),'all actual imported sidecar-only source changes, prior imports exact')
 need(imp['actual_import_exit']==0 and (S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.log')==PINDATA['import_log_sha256'] and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',(S/'actual-import.log').read_text()),'actual clean native target importer')
 current_uid=(S/'project/.godot/uid_cache.bin').read_bytes()
 need(bsha(current_uid)==PINDATA['uid_cache_sha256'] and len(uid_rows(current_uid))==PINDATA['uid_count'],'exact current UID cache')
 old_uid_rows=uid_rows((BASE_SOURCE/'project/.godot/uid_cache.bin').read_bytes());new_uid_rows=uid_rows(current_uid)
 # R359 adds no UID paths, no new raw or imported assets.
 base_receipt=BASE_SOURCE/'actual-import-receipt.json';need(sha(base_receipt)==PINDATA['base_semantic_import_receipt_sha256']==imp['base_actual_import_receipt_sha256'],'exact prior actual R358 import (R354 remains last packed export)')
 prior_imp=get(base_receipt)
 need(prior_imp['actual_uid_path_to_id_map_exact'] and prior_imp['actual_uid_records']==1201 and prior_imp['actual_uid_binary_exact'] and prior_imp['actual_uid_added']==0 and prior_imp['actual_uid_changed']==prior_imp['actual_uid_removed']==0 and not prior_imp['actual_uid_serialization_order_changed'],'exact prior R358 source import semantic/raw map unchanged')
 need(imp['actual_uid_path_to_id_map_exact'] and imp['actual_uid_added']==imp['actual_uid_changed']==imp['actual_uid_removed']==0 and imp['actual_uid_records']==1201 and imp['no_import_rerun'] and not imp['actual_uid_serialization_order_changed'],'actual R359 clean import, exact old UID map/order')
 need(new_uid_rows==old_uid_rows and list(new_uid_rows)==list(old_uid_rows) and not get(SOURCE_RECIPE)['expected_new_uid_cache_paths'] and PINDATA['actual_new_uid_cache_rows']==imp['actual_new_uid_cache_rows']=={},'all 1201 retained UID identities and order')
 need(bsha(current_uid)==imp['actual_post_uid_cache_sha256'] and bsha((BASE_SOURCE/'project/.godot/uid_cache.bin').read_bytes())==imp['actual_prior_uid_cache_sha256']==prior_imp['actual_post_uid_cache_sha256'] and bsha(current_uid)==imp['actual_prior_uid_cache_sha256'] and imp['actual_uid_binary_exact'],'exact current R359 and prior raw cache bytes, order unchanged')
 mp=S/'actual-uid-path-map-files.json';need(sha(mp)==PINDATA['actual_uid_semantic_map_sha256']==imp['actual_uid_semantic_map_sha256'] and get(mp)==new_uid_rows and get(BASE_SOURCE/'actual-uid-path-map-files.json')==old_uid_rows,'exact current and prior semantic UID map')
 need(set(imp['actual_metadata_only_changes'])<={'.godot/editor/filesystem_cache10','.godot/uid_cache.bin'},'actual R359 only known editor UID metadata changes')
 for k,v in PINDATA['new_source_sidecar_pins'].items():need(k in get(SOURCE_RECIPE)['new_source_sidecars'] and sha(S/'project'/k)==v and re.fullmatch(r'uid://[a-z0-9]+\s*',(S/'project'/k).read_text()) is not None,'actual exact generated helper UID sidecar')
 font_receipt=W/'vc-r321-integrated-private-source/actual-import-receipt.json';need(sha(font_receipt)=='9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20' and get(font_receipt)['actual_new_font_import_closure']==PINDATA['actual_new_font_import_closure'],'exact previously imported original font receipts retained')
 for k,v in PINDATA['actual_new_font_import_closure'].items():
  need(old[k]==v['source_sha256'] and old[k+'.import']==v['sidecar_sha256'] and r[v['imported_resource_path']]==v['imported_resource_sha256'] and r[v['imported_md5_path']]==v['imported_md5_sha256'],'actual source font binary/dependencies')
  need(validate_font_payload((S/'project'/v['imported_resource_path']).read_bytes(),(S/'project'/k).read_bytes())==v['actual_uncompressed_sha256'],'actual exact original OTF in source FontFile')

 prior=BASE_SEMANTIC/'actual-source-files.json';need(sha(prior)=='6455cbcb533619ccea9e592c9b0e341a2b60e4636080b7e8b796542ece1a402a' and sha(BASE_SOURCE/'actual-import-receipt.json')==PINDATA['base_semantic_import_receipt_sha256'],'exact R358 actual imported base')
 previous=get(prior);sr=get(SOURCE_RECIPE);delta=sr['changed_source']
 need(sr['new_immutable_raw']==PINDATA['actual_new_raw_assets'] and not sr['new_imports'] and not PINDATA['actual_changed_shader_pins'] and set(k for k in set(previous)|set(pre) if previous.get(k)!=pre.get(k))==set(delta)==set(PINDATA['actual_changed_source_pins'])=={'art/native-r80-paid-halls/roof_slates_02_arm_2k.jpg.bin','art/native-r80-paid-halls/roof_slates_02_nor_gl_2k.jpg.bin','frontier_r130_native_armored_spear.gd','frontier_r293_six_woodland.gd','frontier_r301_six_native_hud.gd','frontier_r351_six_keep_materials.gd','frontier_r46_parallel_fronts_ai.gd','frontier_r46_parallel_fronts_view.gd'} and delta==PINDATA['actual_changed_source_pins'],'exact six existing R359 script paths plus two original slate raw maps, no shader/UID/import')
 for k,v in delta.items():need(previous.get(k)==v['before'] and pre[k]==old[k]==v['after'],'exact actual R359 current source delta '+k)
 validate_retained_timber_source(r,previous);validate_new_slate_source(r,previous);exact_pack_changes(r)
 checks=S/'actual-preimport-check-receipt.json';need(sha(checks)==PINDATA['actual_preimport_check_receipt_sha256'],'exact thirteen actual direct parser receipt')
 c=get(checks);need(c['actual_all_pass'] and c['actual_source_sha256']==sr['expected_source_files_sha256'] and c['candidate_overlay_receipt_sha256']==sha(SOURCE_RECIPE) and set(c['checks'])==set(sr['required_direct_parser_checks']),'exact parser check coverage')
 for k,v in c['checks'].items():need(v['exit']==0 and sha(S/v['log'])==v['sha256'],'exact parser exit/log '+k)

 need(len(FLAGS)==16 and FLAGS[-2:]==['--r263-original-fort-masonry-private','--r272-private-six-balanced-web'] and all('r267' not in x and 'r278' not in x and 'r286' not in x and 'r210' not in x and 'r220' not in x for x in FLAGS),'exact standard14 plus existing 4P masonry and explicit six Web flags only')
 need(sub(r,'import')==get(BASE_SEMANTIC/'actual-import-files.json') and old['art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb']=='8b0e3077831790eb904939470d34ca46e138172e6ee3eb07295f345bb7c22310','all 810 prior imports exact and compact source present')
 script=(S/'project/frontier_r178_native_meadow_understory.gd').read_text()
 need('r272_safe_path=OS.has_feature("web") or R272_NATIVE_PROOF_FLAG in OS.get_cmdline_user_args()' in script and 'r272_regular_nodes:Array[MeshInstance3D]' in script,'actual source Web safe bounded regular decorative pool, no additional launch flags')
 need(old['export_presets.cfg']==previous['export_presets.cfg'] and (S/'project/export_presets.cfg').read_text().count('candidate-layout-balanced-r218.json')==1,'explicit exact original R218 raw manifest filter once')
 for k,v in get(SOURCE_RECIPE)['source_component_receipt_pins'].items():need(sha(W/k)==v,'exact source component receipt '+k)
 for k,v in get(SOURCE_RECIPE).get('unchanged_critical_source_pins',{}).items():need(old[k]==previous[k]==v,'exact unchanged critical source '+k)
 for k,v in get(SOURCE_RECIPE)['shader_export_exact_source_pins'].items():need(old[k]==v,'exact current reviewed shader/geometry source pin '+k)
 sr=get(SOURCE_RECIPE)
 need(all(x in FLAGS for x in ('--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer')) and all(x not in FLAGS for x in ('--r210-native-msaa2-private','--r220-native-static-sky-ibl-private','--r252-native-sky-loading-private','--r255-native-sky-extended-loading-private','--r249-native-battle-cues','--r218-native-six-balanced-ore','--r272-native-safe-understory-private')),'masonry-only opt-in, Web safe decorative path default; IBL/AA/cues/direct6 and native proof flag excluded')
 proof_path=W/'vc-r257-isolated-native-save-actual/actual-native-save-receipt.json';v=get(proof_path)
 need(sha(proof_path)=='c625c1c1f404774e77f77a6fc24d1279080a0f8f3948e124118c5749f0efb994' and v['actual']['pass'] and v['actual_native_exit']==0 and not v['public'] and not v['actual_browser'],'prior native model-only save proof only')
 verify_masonry()
 router=(S/'project/frontier_r121_native_match_router.gd').read_text()
 need('const WEB_ADMITTED:Dictionary={2:true,4:true}' in router and 'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}' in router and 'const R272_WEB_ARG="--r272-private-six-balanced-web"' in router and 'r272_web_admission_ready and R272_WEB_ARG in OS.get_cmdline_user_args()' in router and 'FileAccess.get_sha256(R272_MANIFEST)==R272_MANIFEST_SHA' in router,'default two/four unchanged; explicit verified six route only')
 wood=(S/'project/frontier_r293_six_woodland.gd').read_text();castle=(S/'project/frontier_r142_six_detailed_keep.gd').read_text();basekeep=(S/'project/frontier_r78_native_detailed_keep.gd').read_text()
 need('return ParallelScope.active_view(v) and v.sim.r218_identity() and not v.staff_overview' in wood and 'return ParallelScope.active_view(v) and v.sim.r218_identity() and _r263_requested()' in castle and 'R263_FLAG in OS.get_cmdline_user_args()' in basekeep,'new woodland and castle only existing R218/R263 source gates; no extra launch flag')
 hud=(S/'project/frontier_r301_six_native_hud.gd').read_text();view=(S/'project/frontier_r46_parallel_fronts_view.gd').read_text()
 need('return ParallelScope.active_view(v) and v.sim.r218_identity() and super.active(v)' in hud and 'if sim.r218_identity():' in view and 'r301_battle_hud=R301HUD.new()' in view and 'OS.get_cmdline_user_args()' not in hud,'exact HUD existing six scope, no new launch flag')
 need('R299_WEB_PACKED_AUTH' in wood and 'actual_own_selected_observer_scope' in router,'actual current corrected forest and selection readback source')
 caps=(S/'project/frontier_r306_six_fort_caps.gd').read_text()
 need(both_cap_sources(caps) and 'keep._r263_current(v)' in caps and 'r306_caps.tick(v,self)' in castle and 'OS.get_cmdline_user_args()' not in caps,'existing R218/R263 cap gate and imported-only donor, no raw source path reads')
 fort=get(W/'vc-r306-six-authentic-fort-caps-prep/receipt.json');need(sha(W/'vc-r306-six-authentic-fort-caps-prep/receipt.json')==PINDATA['fort_caps_receipt_sha256'],'exact cap donor source receipt')
 for k,h in PINDATA['fort_source_closure'].items():need(r[k]==h,'exact original cap donor source '+k)
 title=(S/'project/frontier_r122_cinematic_direct_title.gd').read_text();modes=(S/'project/frontier_r158_native_title_modes.gd').read_text();build=(S/'project/frontier_v9_pocket_console_restore_base.gd').read_text()
 need('_r306_layout_battlefield' in title and '_r306_mount_cards' in modes and '_r305_six_paid_context' in build,'actual current title and paid context sources')
 need('_r313_integral' in modes and 'r313_map_digest_verified' in modes and 'r313_static_six_map_source_reason' in modes and 'r312_native_paid_transition' in view,'exact current private title atlas and paid read-only observers')
 atlas=W/'vc-r313-six-title-atlas-auth-prep/receipt.json';need(sha(atlas)==PINDATA['atlas_receipt_sha256'],'exact source atlas receipt')
 for k,v in get(atlas)['exact_original_layouts'].items():need(old[k]==v['sha256'],'exact preserved authored map source '+k)
 worker=(S/'project/frontier_r316_six_worker_wool.gd').read_text()
 need('return ParallelScope.active_view(v) and v.sim.r218_identity() and not v.staff_overview and not v.orientation_suspended' in worker and 'r316_worker.tick(self)' in view and 'OS.get_cmdline_user_args()' not in worker and '_r316_current_placement_candidates' in view and 'r316_title_locale' in title,'exact existing route scoped real worker and placement/title correction')
 for k,v in PINDATA['r317_source_pins'].items():need(r[k]==v,'exact cap active donor source '+k)
 skin=(S/'project/frontier_r301_six_field_skin.gd').read_text()
 need('r323_atlas_geometry' in modes and 'font_hover_pressed_color' in modes and '村%d/%d 待%d  軍%d/%d' in skin,'exact new native schematic recovery and supported idle glyph')
 need(sha(S/'actual-preimport-check-receipt.json')==imp['actual_direct_checks_receipt_sha256'],'semantic import binds actual thirteen parser receipt')
 need('R328_SIX_ROUTE_INTERVAL_MS:=350' in router and 'r328_publish_current_six(self)' in view and '_r328_publish_current_aim()' in view and view.index('_r328_publish_current_aim()')<view.index('r293_woodland.refresh(self)'),'actual current R328 observation source scope and before optional art stages')
 pine=(S/'project/frontier_r332_six_pine_alpha.gd').read_text()
 need('owner._r293_scope(v)' in pine and 'OS.get_cmdline_user_args()' not in pine and 'R332Pine' in wood and 'r332_pine.step(self,v)' in wood and 'r218_identity()' in wood,'exact existing six-only pine helper scope')
 class LocalRaw:
  def read(self,k):return (S/'project'/k).read_bytes()
 validate_pine(LocalRaw())
 need(all(r[k]==previous[k]==v for k,v in PINDATA['r341_roof_original_asset_pins'].items()),'all exact existing R110 roof photographs/credits and original R109 house donor retained')
 beech=(S/'project/frontier_r338_six_beech_depth.gd').read_text();roof=(S/'project/frontier_r341_six_house_thatch.gd').read_text();preview=(S/'project/frontier_v15_civic_crossroads_product_preview_view.gd').read_text();pursuit=(S/'project/frontier_v45_civic_parallel_fronts_match_candidate.gd').read_text()
 need('R338Beech' in wood and 'r338_beech.prepare(self)' in wood and 'frontier_r338_beech_crown.gdshader' in beech and 'OS.get_cmdline_user_args()' not in beech and old['frontier_r338_beech_crown.gdshader']==PINDATA['r338_beech_shader_sha256'],'exact authored six beech material shader existing route')
 need('Scope.active_view(v) and v.sim.r218_identity()' in roof and '--r126-native-quality-private' in roof and 'r341_house_thatch.tick(self)' in preview and 'r341_native_house_thatch' in hud and 'r341_native_worker_shortcut' in hud and '_r341_unit_pursuit_active' in pursuit and '_r341_current_hostile_unit' in pursuit and '_r341_unit_route_current' in pursuit,'exact current housing roof/worker observation/pursuit source scope only; no new launch flag')
 need(sha(W/'vc-r354-split-private-six-web-prep/source-only-packing-plan.json')=='f61a249fe3648073b06ab2453c61147ab6e31d55cc294c8fd7ae1b96dda31cee' and sha(D/'pine-regeneration-receipt.json')=='775ea79feaf846dbfbd90de0c54dce6f03b071eae6f6992b9dd2ec1e43826218','exact prior source-only packing and independent derivative regeneration')
 for k,h in PINDATA['r345_masonry_source_pins'].items():need(r[k]==previous[k]==h,'exact R345 authentic pre-existing 2K masonry/geometry/credits '+k)
 need(sha(W/'vc-r345-six-paid-barracks-masonry-prep/source-receipt.json')==PINDATA['r345_masonry_source_receipt_sha256'],'exact R345 masonry source receipt')
 for sp,field,pin in [(W/'vc-r354-native-stage-proof','prior_actual_original_stage_sha256','stage-receipt.json'),(W/'vc-r354-native-adoption-proof','prior_actual_adoption_stage_sha256','stage-receipt.json')]:
  need(sha(sp/pin)==PINDATA[field],'exact prior actual stage and adoption receipt lineage')
 need('r345_barracks_masonry' in preview and 'r345_formation_current_at' in view and 'r345_formation_expected_goal' in (S/'project/frontier_r75_six_semantic_context_bridge.gd').read_text(),'current reviewed native masonry and military formation routes')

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
 need(i==sub(source,'import'),'exact actual R359 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r273_visual_product','proof_r143_native_current_chainmail','proof_r97_current_relief_courtyard','r273_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r249_native_battle_cues.gd','frontier_r239_duel_field_hud.gd','frontier_r235_duel_move_aim.gd','frontier_r219_native_horse_detail.gd','frontier_r224_native_worker_leather.gd','frontier_r212_native_keep_logistics.gd','frontier_r220_native_sky_ibl.gd','frontier_r62_duel_art_view.gd','frontier_r121_native_match_router.gd','frontier_grand_woodlot_art.gd','frontier_r199_native_stitched_garment.gd','frontier_r130_native_armored_spear.gd','frontier_r133_armored_leather.gd','frontier_r140_armored_chainmail.gd','frontier_r145_armored_woven.gd','frontier_r147_native_paid_work_cues.gd','frontier_r159_native_archer_wool.gd','frontier_r170_native_helmet.gd','frontier_r171_native_satellite_berry.gd','frontier_r168_native_parallel_production.gd','frontier_r184_native_barracks_portal.gd','frontier_r193_native_worker_wool.gd','frontier_r173_native_direct_rally.gd','frontier_r178_native_meadow_understory.gd','frontier_r46_parallel_fronts_ai.gd','frontier_team_view.gd','frontier_r161_native_render_quality.gd','frontier_r121_native_match_router.gd','frontier_r158_native_title_modes.gd','frontier_r134_existing_r50_ridges.gd','frontier_r123_native_command_trace.gd','frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r114_authored_market.gd','frontier_r116_market_hd.gd','frontier_r122_native_ore_detail.gd','frontier_r122_cinematic_direct_title.gd','frontier_r121_paid_forge_art.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r126_native_field_skin.gd','frontier_team_minimap.gd','frontier_r118_four_manual_slot.gd','frontier_r118_four_verified_mount.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_spacing_records_title.gd','frontier_r115_paid_market_witness.gd','frontier_market.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 prior_export=W/'vc-r354-split-native-only-export/export-receipt.json';need(sha(prior_export)=='f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32','exact prior R354 actual export')
 prior_pack=Pack(pathlib.Path('/tmp/vc-r354-native-export-artifacts/output/frontier-r354-native-playable-private.pck'))
 need(sha(prior_pack.path)=='9bdd653326a22cb9fd838097e83e576126572ae51fb6cf33a01efe72fd485186','exact actual prior R354 pack')
 need(get(prior_export)['pack_sha256']==PINDATA['prior_pack_sha256']==sha(prior_pack.path),'exact retained prior R354 pack')
 # Cumulative R358+R359 vs last actual R354: nine existing changed GDSCs.
 cumulative=exact_pack_changes(source)
 for n in [k for k in cumulative if k.endswith('.gd')]:
  cur=p.read(p.remap(n));old=prior_pack.read(prior_pack.remap(n));need(cur.startswith(b'GDSC') and old.startswith(b'GDSC') and bsha(cur)!=bsha(old),'actual cumulative changed compiled script '+n)
  proof['compiled_scripts'][n]={'remap':p.remap(n),'bytes':len(cur),'sha256':bsha(cur)}
 for n,v in get(prior_export)['audit']['compiled_resources']['compiled_scripts'].items():
  if n in cumulative:continue
  cur=p.read(p.remap(n));old=prior_pack.read(prior_pack.remap(n));need(cur.startswith(b'GDSC') and bsha(cur)==bsha(old)==v['sha256'],'actual retained compiled script bytes '+n)
 forecourt='frontier_r296_six_forecourt.gdshader';iron='frontier_r351_six_keep_iron.gdshader'
 need(not PINDATA['actual_changed_shader_pins'] and all(k in prior_pack.entries and bsha(p.read(k))==bsha(prior_pack.read(k))==source[k] for k in (forecourt,iron)),'retained exact original R354 six forecourt and iron shaders')
 ground='frontier_r142_six_ground.gdshader';need(bsha(p.read(ground))==source[ground]=='0093a5c15acb6f3811a7b4f061fb7d46341f13fa3e64207e582cb5a8f69c96c2' and bsha(prior_pack.read(ground))==source[ground],'exact retained R354 six cartway shader')
 proof['actual_retained_six_forecourt_shader_sha256']=bsha(p.read(forecourt))
 proof['actual_retained_six_ground_shader_sha256']=bsha(p.read(ground))
 beech='frontier_r338_beech_crown.gdshader';need(beech in prior_pack.entries and bsha(p.read(beech))==bsha(prior_pack.read(beech))==source[beech]==PINDATA['r338_beech_shader_sha256'],'retained exact prior beech crown shader raw, not runtime')
 proof['actual_retained_R338_beech_crown_shader_sha256']=bsha(p.read(beech))
 # The actual prior compile table is retained exactly except the six reviewed source changes; two new helpers.
 changed={k.removesuffix('.gd')+'.gdc' for k,v in cumulative.items() if k.endswith('.gd') and v['before'] is not None}
 new={k.removesuffix('.gd')+'.gdc' for k,v in cumulative.items() if k.endswith('.gd') and v['before'] is None}
 prior_gdc={k for k in prior_pack.entries if k.endswith('.gdc')};current_gdc={k for k in p.entries if k.endswith('.gdc')}
 need(len(changed)==9 and not new and len(prior_gdc)==752 and changed<=prior_gdc and current_gdc==prior_gdc,'exact existing 752 compiled paths and cumulative nine changed scripts, no new compiled helpers')
 actual_changed={k for k in prior_gdc if bsha(p.read(k))!=bsha(prior_pack.read(k))};need(actual_changed==changed,'exact actual changed compiled script set; no unrelated compiled changes')
 proof['actual_r359_changed_prior_compiled_paths']=sorted(changed);proof['actual_r359_new_compiled_paths']=sorted(new);proof['actual_retained_other_compiled_count']=len(prior_gdc-changed)
 prior_shaders={k for k in prior_pack.entries if k.endswith('.gdshader')};current_shaders={k for k in p.entries if k.endswith('.gdshader')}
 need(len(prior_shaders)==45 and current_shaders==prior_shaders and {forecourt,iron}<=prior_shaders and all(bsha(p.read(k))==bsha(prior_pack.read(k))==source[k] for k in prior_shaders),'all 45 prior raw shaders/fingerprint unchanged')
 proof['actual_retained_six_keep_iron_shader_sha256']=bsha(p.read(iron))
 proof['actual_retained_prior_shader_count']=len(prior_shaders)
 fw=W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json';need(sha(fw)==PINDATA['woodland_auth_receipt_sha256'],'exact R299 source auth receipt')
 auth=get(fw)['actual_packed_remaps_and_imported_dependencies'];need(len(auth)==10,'exact ten packed woodland auth paths')
 proof['actual_R299_woodland_packed_auth_closure']={}
 for row in auth:
  k=row['path'].removeprefix('res://');need(bsha(p.read(k))==bsha(prior_pack.read(k))==row['sha'],'actual exact retained woodland packed auth path '+k)
  proof['actual_R299_woodland_packed_auth_closure'][k]=row['sha']


 six=p.read(p.remap('frontier_r46_parallel_fronts_view.tscn'),2*1024*1024)
 need(six.startswith(b'RSRC') and b'res://frontier_r46_parallel_fronts_view.gd' in six,'actual six scene and compiled view reference packed')
 proof['explicit_six_scene_sha256']=bsha(six)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r205-woodlot/','art/native-r219-mounted/','art/native-r102-civic/','art/native-r106-cobblestone/','art/native-r110-thatch/','art/native-r114-market/','art/native-r115-worker-clothing/','art/native-r116-market/','art/native-r121-forge/','art/native-r122-ore/','art/native-r130-actor-body/','art/native-r133-actor-leather/','art/native-r140-chainmail/','art/native-r145-woven/','art/native-r170-helmet/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw and 'art/native-r110-thatch/SOURCE-CREDITS.md' in raw and 'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw and 'art/native-r114-market/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-RECEIPT.json' in raw and 'art/native-r116-market/SOURCE-CREDITS.md' in raw and 'art/native-r116-market/semantic-split-receipt.json' in raw and 'art/native-r116-market/R115-DONOR-SOURCE-RECEIPT.json' in raw and 'art/native-r121-forge/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-RECEIPT.json' in raw,'actual source notices and new official foliage attribution')
 prior_raw=get(prior_export)['audit']['raw_native_hd_sources'];retained_timber=PINDATA['retained_timber_raw_pins'];new_slate=PINDATA['actual_new_raw_asset_pins']
 need(len(prior_raw)==149 and not set(prior_raw)&set(new_slate) and raw==prior_raw|new_slate and len(raw)==151 and sum(k.endswith('.bin') for k in raw)==82 and all(bsha(p.read(k))==bsha(prior_pack.read(k))==v for k,v in prior_raw.items()),'all 149 prior raw files/80 binaries exact plus 2 genuine new slate maps')
 from PIL import Image
 import io
 for k,h in retained_timber.items():
  need(k in prior_pack.entries and len(p.read(k))==PINDATA['retained_timber_raw_assets'][k]['bytes'] and bsha(p.read(k))==bsha(prior_pack.read(k))==h,'exact retained original timber packed bytes '+k)
  with Image.open(io.BytesIO(p.read(k))) as im:need(im.size==(2048,2048) and im.format=='JPEG','actual original retained timber JPEG dimensions '+k)
 for k,h in new_slate.items():
  need(k not in prior_pack.entries and len(p.read(k))==PINDATA['actual_new_raw_assets'][k]['bytes'] and bsha(p.read(k))==h,'exact new official original slate packed bytes '+k)
  with Image.open(io.BytesIO(p.read(k))) as im:need(im.size==(2048,2048) and im.format=='JPEG','actual new original slate JPEG dimensions '+k)
 proof['actual_R359_retained_original_timber_raw_packed_pins']=retained_timber
 proof['actual_R359_new_original_slate_raw_packed_pins']=new_slate
 for k,h in PINDATA['r345_masonry_source_pins'].items():
  if k in prior_pack.entries and k in source:
   need(k in p.entries and bsha(p.read(k))==bsha(prior_pack.read(k))==source[k]==h,'exact retained paid-barracks authentic raw source '+k)
 original_masonry={'art/native-r70-hd/SOURCE-CREDITS.json':'a13898652d7a7aafff608186dd15055f4a80b174135ce932a0ae8cb244addbb8','art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin':'de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041','art/native-r70-hd/modular_fort_01_wall_nor_gl_2k.jpg.bin':'86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f','art/native-r70-hd/modular_fort_01_wall_arm_2k.jpg.bin':'41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de'}
 need(all(raw.get(k)==v==bsha(p.read(k)) for k,v in original_masonry.items()),'exact current original 2K masonry maps and credits packed')
 from PIL import Image
 import io
 for k in original_masonry:
  if k.endswith('.jpg.bin'):
   im=Image.open(io.BytesIO(p.read(k)));need(im.size==(2048,2048) and im.format=='JPEG','actual exact packed JPEG dimensions '+k)
 credit=json.loads(p.read('art/native-r70-hd/SOURCE-CREDITS.json'))
 crowd=credit['r263_original_fort_aux_candidate'];need(len(crowd)==2 and all(row['license']=='CC0 1.0' and not row['derived'] and row['officialSha256']==row['sha256']==original_masonry[row['native_path']] and row['sourceDimensions']==[2048,2048] for row in crowd),'actual original CC0 masonry provenance packed')
 new_actor={'art/native-r130-actor-body/man-at-arms-skinned-body.bin':'b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6','art/native-r130-actor-body/SOURCE-CREDITS.md':'a50e94079b4e125c17a7a4721039fe68d35265f5b5d1a1993572e0f00a5748fb','art/native-r130-actor-body/SOURCE-RECEIPT.json':'e8fe1719cf8bf7328f4eea44691f4fbf76b3395e3e45398dceaa67b99c8bdbd9','art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin':'3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98','art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin':'8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83','art/native-r133-actor-leather/SOURCE-CREDITS.md':'3d7458ff39569fe553aebc1909ff8b6e57c03ae27a7ea61e59bbd02eb3f46835','art/native-r133-actor-leather/SOURCE-RECEIPT.json':'cf11bef3fafb678c788c8621217dfaf2b758c88514400adf04a1db3c9ae258e1','art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin':'b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8'}
 need(all(raw.get(k)==v for k,v in new_actor.items()),'exact new licensed body and genuine original 2K leather detail closure')
 shader='frontier_r133_armored_leather_detail.gdshader'
 need(bsha(p.read(shader))==source[shader]=='4d638f8d997295f79c73a3651cb5f286202c1082e2e99b4d741330cbc5173060','exact packed actual leather semantic shader bytes')
 new_chainmail={'art/native-r140-chainmail/Chainmail004_2K-JPG_Color.jpg.bin': 'f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d', 'art/native-r140-chainmail/Chainmail004_2K-JPG_NormalGL.jpg.bin': '193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce', 'art/native-r140-chainmail/Chainmail004_2K_Roughness-Metalness-Opacity.png.bin': '78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb', 'art/native-r140-chainmail/SOURCE-CREDITS.md': '7c5cbefe0a0728ad9641890a87826015d5f9bc0786f7b4370a78ff3fcd8c7ccd', 'art/native-r140-chainmail/SOURCE-RECEIPT.json': 'a61740af5c42f24d4c7e48c452651036d3174d74ed1dce1ce0b1080ace407162'}
 need(all(raw.get(k)==v and bsha(p.read(k))==v for k,v in new_chainmail.items()),'exact actual chainmail source maps/credits in pack')
 new_woven={'art/native-r145-woven/Fabric019_2K-JPG_Color.jpg.bin': '03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f', 'art/native-r145-woven/Fabric019_2K-JPG_NormalGL.jpg.bin': '0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666', 'art/native-r145-woven/Fabric019_2K-JPG_Roughness.jpg.bin': 'da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f', 'art/native-r145-woven/SOURCE-CREDITS.md': '981dcbb14810903fc3fb39b9e4e69e84fcf714c27e0a70a6ccbb50725f7d6256', 'art/native-r145-woven/source-files.json': 'b71b9e6ceccc45ea6c5bdf62f02568c29a311d6d6811dbfebab5a27ca88c00c2'}
 need(all(raw.get(k)==v and bsha(p.read(k))==v for k,v in new_woven.items()),'exact current genuine woven texture/credit closure')
 helmet={k:v['after'] for k,v in get(PRIOR_ART_RECIPE)['changed_source'].items() if k.startswith('art/native-r170-helmet/')}
 need(len(helmet)==7 and all(raw.get(k)==v and bsha(p.read(k))==v for k,v in helmet.items()),'exact packed genuine helmet raw maps/role chart/credits')
 dressed={'art/native-r82-architecture/R198-ORIGINAL-DRESSED-STONE-CC0.json': 'dd8cb3c5f563b3601e8ce968e4265da53a67bf1430d40cffab59d7131c290bfd', 'art/native-r82-architecture/medieval_blocks_03_arm_2k.jpg.bin': '50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c', 'art/native-r82-architecture/medieval_blocks_03_nor_gl_2k.jpg.bin': '16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe'}
 need(all(raw.get(k)==v and bsha(p.read(k))==v for k,v in dressed.items()),'exact R198 real original 2K dressed stone maps and provenance')
 stump_bark={'art/native-r205-woodlot/R205-ORIGINAL-SOURCE-ACQUISITION.json': '07115e13c670c9adc9c695d05cab74da6172439833491f7d8e00cb5950f4ff3c', 'art/native-r205-woodlot/tree-stump-fresh-ASSET-CONVERSION-RECEIPT.json': '14d1378c2ca34561e4c3291909b4e5538585c6ebdfc0c5503fd9c3f6281ea4fe', 'art/native-r205-woodlot/tree-stump-fresh-CC0.json': '4d8242994d36f62b8ea25a7cc6a58e34549e6b1ef78794ab9534a5f36a75574e', 'art/native-r96-forest/R208-BARK-NORMAL-ORIGINAL-CC0.json': '4859a12bbedeb6be19100945570f85e219f0134cd511eebfe56f2e214eea4d91', 'art/native-r96-forest/beech-bark-normal-original-mips.bin': '11963f45e633f98dbbe413ef0e8c5ccf61d76bb32b96a7e4105fb6c82c8b723c', 'art/native-r96-forest/spruce-bark-normal-original-mips.bin': 'ff2e23902c9ee8c16d9b79ed625f7bbdc2d5b6555dc4c95531d2c3af148616dc'}
 need(all(raw.get(k)==v and bsha(p.read(k))==v for k,v in stump_bark.items()),'exact genuine bark mip sources and stump original CC0 provenance')
 horse_credits={'art/native-r219-mounted/LICENSE-MESH2MOTION-CC0.MD': '52fec1c484df708c16b4c27b2bf0d7f0d3994105c57adc4b9e6f95bcfd9de65f', 'art/native-r219-mounted/MOUNTED-SOURCE-LICENSE-CLOSURE.json': 'afbc5969d40a3c6da1a78c46342961919b5e3f6ace8b218d92af625f751dea47', 'art/native-r219-mounted/SOURCE-CREDITS.md': '21a7e303473579536ae921c40bac4c70b591ddd4d00b8bf99ea0495c4522b92a'}
 need(all(bsha(p.read(k))==v==source[k] for k,v in horse_credits.items()),'exact original horse CC0 notices')
 need(source['art/native-r219-mounted/original-author-horse-lod1.glb']=='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70','exact original horse source, actual Godot imported remap separately checked')
 layout='candidate-layout-balanced-r218.json';need(bsha(p.read(layout))==source[layout]=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf','exact optional native six layout retained, no Web/direct6 flag')
 shaders={}
 for name in ['frontier_r224_worker_leather.gdshader','frontier_r220_native_sky_ibl.gdshader','frontier_r199_stitched_garment.gdshader','frontier_r140_armored_chainmail_detail.gdshader','frontier_r145_armored_woven_detail.gdshader','frontier_r159_archer_wool.gdshader','frontier_r170_helmet_detail.gdshader','frontier_r194_slate_pitched_roof.gdshader','frontier_r193_worker_wool.gdshader','frontier_r134_existing_r50_ridges.gdshader','frontier_v14_civic_product_district_ground.gdshader','frontier_v14_civic_product_ground.gdshader','frontier_v19_timber_gate_forecourt_ground.gdshader']:
  payload=p.read(name);need(bsha(payload)==source[name],'exact packed actual shader '+name);shaders[name]=bsha(payload)
 packed_uid=p.read('.godot/uid_cache.bin',1024*1024);rows=uid_rows(packed_uid);expected=uid_rows((S/'project/.godot/uid_cache.bin').read_bytes())
 need(rows==expected and bsha(packed_uid)==source['.godot/uid_cache.bin'] and len(rows)==PINDATA['uid_count'],'exact all current corrected UID registrations in packed cache')
 oldrows=uid_rows(prior_pack.read('.godot/uid_cache.bin',1024*1024))
 need(rows==get(S/'actual-uid-path-map-files.json') and oldrows==get(BASE_SOURCE/'actual-uid-path-map-files.json') and {k:v for k,v in rows.items() if k in oldrows}==oldrows and {k:v for k,v in rows.items() if k not in oldrows}==PINDATA['actual_new_uid_cache_rows'],'actual packed 1201 exact UID path/id records retained')
 proof['actual_new_packed_uid_records']={k:rows[k] for k in sorted(set(rows)-set(oldrows))}

 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 need(packed==get(prior_export)['audit']['packed_imports'],'exact prior R354 packed imported byte set retained')
 remaps={}
 for k in sorted(source):
  if not k.endswith('.import') or not k.startswith(('ui/portraits/r93/','ui/portraits/r104/','art/native-r96-forest/','art/native-r205-woodlot/','art/native-r219-mounted/','art/native-r102-civic/','art/native-r114-market/','art/native-r116-market/','art/native-r121-forge/','art/native-r76-title/valley-title-artwork.webp','art/native-r76-title/royal-emblem.png','art/landscape/photo-ore-cluster','ui/folios/command-folio-atlas.png')):continue
  raw_src=(project/k).read_bytes();need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',expected)
  need(targets and all(t.decode() in packed for t in targets) and k in p.entries and p.read(k)==expected,'actual runtime import remap and imported resources '+k)
  remaps[k]={'remap_sha256':bsha(expected),'packed_imports':{t.decode():packed[t.decode()] for t in targets}}
 need(sum(k.startswith('ui/portraits/r93/') for k in remaps)==2 and sum(k.startswith('ui/portraits/r104/') for k in remaps)==5 and sum(k.startswith('art/native-r96-forest/') for k in remaps)==15 and sum(k.startswith('art/native-r205-woodlot/') for k in remaps)==4 and sum(k.startswith('art/native-r219-mounted/') for k in remaps)==4 and sum(k.startswith('art/native-r102-civic/') for k in remaps)==47 and sum(k.startswith('art/native-r114-market/') for k in remaps)==8 and sum(k.startswith('art/native-r116-market/') for k in remaps)==8 and sum(k.startswith('art/native-r121-forge/') for k in remaps)==40 and sum(k.startswith('art/landscape/photo-ore-cluster') for k in remaps)==4 and 'ui/folios/command-folio-atlas.png.import' in remaps and source['art/landscape/photo-ore-cluster.glb']=='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74' and all(k in remaps for k in ['art/native-r76-title/valley-title-artwork.webp.import','art/native-r76-title/royal-emblem.png.import']),'exact prior and new current art runtime remaps')
 compact='art/native-r267-mounted/native-r267-horse-tack-shared-coat.glb'
 need(source[compact]=='8b0e3077831790eb904939470d34ca46e138172e6ee3eb07295f345bb7c22310','exact compact donor raw exists in frozen source')
 if compact+'.import' in p.entries:
  targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',p.read(compact+'.import'))
  need(targets and all(x.decode() in packed for x in targets),'compact dormant remap exact imported closure')
 tower='art/fort/fort.gltf.import';need(tower in p.entries,'actual packed tower donor remap')
 targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',p.read(tower))
 need(targets and all(x.decode() in packed for x in targets),'actual packed tower donor import byte closure')
 # Existing exact imported cap/Tevy PackedScene resources, original source closure and actual original 2K ashlar. No unnecessary raw donor duplicates.
 cap_mounts={}
 for k,h in PINDATA['fort_packed_closure'].items():
  need(bsha(p.read(k))==bsha(prior_pack.read(k))==h,'exact retained cap donor / 2K source runtime bytes '+k);cap_mounts[k]=h
 proof['actual_R306_existing_fort_donor_packed_closure']=cap_mounts
 prior_active_art(prior_pack);prior_active_art(p)
 proof['actual_R317_active_cap_packed_pins']=PINDATA['r317_packed_pins']
 proof['actual_R316_worker_packed_pins']=PINDATA['r316_worker_packed_pins']
 new_fonts={}
 for k,v in PINDATA['actual_new_font_import_closure'].items():
  remap=k+'.import';src=(project/remap).read_bytes();expected=src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  need(bsha(src)==v['sidecar_sha256'] and p.read(remap)==expected and prior_pack.read(remap)==expected and k not in p.entries,'actual exact packed font remap not raw editor metadata')
  payload=p.read(v['imported_resource_path']);need(bsha(payload)==v['imported_resource_sha256'] and validate_font_payload(payload,(project/k).read_bytes())==v['actual_uncompressed_sha256'],'retained exact FontFile original OTF bytes')
  need(v['imported_md5_path'] not in p.entries,'editor font checksum not a runtime payload')
  new_fonts[k]={'packed_remap_sha256':bsha(expected),'packed_fontdata_sha256':bsha(payload),'actual_original_otf_sha256':v['source_sha256'],'actual_uncompressed_sha256':v['actual_uncompressed_sha256']}
 credit='ui/fonts/R316-TITLE-HK-FONT-CREDITS.md';need(bsha(prior_pack.read(credit))==source[credit] and bsha(p.read(credit))==source[credit] and bsha(p.read('ui/fonts/NOTO-LICENSE.txt'))==source['ui/fonts/NOTO-LICENSE.txt'],'actual explicit OFL source notice and retained full license')
 proof['actual_R316_title_font_packed_closure']=new_fonts
 proof['actual_R316_title_font_credits_sha256']=source[credit]
 for k,v in PINDATA['new_pine_raw_pins'].items():need(bsha(prior_pack.read(k))==bsha(p.read(k))==source[k]==v,'actual exact retained pine raw payload '+k)
 for k,v in PINDATA['r341_roof_original_asset_pins'].items():
  need(bsha(prior_pack.read(k))==bsha(p.read(k))==source[k]==v,'actual retained original roof asset '+k)
  if k.endswith('.jpg.bin'):
   with Image.open(io.BytesIO(p.read(k))) as im:need(im.size==(2048,2048),'actual original roof 2K bytes '+k)
 proof['actual_R341_retained_original_paid_house_roof_source_closure']=PINDATA['r341_roof_original_asset_pins']
 pine=validate_pine(p)
 proof['actual_R332_packed_original_and_derivative']=pine


 credits={}
 for k in ['ui/portraits/r93/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-RECEIPT.json']:
  need(bsha(p.read(k))==source[k],'exact portrait credit/source receipt '+k);credits[k]=source[k]
 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') for k in p.entries),'old R88 forest pilot not packed')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'original_masonry_raw_closure':original_masonry,'raw_native_hd_sources':raw,'packed_imports':packed,'runtime_remaps':remaps,'portrait_credits':credits,'actor_pilot_raw_closure':new_actor,'actor_pilot_shader_sha256':source[shader],'chainmail_raw_closure':new_chainmail,'woven_raw_closure':new_woven,'helmet_raw_closure':helmet,'dressed_stone_raw_closure':dressed,'stump_bark_sources_and_credits':stump_bark,'horse_source_credits':horse_credits,'optional_native_six_raw_layout_sha256':source[layout],'actual_current_shader_bytes':shaders,'actual_uid_cache_sha256':bsha(packed_uid),'actual_uid_count':len(rows),'actual_corrected_source_uid_sha256':source['.godot/uid_cache.bin'],'actual_semantic_uid_source_receipt_sha256':IMPORT_SHA,'actual_uid_semantic_map_sha256':PINDATA['actual_uid_semantic_map_sha256'],'actual_packed_uid_binary_matches_source':bsha(packed_uid)==source['.godot/uid_cache.bin'],'all_fixture_scripts_excluded':True}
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
 r=audit_source();base=S/'project';prior=W/'vc-r354-split-native-only-export/export-receipt.json'
 need(sha(prior)=='f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32','exact prior R354 export')
 workspace_need=sum((base/k).stat().st_size for k in r if not immutable_art_link(k))+Z.stat().st_size+128*1024**2
 tmp_need=sum(v['bytes'] for v in get(prior)['files'].values())+sum((base/k).stat().st_size for k in r if k.startswith('art/') and k not in get(BASE_SEMANTIC/'actual-source-files.json'))+sum((base/k).stat().st_size for k in PINDATA['actual_new_imports'])+4*1024**2+128*1024**2
 fw=shutil.disk_usage(W).free;ft=shutil.disk_usage(TMP).free
 return {'workspace_required':workspace_need,'workspace_free':fw,'tmp_required':tmp_need,'tmp_free':ft,'guard_pass':fw>=workspace_need and ft>=tmp_need,'actual_export':False}
def export(out,artifact_root):
 r=audit_source();base=S/'project'
 linked={k:v for k,v in r.items() if immutable_art_link(k)}
 copied_bytes=sum((base/k).stat().st_size for k in r if k not in linked)
 prior_export=W/'vc-r354-split-native-only-export'/'export-receipt.json';need(sha(prior_export)=='f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32','exact prior R354 actual export sizing');prior_output=get(prior_export)['files']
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
 write(out/'immutable-art-link-ledger.json',{'schema':'vc-r359-exact-export-immutable-art-link-ledger/1','linked_source_sha256':linked,'actual_link_count':len(linked),'actual_copied_bytes':copied_bytes,'all_imported_cache_files_independent':True,'all_mutable_source_and_config_independent':True})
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
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r359-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R359 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((artifact_dir(out)/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'corrected R163 frozen source including original art and copied imported cache')
 ledger=out/'immutable-art-link-ledger.json'
 if ledger.is_file():
  z=get(ledger);need(z['linked_source_sha256']=={k:v for k,v in r.items() if immutable_art_link(k)} and all(sha(S/'project'/k)==v for k,v in z['linked_source_sha256'].items()) and z['all_imported_cache_files_independent'] and z['all_mutable_source_and_config_independent'],'exact immutable original art link ledger/frozen source')
 pack=artifact_dir(out)/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(artifact_dir(out)/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r359-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'actual_source_materialization_sha256':SRC_SHA,'actual_corrected_source_recipe_sha256':sha(SOURCE_RECIPE),'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in artifact_dir(out).iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'actual_import_receipt_kind':'actual_clean_R359_semantic_import_all_1201_UID_identities_and_order_preserved','exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r127_actual_browser_receipt_sha256':'f410688d4b26a669fb97a7bf77bf25027d5f8556bafde91a689d5bedbffb202b','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False,'actual_r261_compact_runtime_verified':False,'actual_r272_web_raster_fix_verified':False,'actual_native_masonry_scope':verify_masonry(),'prior_R257_model_only_save_sha256':'c625c1c1f404774e77f77a6fc24d1279080a0f8f3948e124118c5749f0efb994'}
 if ledger.is_file():q['immutable_art_link_ledger_sha256']=sha(ledger)
 q['split_output_location_sha256']=_storage_record(out)[1];q['artifact_storage_scope']='actual_tmp_output_workspace_independent_source';write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r359-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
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
 return {'actual_prior_R229_paid_horse_native_proof_sha256':expected,'actual_prior_R229_worker_leather_native_proof_sha256':sha(leather),'actual_R359_current_horse_source_verified':False,'actual_R359_current_worker_leather_verified':False,'prior_R204_native_material_proof_sha256':sha(prior),'actual_current_web_verified':False,'actual_current_raster_verified':False}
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
 need({k:v0['sha256'] for k,v0 in v['actual_current_original_slate_raw_packed'].items()}==PINDATA['actual_new_raw_asset_pins'],'actual stage independently verifies two genuine new slate raw maps')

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
 manifest={'schema':'vc-r359-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'private_user_args':FLAGS,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_art_proof_scope':'prior_R229_native_paid_horse_and_worker_leather_only_not_R359_and_prior_R204_material_not_current','private_web_admitted':[2,4,6],'default_private_web_admitted':[2,4],'explicit_private_six_web_enabled':True,'private_r278_native_fort_round_shoulders_enabled':False,'private_r286_round_shoulder_coping_enabled':False,'private_r293_woodland_existing_r218_scope':True,'private_r296_masonry_existing_r218_r263_scope':True,'private_r301_native_hud_existing_r218_scope':True,'private_r306_caps_existing_r218_r263_scope':True,'private_r305_construction_context_existing_r218_scope':True,'private_r306_native_title_existing_admission_scope':True,'private_r313_atlas_existing_admission_scope':True,'private_r316_title_original_font_scope':True,'private_r316_worker_existing_r218_scope':True,'private_r332_pine_existing_r218_scope':True,'private_r338_beech_existing_r218_scope':True,'private_r341_house_thatch_existing_r218_quality_scope':True,'private_r341_unit_pursuit_existing_r218_scope':True,'private_r345_paid_barracks_masonry_existing_r218_scope':True,'private_r345_military_formation_existing_r218_scope':True,'private_r345_save_copy_no_new_save_authority':True,'private_r354_dense_beech_existing_scope':True,'private_r354_original_ore_keep_masonry_scope':True,'private_r354_native_stop_assault_existing_authority':True,'private_r358_paid_house_phase_art_existing_authority':True,'private_r359_keep_authored_material_vertex_partition':True,'private_r359_native_batch_training_existing_authority':True,'private_r359_native_ai_maintenance_existing_authority':True,'private_r359_six_authored_spear_existing_scope':True,'private_r359_two_early_groves_existing_scope':True,'actual_r359_keep_original_slate_runtime_verified':False,'actual_r359_keep_partition_runtime_verified':False,'actual_r359_native_ai_runtime_verified':False,'actual_r359_native_batch_training_runtime_verified':False,'actual_r359_six_spear_runtime_verified':False,'actual_r359_two_early_groves_runtime_verified':False,'private_r359_house_roof_eligibility_observer_readonly':True,'private_r359_worker_original_leather_existing_scope':True,'private_r359_progressive_beech_existing_scope':True,'actual_r359_paid_house_phase_raster_verified':False,'actual_r359_house_roof_runtime_bound':False,'actual_r359_worker_leather_runtime_bound':False,'actual_r359_early_beech_raster_verified':False,'actual_r354_original_timber_runtime_verified':False,'actual_r354_native_stop_assault_runtime_verified':False,'actual_r354_dense_grove_runtime_verified':False,'actual_r345_masonry_runtime_verified':False,'actual_r345_formation_runtime_verified':False,'actual_r338_beech_runtime_verified':False,'actual_r341_house_roof_runtime_verified':False,'actual_r341_pursuit_runtime_verified':False,'private_r316_placement_existing_r291_scope':True,'private_r317_cap_existing_r218_r263_scope':True,'private_r312_paid_dispatch_existing_r291_scope':True,'actual_R359_source_receipt_sha256':SRC_SHA,'actual_R359_semantic_import_receipt_sha256':IMPORT_SHA,'actual_R359_semantic_uid_map_sha256':PINDATA['actual_uid_semantic_map_sha256'],'actual_R359_source_overlay_receipt_sha256':sha(SOURCE_RECIPE),'retained_prior_R354_pack_sha256':PINDATA['prior_pack_sha256'],'private_r267_experimental_horse_tack_enabled':False,'private_default_four':True,'optional_r210_msaa_default_off':True,'optional_r220_ibl_default_off':True,'private_r220_ibl_enabled':False,'private_r252_sky_loading_enabled':False,'private_r255_extended_sky_loading_enabled':False,'private_r261_native_compact_ibl_pulse_enabled':False,'private_r263_original_fort_masonry_enabled':True,'private_r272_web_safe_understory_default':True,'private_r272_native_proof_flag_enabled':False,'actual_r272_web_raster_fix_verified':False,'private_r249_battle_cues_enabled':False,'private_native_direct_six_default_off':True,'private_r219_horse_pilot_enabled':True,'private_r235_paid_horse_readonly_observer_enabled':True,'private_r224_worker_leather_pilot_enabled':True,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs','r161-canvas-budget.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(artifact_dir(ex)/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r359-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r359-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_split_output_location_sha256':_storage_record(ex)[1],'actual_artifact_transfer_mode':'verified_copy' if transfer_copy else 'same_filesystem_hardlink','actual_native_art_proof_sha256':psha,'actual_native_art_proof_kind':'prior actual R229 native paid horse and worker leather source proof only; prior R204 material lineage; no current R359 native/Web/raster proof','native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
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
