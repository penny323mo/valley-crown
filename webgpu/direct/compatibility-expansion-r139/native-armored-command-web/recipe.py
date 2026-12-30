#!/usr/bin/env python3
"""Exact R139 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r139-four-stable-command-armored-private-source'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
S=W/PINDATA.get('source_directory','vc-r139-four-stable-command-armored-private-source')
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'5862c8e74191b08e3ab628c23220305c77cd0cc8176f84673fb01af789831f4e'}
STEM='frontier-r139-native-playable-private'; ENTRY='frontier-four-r139-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
def audit_source():
 for p,h in PINS.items():need(sha(p)==h,'exact tool/source '+str(p))
 need(SRC_SHA and IMPORT_SHA and sha(S/'source-receipt.json')==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA,'exact frozen R139 actual import receipt')
 r=scan(S/'project');a=get(S/'source-receipt.json');imp=get(S/'actual-import-receipt.json')
 need(a['schema']==PINDATA.get('source_schema') and imp['schema']==PINDATA.get('import_schema') and not a['public'] and not imp['public'] and imp['source_receipt_sha256']==SRC_SHA,'private exact source/actual import')
 for n in ['source','import','full']:
  f=S/f'actual-{n}-files.json';need(sha(f)==imp[n+'_files_sha256'] and get(f)==sub(r,n),'exact frozen imported '+n)
  f=S/f'pre-import-{n}-files.json';need(sha(f)==a['exact_'+n+'_hashes_sha256'],'exact preimport '+n)
 pre=get(S/'pre-import-full-files.json');old=sub(pre,'source')
 need(imp['actual_import_exit']==0 and (S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.log')==imp['actual_import_log_sha256'] and imp['godot_version']=='4.6.3.stable.official.7d41c59c4' and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',(S/'actual-import.log').read_text()),'actual clean native target importer')
 need(sub(r,'source')==old|imp['new_source_sidecars'],'unchanged preexisting source bytes except actual new sidecars')
 oldimp=sub(pre,'import');newimp=sub(r,'import');changes={k:{'before':oldimp.get(k),'after':v} for k,v in newimp.items() if oldimp.get(k)!=v}
 need(set(oldimp)<=set(newimp) and changes==imp['changed_imports'] and all(x['before'] is None for x in changes.values()),'actual exact inherited R110 cache unchanged')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6' and r['frontier_r78_native_detailed_keep.gd']=='e198961cd29539f7af1b3a02f89727d01c6182ce9bd5a3dd8cbe7bb88f4dd606' and r['frontier_r102_private_civic_precinct.gd']=='fa473c3f98b67b10ae35feaac7b18a7487ae6522f46b27ea140b0ce8b454ede9','actual crop authority and scoped castle/held alternate')
 paid=W/'vc-r104-paid-crop-contact-native-source/actual-native-receipt.json';need(sha(paid)=='4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb' and get(paid)['actual']['pass'] and get(paid)['actual_model_sha256']==r['frontier_r50_timber_reserved_contacts_candidate.gd'],'actual earlier paid native crop proof retained')
 old=W/'vc-r105-native-only-browser-proof/receipt.json';need(sha(old)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65' and get(old)['screenshot']['qualified'],'actual R105 rejected visual evidence retained');prior=W/'vc-r108-native-only-browser-proof/receipt.json';need(sha(prior)=='19018054c14aeb70ab203d6e3b0f4da57c578961c1aaaa8798ab9fefe9044a08' and not get(prior)['actual_native_capture'],'actual R108 no screenshot HOLD retained')
 prior111=W/'vc-r111-native-only-browser-proof/receipt.json'
 need(sha(prior111)=='6f54724d0fe95391fe02d9c28802c859c227474a3b9846dafd4284b41a8c5740' and not get(prior111)['actual_native_capture'] and not get(prior111)['native_opening_pass'],'prior actual R111 1280 freshness HOLD retained')
 oldsrc=W/'vc-r136-four-private-armored-leather-source'
 need(sha(oldsrc/'source-receipt.json')=='96eaef29119fdf25c49a4b5f185020e771ab4c5c530951ce9cde6925e53fa6b6' and sha(oldsrc/'actual-import-receipt.json')=='cb37f619108adbc260874630fe5fde2610f6ba201d8069a6d681b8fe8bbe8aaa' and a['base_import_receipt_sha256']==sha(oldsrc/'actual-import-receipt.json'),'exact R136 actual source baseline')
 b=get(oldsrc/'actual-source-files.json');ns=sub(r,'source');pre_source=sub(pre,'source')
 delta={k:{'before':b.get(k),'after':v} for k,v in pre_source.items() if b.get(k)!=v}
 expected={k:{'before':v['before'],'after':v['after']} for k,v in a['changed_source'].items()}
 need(set(b)==set(pre_source)==set(ns) and delta==expected and len(delta)==3 and a['overlay_receipt_sha256']=='4c952082a1104aa06d1b6179315b89cbcef9d23cd4cd938387f1e04214661f13','exact R139 merged 3-file stable command overlay')
 need(ns['frontier_r123_native_command_trace.gd']=='8ffbf1b61e6401a953dc00a0b2bf0f4a8dc0d2a41d0510285b9ea62b9cffae60' and ns['frontier_r51_spacing_view.gd']=='663daf6e22e0b6215daa7bb2133f16a8b39bc307ac7e65fde1827d31ec235996' and ns['frontier_r70_native_battle_hud_layout.gd']=='22d4bd1a09d4fab73521bf6500c2028cfe5bb56ab4da47f991735ff74cc7a643' and ns['frontier_r130_native_armored_spear.gd']=='740dc6d6efa896e44ba7fe3c0e309d866e720edc83c21826832b0473c6eaff0b' and ns['frontier_r133_armored_leather.gd']=='eebe949a66edce1b7ff2cdf50e74831e824f9c4b8967a42e7db620ec7f50aad1' and ns['frontier_r133_armored_leather_detail.gdshader']=='4d638f8d997295f79c73a3651cb5f286202c1082e2e99b4d741330cbc5173060','exact current stable command/private armored body source')
 need(sub(r,'import')==get(oldsrc/'actual-import-files.json'),'all exact R136 actual imports preserved')
 prior127=W/'vc-r127-native-only-browser-proof/receipt.json';v=get(prior127);p=prior127.parent/v['screenshot']['path']
 need(sha(prior127)=='f410688d4b26a669fb97a7bf77bf25027d5f8556bafde91a689d5bedbffb202b' and v['pass'] and v['native_opening_pass'] and v['actual_browser_run'] and v['screenshot']['qualified'] and sha(p)==v['screenshot']['sha256']=='b94d59d588ce17ca835f7ae13c070e7d0100b8d69cec9451d10aa75364055537' and v['quality_actual_witness']['actual_target_draw_call_observed'] and v['quality_actual_witness']['actual_render_scale_property']==1.25 and not v['full_product_pass'] and not v['public'],'actual R127 opening and real observed GL draw target, not gameplay/public')
 prior125=W/'vc-r125-native-only-browser-proof/receipt.json';need(sha(prior125)=='c57acf1f5bcaaef8d9be909c1377e9efd3b97b77aa7e5dbc708869a4b21519b1' and get(prior125)['pass'] and get(prior125)['screenshot']['qualified'],'actual prior R125 genuine current native raster')
 save=W/'vc-r118-four-manual-save-private-source/actual-native-receipt.json';need(sha(save)=='b8553613314a29b5fd606fa4cecf7221cc09fcabbe9d5b11d3a81f8690bc4190' and get(save)['actual']['pass'] and not get(save)['actual_web'],'prior actual native manual save/fog restore PASS, not Web')
 prior117=W/'vc-r117-native-only-browser-proof/receipt.json';need(sha(prior117)=='a518696a8c2ea826e9d3766fb8993c8736f98434e0f378e0256d7ac9d52745b9' and not get(prior117)['actual_market_raster'],'exact prior real DOM delivery but stale moving-target selection HOLD')
 prior115=W/'vc-r115-native-only-browser-proof/receipt.json';need(sha(prior115)=='c7840c62e42eff745cda1c1ddf604274a72fa207d32158a76564dc454c867420' and get(prior115)['blocked_phase']=='barracks_worker_selected' and not get(prior115)['actual_market_raster'],'exact historical real transport/selection HOLD without market raster')
 prior113=W/'vc-r113-native-only-browser-proof/receipt.json'
 need(sha(prior113)==PINDATA['prior_r113_browser_receipt_sha256'] and get(prior113)['pass'] and get(prior113)['screenshot']['qualified'],'actual prior R113 real native 960 raster baseline')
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
 need(i==sub(source,'import'),'exact actual R139 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r139_visual_product','proof_r97_current_relief_courtyard','r139_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r130_native_armored_spear.gd','frontier_r133_armored_leather.gd','frontier_r123_native_command_trace.gd','frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r114_authored_market.gd','frontier_r116_market_hd.gd','frontier_r122_native_ore_detail.gd','frontier_r122_cinematic_direct_title.gd','frontier_r121_paid_forge_art.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r126_native_field_skin.gd','frontier_team_minimap.gd','frontier_r118_four_manual_slot.gd','frontier_r118_four_verified_mount.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_spacing_records_title.gd','frontier_r115_paid_market_witness.gd','frontier_market.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r102-civic/','art/native-r106-cobblestone/','art/native-r110-thatch/','art/native-r114-market/','art/native-r115-worker-clothing/','art/native-r116-market/','art/native-r121-forge/','art/native-r122-ore/','art/native-r130-actor-body/','art/native-r133-actor-leather/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw and 'art/native-r110-thatch/SOURCE-CREDITS.md' in raw and 'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw and 'art/native-r114-market/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-RECEIPT.json' in raw and 'art/native-r116-market/SOURCE-CREDITS.md' in raw and 'art/native-r116-market/semantic-split-receipt.json' in raw and 'art/native-r116-market/R115-DONOR-SOURCE-RECEIPT.json' in raw and 'art/native-r121-forge/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-RECEIPT.json' in raw,'actual source notices and new official foliage attribution')
 need(sum(k.endswith('.bin') for k in raw)==60 and all(bsha(p.read(k))==v for k,v in raw.items()),'actual prior 57 raw native maps plus genuine body geometry and 2 original leather maps/credits')
 new_actor={'art/native-r130-actor-body/man-at-arms-skinned-body.bin':'b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6','art/native-r130-actor-body/SOURCE-CREDITS.md':'a50e94079b4e125c17a7a4721039fe68d35265f5b5d1a1993572e0f00a5748fb','art/native-r130-actor-body/SOURCE-RECEIPT.json':'e8fe1719cf8bf7328f4eea44691f4fbf76b3395e3e45398dceaa67b99c8bdbd9','art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin':'3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98','art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin':'8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83','art/native-r133-actor-leather/SOURCE-CREDITS.md':'3d7458ff39569fe553aebc1909ff8b6e57c03ae27a7ea61e59bbd02eb3f46835','art/native-r133-actor-leather/SOURCE-RECEIPT.json':'cf11bef3fafb678c788c8621217dfaf2b758c88514400adf04a1db3c9ae258e1','art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin':'b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8'}
 need(all(raw.get(k)==v for k,v in new_actor.items()),'exact new licensed body and genuine original 2K leather detail closure')
 shader='frontier_r133_armored_leather_detail.gdshader'
 need(bsha(p.read(shader))==source[shader]=='4d638f8d997295f79c73a3651cb5f286202c1082e2e99b4d741330cbc5173060','exact packed actual leather semantic shader bytes')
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
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'runtime_remaps':remaps,'portrait_credits':credits,'actor_pilot_raw_closure':new_actor,'actor_pilot_shader_sha256':source[shader],'all_fixture_scripts_excluded':True}
def export(out):
 r=audit_source();base=S/'project';out=fresh(out,sum(x.stat().st_size for x in base.rglob('*') if x.is_file())+200*1024**2)
 p=out/'project';shutil.copytree(base,p);need(scan(p)==r,'exact independent copy')
 (p/'export_presets.cfg').write_text(preset(p/'export_presets.cfg',r))
 for name in ['data','cache','config','output']:(out/name).mkdir()
 t=out/'data/godot/export_templates/4.6.3.stable';t.mkdir(parents=True);shutil.copy2(Z,t/Z.name);need(sha(t/Z.name)==PINS[Z],'template exact')
 env=dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'))
 log=out/'export.log'
 with log.open('x') as f:run=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--export-release','Web',str(out/'output'/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240)
 (out/'export.exit').write_text(str(run.returncode)+'\n')
 need(run.returncode==0 and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log.read_text()),'actual export clean')
 seal_existing(out)
def seal_existing(out):
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r139-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R139 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R139 and R102 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r139-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r127_actual_browser_receipt_sha256':'f410688d4b26a669fb97a7bf77bf25027d5f8556bafde91a689d5bedbffb202b','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r139-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
NATIVE_RECEIPT='6e7eb3b0ce3bc50985c950e82d0f481005b132b84ac363d3adc2bff070f1102d'
def verify_prior_native_art(proof,psha):
 need(psha==NATIVE_RECEIPT and proof.resolve()==W/'vc-r116-four-market-hd-forest-coverage-private-source' and sha(proof/'market-actual-native-receipt.json')==psha,'exact prior actual paid semantic market proof')
 prior={'market':psha,'forest':'51025c21efbb0158f8017633fd149be20720ab585d4a1a944ffcdaae55f4bfb7','worker':PINDATA['prior_r116_worker_receipt_sha256']}
 for key,h in prior.items():
  f=proof/(key+'-actual-native-receipt.json');need(sha(f)==h,'exact prior '+key+' native receipt');v=get(f)
  need(v['actual_check_exit']==0 and v['actual_native_exit']==0 and v['actual_project_bytes_unchanged'] and v['source_receipt_sha256']=='a00f65594f57486682c39e2b795114b18a8a6728d1f58e45ada2c95828b7e35b' and v['import_receipt_sha256']=='1e3c691903ab9a5e458608cb79295c77028fad38442d9ed6f1d1543f200d7244' and v['raw_native_log_sha256']==sha(proof/(key+'-actual-native.log')) and v['actual']['pass'] and not v['actual']['failures'] and not v['actual_raster'] and not v['public'],'actual clean prior '+key+' native proof')
 a=get(proof/'market-actual-native-receipt.json')['actual'];m=a['actual_semantic_hd_before_reset']
 need(a['market_payment']['accepted'] and a['market_payment']['delta']==[0,90,25] and len(a['market_payment']['cells'])==21 and a['actual_semantic_reset'] and m['actual_structural_wood_2k_bound'] and m['actual_fabric_2k_weave_detail_bound'] and m['hd_quality_ready'] is False and len(m['actual_markets'])==1,'actual prior paid market exact source binding, retained cloth pattern quality hold')
 return {'prior_r116_native_paid_market_semantic_pass':True,'prior_r116_native_forest_coverage_pass':True,'prior_r116_native_worker_clothing_pass':True,'current_r139_actual_native_paid_ui_witness':False,'prior_native_receipt_sha256':prior,'full_current_market_browser_pass':False,'native_observation_engine':'Godot4.6.3.stable.official.7d41c59c4','target_engine':'Godot 4.6.3.stable.official.7d41c59c4','native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'actual_ordinary_paid_market_browser_required':True,'current_capture_backing_target':[960,540]}
def verify_native_art(proof,psha):
 # Prior exact native R136 body+leather binds on identical assets/helpers;
 # separate R131 ground/light and R127 HUD proofs. R139 changed stable
 # command source is not yet native or Web interaction qualified.
 need(proof.resolve()==(W/'vc-r136-four-private-armored-leather-source').resolve() and psha=='01e9243f25108fa2222bd2ad1080057c5717658523cae3acad280adcb707fc7a','exact independently proven prior R136 native artwork scope')
 f=proof/'actual-native-receipt.json';need(sha(f)==psha,'exact prior R136 actual receipt')
 v=get(f);a=v['actual'];m=a['actual_current_after_mount'];l=m['native_leather_semantic_source']
 need(v['schema']=='vc-r136-four-private-armored-leather-actual-native/1' and v['actual_check_exit']==0 and v['actual_native_exit']==0 and v['actual_project_bytes_unchanged'] and v['source_receipt_sha256']=='96eaef29119fdf25c49a4b5f185020e771ab4c5c530951ce9cde6925e53fa6b6' and v['import_receipt_sha256']=='cb37f619108adbc260874630fe5fde2610f6ba201d8069a6d681b8fe8bbe8aaa' and not v['actual_browser'] and not v['actual_raster'] and not v['public'],'exact prior R136 target native source proof')
 raw=proof/'actual-native.log';check=proof/'check-external.log'
 need(sha(raw)==v['raw_native_log_sha256'] and sha(check)==v['check_log_sha256'] and (proof/'actual-native.exit').read_text().strip()=='0' and (proof/'check-external.exit').read_text().strip()=='0','actual previous R136 check/runtime')
 need(not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',check.read_text()) and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',raw.read_text()),'actual clean prior R136 runtime')
 need(a['pass'] and not a['failures'] and not a['fixture_grants'] and not a['fixture_positions'] and not a['fixture_fog'] and a['actual_prior_visual_restored'] and a['actual_move']['actual_walk_bone_motion'] and a['actual_attack_source_sample']['actual_two_distinct_bone_poses'] and not a['actual_attack_source_sample']['native_combat_committed'] and not a['actual_raster'],'actual native prior body/movement, attack sample not combat')
 need(m['private_enabled'] and not m['actual_runtime_visual_qualified'] and len(m['current_rows'])==1 and m['current_rows'][0]['actual_author_body_triangles']==5333 and m['current_rows'][0]['actual_old_mesh_preserved_hidden'] and m['current_rows'][0]['actual_same_native_skin_animation_selection_shield'] and m['current_rows'][0]['original_512_pbr_atlas'] and not m['current_rows'][0]['full_hd_body_texture_claim'] and l['actual_current_bound'] and l['actual_leather_triangles']==349 and l['actual_original_photo_detail_pixels']==[2048,2048,2048] and l['original_atlas_pixels']==512 and not l['full_hd_atlas_claim'],'actual prior original authored body and true 2K leather semantic349 only, not full HD')
 base=W/'vc-r131-four-coherent-ground-depth-command-private-source';nf=base/'actual-native-receipt.json';n=get(nf)
 need(sha(nf)=='b724c6d0dfad3e864c1ef1e1f3ee4a311c855d6639c51052f013f41b100e8092' and n['actual_check_exit']==0 and n['actual_native_exit']==0 and n['actual']['pass'] and n['actual']['actual_same_model_camera_fog'] and n['actual']['actual_ground_source']['actual_native_mask_identity'] and n['actual']['actual_ground_source']['actual_native_texture_identity'] and n['actual']['actual_lighting']['actual_current_light_properties_bound'] and not n['actual_raster'],'exact prior native R131 ground/light actual proof retained')
 oldhud=W/'vc-r127-four-native-quality-hud-private-source/actual-hud-native-receipt.json';h=get(oldhud)
 need(sha(oldhud)=='b555a33c837c05c60e7403c03b2e85ecf277d2d78010a63e1ea834a003d87493' and h['actual_check_exit']==0 and h['actual_native_exit']==0 and h['actual']['pass'] and h['actual']['actual_barracks_armed'] and h['actual']['actual_native_signal_only'] and not h['actual']['actual_physical_input'],'exact prior native R127 HUD source signal proof only')
 return {'actual_prior_r136_body_leather_pass':True,'actual_r136_native_receipt_sha256':psha,'actual_prior_r131_ground_light_pass':True,'actual_r131_native_receipt_sha256':sha(nf),'actual_prior_r127_hud_signal_pass':True,'actual_r127_hud_receipt_sha256':sha(oldhud),'current_r139_native_combined_proof':False,'current_r139_stable_physical_command_verified':False,'current_r139_actual_web_quality_unverified':True,'actual_native_raster':False,'quality_admitted':False,'native_observation_engine':'Godot 4.6.3.stable.official.7d41c59c4','actual_prior_body_triangles':5333,'actual_prior_leather_triangles':349,'actual_prior_atlas_pixels':512,'full_hd_body_claim':False}
def verify_current_native_hud():
 # The prior R136 body/ground lineage does not qualify the R139 input
 # changes. Require the independent actual current native signal fixture
 # when produced, but never call its method a real physical browser tap.
 need(PINDATA.get('actual_r139_current_hud_receipt_sha256'),'actual current R139 HUD scope proof pin pending')
 root=S;f=root/PINDATA['actual_r139_current_hud_receipt_file'];need(sha(f)==PINDATA['actual_r139_current_hud_receipt_sha256'],'exact actual current native HUD receipt')
 v=get(f);a=v['actual']
 need(v['schema']==PINDATA['actual_r139_current_hud_receipt_schema'] and v['actual_check_exit']==0 and v['actual_native_exit']==0 and v['source_receipt_sha256']==SRC_SHA and v['import_receipt_sha256']==IMPORT_SHA and v['actual_project_bytes_unchanged'] and not v['public'] and not v['actual_browser'] and not v['actual_raster'] and v['fixture_sha256']=='e0ac96089f46db6c10f99e94b1d1c01e87d592480e34366282cbaaaded8a80ee','actual current native scope exact frozen source/import')
 raw=root/PINDATA['actual_r139_current_hud_log_file'];check=root/PINDATA['actual_r139_current_hud_check_file']
 need(sha(raw)==v['raw_native_log_sha256'] and sha(check)==v['check_log_sha256'] and (root/PINDATA['actual_r139_current_hud_exit_file']).read_text().strip()=='0' and (root/PINDATA['actual_r139_current_hud_check_exit_file']).read_text().strip()=='0','exact current native HUD check/runtime log/exit')
 marker='R139_NATIVE_STABLE_HUD_SIGNAL_PROOF ';txt=raw.read_text();lines=[x[len(marker):] for x in txt.splitlines() if x.startswith(marker)]
 need(len(lines)==1 and json.loads(lines[0])==a and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',txt[:txt.index(marker)]) and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',check.read_text()),'actual current R139 native signal proof marker, no source errors')
 need(a['schema']=='vc-r139-native-stable-hud-signal-proof/1' and a['pass'] and not a['failures'] and a['actual_native_signal_only'] and not a['actual_physical_input'] and not a['actual_browser'] and not a['actual_raster'] and not a['physical_phone'] and not a['fixture_grants'] and not a['public'],'actual native GUI signal only')
 t=a['actual_initial_trace'];w=a['worker_signal_receipt'];z=a['actual_after_native_signal_trace'];rows=z['rows']
 need(t['actual_trace_profile']=='vc-r137-root-passive-all-pointer/1' and t['actual_root_input_registered'] and t['actual_observer_can_process'] and t['actual_root_events']==0 and t['serial']==0 and not t['rows'] and not t['actual_layout_hold'],'actual current native root observer idle and registered')
 need(w['actual_pressed'] and w['actual_own_visible_at_press'] and w['actual_actor_unchanged'] and w['actual_bank_unchanged'] and w['actual_selected_after']==[w['actor']] and a['actual_model_unchanged'] and a['actual_barracks_armed'] and a['actual_pending_after_signal']=='barracks','actual original native worker/arm signal and unchanged model')
 samples=a['actual_layout_samples'];rect=a['actual_barracks_rect'];instance=a['actual_barracks_instance']
 need(a['actual_viewport']==[960,540] and len(samples)==3 and all(x['grid']['schema']=='vc-r137-native-single-grid-commit/1' and x['grid']['trial_grid_writes']==0 and x['grid']['actual_writes_this_reflow']==0 and x['actual_rect']==rect and x['actual_instance']==instance and x['grid']['final_columns']==x['actual_grid_columns'] for x in samples),'actual current 3 stable layout frames, exact native original button')
 need(z['actual_root_events']==0 and z['actual_scope_skipped_raw']==0 and not z['actual_layout_hold'] and len(rows)==2 and rows[0]['phase']=='actual_command_enter' and rows[0]['action']=='barracks' and rows[0]['button']['instance']==instance and rows[0]['button']['pressed_connections']==1 and rows[1]['phase']=='actual_command_return' and rows[1]['action']=='barracks' and rows[1]['armed'] and rows[1]['same_native_tick'] and rows[1]['actual_bank_unchanged'] and rows[1]['actual_site_count_unchanged'],'actual current native arm enters/returns, no physical event or payment')
 return {'actual_current_r139_native_hud_signal_pass':True,'actual_current_r139_native_hud_receipt_sha256':sha(f),'actual_native_stable_layout_frames':3,'actual_native_barracks_signal_only':True,'actual_native_barracks_payment_verified':False,'actual_native_physical_input_verified':False}
def stage(out,ex,exsha,proof,psha):
 q=verify_export(ex,exsha);v=verify_native_art(proof,psha);v.update(verify_current_native_hud())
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
 manifest={'schema':'vc-r139-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'private_user_args':['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot'],'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r139-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r139-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
 print(sha(out/'stage-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sp=a.add_subparsers(dest='action',required=True)
 e=sp.add_parser('audit')
 e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path)
 e=sp.add_parser('seal-existing');e.add_argument('out',type=pathlib.Path)
 for cmd in ['stage']:
  e=sp.add_parser(cmd);e.add_argument('out',type=pathlib.Path);e.add_argument('export',type=pathlib.Path);e.add_argument('--export-sha',required=True)
  if cmd=='stage':e.add_argument('proof',type=pathlib.Path);e.add_argument('--proof-sha',required=True)
 a=a.parse_args()
 try:
  if a.action=='audit':print('source exact',len(audit_source()))
  elif a.action=='export':export(a.out)
  elif a.action=='seal-existing':seal_existing(a.out)
  else:stage(a.out,a.export,a.export_sha,a.proof,a.proof_sha)
 except Exception as exc:sys.exit('HOLD: '+str(exc))
