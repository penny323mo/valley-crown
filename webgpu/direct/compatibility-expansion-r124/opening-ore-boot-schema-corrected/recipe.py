#!/usr/bin/env python3
"""Exact R124 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r124-four-hd-materials-private-source'
# Exact frozen pins completed after actual import/receipt; intentionally HOLD until present.
PINFILE=D/'frozen-pins.json'
PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}
S=W/PINDATA.get('source_directory','vc-r124-four-hd-materials-private-source')
SRC_SHA=PINDATA.get('source_receipt_sha256','')
IMPORT_SHA=PINDATA.get('import_receipt_sha256','')
B=W/'vc-r106-art-quality-private-source'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r94_art_clarity.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'855a45205dbdf24d89c8ee6005533a3499deb0fe9c908764723208f3a28aa04f',HOST:'e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'fedeed74bf14d92be6f9be7fe1df1c41576665faef60706d165fd5263a5f950f',BOOT:'ab76aada773190aa1f1cbc79c08d5195b86e29aa883698757d3d97e3fb81d869'}
STEM='frontier-r124-native-playable-private'; ENTRY='frontier-four-r124-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
 need(SRC_SHA and IMPORT_SHA and sha(S/'source-receipt.json')==SRC_SHA and sha(S/'actual-import-receipt.json')==IMPORT_SHA,'exact frozen R124 actual import receipt')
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
 oldsrc=W/'vc-r123-four-cinematic-ore-forge-private-source'
 rh=oldsrc/'actual-import-hold-receipt.json'
 need(sha(rh)==PINDATA['prior_r123_import_hold_sha256'] and not get(rh)['actual_clean_import'] and "Invalid operand of type \"Basis\" for unary operator" in (oldsrc/'actual-import.log').read_text(),'exact prior R123 parse HOLD preserved')
 b=get(oldsrc/'actual-hold-source-files.json');ns=sub(r,'source');pre_source=sub(pre,'source')
 delta={k:{'before':b.get(k),'after':v} for k,v in pre_source.items() if b.get(k)!=v}
 need(set(b)<=set(ns) and delta==a['changed_source'],'exact distinct R124 source correction delta')
 need(ns['frontier_r70_native_battle_hud_layout.gd']=='7b96f92cbace77e09a44d751492fbbca7055eca3c569749e8e50a479436a16b4' and ns['frontier_r122_native_ore_detail.gd']==PINDATA['exact_r124_ore_helper_sha256'] and ns['frontier_r122_cinematic_direct_title.gd']=='7160fb94ea24513139b1dc6a22a8594ebcd49758fbc824cdcb0a3273cbe1938c' and ns['frontier_r121_paid_forge_art.gd']=='3243716d8a4a2edd02720f599785bff3eab02a6cd5eaae91187f23ca1b92e84b' and ns['art/native-r76-title/valley-title-artwork.webp']=='5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5' and ns['art/native-r76-title/royal-emblem.png']=='ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964','exact current cinematic asset and current ore/forge helpers')
 need(ns['frontier_r53_spacing_artist_bridge.gd']==PINDATA['exact_r124_backfill_bridge_sha256'] and ns['frontier_r83_startup_transition_bridge.gd']=='c1ed1275212f19e47047e3d220dd7407b20fd3146b263c79775125190130b25d','exact native-only passive source pair including distinct actual native backfill guard')
 old_import=get(oldsrc/'actual-hold-import-files.json');need(all(sub(r,'import').get(k)==v for k,v in old_import.items()),'all prior exact imports unchanged')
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
 need(i==sub(source,'import'),'exact actual R124 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'proof_r124_visual_product','proof_r97_current_relief_courtyard','r124_four_ground_check','frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r95_native_lead_roof.gd','frontier_r102_private_civic_precinct.gd','frontier_r78_native_detailed_keep.gd','frontier_r106_native_cobblestone.gd','frontier_r114_authored_market.gd','frontier_r116_market_hd.gd','frontier_r122_native_ore_detail.gd','frontier_r122_cinematic_direct_title.gd','frontier_r121_paid_forge_art.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r118_four_manual_slot.gd','frontier_r118_four_verified_mount.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_spacing_records_title.gd','frontier_r115_paid_market_witness.gd','frontier_market.gd','frontier_r66_command_art_hud.gd','frontier_r93_pine_photo_detail.gd','frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_v14_civic_forest_dense_shell.gd','frontier_v15_civic_crossroads_forest_dense_shell.gd','frontier_v9_r043_woodland_shell.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/','art/native-r95-lead/','art/native-r96-forest/','art/native-r102-civic/','art/native-r106-cobblestone/','art/native-r110-thatch/','art/native-r114-market/','art/native-r115-worker-clothing/','art/native-r116-market/','art/native-r121-forge/','art/native-r122-ore/')) and k.endswith(('.bin','.json','.md'))}
 need('art/native-r95-lead/SOURCE-CREDITS.md' in raw and 'art/native-r95-lead/SOURCE-RECEIPT.json' in raw and 'art/native-r106-cobblestone/SOURCE-CREDITS.md' in raw and 'art/native-r106-cobblestone/SOURCE-RECEIPT.json' in raw and 'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw and 'art/native-r110-thatch/SOURCE-CREDITS.md' in raw and 'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw and 'art/native-r114-market/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-RECEIPT.json' in raw and 'art/native-r116-market/SOURCE-CREDITS.md' in raw and 'art/native-r116-market/semantic-split-receipt.json' in raw and 'art/native-r116-market/R115-DONOR-SOURCE-RECEIPT.json' in raw and 'art/native-r121-forge/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-CREDITS.md' in raw and 'art/native-r122-ore/SOURCE-RECEIPT.json' in raw,'actual source notices and new official foliage attribution')
 need(sum(k.endswith('.bin') for k in raw)==57 and all(bsha(p.read(k))==v for k,v in raw.items()),'actual fifty-seven exact raw native HD maps and credits')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 remaps={}
 for k in sorted(source):
  if not k.endswith('.import') or not k.startswith(('ui/portraits/r93/','ui/portraits/r104/','art/native-r96-forest/','art/native-r102-civic/','art/native-r114-market/','art/native-r116-market/','art/native-r121-forge/','art/native-r76-title/valley-title-artwork.webp','art/native-r76-title/royal-emblem.png')):continue
  raw_src=(project/k).read_bytes();need(bsha(raw_src)==source[k] and raw_src.count(b'[deps]')==1,'exact source import metadata '+k)
  expected=raw_src.split(b'[deps]',1)[0].rstrip(b'\n')+b'\n\x00'
  targets=re.findall(rb'path(?:\.[a-z]+)?="res://(\.godot/imported/[^"]+)"',expected)
  need(targets and all(t.decode() in packed for t in targets) and k in p.entries and p.read(k)==expected,'actual runtime import remap and imported resources '+k)
  remaps[k]={'remap_sha256':bsha(expected),'packed_imports':{t.decode():packed[t.decode()] for t in targets}}
 need(sum(k.startswith('ui/portraits/r93/') for k in remaps)==2 and sum(k.startswith('ui/portraits/r104/') for k in remaps)==5 and sum(k.startswith('art/native-r96-forest/') for k in remaps)==15 and sum(k.startswith('art/native-r102-civic/') for k in remaps)==47 and sum(k.startswith('art/native-r114-market/') for k in remaps)==8 and sum(k.startswith('art/native-r116-market/') for k in remaps)==8 and sum(k.startswith('art/native-r121-forge/') for k in remaps)==PINDATA['actual_forge_runtime_remap_count'] and all(k in remaps for k in ['art/native-r76-title/valley-title-artwork.webp.import','art/native-r76-title/royal-emblem.png.import']),'exact prior and new current art runtime remaps')
 credits={}
 for k in ['ui/portraits/r93/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-CREDITS.md','ui/portraits/r104/SOURCE-RECEIPT.json']:
  need(bsha(p.read(k))==source[k],'exact portrait credit/source receipt '+k);credits[k]=source[k]
 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') for k in p.entries),'old R88 forest pilot not packed')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'runtime_remaps':remaps,'portrait_credits':credits,'all_fixture_scripts_excluded':True}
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
 out=out.absolute();need(out.is_relative_to(W) and out.name.startswith('vc-r124-') and out.is_dir() and not (out/'export-receipt.json').exists(),'exact existing independent R124 output, no overwrite')
 r=audit_source();p=out/'project';log=out/'export.log'
 text=log.read_text()
 need((out/'export.exit').read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean already executed export process')
 need((out/'output'/(STEM+'.pck')).is_file(),'existing actual pack only, no rerun')
 post=validate_post(p,r);need(audit_source()==r,'R124 and R102 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r124-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','actual_import_receipt_sha256':IMPORT_SHA,'exact_native_crop_contact_pass_sha256':'4a81ba5839fd0fee5a1d856ecb9e63b9a1ed490ed9c2e010d80a8d3d2c85eddb','exact_prior_r102_capture_hold_sha256':'d880f3d5d424e283a67ff4e7ce36a61a2436498d0d90f6c6a0526d85c2590fa0','exact_prior_r100_browser_raster_receipt_sha256':'8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd','exact_prior_r100_visual_quality_hold_sha256':'f8ebb7a6e3ef5daf3c7906b47e42a49c24167ad9a8639e8bf8da4bf6b2d6c689','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r124-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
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
 return {'prior_r116_native_paid_market_semantic_pass':True,'prior_r116_native_forest_coverage_pass':True,'prior_r116_native_worker_clothing_pass':True,'current_r124_actual_native_paid_ui_witness':False,'prior_native_receipt_sha256':prior,'full_current_market_browser_pass':False,'native_observation_engine':'Godot4.6.3.stable.official.7d41c59c4','target_engine':'Godot 4.6.3.stable.official.7d41c59c4','native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'actual_ordinary_paid_market_browser_required':True,'current_capture_backing_target':[960,540]}
def verify_native_art(proof,psha):
 need(proof.resolve()==S.resolve() and psha==PINDATA.get('actual_r124_native_art_receipt_sha256'),'exact current actual native opening art proof pin')
 f=proof/PINDATA['actual_r124_native_art_receipt_file'];need(sha(f)==psha,'exact current actual native art receipt')
 v=get(f);a=v['actual']
 need(v['schema']=='vc-r124-four-cinematic-ore-forge-actual-native/1' and v['actual_check_exit']==0 and v['actual_native_exit']==0 and v['actual_project_bytes_unchanged'] and v['source_receipt_sha256']==SRC_SHA and v['import_receipt_sha256']==IMPORT_SHA and a['pass'] and not a['failures'] and not a['ore_failures'] and not v['actual_raster'] and not v['actual_browser'] and not v['public'],'actual current native art binding passed; not raster/public')
 raw=proof/'actual-native.log';check=proof/'check-external.log'
 need(sha(raw)==v['raw_native_log_sha256'] and sha(check)==v['check_log_sha256'] and (proof/'actual-native.exit').read_text().strip()=='0' and (proof/'check-external.exit').read_text().strip()=='0','exact actual native check/runtime/logs')
 txt=raw.read_text();need(not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR):',txt) and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',check.read_text()),'no script/shader compile errors')
 marker='R123_NATIVE_COMBINED_ART_PROOF '
 markers=[line[len(marker):] for line in txt.splitlines() if line.startswith(marker)]
 need(len(markers)==1 and json.loads(markers[0])==a,'actual exact raw native final proof marker')
 # The seven pre-bind original inspection probes logged absent metadata.
 # Keep that actual diagnostic explicit rather than claiming a clean native log.
 meta_warning="ERROR: The object does not have any 'meta' values with the key 'r122_original_ore_inspection_pose'."
 meta_count=txt.count(meta_warning)
 need(meta_count==7 and all(line==meta_warning for line in txt[:txt.index(marker)].splitlines() if line.startswith('ERROR:')),'scope known prior query diagnostic only; no other pre-result ERROR')
 ore=a['actual_opening_ore'];rows=ore['actual_current_ore_rows'];need(ore['schema']=='vc-r122-native-ore-detail/1' and ore['shared_map_count']==3 and not ore['error'] and not ore['actual_raster_verified'] and not ore['public_quality_admitted'] and len(rows)==1 and a['actual_ore_reset'],'actual opening ore binding and reset')
 row=rows[0];w=row['actual_crop_witness']
 need(row['id']==2 and row['kind']==2 and row['owner']==0 and row['left']>0 and row['same_actual_mesh'] and row['actual_triangles']==2040 and row['original_query_pose_retained'] and row['original_fallback_retained'] and len(row['actual_native_current_mask'])==9 and row['source_glb_sha256']=='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74' and [row['actual_diffuse_pixels'],row['actual_normal_pixels'],row['actual_arm_pixels']]==[2048,1024,1024] and w['projection_space']=='native_logical_viewport_not_raster' and w['actual_projected_visual_in_viewport'] and w['actual_native_hud_observed'] and w['actual_projected_visual_hud_clear'] and not w['actual_projected_hud_overlaps'],'actual original 9-cell query preserved; real 2K ore and projected native rect')
 p=a['forge_payment'];need(p['accepted'] and p['delta']==[0,100,30] and len(p['cells'])==21 and a['forge_triangle_roles']=={'all':9334,'original_accents':2768,'true_2k_broad':6566} and a['actual_forge_reset'],'actual independent paid forge method PASS; not opening raster or Web proof')
 prior=verify_prior_native_art(W/'vc-r116-four-market-hd-forest-coverage-private-source',NATIVE_RECEIPT)
 fixed=W/'vc-r120-four-fixed-worker-native-scope-private-source/actual-native-receipt.json';need(sha(fixed)=='b8d8559b66b3e746a8192a1fce89316ac7da867a25910319573d8eba73bf2558' and get(fixed)['actual']['pass'],'actual prior native fixed worker signal pass')
 return {**prior,'actual_r124_current_native_opening_art_pass':True,'actual_current_native_receipt_sha256':psha,'actual_native_prebind_inspection_metadata_errors':meta_count,'actual_native_script_shader_errors':0,'actual_native_log_clean':False,'actual_native_paid_forge_method_pass':True,'prior_r120_native_fixed_worker_signal_pass':True,'current_r124_actual_web_ore_visual_unverified':True,'actual_native_raster':False,'quality_admitted':False}
def stage(out,ex,exsha,proof,psha):
 q=verify_export(ex,exsha);v=verify_native_art(proof,psha)
 donor=D/'actual-existing-ore-donor-closure-receipt.json';need(sha(donor)=='c5fd1035f4657058902a9e7472e192ac08fa4557db5faf00a7cc5961823896ee' and get(donor)['actual_export_receipt_sha256']==exsha and get(donor)['actual_pack_sha256']==q['pack_sha256'] and len(get(donor)['actual_runtime_remaps'])==4,'separate actual existing ore donor closure, exact same pack')
 v['actual_donor_closure_receipt_sha256']=sha(donor)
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
 manifest={'schema':'vc-r124-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'native_art_proof_sha256':psha,'native_observation_pair':v,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r124-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r124-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha,'native_observation_pair':v,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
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
