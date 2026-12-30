#!/usr/bin/env python3
"""Exact R150 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys,struct
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r143-four-chainmail-ridge-private-source'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
S=W/PINDATA.get('source_directory','vc-r143-four-chainmail-ridge-private-source')
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'907fd38048e5e971a265d7850576fd4c8a7a4ac00c62f5bdec40b752ef72d041'}
STEM='frontier-r150-native-playable-private'; ENTRY='frontier-four-r150-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
NEW_UID_PATHS={
 'res://frontier_r134_existing_r50_ridges.gd':4077648311309405300,
 'res://frontier_r134_existing_r50_ridges.gdshader':7434864740975904357,
 'res://frontier_r140_armored_chainmail.gd':2685848352552983970,
 'res://frontier_r140_armored_chainmail_detail.gdshader':2065980585506035965}
FLAGS=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot']
def uid_rows(data):
 need(len(data)>=4,'actual uid cache framing');n=struct.unpack_from('<I',data)[0];need(1<=n<=20000,'actual bounded UID count')
 at=4;rows={};used=set()
 for _ in range(n):
  need(at+12<=len(data),'actual UID record header');uid,size=struct.unpack_from('<QI',data,at);at+=12
  need(0<size<=8192 and at+size<=len(data),'actual UID record extent');path=data[at:at+size].decode('utf-8','strict');at+=size
  need(path.startswith('res://') and path not in rows and uid not in used,'actual unique UID/path');rows[path]=uid;used.add(uid)
 need(at==len(data),'actual UID trailing bytes');return rows
def audit_source():
 for path,h in PINS.items():need(sha(path)==h,'exact tool/source '+str(path))
 need(sha(S/'source-receipt.json')==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA,'exact frozen R143 actual source/import')
 r=scan(S/'project');a=get(S/'source-receipt.json');imp=get(S/'actual-import-receipt.json')
 need(a['schema']==PINDATA['source_schema'] and imp['schema']==PINDATA['import_schema'] and not a['public'] and not imp['public'] and imp['source_receipt_sha256']==SRC_SHA,'current exact private source/import')
 for n in ['source','import','full']:
  f=S/f'actual-{n}-files.json';need(sha(f)==imp[n+'_files_sha256'] and get(f)==sub(r,n),'exact frozen imported '+n)
  f=S/f'pre-import-{n}-files.json';need(sha(f)==a['exact_'+n+'_hashes_sha256'],'exact preimport '+n)
 pre=get(S/'pre-import-full-files.json');old=sub(pre,'source')
 need(imp['actual_import_exit']==0 and (S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.log')==imp['actual_import_log_sha256'] and imp['godot_version']=='4.6.3.stable.official.7d41c59c4' and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',(S/'actual-import.log').read_text()),'actual clean native target importer')
 need(sub(r,'source')==old|imp['new_source_sidecars'] and len(sub(r,'source'))==2433 and len(sub(r,'import'))==788 and not imp['changed_imports'],'exact R143 source and actual sidecars, inherited imports')
 oldsrc=W/'vc-r139-four-stable-command-armored-private-source'
 need(sha(oldsrc/'source-receipt.json')=='634eaf40f14b5d3f0b834953377748f0e0859f7e93715318460b0170b5e80dce' and sha(oldsrc/'actual-import-receipt.json')=='cf61ebf2d8532a85db02503cea8191cc5a71555db8527141e0026c5acbc00c4c' and a['base_import_receipt_sha256']==sha(oldsrc/'actual-import-receipt.json'),'exact prior R139 actual imported source')
 b=get(oldsrc/'actual-source-files.json');delta={k:{'before':b.get(k),'after':v} for k,v in old.items() if b.get(k)!=v}
 need(set(b)<=set(old) and delta=={k:{'before':v['before'],'after':v['after']} for k,v in a['changed_source'].items()} and len(delta)==15,'exact R143 actual chainmail+ridge source delta from R139')
 need(sub(r,'import')==get(oldsrc/'actual-import-files.json'),'all exact R139 imports preserved')
 current_uid=(S/'project/.godot/uid_cache.bin').read_bytes()
 need(bsha(current_uid)=='9968260963cb44d96eab26ffa5cea5bc525148193df545ac5ef365f0d4afb1cd','exact actual R143 UID cache bytes')
 current_rows=uid_rows(current_uid);prior_uid=uid_rows((oldsrc/'project/.godot/uid_cache.bin').read_bytes())
 need(len(current_rows)==1105 and len(prior_uid)==1101 and current_rows==prior_uid|NEW_UID_PATHS,'exact four new script/shader UID rows, no old UID changes')
 need(sub(r,'source')['frontier_r51_spacing_view.gd']=='ed1d09b645296535cfeaeca02075d7277c56be7ed3db91160455679816a9154b' and sub(r,'source')['frontier_r50_timber_reserved_contacts_candidate.gd']=='cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6','exact current native view and unchanged rule model')
 verify_prior_r139()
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
 return text[:m.start(1)]+','.join(new)+text[m.end(1):]
def validate_post(project,source):
 r=scan(project);s=sub(r,'source');i=sub(r,'import');old=sub(source,'source');old['export_presets.cfg']=bsha(preset(S/'project/export_presets.cfg',source).encode())
 need(all(s.get(k)==v for k,v in old.items()),'source unexpectedly changed during export')
 need(all(k.endswith('.gd.uid') and k.removesuffix('.uid') in old for k in s.keys()-old.keys()),'unexpected added source')
 need(i==sub(source,'import'),'exact actual R150 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r150_visual_product','proof_r143_native_current_chainmail','proof_r97_current_relief_courtyard','r150_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r130_native_armored_spear.gd','frontier_r133_armored_leather.gd','frontier_r140_armored_chainmail.gd','frontier_r134_existing_r50_ridges.gd','frontier_r123_native_command_trace.gd','frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r114_authored_market.gd','frontier_r116_market_hd.gd','frontier_r122_native_ore_detail.gd','frontier_r122_cinematic_direct_title.gd','frontier_r121_paid_forge_art.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r126_native_field_skin.gd','frontier_team_minimap.gd','frontier_r118_four_manual_slot.gd','frontier_r118_four_verified_mount.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_spacing_records_title.gd','frontier_r115_paid_market_witness.gd','frontier_market.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r102-civic/','art/native-r106-cobblestone/','art/native-r110-thatch/','art/native-r114-market/','art/native-r115-worker-clothing/','art/native-r116-market/','art/native-r121-forge/','art/native-r122-ore/','art/native-r130-actor-body/','art/native-r133-actor-leather/','art/native-r140-chainmail/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw and 'art/native-r110-thatch/SOURCE-CREDITS.md' in raw and 'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw and 'art/native-r114-market/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-RECEIPT.json' in raw and 'art/native-r116-market/SOURCE-CREDITS.md' in raw and 'art/native-r116-market/semantic-split-receipt.json' in raw and 'art/native-r116-market/R115-DONOR-SOURCE-RECEIPT.json' in raw and 'art/native-r121-forge/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-RECEIPT.json' in raw,'actual source notices and new official foliage attribution')
 need(sum(k.endswith('.bin') for k in raw)==63 and all(bsha(p.read(k))==v for k,v in raw.items()),'actual prior 60 raw native files plus three original chainmail maps and source/credits')
 new_actor={'art/native-r130-actor-body/man-at-arms-skinned-body.bin':'b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6','art/native-r130-actor-body/SOURCE-CREDITS.md':'a50e94079b4e125c17a7a4721039fe68d35265f5b5d1a1993572e0f00a5748fb','art/native-r130-actor-body/SOURCE-RECEIPT.json':'e8fe1719cf8bf7328f4eea44691f4fbf76b3395e3e45398dceaa67b99c8bdbd9','art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin':'3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98','art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin':'8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83','art/native-r133-actor-leather/SOURCE-CREDITS.md':'3d7458ff39569fe553aebc1909ff8b6e57c03ae27a7ea61e59bbd02eb3f46835','art/native-r133-actor-leather/SOURCE-RECEIPT.json':'cf11bef3fafb678c788c8621217dfaf2b758c88514400adf04a1db3c9ae258e1','art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin':'b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8'}
 need(all(raw.get(k)==v for k,v in new_actor.items()),'exact new licensed body and genuine original 2K leather detail closure')
 shader='frontier_r133_armored_leather_detail.gdshader'
 need(bsha(p.read(shader))==source[shader]=='4d638f8d997295f79c73a3651cb5f286202c1082e2e99b4d741330cbc5173060','exact packed actual leather semantic shader bytes')
 new_chainmail={'art/native-r140-chainmail/Chainmail004_2K-JPG_Color.jpg.bin': 'f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d', 'art/native-r140-chainmail/Chainmail004_2K-JPG_NormalGL.jpg.bin': '193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce', 'art/native-r140-chainmail/Chainmail004_2K_Roughness-Metalness-Opacity.png.bin': '78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb', 'art/native-r140-chainmail/SOURCE-CREDITS.md': '7c5cbefe0a0728ad9641890a87826015d5f9bc0786f7b4370a78ff3fcd8c7ccd', 'art/native-r140-chainmail/SOURCE-RECEIPT.json': 'a61740af5c42f24d4c7e48c452651036d3174d74ed1dce1ce0b1080ace407162'}
 need(all(raw.get(k)==v and bsha(p.read(k))==v for k,v in new_chainmail.items()),'exact actual chainmail source maps/credits in pack')
 shaders={}
 for name in ['frontier_r140_armored_chainmail_detail.gdshader','frontier_r134_existing_r50_ridges.gdshader','frontier_v14_civic_product_district_ground.gdshader','frontier_v14_civic_product_ground.gdshader','frontier_v19_timber_gate_forecourt_ground.gdshader']:
  payload=p.read(name);need(bsha(payload)==source[name],'exact packed actual shader '+name);shaders[name]=bsha(payload)
 packed_uid=p.read('.godot/uid_cache.bin',1024*1024);rows=uid_rows(packed_uid);expected=uid_rows((S/'project/.godot/uid_cache.bin').read_bytes())
 need(rows==expected and len(rows)==1105 and all(rows[k]==v for k,v in NEW_UID_PATHS.items()),'exact actual new and all preserved UID registrations in pack')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 remaps={}
 for k in sorted(source):
  if not k.endswith('.import') or not k.startswith(('ui/portraits/r93/','ui/portraits/r104/','art/native-r96-forest/','art/native-r102-civic/','art/native-r114-market/','art/native-r116-market/','art/native-r121-forge/','art/native-r76-title/valley-title-artwork.webp','art/native-r76-title/royal-emblem.png','art/landscape/photo-ore-cluster','ui/folios/command-folio-atlas.png')):continue
  raw_src=(project/k).read_bytes();need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',expected)
  need(targets and all(t.decode() in packed for t in targets) and k in p.entries and p.read(k)==expected,'actual runtime import remap and imported resources '+k)
  remaps[k]={'remap_sha256':bsha(expected),'packed_imports':{t.decode():packed[t.decode()] for t in targets}}
 need(sum(k.startswith('ui/portraits/r93/') for k in remaps)==2 and sum(k.startswith('ui/portraits/r104/') for k in remaps)==5 and sum(k.startswith('art/native-r96-forest/') for k in remaps)==15 and sum(k.startswith('art/native-r102-civic/') for k in remaps)==47 and sum(k.startswith('art/native-r114-market/') for k in remaps)==8 and sum(k.startswith('art/native-r116-market/') for k in remaps)==8 and sum(k.startswith('art/native-r121-forge/') for k in remaps)==40 and sum(k.startswith('art/landscape/photo-ore-cluster') for k in remaps)==4 and 'ui/folios/command-folio-atlas.png.import' in remaps and source['art/landscape/photo-ore-cluster.glb']=='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74' and all(k in remaps for k in ['art/native-r76-title/valley-title-artwork.webp.import','art/native-r76-title/royal-emblem.png.import']),'exact prior and new current art runtime remaps')
 credits={}
 for k in ['ui/portraits/r93/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-RECEIPT.json']:
  need(bsha(p.read(k))==source[k],'exact portrait credit/source receipt '+k);credits[k]=source[k]
 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') for k in p.entries),'old R88 forest pilot not packed')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'runtime_remaps':remaps,'portrait_credits':credits,'actor_pilot_raw_closure':new_actor,'actor_pilot_shader_sha256':source[shader],'chainmail_raw_closure':new_chainmail,'actual_current_shader_bytes':shaders,'actual_uid_cache_sha256':bsha(packed_uid),'actual_uid_count':len(rows),'actual_new_uid_rows':NEW_UID_PATHS,'all_fixture_scripts_excluded':True}
def immutable_art_link(k):
 # Only original art data formats consumed read-only by engine export.
 # Never link project source/config/editor metadata/UID/imported cache.
 return k.startswith('art/') and pathlib.Path(k).suffix.lower() in {'.bin','.jpg','.jpeg','.png','.webp','.glb','.gltf','.bmp','.tga','.exr','.hdr','.dds','.ktx','.ktx2','.ogg','.wav','.mp3','.ttf','.otf'}
def export(out):
 r=audit_source();base=S/'project'
 linked={k:v for k,v in r.items() if immutable_art_link(k)}
 copied_bytes=sum((base/k).stat().st_size for k in r if k not in linked)
 prior_output=get(W/'vc-r139-native-only-export'/'export-receipt.json')['files']
 # Reserve actual prior output size plus full new source raw chainmail size,
 # template, independent mutable/cache source, and headroom. No retries.
 output_reserve=sum(x['bytes'] for x in prior_output.values())+24*1024**2
 out=fresh(out,copied_bytes+output_reserve+Z.stat().st_size)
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
 write(out/'immutable-art-link-ledger.json',{'schema':'vc-r150-exact-export-immutable-art-link-ledger/1','linked_source_sha256':linked,'actual_link_count':len(linked),'actual_copied_bytes':copied_bytes,'all_imported_cache_files_independent':True,'all_mutable_source_and_config_independent':True})
 (p/'export_presets.cfg').write_text(preset(p/'export_presets.cfg',r))
 for name in ['data','cache','config','output']:(out/name).mkdir()
 t=out/'data/godot/export_templates/4.6.3.stable';t.mkdir(parents=True);shutil.copy2(Z,t/Z.name);need(sha(t/Z.name)==PINS[Z],'template exact')
 env=dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'))
 log=out/'export.log'
 with log.open('x') as f:run=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--export-release','Web',str(out/'output'/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240)
 (out/'export.exit').write_text(str(run.returncode)+'\n')
 # Validate every linked origin after actual export even on a failed process.
 need(all(sha(base/k)==h for k,h in linked.items()),'actual frozen linked art origin bytes unchanged after one export')
 need(run.returncode==0 and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()),'actual export clean')
 seal_existing(out)
def seal_existing(out):
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r150-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R150 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R143 frozen source including original art and copied imported cache')
 ledger=out/'immutable-art-link-ledger.json'
 if ledger.is_file():
  z=get(ledger);need(z['linked_source_sha256']=={k:v for k,v in r.items() if immutable_art_link(k)} and all(sha(S/'project'/k)==v for k,v in z['linked_source_sha256'].items()) and z['all_imported_cache_files_independent'] and z['all_mutable_source_and_config_independent'],'exact immutable original art link ledger/frozen source')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r150-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r127_actual_browser_receipt_sha256':'f410688d4b26a669fb97a7bf77bf25027d5f8556bafde91a689d5bedbffb202b','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False}
 if ledger.is_file():q['immutable_art_link_ledger_sha256']=sha(ledger)
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r150-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 if 'immutable_art_link_ledger_sha256' in q:need(sha(out/'immutable-art-link-ledger.json')==q['immutable_art_link_ledger_sha256'],'exact immutable original art links receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
NATIVE_RECEIPT='e797ba43dee2641319346fd9b3a7115391dcec5503eca3cf7b0547f69321cbbc'
def verify_prior_r139():
 prior=W/'vc-r139-native-opening-paid-barracks-browser-proof';f=prior/'receipt.json'
 need(sha(f)=='dc999b38d25b74419ca4bb48a1296a36b8eef15f20b64866880e9fb4a4dbae4e','exact prior actual R139 browser receipt')
 j=get(f);shot=j['screenshot'];pre=j['opening_capture_pre'];post=j['opening_capture_post']
 need(j['pass'] and j['actual_visual_capture_pass'] and j['actual_ordinary_barracks_70w'] and j['actual_pack_transfer'] and j['actual_barracks_arm_trace'] and not j['public'] and not j['phone_verified'] and shot['qualified'] and shot['raster']==[960,540] and sha(prior/shot['path'])==shot['sha256']=='3ee7d1032dfa77c08685dc30de06ff237c4e3ebb109d5c96d5bf96eedc2391a9' and pre['readback']['native']['view']==post['readback']['native']['view'],'actual prior matched camera + native paid Web proof')
 stage=W/'vc-r139-native-only-stage'/'stage-receipt.json'
 ex=W/'vc-r139-native-only-export'/'export-receipt.json'
 need(sha(stage)==j['stage_sha256']=='2ab53ae38f3faea20a0c9849d01c6a7670100b2a12bd04f0ff44e3dd76e3d098' and sha(ex)==j['actual_export_sha256']=='d0a357a1aa4230aa8405b41d49c370202dad878ceac553ee4a706bf32c27f013' and get(stage)['pack_sha256']==get(ex)['pack_sha256']==j['pack_sha256'],'actual prior R139 stage/export/pack witness')
 return j
def verify_native_art():
 raw=S/'actual-native-chainmail.log';check=S/'actual-native-check.log'
 need(sha(raw)==NATIVE_RECEIPT and sha(check)=='a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da' and (S/'actual-native-chainmail.exit').read_text().strip()=='0' and (S/'actual-native-check.exit').read_text().strip()=='0','exact actual current R143 native proof and check log/exit')
 marker='R143_NATIVE_CURRENT_CHAINMAIL_PROOF ';txt=raw.read_text();lines=[x[len(marker):] for x in txt.splitlines() if x.startswith(marker)]
 need(len(lines)==1 and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',txt[:txt.index(marker)]) and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',check.read_text()),'actual current native marker, no source errors')
 a=json.loads(lines[0]);m=a['actual_current'];l=m['native_leather_semantic_source'];c=m['native_chainmail_semantic_source'];q=m['current_rows']
 need(a['schema']=='vc-r143-native-current-chainmail/1' and a['pass'] and not a['failures'] and not a['fixture_fog'] and not a['fixture_grants'] and not a['fixture_positions'] and not a['actual_browser'] and not a['actual_raster'] and a['actual_previous_visual_restored'] and a['actual_same_native_query_and_skin'] and a['actual_current_native_surface_counts']==[1928,2384,349,672] and not a['paid_gameplay_repeated'] and not a['ridge_scout_repeated'],'actual exact current native role proof, no Web claim')
 need(len(q)==1 and q[0]['id']==8 and q[0]['actual_same_native_skin_animation_selection_shield'] and q[0]['actual_author_body_triangles']==5333 and q[0]['original_512_pbr_atlas'] and not q[0]['full_hd_body_texture_claim'] and l['actual_current_bound'] and l['actual_leather_triangles']==349 and l['exact_downstream_chainmail_mesh'] and c['actual_current_bound'] and c['actual_source_chainmail_triangles']==672 and c['actual_bound_original_color_normal_and_packed_rmo_pixels']==[2048,2048,2048] and c['actual_original_skin_and_uv0_retained'] and not c['full_body_hd_claim'],'actual current original skin with independent genuine leather/chainmail, not full atlas HD')
 rf=W/'vc-r134-four-authoritative-ridge-private-source'/'actual-native-receipt.json'
 need(sha(rf)=='6d78ff20380131d6e7aa8440235d794bcaf2428ad382ec78a09fa62a0ce6f5ec','exact prior native ridge receipt')
 ridge=get(rf)['actual'];rr=ridge['actual_ridge_receipt']
 need(ridge['pass'] and not ridge['fixture_fog'] and not ridge['fixture_grants'] and not ridge['actual_raster'] and rr['actual_geometry']['cells']==1800 and rr['actual_geometry']['triangles']==7200 and rr['actual_query_projection']['actual_valid'] and rr['actual_current_cells']>0,'prior genuine native scout/ridge not current Web proof')
 return {'actual_current_r143_native_log_sha256':NATIVE_RECEIPT,'actual_current_r143_native_chainmail_pass':True,'actual_current_r143_native_leather_triangles':349,'actual_current_r143_native_chainmail_triangles':672,'actual_native_original_body_atlas_pixels':512,'actual_native_raster':False,'actual_prior_r134_ridge_native_receipt_sha256':sha(rf),'actual_prior_r139_web_paid_and_opening_pass_receipt_sha256':'dc999b38d25b74419ca4bb48a1296a36b8eef15f20b64866880e9fb4a4dbae4e','current_r150_web_chainmail_raster_verified':False,'current_r150_web_ridge_verified':False,'quality_admitted':False,'native_observation_engine':'Godot 4.6.3.stable.official.7d41c59c4'}
def stage(out,ex,exsha):
 q=verify_export(ex,exsha);v=verify_native_art();psha=NATIVE_RECEIPT
 # Independent stage-only check of the three changed raw shaders in the
 # already sealed pack. No retroactive export receipt mutation.
 from inspect_spacing_pck import Pack
 packed=Pack(ex/'output'/(STEM+'.pck'))
 actual_shader_bytes={}
 for n in ['frontier_v14_civic_product_district_ground.gdshader','frontier_v14_civic_product_ground.gdshader','frontier_v19_timber_gate_forecourt_ground.gdshader']:
  data=packed.read(n);expected=sha(S/'project'/n)
  need(bsha(data)==expected,'actual current packed coherent ground shader '+n);actual_shader_bytes[n]={'sha256':expected,'bytes':len(data)}
 v['actual_current_ground_shaders_packed']=actual_shader_bytes

 out=fresh(out,8*1024**2);(out/'runtime').mkdir()
 pack=STEM+'-'+q['pack_sha256']+'.pck'
 for n,r in q['files'].items():
  if n.endswith('.html'):continue
  dst=out/(pack if n.endswith('.pck') else n);os.link(ex/'output'/n,dst);need(row(dst)==r,'actual immutable exported artifact link, no duplicate transfer or mutation')
 # Passive packet decoder from exact native host; no Three assets.
 hostsource={'host_template_sha256':sha(HOST),'attest_module_sha256':sha(ATTEST),'boot_template_sha256':sha(BOOT),'scope':'native packet readback only; no render/lease/commands'}
 write(out/'passive-host-source.json',hostsource);hsrc=sha(out/'passive-host-source.json')
 host=HOST.read_text()
 for k,val in [('QUALIFIED_PACK_SHA256',q['pack_sha256']),('QUALIFIED_ROUTE_PROOF_SHA256',psha),('QUALIFIED_RENDER_SOURCE_SHA256',hsrc)]:
  marker=k+"=''";need(host.count(marker)==1,'one host pin');host=host.replace(marker,k+"='"+val+"'")
 (out/'runtime/r83-startup-admission.mjs').write_text(host);shutil.copy2(ATTEST,out/'runtime/r65-frame-attest.mjs');shutil.copy2(AIM,out/'runtime/wait-current-four-native-aim-r90.mjs')
 manifest={'schema':'vc-r150-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'private_user_args':FLAGS,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r150-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r150-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'actual_native_art_proof_kind':'actual current R143 native stdout log SHA256','native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
 print(sha(out/'stage-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sp=a.add_subparsers(dest='action',required=True)
 e=sp.add_parser('audit')
 e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path)
 e=sp.add_parser('seal-existing');e.add_argument('out',type=pathlib.Path)
 for cmd in ['stage']:
  e=sp.add_parser(cmd);e.add_argument('out',type=pathlib.Path);e.add_argument('export',type=pathlib.Path);e.add_argument('--export-sha',required=True)

 a=a.parse_args()
 try:
  if a.action=='audit':print('source exact',len(audit_source()))
  elif a.action=='export':export(a.out)
  elif a.action=='seal-existing':seal_existing(a.out)
  else:stage(a.out,a.export,a.export_sha)
 except Exception as exc:sys.exit('HOLD: '+str(exc))
