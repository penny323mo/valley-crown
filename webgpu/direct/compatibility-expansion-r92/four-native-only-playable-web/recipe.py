#!/usr/bin/env python3
"""Exact R92 private native-only export -> independent native proof -> byte-bound stage.
No work unless explicit subcommand and fresh output. No public/push/browser.
"""
import argparse,base64,hashlib,json,os,pathlib,re,shutil,subprocess,sys
D=pathlib.Path(__file__).resolve().parent; W=D.parent
S=W/'vc-r92-four-contact-courtyard-aim-source'; SRC_SHA='d3eb56aa8d6554c756c8d45aa490c0467d007c3382fbf40abfc0f401eb8be782'
B=W/'vc-r90-four-paid-contact-product-source'; B_SHA='9f7cbeda518b2bdde165b77645b54b9df0c5ebf57492e70a503c86d0e32de47e'
ENGINE=pathlib.Path('/tmp/vc-r32-work/pack/godot'); Z=pathlib.Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
H=pathlib.Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
FIX=D/'proof_r89_courtyard.gd'; HOST=D/'host.template.mjs'; ATTEST=D/'r65-frame-attest.mjs'; AIM=D/'wait-current-four-native-aim-r90.mjs'; BOOT=D/'native-only-boot.template.mjs'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',Z:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',H:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',FIX:'fbae24d3f67e4bc3c5a30e1d2c506bdb37ea261b22d7c7ca36f2db0aca2a6238',HOST:'926bc86366a4335261fa6961b9d4f4a53b2313d3cf111551e9ce1476c308be54',ATTEST:'e811afab19b97a750d6b1b77a789790912d05a8675c6f8937b5b2125ed2922cf',AIM:'db5b7944e9b9cf49e6fa274dfde5b33690e35a67fb6932ec428f9126acf2f13c',BOOT:'7fd7cadec5d89cf3104ff049aaad48bd43a4895011be1309867c0df32d3923db'}
STEM='frontier-r92-native-playable-private'; ENTRY='frontier-four-r92-native-playable-private.html'; SCENE='res://frontier_r51_spacing_view.tscn'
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
 need(sha(S/'source-receipt.json')==SRC_SHA and sha(B/'full-files.json')==B_SHA,'exact R92 and R90 receipts')
 r=scan(S/'project');b=scan(B/'project');need(b==get(B/'full-files.json'),'R90 unchanged')
 a=get(S/'source-receipt.json')
 for n in ['source','import','full']:
  f=S/f'{n}-files.json';need([len(sub(r,n)),sha(f)]==a[n] and get(f)==sub(r,n),'exact R92 '+n)
 need(a['native_photo_forest_fallback'] and a['observer_only'] and a['paid_contact_preserved'] and not a['actual_runtime'],'private source identity')
 allowed={'frontier_r51_spacing_view.gd','frontier_r53_spacing_district_contact.gd'}
 need(all(r.get(k)==v for k,v in b.items() if k not in allowed),'same exact R90 contact model, dense native forest, worker, camera, assets')
 need(r['frontier_r50_timber_reserved_contacts_candidate.gd']=='e2467263bcc0b9591b3de42262243295debf03eb2f26231256f7411e120ec0ca' and r['frontier_r82_native_environment.gd']=='f1a8c8eefa8edecb386ca91d998ab509580c24180f02d3e0d2d6a3625d3aac5d' and r['frontier_r90_native_compact_aim.gd']=='060a75ef672cbaf8433ad7c11d08fd1ba10779a83fb71ec3c64ab42617aa3f45' and r['frontier_r89_native_courtyard.gd']=='e26f833a8eb08c88f6db00d3f22bed3519b42b06f09a48add68c0360c0b34421','exact current native helpers')
 proof=W/'vc-r92-four-courtyard-native-proof/actual-native-receipt.json';need(sha(proof)=='ddfe1d1a61062c820092026542812bb32214efa222adfbb8c2eee4c3a9d0b3d9' and get(proof)['actual']['pass'],'actual R92 exact source native courtyard proof')
 paid=W/'vc-r90-native-paid-guard-contact-proof/actual-native-receipt.json';need(sha(paid)=='0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','separate exact actual paid contact proof')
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
 need(i==sub(source,'import'),'exact inherited 538 import bytes')
 return r
def pack_audit(path,project,source):
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack,inspect_spacing
 p=Pack(path);ex=[pathlib.Path(x).stem for x in fixture_names(source)]+[FIX.stem,'frontier_r48_timber_worker_spacing_candidate']
 req=['frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r82_native_environment.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','frontier_r83_startup_transition_bridge.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r90_native_compact_aim.gd','frontier_r50_timber_reserved_contacts_candidate.gd']
 proof=inspect_spacing(path,SCENE,req,ex)
 raw={k:v for k,v in source.items() if k.startswith(('art/native-r70-hd/','art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/','art/native-r83-workers/')) and k.endswith(('.bin','.json','.md'))}
 need(sum(k.endswith('.bin') for k in raw)==21 and all(bsha(p.read(k))==v for k,v in raw.items()),'exact genuine native HD ground/architecture/worker source maps and credits packed')
 packed={k:bsha(p.read(k)) for k in p.entries if k.startswith('.godot/imported/')}
 need(packed and all(source.get(k)==v for k,v in packed.items()),'actual imported resource byte closure')
 for body in ['tevy-castle-keep-lod1-standard','vinish-farmer-detail-body']:
  need(any(k.startswith('.godot/imported/'+body+'.glb-') and k.endswith('.scn') for k in packed),'actual imported source scene '+body)
 need(not any(k.startswith('art/native-r86-forest/') or 'tevy-european-beech-lod2-standard' in k for k in p.entries),'R88 forest pilot not packed')
 need(not any(re.search(r'(^|/)[^/]*(?:proof|fixture|qualify)[^/]*\.(?:gdc|gd\.remap)$',k,re.I) for k in p.entries),'no proof fixture scripts packed')
 return {'compiled_resources':proof,'raw_native_hd_sources':raw,'packed_imports':packed,'all_fixture_scripts_excluded':True}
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
 post=validate_post(p,r);need(audit_source()==r,'R92 and R90 frozen')
 pack=out/'output'/(STEM+'.pck');pa=pack_audit(pack,p,r)
 html=(out/'output'/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'native no-thread config')
 cfg=json.loads(m[0]);need(cfg['executable']==STEM and cfg['experimentalVK'] is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size,'exact native engine config')
 q={'schema':'vc-r92-private-native-only-actual-export/1','source_receipt_sha256':SRC_SHA,'pack_sha256':sha(pack),'source_after':post,'raw_sha256':sha(log),'files':{x.name:row(x) for x in (out/'output').iterdir() if x.is_file()},'config':cfg,'audit':pa,'actual_export':True,'exact_separate_paid_contact_proof_sha256':'0ece64ce13624aa4685cb67ee3d147b15a9f77b8aa95f95c5c264873a3003aa3','exact_preexport_native_courtyard_proof_sha256':'ddfe1d1a61062c820092026542812bb32214efa222adfbb8c2eee4c3a9d0b3d9','native_only_private':True,'public':False,'browser':False}
 write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))
def verify_export(out,expected):
 r=audit_source();f=out/'export-receipt.json';need(sha(f)==expected,'exact export receipt');q=get(f);p=out/'project'
 need(q['schema']=='vc-r92-private-native-only-actual-export/1' and q['source_receipt_sha256']==SRC_SHA and q['actual_export'] and not q['public'] and q['native_only_private'] and scan(p)==q['source_after']==validate_post(p,r),'exact actual export source')
 need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')
 need({x.name:row(x) for x in (out/'output').iterdir() if x.is_file()}==q['files'],'actual exact export files')
 pack=out/'output'/(STEM+'.pck');need(sha(pack)==q['pack_sha256'] and pack_audit(pack,p,r)==q['audit'],'exact pack byte audit')
 return q
def prepare(out,ex,exsha):
 q=verify_export(ex,exsha);out=fresh(out,sum(x.stat().st_size for x in (ex/'project').rglob('*') if x.is_file()));shutil.copytree(ex/'project',out/'project')
 need(scan(out/'project')==q['source_after'],'exact separate proof copy')
 shutil.copy2(FIX,out/'project'/FIX.name)
 for n in ['data','cache','config']:(out/n).mkdir()
 write(out/'prepare-receipt.json',{'export_sha256':exsha,'pack_sha256':q['pack_sha256'],'fixture_sha256':sha(FIX),'actual_run':False})
 print('Run exactly once: env XDG_DATA_HOME='+str(out/'data')+' XDG_CACHE_HOME='+str(out/'cache')+' XDG_CONFIG_HOME='+str(out/'config')+' timeout 95s '+str(ENGINE)+' --headless --path '+str(out/'project')+' --resolution 960x540 --script res://'+FIX.name+' > '+str(out/'native.log')+' 2>&1; echo $? > '+str(out/'native.exit'))
def admit(out,ex,exsha):
 q=verify_export(ex,exsha);need((out/'native.exit').read_text().strip()=='0','actual native proof exit')
 text=(out/'native.log').read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR|FAIL)[: ]',text),'actual native proof clean')
 rows=scan(out/'project');need(rows==q['source_after']|{FIX.name:sha(FIX)},'actual proof-only source unchanged')
 mark=[x.split('R89_NATIVE_COURTYARD_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R89_NATIVE_COURTYARD_PROOF ')];need(len(mark)==1,'one actual native marker')
 a=json.loads(mark[0]);env=a['actual'];rows=env['actual_current_retired_paving']
 need(a['pass'] and not a['failures'] and not a['actual_raster'] and a['actual_native_query']==0 and a['actual_native_mask_cells']==81 and a['actual_unchanged_old_mesh'] and a['old_restored_on_explicit_scope_loss'] and {r['seat'] for r in rows}>={0} and all(r['actual_legacy_square_hidden'] and r['actual_original_paving_mesh_retained'] and r['actual_original_query_body_retained'] and r['actual_ground_source_pixels']==[2048,2048] and r['actual_earth_atlas_samples']>0 and r['actual_stone_atlas_samples']>0 for r in rows),'actual native courtyard retirement, source binding, query and scope loss restoration')
 result={'schema':'vc-r92-native-only-post-export-binding-proof/1','export_sha256':exsha,'pack_sha256':q['pack_sha256'],'actual':a,'raw_sha256':sha(out/'native.log'),'fixture_sha256':sha(FIX),'actual_native_run':True,'native_only_private':True,'browser':False}
 write(out/'native-proof-receipt.json',result);print(sha(out/'native-proof-receipt.json'))
def stage(out,ex,exsha,proof,psha):
 q=verify_export(ex,exsha);p=proof/'native-proof-receipt.json';need(sha(p)==psha,'exact actual post-export proof')
 v=get(p);need(v['schema']=='vc-r92-native-only-post-export-binding-proof/1' and v['actual_native_run'] and v['pack_sha256']==q['pack_sha256'] and v['export_sha256']==exsha and v['actual']['pass'] and v['native_only_private'] and sha(proof/'native.log')==v['raw_sha256'],'actual native binding scope')
 need(scan(proof/'project')==q['source_after']|{FIX.name:sha(FIX)} and (proof/'native.exit').read_text().strip()=='0','exact postexport proof source')
 out=fresh(out,sum(x['bytes'] for x in q['files'].values()));(out/'runtime').mkdir()
 pack=STEM+'-'+q['pack_sha256']+'.pck'
 for n,r in q['files'].items():
  if n.endswith('.html'):continue
  dst=out/(pack if n.endswith('.pck') else n);shutil.copy2(ex/'output'/n,dst);need(row(dst)==r,'actual export file copy')
 # Passive packet decoder from exact native host; no Three assets.
 hostsource={'host_template_sha256':sha(HOST),'attest_module_sha256':sha(ATTEST),'boot_template_sha256':sha(BOOT),'scope':'native packet readback only; no render/lease/commands'}
 write(out/'passive-host-source.json',hostsource);hsrc=sha(out/'passive-host-source.json')
 host=HOST.read_text()
 for k,val in [('QUALIFIED_PACK_SHA256',q['pack_sha256']),('QUALIFIED_ROUTE_PROOF_SHA256',psha),('QUALIFIED_RENDER_SOURCE_SHA256',hsrc)]:
  marker=k+"=''";need(host.count(marker)==1,'one host pin');host=host.replace(marker,k+"='"+val+"'")
 (out/'runtime/r83-startup-admission.mjs').write_text(host);shutil.copy2(ATTEST,out/'runtime/r65-frame-attest.mjs');shutil.copy2(AIM,out/'runtime/wait-current-four-native-aim-r90.mjs')
 manifest={'schema':'vc-r92-private-native-only-stage/1','private':True,'public':False,'native_only_private':True,'wire':WIRE,'profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','stem':STEM,'pack':{'path':pack,**row(out/pack)},'wasm':{'path':STEM+'.wasm',**row(out/(STEM+'.wasm'))},'post_export_proof_sha256':psha,'passive_host_source_sha256':hsrc,'files':{'runtime/'+n:row(out/'runtime'/n) for n in ['r83-startup-admission.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs']}}
 write(out/'native-only-manifest.json',manifest);mf=out/'native-only-manifest.json'
 boot=BOOT.read_text().replace("MANIFEST_SHA=''","MANIFEST_SHA='"+sha(mf)+"'").replace('MANIFEST_BYTES=0','MANIFEST_BYTES='+str(mf.stat().st_size));bootpath=out/'runtime/native-only-boot.mjs';bootpath.write_text(boot)
 cfg=dict(q['config']);cfg['mainPack']=pack;cfg['fileSizes']={pack:manifest['pack']['bytes'],STEM+'.wasm':manifest['wasm']['bytes']};cfg['ensureCrossOriginIsolationHeaders']=False;cfg['persistentPaths']=[]
 html=(ex/'output'/(STEM+'.html')).read_text();# Preserve exact Godot native CSS/body/viewport and replace generated script only.
 script=re.search(r'<script[^>]*src="'+re.escape(STEM)+r'\.js"[^>]*></script>',html);need(script,'actual generated native engine script')
 end=html.index('</body>');need(script.start()<end and 'const GODOT_CONFIG' in html[script.end():end],'actual generated native launch tail')
 html=html[:script.start()]+f'<script src="{STEM}.js" integrity="{sri(out/(STEM+".js"))}" crossorigin="anonymous"></script>\n<script type="application/json" id="r92-native-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n'+f'<script type="module" src="runtime/native-only-boot.mjs" integrity="{sri(bootpath)}" crossorigin="anonymous"></script>\n'+html[end:]
 (out/ENTRY).write_text(html);need('const GODOT_CONFIG' not in html and 'three-toggle' not in html,'no separate renderer/menu')
 files={x.relative_to(out).as_posix():row(x) for x in out.rglob('*') if x.is_file()}
 write(out/'stage-receipt.json',{'schema':'vc-r92-native-only-stage-receipt/1','entry':ENTRY,'private':True,'public':False,'native_only_private':True,'actual_export_sha256':exsha,'actual_post_export_native_proof_sha256':psha,'pack_sha256':q['pack_sha256'],'manifest_sha256':sha(mf),'files':files,'browser':False})
 print(sha(out/'stage-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sp=a.add_subparsers(dest='action',required=True)
 e=sp.add_parser('audit')
 e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path)
 for cmd in ['prepare-proof','admit-proof','stage']:
  e=sp.add_parser(cmd);e.add_argument('out',type=pathlib.Path);e.add_argument('export',type=pathlib.Path);e.add_argument('--export-sha',required=True)
  if cmd=='stage':e.add_argument('proof',type=pathlib.Path);e.add_argument('--proof-sha',required=True)
 a=a.parse_args()
 try:
  if a.action=='audit':print('source exact',len(audit_source()))
  elif a.action=='export':export(a.out)
  elif a.action=='prepare-proof':prepare(a.out,a.export,a.export_sha)
  elif a.action=='admit-proof':admit(a.out,a.export,a.export_sha)
  else:stage(a.out,a.export,a.export_sha,a.proof,a.proof_sha)
 except Exception as exc:sys.exit('HOLD: '+str(exc))
